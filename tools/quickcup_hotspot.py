#!/usr/bin/env python3
"""Read-only QuickCup hotspot and fixed thermocouple analysis; never runs CFD."""
import argparse
import bisect
import csv
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re

NUM = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
HEIGHTS = (20,25,30,32,33,34,35,36,36.5,37,37.5,38,38.5,39)

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def schedule(case, start, end, step):
    start,end,step=map(Decimal,(start,end,step))
    need(start.is_finite() and end.is_finite() and step.is_finite()
         and start>=0 and end>start and step>0 and (end-start)%step==0,
         "invalid time grid")
    need((end-start)/step<=100000,"time grid too large")
    return [(float(t),format(t.normalize(),"f")) for t in
            (start+i*step for i in range(int((end-start)/step)+1))]

def profile(path):
    lines=path.read_text(encoding="utf-8").splitlines()
    header=next((s.split() for s in lines if s.lstrip().startswith("#")),[])
    need(header[:6]==["#","y","U_x","U_y","U_z","T"],"unexpected profile header: "+str(path))
    rows=[tuple(map(float,s.split())) for s in lines if s.strip() and not s.lstrip().startswith("#")]
    need(len(rows)>=2 and all(len(r)>=5 and all(math.isfinite(v) for v in r) and r[4]>0 for r in rows)
         and all(a[0]<b[0] for a,b in zip(rows,rows[1:])), "invalid profile rows: "+str(path))
    return [(r[0],r[4]) for r in rows]

def interp(rows,y):
    xs=[r[0] for r in rows]
    i=bisect.bisect_left(xs,y)
    if i<len(xs) and math.isclose(xs[i],y,abs_tol=1e-12,rel_tol=0):
        return rows[i][1]
    need(0<i<len(xs),"candidate outside sampled line; extrapolation refused")
    a,b=rows[i-1],rows[i]
    return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])

def ranking(times, series):
    duration=times[-1]-times[0]
    need(duration>0,"at least two times required")
    def result(name, e):
        area=math.fsum((a*a+b*b)*.5*(t1-t0)
             for a,b,t0,t1 in zip(e,e[1:],times,times[1:]))
        return dict(candidate=name,rms_K=math.sqrt(area/duration),max_error_K=max(e))
    return sorted((result(k,v) for k,v in series.items()),key=lambda r:(r["rms_K"],r["max_error_K"],r["candidate"]))

def profiles(case, times, heights, bottom, band, group="verticalProfiles"):
    summary=[]; errors={str(h):[] for h in heights}; hashes={}
    for t,label in times:
        p=case/"postProcessing/metal"/group/label/"line_x20mm.xy"
        rows=profile(p); hashes[str(p.relative_to(case))]=digest(p)
        mx=max(v for _,v in rows)
        exact=[(y-bottom)*1000 for y,v in rows if v==mx]
        near=[(y-bottom)*1000 for y,v in rows if mx-v<=band]
        row=dict(time_s=t,Tmax_axial_K=mx,max_height_min_mm=min(exact),max_height_max_mm=max(exact),
                 exact_max_sample_count=len(exact),near_hot_height_min_mm=min(near),near_hot_height_max_mm=max(near),
                 near_hot_sample_count=len(near),sample_count=len(rows))
        for h in heights:
            value=interp(rows,bottom+h/1000)
            error=max(0.0,mx-value)
            errors[str(h)].append(error)
            row[f"T_h{h}_K"]=value
        summary.append(row)
    return summary,dict(scope="AXIAL_SAMPLES_ONLY",hot_band_K=band,bottom_y_m=bottom,
                        input_sha256=hashes,ranking=ranking([t for t,_ in times],errors),
                        scientific_validation="NOT_PERFORMED",final_solidification="NOT_DETERMINED_FROM_LINE")

