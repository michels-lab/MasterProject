#!/usr/bin/env python3
"""Read-only archived QuickCup spatial/thermal analysis. No OpenFOAM calls."""
from __future__ import annotations
import argparse
import csv
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import tarfile
import tempfile

from quickcup_hotspot import HEIGHTS, need, interp, ranking, digest
from thermal_probe_engine import Candidate, Study, export_candidates, write_points, write_pvd

AXIS={"x":0,"y":1,"z":2}
THRESHOLDS=(.01,.001)
ALPHA_ROUNDOFF=1e-12

def checked_alpha(value,stats=None,context=""):
    need(math.isfinite(value) and -ALPHA_ROUNDOFF<=value<=1+ALPHA_ROUNDOFF,
         f"invalid phase: {context}, alpha={value}")
    if value<0 or value>1:
        if stats is not None:
            stats["count"]+=1
            stats["max_abs_correction"]=max(stats["max_abs_correction"],abs(value-min(1,max(0,value))))
        return min(1,max(0,value))
    return value

def roundoff_stats():
    return {"tolerance":ALPHA_ROUNDOFF,"count":0,"max_abs_correction":0.0}

def clock(start,end,step):
    a,b,c=map(Decimal,(start,end,step))
    need(c>0 and b>a and (b-a)%c==0,"invalid clock")
    return [a+i*c for i in range(int((b-a)/c)+1)]

def read_series(text):
    rows=[tuple(map(float,line.split())) for line in text.splitlines()
          if line.strip() and not line.lstrip().startswith("#")]
    need(len(rows)>1 and all(len(r)==2 and all(map(math.isfinite,r)) for r in rows)
         and all(a[0]<b[0] for a,b in zip(rows,rows[1:])),"bad scalar series")
    return rows

def read_lines(report):
    s=report["sampling"]
    out={}
    for name,d in s["original_profiles"].items():
        out[("verticalProfiles" if name=="line_x20mm" else "horizontalProfiles",name)]=d
    for name,d in s["additional_3D_profiles"].items():
        out[("additional3DProfiles",name)]=d
    need(len(out)==17 and ("verticalProfiles","line_x20mm") in out,"expected 17 source lines")
    return out

def xy(text,d,stats=None):
    lines=text.splitlines()
    header=next((l.strip()[1:].split() for l in lines if l.lstrip().startswith("#")),[])
    need(header and header[0]==d["axis"] and header.count("T")==1,"profile axis/T header mismatch")
    ai=[i for i,x in enumerate(header) if x=="phaseChangeSource:alpha1" or x.startswith("phaseChang")]
    need(len(ai)==1,"missing/ambiguous phase fraction column")
    ti=header.index("T"); ai=ai[0]
    rows=[tuple(map(float,l.split())) for l in lines if l.strip() and not l.lstrip().startswith("#")]
    need(2<=len(rows)<=int(d["points"]) and all(len(r)==len(header) for r in rows),"profile point count/width mismatch")
    need(all(a[0]<b[0] for a,b in zip(rows,rows[1:])),"profile axis not increasing")
    start,end=d["start"],d["end"]; k=AXIS[d["axis"]]
    need(end[k]>start[k],"invalid coordinate mapping")
    vals=[]; indices=[]
    for row in rows:
        q=row[0]; r=(q-start[k])/(end[k]-start[k])
        i=round(r*(int(d["points"])-1))
        need(0<=i<int(d["points"]),"sample outside requested coordinate grid")
        indices.append(i)
        nominal=start[k]+(end[k]-start[k])*i/(int(d["points"])-1)
        need(abs(q-nominal)<=2e-7,f"coordinate mismatch: q={q}, nominal={nominal}, index={i}, geometry={d}")
        need(math.isfinite(row[ti]) and row[ti]>0,f"invalid temperature: q={q}, T={row[ti]}")
        alpha=checked_alpha(row[ai],stats,f"q={q}")
        # Only coordinate, temperature and phase participate in this analysis.
        # Other diagnostic columns are not consumed (e.g. undefined derivatives at t=0).
        xyz=tuple(start[j]+r*(end[j]-start[j]) for j in range(3))
        vals.append((xyz,row[ti],alpha))
    need(all(b==a+1 for a,b in zip(indices,indices[1:])),"interior sample gaps; refusing interpolation across holes")
    if d["axis"]=="y":need(len(rows)==int(d["points"]),"vertical profile coverage incomplete")
    return vals

