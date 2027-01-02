#!/usr/bin/env python3
"""Compare fixed virtual probes across independent runs, never select hardware.
Require an operator-declared common physical Cartesian frame and identical saved
window endpoints. Different time discretizations remain separately reported.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict,Counter
from pathlib import Path
from itertools import product
from thermal_probe_engine import require,finite,write_points

def prepare(report,window,tol):
    require(report.get("installed_position_selected") is False,"not an independent probe study")
    w=report["windows"][window];clock=w["window_s"]
    require(len(clock)==2 and all(finite(x) for x in clock) and clock[1]>clock[0],"invalid saved window")
    rows=w["candidates"];require(rows,"empty candidate study")
    byname={r["candidate"]:r for r in rows}
    require(len(byname)==len(rows),"duplicate candidate id")
    bins=defaultdict(list)
    for r in rows:
        xyz=r["xyz_m"];require(len(xyz)==3 and all(finite(x) for x in xyz),"bad candidate coordinates")
        if r["eligible"]:
            require(all(finite(r[k]) and r[k]>=0 for k in ("rms_K","worst_K")),"invalid eligible metric")
        bins[tuple(math.floor(x/tol) for x in xyz)].append(r)
    return w,byname,bins

def match(ref,byname,bins,tol):
    # Prefer identical sample identity only if physical coordinates also match.
    xyz=ref["xyz_m"];same=byname.get(ref["candidate"])
    if same is not None and math.dist(xyz,same["xyz_m"])<=tol:return same,"id_and_coordinate"
    key=tuple(math.floor(x/tol) for x in xyz)
    near=[r for delta in product((-1,0,1),repeat=3) for r in bins.get(tuple(a+b for a,b in zip(key,delta)),())
          if math.dist(xyz,r["xyz_m"])<=tol]
    if len(near)==1:return near[0],"unique_coordinate"
    return None,"missing" if not near else "ambiguous"

def compare(reports,window,frame,tol=1e-9):
    require(len(reports)>=2 and bool(frame.strip()) and finite(tol) and tol>0,"declare shared frame and positive matching tolerance")
    prepared={k:prepare(r,window,tol) for k,r in reports.items()}
    names=list(prepared);baseline=names[0];ref=prepared[baseline][0];clock=ref["window_s"]
    require(all(w["window_s"]==clock for w,_,_ in prepared.values()),
        "different physical window endpoints; compare independently, do not aggregate")
    raw=[];counts={k:Counter() for k in names[1:]}
    for r in ref["candidates"]:
        matches={baseline:r}
        for k in names[1:]:
            w,byname,bins=prepared[k];m,reason=match(r,byname,bins,tol);counts[k][reason]+=1
            if m is not None:matches[k]=m
        raw.append((r,matches))
    # Reject non-bijective correspondence instead of duplicating measurements.
    use={k:Counter(m[k]["candidate"] for _,m in raw if k in m) for k in names[1:]}
    paired=[];excluded=Counter()
    for r,m in raw:
        if len(m)!=len(names):excluded["missing_or_ambiguous"]+=1;continue
        if any(use[k][m[k]["candidate"]]!=1 for k in names[1:]):excluded["non_bijective"]+=1;continue
        if not all(v["eligible"] for v in m.values()):excluded["incomplete_coverage"]+=1;continue
        row={"reference_candidate":r["candidate"],"xyz_m":r["xyz_m"],"per_run":{}}
        for k,v in m.items():
            row["per_run"][k]={"candidate":v["candidate"],"xyz_m":v["xyz_m"],
                "distance_from_reference_m":math.dist(r["xyz_m"],v["xyz_m"]),
                "rms_K":v["rms_K"],"worst_K":v["worst_K"],"last_liquid_lag_s":v["last_liquid_lag_s"],
                "phase_status":v["phase"]["status"],"coverage_states":v["coverage_states"],
                "rms_delta_vs_reference_K":v["rms_K"]-r["rms_K"]}
        rr=[x["rms_K"] for x in row["per_run"].values()]
        row["rms_range_K"]=max(rr)-min(rr);paired.append(row)
    return dict(scope="COORDINATE_MATCHED_INDEPENDENT_RUNS",frame_id=frame,matching_tolerance_m=tol,
        window=window,window_s=clock,reference_run=baseline,run_ids=names,
        run_metadata={k:{"scope":reports[k]["scope"],"states":w["states"],"candidate_count":len(w["candidates"]),
                         "phase_threshold":reports[k]["threshold_alphaL"],"reference_phase":w["reference_phase"]}
                      for k,(w,_,_) in prepared.items()},
        matched_count=len(paired),reference_candidate_count=len(ref["candidates"]),
        excluded=dict(excluded),matching_counts={k:dict(v) for k,v in counts.items()},
        matched=paired,installed_position_selected=False,physical_validation=False,
        limitations=["Shared frame is declared by the operator; no CAD registration is inferred.",
                     "Same endpoints do not imply identical solver clocks or mesh independence.",
                     "Errors are relative to each run's own reference support; phase metrics require compatible definitions.",
                     "No cross-run optimum, weighted score or installation decision is produced."])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",action="append",required=True,help="label=/path/to/spatial summary.json")
    p.add_argument("--window",required=True);p.add_argument("--frame-id",required=True)
    p.add_argument("--tolerance-m",type=float,default=1e-9);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();reports={};hashes={};inputs=[]
    for arg in a.run:
        name,sep,raw=arg.partition("=");require(sep and name and name not in reports,"bad or duplicate run label")
        path=Path(raw).resolve();data=path.read_bytes()
        reports[name]=json.loads(data);hashes[name]=hashlib.sha256(data).hexdigest();inputs.append(path)
    out=a.out.resolve()
    require(not out.exists() and all(not path.is_relative_to(out) for path in inputs),"fresh output required")
    result=compare(reports,a.window,a.frame_id,a.tolerance_m);result["input_sha256"]=hashes
    out.mkdir(parents=True,exist_ok=False)
    (out/"comparison.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"comparison.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["reference_candidate","x_m","y_m","z_m","run_id","run_candidate",
          "distance_m","rms_K","worst_K","last_liquid_lag_s","phase_status","coverage_states","rms_delta_vs_reference_K","rms_range_K"])
        for row in result["matched"]:
            for k,v in row["per_run"].items():w.writerow([row["reference_candidate"],*row["xyz_m"],k,v["candidate"],
                v["distance_from_reference_m"],v["rms_K"],v["worst_K"],v["last_liquid_lag_s"],v["phase_status"],
                v["coverage_states"],v["rms_delta_vs_reference_K"],row["rms_range_K"]])
    if result["matched"]:
        write_points(out/"comparison.vtp",[r["xyz_m"] for r in result["matched"]],
            {"rms_range_K":[r["rms_range_K"] for r in result["matched"]]})
    print(json.dumps({k:v for k,v in result.items() if k!="matched"},indent=2,allow_nan=False))
if __name__=="__main__":main()