def native_field(path,kind,n,dimensions):
    raw=path.read_text(encoding="utf-8")
    raw=re.sub(r"/\*.*?\*/|//[^\n]*","",raw,flags=re.S)
    head,sep,body=raw.partition("internalField")
    need(sep and re.search(r"\bformat\s+ascii\s*;",head),"ASCII native field required: "+str(path))
    need(re.search(r"\bclass\s+vol"+("Scalar" if kind=="scalar" else "Vector")+r"Field\s*;",head),
         "unexpected native field class: "+str(path))
    dim=re.search(r"\bdimensions\s*\[([^\]]+)\]\s*;",head)
    need(dim and tuple(map(float,dim.group(1).split()))==dimensions,"unexpected field dimensions: "+str(path))
    token=NUM if kind=="scalar" else r"\(\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM+r"\s*\)"
    def parse(s):
        v=tuple(map(float,re.findall(NUM,s)))
        need(all(math.isfinite(x) for x in v),"nonfinite native field")
        return v[0] if kind=="scalar" else v
    uniform=re.match(r"\s*uniform\s+("+token+r")\s*;",body)
    if uniform:
        return [parse(uniform.group(1))]*n
    many=re.match(r"\s*nonuniform\s+List<"+kind+r">\s*(\d+)\s*\((.*?)\)\s*;",body,re.S)
    need(many and int(many.group(1))==n,"missing field or wrong native cell count: "+str(path))
    payload=many.group(2)
    matches=list(re.finditer(token,payload))
    need(len(matches)==n and not re.sub(token,"",payload).strip(),"malformed native field: "+str(path))
    return [parse(m.group()) for m in matches]

def centroid(ids,centres,volumes):
    weight=math.fsum(volumes[i] for i in ids)
    return [math.fsum(centres[i][k]*volumes[i] for i in ids)/weight for k in range(3)]