def assemble(root,tmp,manifest):
    need(manifest["complete"] is True and manifest["volume_fields_included"] is False,"unexpected archive contract")
    sha=hashlib.sha256(); count=0
    with tmp.open("xb") as f:
        for i,part in enumerate(manifest["parts"]):
            name=f"archive.tar.gz.part{i:06d}"
            need(part["name"]==name,"part order mismatch")
            p=root/name
            need(p.stat().st_size==part["bytes"] and digest(p)==part["sha256"],"archive part hash/size mismatch")
            with p.open("rb") as src:
                while data:=src.read(1024*1024):
                    f.write(data);sha.update(data);count+=len(data)
    need(count==manifest["archive_bytes"] and sha.hexdigest()==manifest["archive_sha256"],"archive hash/size mismatch")

def collect_archive(root,lines,times,case_name,stats=None):
    """Read selected native profiles only; never extract arbitrary tar members."""
    wanted=set(times); results={}; aux={}; hashes={}
    manifest=json.loads((root/"MANIFEST.json").read_text())
    need(manifest["case"]==case_name and manifest["native_runtime_coverage_complete"] is True,"case/coverage mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"verified.tar.gz";assemble(root,path,manifest)
        with tarfile.open(path,"r:gz") as tar:
            for m in tar:
                parts=PurePosixPath(m.name).parts
                if len(parts)<4 or tuple(parts[:3])!=(case_name,"postProcessing","metal"):
                    continue
                rel=parts[3:]
                isprofile=len(rel)==3 and (rel[0],Path(rel[2]).stem) in lines and rel[2].endswith(".xy")
                isaux=rel in (("temperatureProbe","0","T"),("temperatureProbe","0","phaseChangeSource:alpha1"),
                              ("metalMeanLiquidFraction","0","volFieldValue.dat"))
                if not (isprofile or isaux):continue
                need(m.isfile() and m.size<=50_000_000,"unsafe selected archive member")
                if isprofile:
                    t=Decimal(rel[1])
                    if t not in wanted:continue
                    key=(t,rel[0],Path(rel[2]).stem)
                    need(key not in results,"duplicate archived profile")
                else:
                    key="/".join(rel);need(key not in aux,"duplicate archive series")
                data=tar.extractfile(m).read()
                hashes[m.name]=hashlib.sha256(data).hexdigest()
                if isprofile:
                    try: results[key]=xy(data.decode(),lines[key[1:]],stats)
                    except ValueError as exc: raise ValueError(f'{m.name}: {exc}') from exc
                else:aux[key]=read_series(data.decode())
    return results,aux,hashes,manifest

def collect_tree(case,lines,times,start_label,stats=None):
    results={};aux={};hashes={}
    pp=case/"postProcessing/metal"
    for t in times:
        label=format(t.normalize(),"f")
        for (group,name),d in lines.items():
            p=pp/group/label/(name+".xy")
            try: results[(t,group,name)]=xy(p.read_text(),d,stats)
            except ValueError as exc: raise ValueError(f"{p}: {exc}") from exc
            hashes[str(p.relative_to(case))]=digest(p)
    for g,name in (("temperatureProbe","T"),("temperatureProbe","phaseChangeSource:alpha1"),
                   ("metalMeanLiquidFraction","volFieldValue.dat")):
        p=pp/g/start_label/name
        aux[f"{g}/0/{name}"]=read_series(p.read_text())
        hashes[str(p.relative_to(case))]=digest(p)
    return results,aux,hashes,None

def diff(t,v):
    # Nonuniform 3-point Lagrange derivative and curvature; omit endpoints.
    a=[None]*len(v);b=[None]*len(v)
    for i in range(1,len(v)-1):
        h=t[i]-t[i-1];k=t[i+1]-t[i]
        l=(v[i]-v[i-1])/h;r=(v[i+1]-v[i])/k
        a[i]=(k*l+h*r)/(h+k);b[i]=2*(r-l)/(h+k)
    return a,b

def slope_window(t,v,half):
    # Local least-squares slope on the exact physical time window.
    import bisect
    out=[]
    # Prefix sums reduce dense 1 ms probe regression from O(N*window) to O(N).
    # Center global coordinates; windows are local in physical time.
    xs0=[x-t[0] for x in t]; ys0=[x-v[0] for x in v]
    from itertools import accumulate
    sx=[0.0,*accumulate(xs0)];sy=[0.0,*accumulate(ys0)]
    sxx=[0.0,*accumulate(x*x for x in xs0)];sxy=[0.0,*accumulate(x*y for x,y in zip(xs0,ys0))]
    for i,x in enumerate(t):
        if x-t[0]<half-1e-9 or t[-1]-x<half-1e-9:out.append(None);continue
        lo=bisect.bisect_left(t,x-half-1e-9);hi=bisect.bisect_right(t,x+half+1e-9)
        n=hi-lo
        if n<3:out.append(None);continue
        xsum=sx[hi]-sx[lo];ysum=sy[hi]-sy[lo]
        den=sxx[hi]-sxx[lo]-xsum*xsum/n
        need(den>0,"degenerate physical-time regression window")
        out.append((sxy[hi]-sxy[lo]-xsum*ysum/n)/den)
    return out

def csvwrite(p,rows):
    with p.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def analyze(results,aux,lines,times,heights,stats=None):
    need(len(results)==len(lines)*len(times),"incomplete exact spatial coverage")
    floats=list(map(float,times))
    mean=aux["metalMeanLiquidFraction/0/volFieldValue.dat"]
    mean_lookup=dict(mean)
    need(all(t in mean_lookup for t in floats),"mean alpha clock mismatch")
    means=[checked_alpha(mean_lookup[t],stats,f"mean t={t}") for t in floats]
    probe=aux["temperatureProbe/0/T"];probe_alpha=aux["temperatureProbe/0/phaseChangeSource:alpha1"]
    need([t for t,_ in probe]==[t for t,_ in probe_alpha] and
         math.isclose(probe[0][0],floats[0],abs_tol=1e-8) and
         math.isclose(probe[-1][0],floats[-1],abs_tol=1e-8),"probe source clock mismatch")
    need(all(v>0 for _,v in probe),"invalid probe T")
    last={q:None for q in THRESHOLDS}; last_pts={q:[] for q in THRESHOLDS}
    curves=[]; errors={str(h):[] for h in heights}
    for t,ft,avg in zip(times,floats,means):
        pts=[v for g,n in lines for v in results[(t,g,n)]]
        axis=results[(t,"verticalProfiles","line_x20mm")]
        axial=[(v[0][1],v[1]) for v in axis]; axalpha=[(v[0][1],v[2]) for v in axis]
        mx=max(v[1] for v in pts);ax=max(v for _,v in axial)
        exact=[v[0] for v in pts if v[1]==mx];near=[v[0] for v in pts if mx-v[1]<=.5]
        row=dict(time_s=ft,sample_count=len(pts),Tmax_sampled_K=mx,Tmax_axial_K=ax,off_axis_gap_K=mx-ax,
                 exact_sample_count=len(exact),near_hot_sample_count=len(near),
                 exact_x_min_m=min(v[0] for v in exact),exact_x_max_m=max(v[0] for v in exact),
                 exact_z_min_m=min(v[2] for v in exact),exact_z_max_m=max(v[2] for v in exact),
                 hot_sample_centroid_x_m=math.fsum(v[0] for v in near)/len(near),
                 hot_sample_centroid_y_m=math.fsum(v[1] for v in near)/len(near),
                 hot_sample_centroid_z_m=math.fsum(v[2] for v in near)/len(near),
                 max_h_min_mm=(min(v[1] for v in exact)+.04)*1000,
                 max_h_max_mm=(max(v[1] for v in exact)+.04)*1000,
                 hot_band_x_min_m=min(v[0] for v in near),hot_band_x_max_m=max(v[0] for v in near),
                 hot_band_y_min_m=min(v[1] for v in near),hot_band_y_max_m=max(v[1] for v in near),
                 hot_band_z_min_m=min(v[2] for v in near),hot_band_z_max_m=max(v[2] for v in near),
                 alphaL_volume_mean=avg,alphaL_sampled_max=max(v[2] for v in pts))
        for q in THRESHOLDS:
            liquid=[v[0] for v in pts if v[2]>q]
            if liquid:last[q]=ft;last_pts[q]=liquid
        for h in heights:
            val=interp(axial,h/1000-.04)
            row[f"T_h{h}_K"]=val;row[f"alphaL_h{h}"]=interp(axalpha,h/1000-.04)
            errors[str(h)].append(max(0,mx-val))
        curves.append(row)
    # Observed final interval with native mean alpha exactly zero; no claim of physical solidus.
    positive=[i for i,a in enumerate(means) if a>0]
    k=max(positive,default=None)
    end=(None if k is None or k==len(means)-1 else k+1)
    phase={"last_positive_mean_s":None if k is None else floats[k],
           "first_saved_zero_after_last_positive_s":None if end is None else floats[end],
           "final_mean":means[-1],"right_censored":means[-1]>0}
    solidrank=ranking(floats[:end+1],{h:e[:end+1] for h,e in errors.items()}) if end is not None and end>0 else None
    for h in heights:
        v=[r[f"T_h{h}_K"] for r in curves]; a,b=diff(floats,v)
        w1=slope_window(floats,v,.2);w2=slope_window(floats,v,.5)
        for i,row in enumerate(curves):
            row[f"dTdt_h{h}_K_s"]=a[i];row[f"d2Tdt2_h{h}_K_s2_raw"]=b[i]
            row[f"slope_0p4s_h{h}_K_s"]=w1[i];row[f"slope_1s_h{h}_K_s"]=w2[i]
    pt,pv=map(list,zip(*probe));pa=[checked_alpha(v,stats,f"probe t={t}") for t,v in probe_alpha]
    a,b=diff(pt,pv);w1=slope_window(pt,pv,.2);w2=slope_window(pt,pv,.5)
    probe_rows=[dict(time_s=t,T_K=v,alphaL=al,dTdt_K_s=der,d2Tdt2_K_s2_raw=curv,
                     slope_0p4s_K_s=q,slope_1s_K_s=r) for t,v,al,der,curv,q,r in zip(pt,pv,pa,a,b,w1,w2)]
    threshold_results=[]
    for q in THRESHOLDS:
        ps=last_pts[q];stamp=last[q]
        threshold_results.append(dict(threshold=q,last_sample_above_s=stamp,
          right_censored=stamp==floats[-1],sample_count=len(ps),
          height_min_mm=None if not ps else (min(v[1] for v in ps)+.04)*1000,
          height_max_mm=None if not ps else (max(v[1] for v in ps)+.04)*1000,
          distinct_sample_xyz_m=sorted(set(ps))))
    peak=max(curves,key=lambda r:r["off_axis_gap_K"])
    return curves,probe_rows,dict(scope="17_NATIVE_LINES_NOT_VOLUME",sampled_states=len(times),
        samples_per_state_min=min(r["sample_count"] for r in curves),
        samples_per_state_max=max(r["sample_count"] for r in curves),
        requested_samples_per_state=sum(int(d["points"]) for d in lines.values()),
        line_coverage={g+"/"+n:{"requested":int(d["points"]),"min":min(len(results[(t,g,n)]) for t in times),"max":max(len(results[(t,g,n)]) for t in times)} for (g,n),d in lines.items()},phase=phase,
        sampled_last_liquid=threshold_results,ranking_full=ranking(floats,errors),
        ranking_to_last_mean_zero=solidrank,max_off_axis_gap=peak["off_axis_gap_K"],
        max_off_axis_gap_time_s=peak["time_s"],probe_samples=len(probe_rows),
        probe_cadence_min_s=min(b-a for a,b in zip(pt,pt[1:])),
        probe_cadence_max_s=max(b-a for a,b in zip(pt,pt[1:])),
        derivatives="3-point physical-time Lagrange; least-squares slopes 0.4 and 1 s; endpoints unsupported; raw curvature sensitive to rounding",
        physical_validation=False,solver_executed=False)


def sampled_probe_study(results,lines,times,curves,phase,config=None):
    """Rank fixed 3D coordinates on actual initial line support, not a volume."""
    config=config or {}
    stride=config.get("sample_stride",1)
    need(type(stride) is int and stride>=1,"invalid sample stride")
    start,end=map(float,(times[0],times[-1]))
    windows={"full":[start,end]}
    if start<=0 and end>=10:windows["first_10s"]=[0.,10.]
    zero=phase["first_saved_zero_after_last_positive_s"]
    if zero is not None and zero>start:windows["through_mean_zero"]=[start,zero]
    if "windows" in config:windows=config["windows"]
    keys=[];candidates=[]
    for g,n in lines:
        pts=results[(times[0],g,n)]
        for j,(xyz,_,_) in enumerate(pts):
            if j%stride and j!=len(pts)-1:continue
            key=(g,n,tuple(round(x,9) for x in xyz))
            keys.append(key);candidates.append(Candidate(f"{g}/{n}/{j}",xyz,f"{g}/{n}"))
    need(len(set(keys))==len(keys),"duplicate coordinates within a line")
    study=Study(candidates,windows,**config.get("criteria",{}))
    for t,curve in zip(times,curves):
        lookup={(g,n,tuple(round(x,9) for x in xyz)):(T,a)
                for g,n in lines for xyz,T,a in results[(t,g,n)]}
        study.observe(float(t),curve["Tmax_sampled_K"],curve["alphaL_sampled_max"],[lookup.get(k) for k in keys])
    r=study.finish()
    r.update(scope="FIXED_COORDINATES_ON_NATIVE_SAMPLED_LINES_NOT_VOLUME",
             candidate_support="initial saved line samples; line-specific duplicate coordinates retained; missing coordinates ineligible",
             coordinate_match_decimals_m=9,sample_stride=stride,solver_executed=False)
    return r


def selected_curve_ids(study,requested=()):
    names=set()
    for w in study["windows"].values():
        available={r["candidate"] for r in w["candidates"]}
        need(set(requested)<=available,"unknown requested curve candidate")
        names.update(requested)
        for key in ("rank_rms","rank_worst","rank_last_liquid"):
            names.update(w[key][:3])
    return sorted(names)

def derived_candidate_rows(times,name,values):
    """Derivatives only inside contiguous valid saved-state segments."""
    need(len(times)==len(values),"candidate curve clock mismatch")
    rows=[dict(time_s=t,candidate=name,T_K=None if v is None else v[0],alphaL=None if v is None else v[1],
               dTdt_K_s=None,d2Tdt2_K_s2_raw=None,slope_0p4s_K_s=None,slope_1s_K_s=None)
          for t,v in zip(times,values)]
    i=0
    while i<len(values):
        if values[i] is None:i+=1;continue
        j=i+1
        while j<len(values) and values[j] is not None:j+=1
        t=times[i:j];v=[x[0] for x in values[i:j]]
        a,b=diff(t,v);w1=slope_window(t,v,.2);w2=slope_window(t,v,.5)
        for k,(der,curv,q,r) in enumerate(zip(a,b,w1,w2),i):
            rows[k].update(dTdt_K_s=der,d2Tdt2_K_s2_raw=curv,slope_0p4s_K_s=q,slope_1s_K_s=r)
        i=j
    return rows

def export_sampled_curves(out,study,results,times,requested=()):
    ids=selected_curve_ids(study,requested)
    if not ids:return ids
    candidates={r["candidate"]:r for w in study["windows"].values() for r in w["candidates"]}
    keys={}
    for name in ids:
        r=candidates[name];g,n=r["source"].split("/")
        keys[name]=(g,n,tuple(round(x,9) for x in r["xyz_m"]))
    groups={(g,n) for g,n,_ in keys.values()}
    series={name:[] for name in ids}
    for t in times:
        lookup={(g,n,tuple(round(x,9) for x in xyz)):(T,a) for g,n in groups for xyz,T,a in results[(t,g,n)]}
        for name,key in keys.items():series[name].append(lookup.get(key))
    rows=[row for name in ids for row in derived_candidate_rows(list(map(float,times)),name,series[name])]
    csvwrite(out/"candidate_thermal_curves.csv",rows)
    return ids

def export_sampled_study(out,study,curves,results,times,phase_regions,lines,config=None):
    p=out/"spatial_candidates";p.mkdir()
    export_candidates(p,study)
    (p/"summary.json").write_text(json.dumps(study,indent=2,allow_nan=False)+"\n")
    write_points(p/"sampled_hot_trajectory.vtp",
        [(r["hot_sample_centroid_x_m"],r["hot_sample_centroid_y_m"],r["hot_sample_centroid_z_m"]) for r in curves],
        {"time_s":[r["time_s"] for r in curves],"Tmax_sampled_K":[r["Tmax_sampled_K"] for r in curves]})
    config=config or {}
    stride=config.get("hot_vtk_stride",10)
    need(type(stride) is int and stride>=0,"invalid sampled hot VTK stride")
    frames=[]
    if stride:
        for i,(t,row) in enumerate(zip(times,curves)):
            if i%stride and i!=len(times)-1:continue
            mx=row["Tmax_sampled_K"]
            pts=[(xyz,T,a) for g,n in lines for xyz,T,a in results[(t,g,n)] if mx-T<=.5]
            name=f"sampled_hot_{i:06d}.vtp";frames.append((float(t),name))
            write_points(p/name,[x[0] for x in pts],{"T_K":[x[1] for x in pts],"alphaL":[x[2] for x in pts]})
        write_pvd(p/"sampled_hot_region.pvd",frames)
    ids=export_sampled_curves(p,study,results,times,config.get("curve_candidates",[]))
    for row in phase_regions:
        pts=row["distinct_sample_xyz_m"]
        if pts:write_points(p/f"last_liquid_alpha_{row['threshold']}.vtp",pts,{"time_s":[row["last_sample_above_s"]]*len(pts)})
    compact={}
    for k,w in study["windows"].items():
        rows={r["candidate"]:r for r in w["candidates"]}
        compact[k]={"eligible_count":w["eligible_count"],"reference_phase":w["reference_phase"],
            "best_rms":[rows[x] for x in w["rank_rms"][:3]],
            "best_worst":[rows[x] for x in w["rank_worst"][:3]],
            "best_last_liquid":[rows[x] for x in w["rank_last_liquid"][:3]],
            "pareto_count":len(w["pareto_phase_thermal"])}
    return compact,ids

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive-root",type=Path);p.add_argument("--case",type=Path)
    p.add_argument("--report",type=Path,required=True);p.add_argument("--case-name")
    p.add_argument("--start",required=True);p.add_argument("--end",required=True);p.add_argument("--step",default=".1")
    p.add_argument("--source-sha",required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--probe-config",type=Path,help="Optional JSON windows, criteria and sample_stride")
    a=p.parse_args()
    need(bool(a.archive_root)!=bool(a.case),"choose archive or tree")
    root=(a.archive_root or a.case).resolve();out=a.out.resolve()
    need(not out.exists() and not out.is_relative_to(root) and not root.is_relative_to(out),"fresh independent output required")
    report=json.loads(a.report.read_text());lines=read_lines(report);times=clock(a.start,a.end,a.step)
    stats=roundoff_stats()
    if a.archive_root:
        results,aux,hashes,manifest=collect_archive(root,lines,times,a.case_name,stats)
    else:
        results,aux,hashes,manifest=collect_tree(root,lines,times,format(times[0].normalize(),"f"),stats)
    curves,probe,summary=analyze(results,aux,lines,times,HEIGHTS,stats)
    summary.update(alpha_roundoff_corrections=stats,source_sha=a.source_sha,source_manifest=manifest,profile_metadata_sha256=digest(a.report),
                   input_sha256=hashes,time_start_s=float(times[0]),time_end_s=float(times[-1]))
    config=json.loads(a.probe_config.read_text()) if a.probe_config else None
    study=sampled_probe_study(results,lines,times,curves,summary["phase"],config)
    out.mkdir(parents=True,exist_ok=False)
    summary["spatial_probe_study"],summary["exported_candidate_curve_ids"]=export_sampled_study(out,study,curves,results,times,summary["sampled_last_liquid"],lines,config)
    csvwrite(out/"trajectory_and_cooling.csv",curves);csvwrite(out/"native_probe_cooling.csv",probe)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k not in ("source_manifest","input_sha256")},indent=2,allow_nan=False))
if __name__=="__main__":main()
