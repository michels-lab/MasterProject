#!/usr/bin/env python3
"""Per-run native OpenFOAM thermal instrumentation analysis, read-only, no solver.
Supports actual Foundation14 cell containment or explicitly approximate ASCII centre mapping.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from decimal import Decimal
from itertools import product
from collections import defaultdict

from thermal_probe_engine import Candidate, Study, require, finite, write_points, export_candidates, write_pvd
from quickcup_hotspot import native_field, digest, NUM
from thermal_probe_foundation import FoundationReader
from quickcup_hotspot_campaign import checked_alpha, roundoff_stats, selected_curve_ids, derived_candidate_rows, csvwrite

D0=(0,0,0,0,0,0,0)
DT=(0,0,0,1,0,0,0)
DX=(0,1,0,0,0,0,0)
DV=(0,3,0,0,0,0,0)

def field_name(name):
    require(isinstance(name,str) and re.fullmatch(r"[A-Za-z0-9_.:-]+",name) and name not in (".",".."),"invalid field/region name")
    return name

class RadiusMap:
    def __init__(self,centres,radius,active):
        require(finite(radius) and radius>0,"positive mapping radius required")
        self.radius=radius;self.centres=centres;self.bins=defaultdict(list)
        for i in active:self.bins[self.key(centres[i])].append(i)
    def key(self,p):
        return tuple(math.floor(v/self.radius) for v in p)
    def find(self,p):
        k=self.key(p);r=self.radius;best=None;d=r
        for x in range(k[0]-1,k[0]+2):
            for y in range(k[1]-1,k[1]+2):
                for z in range(k[2]-1,k[2]+2):
                    for i in self.bins.get((x,y,z),()):
                        dd=math.dist(p,self.centres[i])
                        if dd<=d and (best is None or dd<d or i<best):
                            best=i;d=dd
        return (best,d) if best is not None else (None,None)

def region_path(case,label,region):
    require(isinstance(label,str) and re.fullmatch(NUM,label),"non-numeric state directory")
    return case/label/region if region else case/label

def geometry(case,label,region,n,hashes):
    p=region_path(case,label,region)
    coords=native_field(p/"C","vector",n,DX);vol=native_field(p/"V","scalar",n,DV)
    require(len(set(coords))==n and all(v>0 for v in vol),"invalid C/V")
    for f in (p/"C",p/"V"):hashes[str(f.relative_to(case))]=digest(f)
    return coords,vol

def scalar(p,n,dim,case,hashes):
    v=native_field(p,"scalar",n,dim);hashes[str(p.relative_to(case))]=digest(p);return v

def weighted(ids,coords,weights):
    v=math.fsum(weights[i] for i in ids)
    return tuple(math.fsum(coords[i][k]*weights[i] for i in ids)/v for k in range(3))


def discover_states(case,region,cfg,mode,native_extractor=False):
    """Explicit schedule against actual numeric directories; never invent saved fields."""
    spec=cfg["discover_states"]
    start,end,step=map(lambda k:Decimal(str(spec[k])),("start_s","end_s","step_s"))
    require(all(x.is_finite() for x in (start,end,step)) and 0<=start<end and step>0 and (end-start)%step==0,
        "invalid requested schedule")
    require((end-start)/step<=100000,"too many states")
    labels={}
    for p in case.iterdir():
        if p.is_dir() and re.fullmatch(NUM,p.name):
            t=Decimal(p.name)
            if start<=t<=end:
                require(t not in labels,"ambiguous numeric state labels")
                labels[t]=p.name
    times=[start+i*step for i in range(int((end-start)/step)+1)]
    require(all(t in labels for t in times),"requested state directory missing")
    def count(label):
        p=region_path(case,label,region)/"C"
        raw=p.read_text(encoding="utf-8")
        m=re.search(r"\binternalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(",raw)
        require(m and int(m.group(1))>0,"nonuniform native C required to discover cell count")
        return int(m.group(1))
    if native_extractor:return [dict(time_s=float(t),label=labels[t]) for t in times]
    n=count(cfg["geometry_label"]) if mode=="static" else None
    return [dict(time_s=float(t),label=labels[t],cells=n if n is not None else count(labels[t])) for t in times]

def generate_candidates(cfg,coords=None,active=None):
    """Fixed positions chosen from a caller-specified grid or initial occupied support."""
    limit=cfg.get("max_candidates",2500)
    require(type(limit) is int and 1<=limit<=10000,"invalid candidate limit")
    require(sum(k in cfg for k in ("candidates","candidate_grid","candidate_support"))==1,"choose exactly one candidate source")
    if "candidates" in cfg:
        r=[Candidate(x["id"],tuple(x["xyz_m"])) for x in cfg["candidates"]]
    elif "candidate_grid" in cfg:
        d=cfg["candidate_grid"];a,b,h=(d[k] for k in ("min_xyz_m","max_xyz_m","step_xyz_m"))
        require(all(len(v)==3 and all(finite(x) for x in v) for v in (a,b,h)) and
            all(lo<=hi and step>0 for lo,hi,step in zip(a,b,h)),"invalid candidate grid")
        counts=[int(math.floor((hi-lo)/step+1e-9))+1 for lo,hi,step in zip(a,b,h)]
        require(math.prod(counts)<=limit,"grid exceeds candidate limit; increase spacing")
        r=[Candidate(f"grid-{i:06d}",tuple(a[k]+idx[k]*h[k] for k in range(3)),"explicit Cartesian grid")
           for i,idx in enumerate(product(*[range(n) for n in counts]))]
    else:
        d=cfg["candidate_support"];h=d["spacing_m"]
        require(d["source"]=="initial_metal_cell_centres" and finite(h) and h>0 and coords and active,"invalid initial support request")
        best={}
        for i in active:
            p=coords[i];key=tuple(math.floor(x/h) for x in p)
            centre=tuple((x+.5)*h for x in key);dist=math.dist(p,centre)
            if key not in best or (dist,i)<best[key]:best[key]=(dist,i)
        require(len(best)<=limit,"initial support exceeds candidate limit; increase spacing")
        r=[Candidate(f"initial-cell-{i}",coords[i],"initial occupied cell centre")
           for _,i in sorted(best.values(),key=lambda v:v[1])]
    require(0<len(r)<=limit,"candidate limit exceeded")
    return r

def relative_liquid(raw,occupancy,active,convention,stats,t):
    """Convert explicitly declared cell-volume fractions to fraction within metal."""
    if convention=="liquid_fraction_in_metal":
        return raw
    result=[0.]*len(raw)
    for i in active:
        ratio=checked_alpha(raw[i]/occupancy[i],stats,f"phase/metal ratio t={t}, cell={i}")
        result[i]=1-ratio if convention=="solid_volume_fraction_of_cell" else ratio
    return result

def native_run(case,out,cfg,extractor=None):
    convention=cfg["phase_convention"]
    require(convention in ("liquid_fraction_in_metal","solid_volume_fraction_of_cell","liquid_volume_fraction_of_cell"),"explicit supported phase convention required")
    basis=cfg.get("phase_basis","volume")
    require(basis in ("volume","mass") and (convention=="liquid_fraction_in_metal" or basis=="volume"),"invalid phase basis")
    mode=cfg["mesh_mode"];require(mode in ("static","per_state"),"unsupported mesh mode")
    region=cfg["region"]
    if region:field_name(region)
    Tname=field_name(cfg["temperature_field"])
    require(("phase_field" in cfg)!=("liquid_fraction_field" in cfg),"provide phase_field (or legacy liquid_fraction_field) exactly once")
    aname=field_name(cfg.get("phase_field",cfg.get("liquid_fraction_field")))
    occ=cfg.get("metal_occupancy_field")
    if occ:field_name(occ)
    cutoff=cfg.get("minimum_metal_occupancy",.5)
    require(finite(cutoff) and 0<cutoff<=1,"invalid metal occupancy cutoff")
    require(cfg.get("domain_convention") in ("metal_only","mixed_cells"),"explicit domain convention required")
    require((cfg["domain_convention"]=="mixed_cells")==bool(occ),"mixed domain requires explicit occupancy field")
    require(convention=="liquid_fraction_in_metal" or bool(occ),"cell-volume phase convention requires metal occupancy")
    radius=cfg.get("max_mapping_distance_m")
    if not extractor:require(finite(radius) and radius>0,"invalid mapping distance")
    else:require(radius is None,"native containment does not use nearest-centre radius; remove max_mapping_distance_m")
    band=cfg.get("hot_band_K",.5);require(finite(band) and band>=0,"invalid hot band")
    stride=cfg.get("vtk_stride",0);require(type(stride) is int and stride>=0,"invalid VTK stride")
    require(("states" in cfg)!=("discover_states" in cfg),"provide states or discover_states, not both")
    states=cfg["states"] if "states" in cfg else discover_states(case,region,cfg,mode,bool(extractor))
    require(len(states)>=2 and all(finite(s["time_s"]) and s["time_s"]>=0 and
        (("cells" not in s and extractor is not None) or (type(s.get("cells")) is int and s["cells"]>0))
        and isinstance(s["label"],str) and re.fullmatch(NUM,s["label"]) and float(s["label"])==s["time_s"] for s in states),"invalid states")
    require(all(a["time_s"]<b["time_s"] for a,b in zip(states,states[1:])),"nonmonotonic states")
    windows=cfg.get("windows",{"full":[states[0]["time_s"],states[-1]["time_s"]]})
    hashes={};stats=roundoff_stats();reader=None
    if extractor:
        reader=FoundationReader(extractor,case,region,states,Tname,aname,occ,cfg.get("native_timeout_s",120))
        hashes=reader.hashes
    if mode=="static" and not reader:
        require(all(s["cells"]==states[0]["cells"] for s in states),"static cell count changes")
        mesh=case/"constant"/region/"polyMesh" if region else case/"constant/polyMesh"
        for name in ("points","faces","owner","neighbour","boundary"):
            p=mesh/name;require(p.is_file(),"missing static native polyMesh "+str(p));hashes[str(p.relative_to(case))]=digest(p)
        for p in case.iterdir():
            if p.is_dir() and re.fullmatch(NUM,p.name):
                require(not (p/region/"polyMesh").exists() and not (p/"polyMesh").exists(),"time-dependent mesh in static mode")
        coords,vol=geometry(case,cfg["geometry_label"],region,states[0]["cells"],hashes)
    if mode=="static" and reader:
        # No time-dependent polyMesh is permitted under a static declaration.
        require(not any(p.is_dir() and re.fullmatch(NUM,p.name) and ((p/region/"polyMesh").exists() or (p/"polyMesh").exists()) for p in case.iterdir()),"time-dependent mesh in static mode")
    if "candidate_support" in cfg and reader:
        coords,vol,T,raw,initial_occ,_=reader.read(states[0],[])
        active=[i for i,v in enumerate(initial_occ) if checked_alpha(v)>=cutoff]
        candidates=generate_candidates(cfg,coords,active)
    elif "candidate_support" in cfg:
        if mode=="per_state":
            coords,vol=geometry(case,states[0]["label"],region,states[0]["cells"],hashes)
        if occ:
            p=region_path(case,states[0]["label"],region)
            initial_occ=scalar(p/occ,states[0]["cells"],D0,case,hashes)
            # Validate without double-counting roundoff; the main loop records it.
            active=[i for i,v in enumerate(initial_occ) if checked_alpha(v)>=cutoff]
        else:active=list(range(states[0]["cells"]))
        candidates=generate_candidates(cfg,coords,active)
    else:candidates=generate_candidates(cfg)
    study=Study(candidates,windows,**cfg.get("criteria",{}))
    out.mkdir(parents=True,exist_ok=False)
    trajectory=[];static_map=None;last_liquid=None;vtk_states=[];static_geometry=None
    with (out/"probe_curves.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["time_s","candidate","requested_x_m","requested_y_m","requested_z_m",
            "cell_id","cell_x_m","cell_y_m","cell_z_m","distance_m","T_K","alphaL","metal_occupancy"])
        for k,s in enumerate(states):
            t=s["time_s"];p=region_path(case,s["label"],region)
            if reader:
                coords,vol,T,raw,raw_occ,containing=reader.read(s,candidates);n=len(coords)
                if mode=="static":
                    if static_geometry is None:static_geometry=(coords,vol)
                    else:require(static_geometry==(coords,vol),"native static geometry changed")
            else:
                n=s["cells"]
                if mode=="per_state":coords,vol=geometry(case,s["label"],region,n,hashes)
                T=scalar(p/Tname,n,DT,case,hashes)
                raw=scalar(p/aname,n,D0,case,hashes)
                raw_occ=scalar(p/occ,n,D0,case,hashes) if occ else [1.]*n
            raw_phase=[checked_alpha(v,stats,f"phase field t={t}") for v in raw]
            occupancy=[checked_alpha(v,stats,f"occupancy t={t}") for v in raw_occ]
            active=[i for i in range(n) if occupancy[i]>=cutoff]
            require(active and all(T[i]>0 for i in active),"empty/invalid metal support")
            alpha=relative_liquid(raw_phase,occupancy,active,convention,stats,t)
            weights=[v*a for v,a in zip(vol,occupancy)]
            total=math.fsum(weights[i] for i in active)
            mx=max(T[i] for i in active);ma=max(alpha[i] for i in active)
            exact=[i for i in active if T[i]==mx];hot=[i for i in active if mx-T[i]<=band]
            liquid=[i for i in active if alpha[i]>study.threshold]
            hc=weighted(hot,coords,weights);ec=weighted(exact,coords,weights)
            lc=weighted(liquid,coords,weights) if liquid else (None,None,None)
            if liquid:last_liquid=(t,[coords[i] for i in liquid],[alpha[i] for i in liquid],[T[i] for i in liquid])
            trajectory.append(dict(time_s=t,Tmax_K=mx,alphaL_max=ma,active_metal_cells=len(active),
                metal_support_volume_m3=total,alphaL_mean_on_support=math.fsum(weights[i]*alpha[i] for i in active)/total,
                exact_max_cells=len(exact),hot_band_cells=len(hot),hot_band_volume_fraction=math.fsum(weights[i] for i in hot)/total,
                exact_x_m=ec[0],exact_y_m=ec[1],exact_z_m=ec[2],hot_x_m=hc[0],hot_y_m=hc[1],hot_z_m=hc[2],
                liquid_cells=len(liquid),liquid_x_m=lc[0],liquid_y_m=lc[1],liquid_z_m=lc[2]))
            if reader:
                mapping=[(i,math.dist(cand.xyz,coords[i])) if i is not None and occupancy[i]>=cutoff else (None,None)
                         for cand,i in zip(candidates,containing)]
            elif mode=="static" and not occ and static_map is not None:mapping=static_map
            else:
                index=RadiusMap(coords,radius,active);mapping=[index.find(c.xyz) for c in candidates]
                if mode=="static" and not occ:static_map=mapping
            values=[]
            for cand,(i,d) in zip(candidates,mapping):
                if i is None:
                    values.append(None);w.writerow([t,cand.name,*cand.xyz,*([None]*8)])
                else:
                    values.append((T[i],alpha[i]));w.writerow([t,cand.name,*cand.xyz,i,*coords[i],d,T[i],alpha[i],occupancy[i]])
            study.observe(t,mx,ma,values)
            if stride and (k%stride==0 or k==len(states)-1):
                name=f"hot_{k:06d}.vtp";vtk_states.append((t,name))
                write_points(out/name,[coords[i] for i in hot],
                    {"T_K":[T[i] for i in hot],"alphaL":[alpha[i] for i in hot],"metal_occupancy":[occupancy[i] for i in hot]})
    if reader:reader.verify_unchanged()
    if vtk_states:write_pvd(out/"hot_region.pvd",vtk_states)
    result=study.finish();result.update(scope="VOLUMETRIC_FOUNDATION14_CONTAINING_CELL" if reader else "VOLUMETRIC_NATIVE_CELL_CENTRES",mesh_mode=mode,domain_convention=cfg["domain_convention"],
        minimum_metal_occupancy=cutoff,max_mapping_distance_m=radius,hot_band_K=band,alpha_roundoff_corrections=stats,
        phase_convention=convention,phase_basis=basis,candidate_count=len(candidates),
        phase_average_interpretation="volume-weighted fraction on retained metal support; mass-basis fraction is not a liquid-volume integral",
        input_sha256=hashes,solver_executed=False,
        mapping_method="foundation14_meshSearch_findCell" if reader else "nearest_cell_centre_radius_approximation",
        native_extractor_sha256=reader.binary_sha if reader else None,
        source_unchanged_verified=bool(reader),
        limitations=[("Fixed Cartesian coordinates use the native containing cell, with piecewise-constant cell value; not a finite sensor model." if reader else "Fixed Cartesian coordinates mapped to nearest eligible cell centre within explicit radius; not cell containment or interpolation."),
          ("Geometry and thermal fields loaded by one native mesh instance per saved state; no external C/V required." if reader else "Per-state geometry requires C/V generated from the same mesh and ordering as T and alpha; provenance must be verified by operator."),
          "Mixed cells below occupancy cutoff excluded; reported volume and phase statistics describe retained support, not whole domain.",
          "No experimental placement, uncertainty or physical validation inferred."])
    with (out/"hotspot_trajectory.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(trajectory[0]));w.writeheader();w.writerows(trajectory)
    write_points(out/"hotspot_trajectory.vtp",[(r["hot_x_m"],r["hot_y_m"],r["hot_z_m"]) for r in trajectory],
                 {"time_s":[r["time_s"] for r in trajectory],"Tmax_K":[r["Tmax_K"] for r in trajectory]})
    if last_liquid is not None:
        stamp,points,phase_values,temperatures=last_liquid
        write_points(out/"last_sampled_liquid.vtp",points,{"alphaL":phase_values,"T_K":temperatures})
        result["last_liquid_snapshot"]={"time_s":stamp,"cells":len(points),"right_censored":stamp==states[-1]["time_s"]}
    else:result["last_liquid_snapshot"]=None
    export_candidates(out,result)
    ids=selected_curve_ids(result,cfg.get("curve_candidates",[]))
    if ids:
        series={name:[] for name in ids}
        with (out/"probe_curves.csv").open(newline="",encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["candidate"] in series:
                    series[row["candidate"]].append(None if not row["T_K"] else (float(row["T_K"]),float(row["alphaL"])))
        rows=[row for name in ids for row in derived_candidate_rows([s["time_s"] for s in states],name,series[name])]
        csvwrite(out/"candidate_thermal_curves.csv",rows)
    result["exported_candidate_curve_ids"]=ids
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--case",type=Path,required=True)
    p.add_argument("--config",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--extractor",type=Path,help="Compiled thermalProbeExtract from Foundation14; exact containment")
    a=p.parse_args();case=a.case.resolve();out=a.out.resolve()
    require(case.is_dir() and not out.exists() and not out.is_relative_to(case) and not case.is_relative_to(out),"fresh external output required")
    cfg=json.loads(a.config.read_text());cfg_sha=digest(a.config)
    result=native_run(case,out,cfg,a.extractor)
    # Preserve the input configuration separately from the native field hashes.
    (out/"run_config.json").write_text(json.dumps({"config_sha256":cfg_sha,"config":cfg},indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()
