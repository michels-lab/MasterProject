#!/usr/bin/env python3
"""Per-run native OpenFOAM thermal instrumentation analysis, read-only, no solver.
Coordinates and mapping are cell-centre approximations, not probe containment.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from collections import defaultdict

from thermal_probe_engine import Candidate, Study, require, finite, write_points, export_candidates
from quickcup_hotspot import native_field, digest, NUM
from quickcup_hotspot_campaign import checked_alpha, roundoff_stats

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

def native_run(case,out,cfg):
    require(cfg["phase_convention"]=="liquid_fraction_in_metal","explicit liquid phase convention required")
    mode=cfg["mesh_mode"];require(mode in ("static","per_state"),"unsupported mesh mode")
    region=cfg["region"]
    if region:field_name(region)
    Tname=field_name(cfg["temperature_field"]);aname=field_name(cfg["liquid_fraction_field"])
    occ=cfg.get("metal_occupancy_field")
    if occ:field_name(occ)
    cutoff=cfg.get("minimum_metal_occupancy",.5)
    require(finite(cutoff) and 0<cutoff<=1,"invalid metal occupancy cutoff")
    require(cfg.get("domain_convention") in ("metal_only","mixed_cells"),"explicit domain convention required")
    require((cfg["domain_convention"]=="mixed_cells")==bool(occ),"mixed domain requires explicit occupancy field")
    radius=cfg["max_mapping_distance_m"];require(finite(radius) and radius>0,"invalid mapping distance")
    band=cfg.get("hot_band_K",.5);require(finite(band) and band>=0,"invalid hot band")
    stride=cfg.get("vtk_stride",0);require(type(stride) is int and stride>=0,"invalid VTK stride")
    candidates=[Candidate(r["id"],tuple(r["xyz_m"])) for r in cfg["candidates"]]
    states=cfg["states"]
    require(len(states)>=2 and all(finite(s["time_s"]) and s["time_s"]>=0 and
        type(s["cells"]) is int and s["cells"]>0 and float(s["label"])==s["time_s"] for s in states),"invalid states")
    require(all(a["time_s"]<b["time_s"] for a,b in zip(states,states[1:])),"nonmonotonic states")
    windows=cfg.get("windows",{"full":[states[0]["time_s"],states[-1]["time_s"]]})
    study=Study(candidates,windows,**cfg.get("criteria",{}));hashes={};stats=roundoff_stats()
    if mode=="static":
        require(all(s["cells"]==states[0]["cells"] for s in states),"static cell count changes")
        mesh=case/"constant"/region/"polyMesh" if region else case/"constant/polyMesh"
        for name in ("points","faces","owner","neighbour","boundary"):
            p=mesh/name;require(p.is_file(),"missing static native polyMesh "+str(p));hashes[str(p.relative_to(case))]=digest(p)
        for p in case.iterdir():
            if p.is_dir() and re.fullmatch(NUM,p.name):
                require(not (p/region/"polyMesh").exists() and not (p/"polyMesh").exists(),"time-dependent mesh in static mode")
        coords,vol=geometry(case,cfg["geometry_label"],region,states[0]["cells"],hashes)
    out.mkdir(parents=True,exist_ok=False)
    trajectory=[];static_map=None;last_liquid=None
    with (out/"probe_curves.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["time_s","candidate","requested_x_m","requested_y_m","requested_z_m",
            "cell_id","cell_x_m","cell_y_m","cell_z_m","distance_m","T_K","alphaL","metal_occupancy"])
        for k,s in enumerate(states):
            n=s["cells"];t=s["time_s"];p=region_path(case,s["label"],region)
            if mode=="per_state":coords,vol=geometry(case,s["label"],region,n,hashes)
            T=scalar(p/Tname,n,DT,case,hashes)
            alpha=[checked_alpha(v,stats,f"liquid t={t}") for v in scalar(p/aname,n,D0,case,hashes)]
            occupancy=([checked_alpha(v,stats,f"occupancy t={t}") for v in scalar(p/occ,n,D0,case,hashes)] if occ else [1.]*n)
            active=[i for i in range(n) if occupancy[i]>=cutoff]
            require(active and all(T[i]>0 for i in active),"empty/invalid metal support")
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
            if mode=="static" and not occ and static_map is not None:mapping=static_map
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
                write_points(out/f"hot_{k:06d}.vtp",[coords[i] for i in hot],
                    {"T_K":[T[i] for i in hot],"alphaL":[alpha[i] for i in hot],"metal_occupancy":[occupancy[i] for i in hot]})
    result=study.finish();result.update(scope="VOLUMETRIC_NATIVE_CELL_CENTRES",mesh_mode=mode,domain_convention=cfg["domain_convention"],
        minimum_metal_occupancy=cutoff,max_mapping_distance_m=radius,hot_band_K=band,alpha_roundoff_corrections=stats,
        input_sha256=hashes,solver_executed=False,
        limitations=["Fixed Cartesian coordinates mapped to nearest eligible cell centre within explicit radius; not cell containment or interpolation.",
          "Per-state geometry requires C/V generated from the same mesh and ordering as T and alpha; provenance must be verified by operator.",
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
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--case",type=Path,required=True)
    p.add_argument("--config",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();case=a.case.resolve();out=a.out.resolve()
    require(case.is_dir() and not out.exists() and not out.is_relative_to(case) and not case.is_relative_to(out),"fresh external output required")
    cfg=json.loads(a.config.read_text());native_run(case,out,cfg)
if __name__=="__main__":main()
