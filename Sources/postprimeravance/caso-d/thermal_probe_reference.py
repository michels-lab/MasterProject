#!/usr/bin/env python3
"""Evaluate reusable probe engine on D1's existing synthetic 1D CHT reference.
No OpenFOAM execution, no changes to D1 kinetics, no physical placement."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from thermal_probe_engine import Candidate,Study,export_candidates,require
from quickcup_hotspot_campaign import checked_alpha,roundoff_stats
from quickcup_hotspot import digest
from spatial_cht_reference import LENGTH,END

def analyze(path,out):
    match=re.fullmatch(r"n(\d+)_dt([\d.]+)_latent([01])\.csv",path.name)
    require(match,"unrecognized D1 reference")
    n=int(match[1]);require(n>0,"invalid reference grid")
    candidates=[Candidate(f"metal_cell_{i}",((i+.5)*LENGTH/n,0.,0.),"synthetic 1D cell centre") for i in range(n)]
    s=Study(candidates,{"full":[0.,END]},threshold=.001)
    stats=roundoff_stats();count=0
    with path.open(newline="",encoding="utf-8") as f:
        rows=csv.DictReader(f)
        keys=["time_s"]+[f"metal_x{i}_T_K" for i in range(n)]+[f"metal_x{i}_{k}" for i in range(n) for k in ("fGamma","fEutectic")]
        require(rows.fieldnames and len(set(rows.fieldnames))==len(rows.fieldnames) and set(keys)<=set(rows.fieldnames),"invalid D1 headers")
        for j,row in enumerate(rows):
            t=float(row["time_s"]);require(math.isclose(t,j/10,rel_tol=0,abs_tol=1e-9),"unexpected D1 sample clock")
            vals=[]
            for i in range(n):
                T=float(row[f"metal_x{i}_T_K"])
                g=checked_alpha(float(row[f"metal_x{i}_fGamma"]),stats)
                e=checked_alpha(float(row[f"metal_x{i}_fEutectic"]),stats)
                a=checked_alpha(1-g-e,stats,"D1 remaining liquid mass fraction")
                vals.append((T,a))
            s.observe(t,max(v[0] for v in vals),max(v[1] for v in vals),vals);count+=1
    require(count==1001,"D1 reference must contain all 1001 states")
    r=s.finish();w=r["windows"]["full"]
    require(w["eligible_count"]==n,"D1 fixed-centre support incomplete")
    rises=sum(x["positive_rise_candidates"] for x in w["candidates"])
    if match[3]=="0":require(rises==0,"false positive rises in latent-disabled control")
    else:require(rises>0,"latent-enabled reference lost known thermal rise")
    r.update(scope="D1_SYNTHETIC_1D_CHT_REFERENCE_NOT_CFD",phase_basis="mass",source_sha256=digest(path),
             latent_enabled=match[3]=="1",cell_count=n,states=count,alpha_roundoff_corrections=stats,
             solver_executed=False,physical_validation=False)
    out.mkdir(parents=True,exist_ok=False);export_candidates(out,r)
    (out/"summary.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    return dict(source=path.name,cells=n,states=count,positive_rise_candidates=rises,
                phase_status=w["reference_phase"]["status"],latent_enabled=r["latent_enabled"])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("reference",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();src=a.reference.resolve();out=a.out.resolve()
    require(src.is_dir() and not out.exists() and not out.is_relative_to(src) and not src.is_relative_to(out),"fresh external output required")
    paths=sorted(src.glob("n*_dt*_latent*.csv"));require(len(paths)==7,"expected seven D1 synthetic variants")
    out.mkdir(parents=True,exist_ok=False)
    r=[analyze(path,out/path.stem) for path in paths]
    require(sum(not v["latent_enabled"] for v in r)==2,"expected two controls")
    result=dict(scope="SYNTHETIC_D1_REFERENCE_ONLY",variants=r,solver_executed=False,physical_validation=False,installed_position_selected=False)
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