def volume(case,times,heights,bottom,band,n,geometry_time,threshold,x,z):
    region="metal"; dims=(0,0,0,0,0,0,0)
    mesh=case/"constant"/region/"polyMesh"
    need(all((mesh/f).is_file() for f in ("points","faces","owner","neighbour","boundary")),
         "reconstructed static metal polyMesh required")
    # Reject moving/remeshed cases, even if the changed mesh lies outside selected times.
    for p in case.iterdir():
        if p.is_dir() and re.fullmatch(NUM,p.name):
            need(not (p/region/"polyMesh").exists() and not (p/"polyMesh").exists(),
                 "time-dependent mesh unsupported")
    geo=case/geometry_time/region
    cp,vp=geo/"C",geo/"V"
    centres=native_field(cp,"vector",n,(0,1,0,0,0,0,0))
    volumes=native_field(vp,"scalar",n,(0,3,0,0,0,0,0))
    need(all(v>0 for v in volumes) and len(set(centres))==n,"invalid geometry")
    total=math.fsum(volumes)
    candidates={}
    for h in heights:
        target=(x,bottom+h/1000,z)
        i=min(range(n),key=lambda j:math.dist(centres[j],target))
        candidates[str(h)]=dict(cell_id=i,requested_xyz_m=target,cell_xyz_m=centres[i],
                                 distance_m=math.dist(centres[i],target))
    hashes={str(p.relative_to(case)):digest(p) for p in [cp,vp,*[mesh/f for f in ("points","faces","owner","neighbour","boundary")]]}
    errors={k:[] for k in candidates}; last=[None]*n; summary=[]
    for k,(t,label) in enumerate(times):
        tp=case/label/region/"T"; ap=case/label/region/"phaseChangeSource:alpha1"
        T=native_field(tp,"scalar",n,(0,0,0,1,0,0,0))
        alpha=native_field(ap,"scalar",n,dims)
        need(all(v>0 for v in T) and all(0<=a<=1 for a in alpha),"unphysical T or alphaL; verify field convention")
        for p in (tp,ap): hashes[str(p.relative_to(case))]=digest(p)
        mx=max(T); exact=[i for i,v in enumerate(T) if v==mx]
        near=[i for i,v in enumerate(T) if mx-v<=band]
        liquid=[i for i,a in enumerate(alpha) if a>threshold]
        for i in liquid: last[i]=k
        c=centroid(near,centres,volumes)
        e=centroid(exact,centres,volumes)
        row=dict(time_s=t,Tmax_K=mx,max_cell_count=len(exact),max_representative_cell_id=exact[0],
                 max_x_m=centres[exact[0]][0],max_y_m=centres[exact[0]][1],max_z_m=centres[exact[0]][2],
                 exact_max_centroid_x_m=e[0],exact_max_centroid_y_m=e[1],exact_max_centroid_z_m=e[2],
                 hot_band_centroid_x_m=c[0],hot_band_centroid_y_m=c[1],hot_band_centroid_z_m=c[2],
                 hot_band_volume_fraction=math.fsum(volumes[i] for i in near)/total,
                 alphaL_volume_mean=math.fsum(v*a for v,a in zip(volumes,alpha))/total,
                 liquid_threshold_volume_fraction=math.fsum(volumes[i] for i in liquid)/total)
        for h,d in candidates.items():
            value=T[d["cell_id"]]; errors[h].append(mx-value); row[f"T_h{h}_K"]=value
        summary.append(row)
    observed=[i for i,k in enumerate(last) if k is not None]
    last_k=max((last[i] for i in observed),default=None)
    ids=[i for i in observed if last[i]==last_k]
    end_k=len(times)-1
    status=("NO_LIQUID_ABOVE_THRESHOLD_OBSERVED" if last_k is None else
            "RIGHT_CENSORED_LIQUID_REMAINS" if last_k==end_k else "FINAL_OBSERVED_THRESHOLD_CROSSING")
    last_region=dict(status=status,threshold_alphaL=threshold,
        last_above_time_s=None if last_k is None else times[last_k][0],
        first_saved_time_after_last_above_s=None if last_k is None or last_k==end_k else times[last_k+1][0],
        cell_count=len(ids),volume_weighted_centroid_xyz_m=centroid(ids,centres,volumes) if ids else None,
        cell_ids=ids)
    return summary,dict(scope="VOLUMETRIC_CELL_CENTRES_STATIC_MESH",hot_band_K=band,cell_count=n,
                        volume_m3=total,liquid_threshold=threshold,final_liquid_region=last_region,
                        candidate_mapping=candidates,input_sha256=hashes,
                        ranking=ranking([t for t,_ in times],errors),scientific_validation="NOT_PERFORMED",
                        caveat="Nearest cell centre is not a probe interpolation or feasibility check; threshold crossing is interval-censored and only within saved window.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("profiles","volume"))
    p.add_argument("--case",type=Path,required=True); p.add_argument("--out",type=Path,required=True)
    p.add_argument("--start",default="0");p.add_argument("--end",required=True);p.add_argument("--step",required=True)
    p.add_argument("--heights",type=float,nargs="+",default=HEIGHTS)
    p.add_argument("--bottom-y",type=float,default=-.04);p.add_argument("--band",type=float,default=.5)
    p.add_argument("--profile-group",choices=("verticalProfiles","verticalProfilesB3D"),default="verticalProfiles")
    p.add_argument("--expected-cells",type=int);p.add_argument("--geometry-time",default="0")
    p.add_argument("--liquid-threshold",type=float,default=.01)
    p.add_argument("--x",type=float,default=.0259);p.add_argument("--z",type=float,default=.0259)
    a=p.parse_args()
    case=a.case.resolve();out=a.out.resolve()
    need(case.is_dir() and not out.exists() and not out.is_relative_to(case) and not case.is_relative_to(out),
         "output must be fresh and outside original case")
    need(all(math.isfinite(h) and h>=0 for h in a.heights) and len(set(a.heights))==len(a.heights)
         and math.isfinite(a.band) and a.band>=0 and all(math.isfinite(v) for v in (a.bottom_y,a.x,a.z))
         and 0<=a.liquid_threshold<1,"invalid candidate/band/threshold")
    times=schedule(case,a.start,a.end,a.step)
    if a.mode=="profiles":
        rows,report=profiles(case,times,a.heights,a.bottom_y,a.band,a.profile_group)
    else:
        need(a.expected_cells and a.expected_cells>0,"--expected-cells required for volume")
        need(re.fullmatch(NUM,a.geometry_time),"geometry time must be numeric")
        rows,report=volume(case,times,a.heights,a.bottom_y,a.band,a.expected_cells,
                           a.geometry_time,a.liquid_threshold,a.x,a.z)
    report.update(case=str(case),time_start_s=times[0][0],time_end_s=times[-1][0],
                  saved_states=len(times),solver_executed=False)
    out.mkdir(parents=True,exist_ok=False)
    with (out/"trajectory.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="input_sha256"},indent=2,allow_nan=False))
if __name__=="__main__":
    main()
