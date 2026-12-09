#!/usr/bin/env python3
"""Compare explicit foamLog Courant labels and saved CoCell; no solver or inferred time shift."""
import argparse
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
from case_a_fixed_200s_preview import read_series, need, git_blob, SPECS

PINS = {
    "logs/CourantMax_0":"a049643b94363710bdc8ec1726c9b0101fe3e1bb",
    "logs/CourantMean_0":"79181eb260bea269d061895d0789ff8b6778b5d9",
    "logs/CourantMax_1":"5b7d2a449a014808d3264ab37c3ef089afec46bd",
    "logs/CourantMean_1":"5b7d2a449a014808d3264ab37c3ef089afec46bd",
    "logs/Time_0":"62dc47b529983366d8d9eeb6ae1bddaefd03205c",
    "logs/foamLog.awk":"489f31dd5199b49db767285cb62ee4067f18e440",
    "postProcessing/metal/"+SPECS["Co"][0]:"4b6d0d5f91b55a4f97b82856cddbf0f1b1d828d6",
}
def time_label(token):
    t=Decimal(token.strip().removesuffix("s"))
    need(t.is_finite() and t>=0,"invalid time label")
    return t

def parse_courant(data):
    rows={}
    unlabeled=[]
    previous=None
    for line in data.decode().splitlines():
        if not line.strip():
            continue
        pieces=line.split("\t")
        need(len(pieces)==2,"expected time-tab-value")
        value=float(pieces[1])
        need(math.isfinite(value) and value>=0,"invalid Courant")
        if not pieces[0].strip():
            unlabeled.append(value)
            continue
        t=time_label(pieces[0])
        need(previous is None or t>previous,"duplicate or unordered time labels")
        previous=t
        rows[t]=value
    return rows,unlabeled

def parse_timeline(data, end, dt):
    n=int(end/dt)
    need(n*dt==end,"nonintegral fixed time grid")
    lines=[line for line in data.decode().splitlines() if line.strip()]
    need(len(lines)==n,"unexpected solver time marker count")
    for i,line in enumerate(lines,1):
        p=line.split()
        need(len(p)==2 and time_label(p[0])==time_label(p[1])==i*dt,"solver grid mismatch")
    return n

def compare_explicit(saved,maximum,mean):
    need(maximum.keys()==mean.keys(),"mean/max explicit labels differ")
    need(all(mean[t]<=maximum[t] for t in maximum),"mean exceeds maximum")
    matches=[]
    for row in saved:
        t=Decimal(str(row[0]))
        if t in maximum:
            matches.append((float(t),row[1],maximum[t]))
    need(bool(matches),"no exact labeled comparison")
    worst=max(matches,key=lambda r:abs(r[1]-r[2]))
    return {"common_labeled_samples":len(matches),"first_common_s":matches[0][0],
            "last_common_s":matches[-1][0],
            "unmatched_saved_times_s":[r[0] for r in saved if Decimal(str(r[0])) not in maximum],
            "max_abs_difference":abs(worst[1]-worst[2]),"worst_time_s":worst[0],
            "saved_and_foamlog_at_worst":list(worst[1:]),
            "rmse":math.sqrt(math.fsum((r[1]-r[2])**2 for r in matches)/len(matches))}

def analyze(root,end,dt,published_ten=False):
    end,dt=Decimal(str(end)),Decimal(str(dt))
    need(end.is_finite() and dt.is_finite() and end>0 and dt>0,"invalid duration/dt")
    need(end%Decimal(".1")==0,"saved interval must end on 0.1 s grid")
    paths={}
    def load(rel):
        data=(root/rel).read_bytes()
        if published_ten:
            need(git_blob(data)==PINS[rel],f"pinned source mismatch: {rel}")
        paths[rel]={"sha256":hashlib.sha256(data).hexdigest(),"git_blob":git_blob(data)}
        return data
    n=parse_timeline(load("logs/Time_0"),end,dt)
    maximum,umax=parse_courant(load("logs/CourantMax_0"))
    mean,umean=parse_courant(load("logs/CourantMean_0"))
    # This contract is specific to the observed serial fixed C14 FoamLog.
    # Any other streams or label policies require explicit inspection.
    expected={i*dt for i in range(1,n)}
    need(maximum.keys()==expected and mean.keys()==expected and len(umax)==len(umean)==1,
         "unexpected fixed-run Courant label coverage")
    need(umean[0]<=umax[0],"unlabeled mean exceeds max")
    for rel in ("logs/CourantMax_1","logs/CourantMean_1"):
        second,unknown=parse_courant(load(rel))
        need(not second and unknown==[0.0],"unexpected secondary Courant stream")
    load("logs/foamLog.awk")
    for p in (root/"logs").glob("Courant*_*"):
        need(p.name in ("CourantMax_0","CourantMax_1","CourantMean_0","CourantMean_1"),
             "additional Courant stream; inspect manually")
    saved=read_series(load("postProcessing/metal/"+SPECS["Co"][0]),6,SPECS["Co"][3],
                      count=int(end/Decimal(".1"))+1)
    peak=max(maximum,key=maximum.get)
    r=compare_explicit(saved,maximum,mean)
    return {"scope":"derived foamLog and saved CoCell; original raw log not independently parsed",
            "fixed_run_end_s":float(end),"fixed_dt_s":float(dt),"time_marker_count":n,
            "unlabeled_first_max":umax[0],"unlabeled_first_mean":umean[0],
            "max_labeled_foamlog_Courant":maximum[peak],"max_labeled_foamlog_time_s":float(peak),
            "labeled_foamlog_above_025_count":sum(x>.25 for x in maximum.values()),
            "saved_CoCell_peak_time_value_xyz_cell":max(saved,key=lambda row:row[1]),
            "comparison":r,"input_identity":paths,
            "published_ten_blob_pins_verified":published_ten,
            "limitations":["Time labels preserved as emitted by foamLog.awk, not reassigned to the next solver step",
                           "unlabeled initial row and unpaired final saved sample not matched",
                           "a matching diagnostic does not establish stability, mass or energy conservation",
                           "200s local execution requires full native logs and corresponding saved CoCell data"],
            "physical_validation":False,"temporal_independence":False,"new_CFD":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case",type=Path)
    ap.add_argument("--end",default="10")
    ap.add_argument("--dt",default=".001")
    ap.add_argument("--published-ten",action="store_true")
    a=ap.parse_args()
    if a.published_ten:
        need(Decimal(a.end)==10 and Decimal(a.dt)==Decimal(".001"),"published-ten run identity mismatch")
    print(json.dumps(analyze(a.case,a.end,a.dt,a.published_ten),indent=2,allow_nan=False))
