#!/usr/bin/env python3
"""Saved-time C14 sensible-enthalpy/latent/outward-flux budget.
This is a diagnostic, not a discrete solver energy balance."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

FIELDS={
 "H":("metalSensibleEnthalpy","volFieldValue.dat",["volIntegrate(rho,h)"]),
 "L":("metalLatentHeatPower","volFieldValue.dat",["volIntegrate(latentHeatRateVol)"]),
 "Q":("metalBoundaryEnergyPower","surfaceFieldValue.dat",["sum(energyAdvectiveFlux)","sum(heatFlux)","sum(energyFlux)"]),
 "M":("metalMoldEnergyPower","surfaceFieldValue.dat",["sum(energyAdvectiveFlux)","sum(heatFlux)","sum(energyFlux)"]),
 "S":("metalTopEnergyPower","surfaceFieldValue.dat",["sum(energyAdvectiveFlux)","sum(heatFlux)","sum(energyFlux)"]),
 "a":("metalMeanLiquidFraction","volFieldValue.dat",["volAverage(phaseChangeSource:alpha1)"]),
}
def need(ok,msg):
    if not ok:raise ValueError(msg)

def read(path,expected):
    data=path.read_bytes();header=None;rows=[];metadata={}
    for line in data.decode().splitlines():
        line=line.strip()
        if not line:continue
        if line.startswith("#"):
            m=re.fullmatch(r"#\s*(Volume|Area|Cells|Faces)\s*:\s*([-+\d.eE]+)\s*",line)
            if m:
                value=float(m[2]);need(math.isfinite(value) and value>0 and m[1] not in metadata,"invalid geometric metadata")
                metadata[m[1]]=value
            words=line[1:].strip().split()
            if words and words[0]=="Time":
                need(header is None and words[1:]==expected,"unexpected column semantics: "+str(path))
                header=words
            continue
        need(header is not None,"missing time header")
        row=list(map(float,line.split()))
        need(len(row)==len(header) and all(map(math.isfinite,row)),"bad row: "+str(path))
        need(not rows or row[0]>rows[-1][0],"nonmonotonic saved times")
        rows.append(row)
    need(header and len(rows)>=2,"missing observations")
    return rows,hashlib.sha256(data).hexdigest(),metadata

def integrate(t,v):
    out=[0.]
    for i in range(1,len(t)):
        out.append(out[-1]+(t[i]-t[i-1])*(v[i]+v[i-1])/2)
    return out

def audit(root,start_label="0"):
    tables={};hashes={};geometry={}
    for k,(group,name,header) in FIELDS.items():
        p=root/group/start_label/name
        tables[k],hashes[str(p.relative_to(root))],geometry[k]=read(p,header)
    volumes=[geometry[k].get("Volume") for k in ("H","L","a")]
    if any(x is not None for x in volumes):need(all(x is not None for x in volumes) and len(set(volumes))==1,"native volume metadata disagree")
    volume=volumes[0]
    t=[r[0] for r in tables["H"]]
    need(all([r[0] for r in a]==t for a in tables.values()),"series clocks differ; no interpolation")
    v={k:[r[-1] for r in rows] for k,rows in tables.items()}
    need(all(-1e-12<=a<=1+1e-12 for a in v["a"]),"invalid liquid fraction")
    integrals={k:integrate(t,v[k]) for k in ("L","Q","M","S")}
    rows=[]
    for i,time in enumerate(t):
        H=v["H"][i]-v["H"][0]
        L,Q,M,S=[integrals[k][i] for k in ("L","Q","M","S")]
        R=H+Q-L
        rows.append(dict(time_s=time,alphaL_mean=v["a"][i],H_sensible_J=v["H"][i],delta_H_J=H,
                         latent_power_W=v["L"][i],boundary_power_W=v["Q"][i],
                         Q_out_J=Q,Q_mold_J=M,Q_top_J=S,L_diagnostic_J=L,residual_J=R,
                         residual_over_abs_Q=R/abs(Q) if Q else None,
                         boundary_partition_residual_J=Q-M-S,
                         residual_since_first_positive_saved_time_J=R-rows[1]["residual_J"] if i>=2 else None))
    first=rows[1];last=rows[-1]
    # Compare explicit windows; do not replace or reconstruct missing initial flux.
    span=last["time_s"]-t[0]
    quadrature=[]
    for stride in (1,2,5,10):
        ids=list(range(0,len(t),stride))
        if ids[-1]!=len(t)-1:ids.append(len(t)-1)
        tt=[t[i] for i in ids]
        q=integrate(tt,[v["Q"][i] for i in ids])[-1]
        l=integrate(tt,[v["L"][i] for i in ids])[-1]
        quadrature.append(dict(stride_saved_states=stride,Q_out_J=q,L_diagnostic_J=l,
                               residual_J=last["delta_H_J"]+q-l))
    pos=[i for i,a in enumerate(v["a"]) if a>0]
    zero=pos[-1]+1 if pos and pos[-1]+1<len(t) else None
    summary=dict(scope="SAVED_TIME_METAL_SENSIBLE_LATENT_BOUNDARY_DIAGNOSTIC_NOT_DISCRETE_CLOSURE",
                 samples=len(t),window_s=[t[0],t[-1]],duration_s=span,
                 first_interval=first,final=last,
                 last_positive_alpha_time_s=t[pos[-1]] if pos else None,
                 first_saved_zero_after_last_positive_s=t[zero] if zero is not None else None,
                 first_interval_endpoint_power_W=[v["Q"][0],v["Q"][1]],
                 initial_interval_endpoint_quadrature_spread_J=abs(v["Q"][1]-v["Q"][0])*(t[1]-t[0]),
                 residual_drift_after_first_interval_J=last["residual_J"]-first["residual_J"],
                 max_instantaneous_boundary_partition_error_W=max(abs(q-m-s) for q,m,s in zip(v["Q"],v["M"],v["S"])),
                 max_instantaneous_flux_component_error_W=max(abs(r[1]+r[2]-r[3]) for k in ("Q","M","S") for r in tables[k]),
                 quadrature_sensitivity=quadrature,peak_latent_power_W=max(v["L"]),minimum_latent_power_W=min(v["L"]),
                 native_geometry_metadata=geometry,metal_native_volume_m3=volume,
                 final_per_native_metal_volume_J_m3={k:last[k]/volume for k in ("delta_H_J","Q_out_J","L_diagnostic_J","residual_J")} if volume else None,
                 input_sha256=hashes,physical_validation=False,discrete_energy_conservation_verified=False,
                 limitations=["Stored sensible enthalpy is not total energy.",
                    "Latent diagnostic uses sampled rho*L*(-ddt(alphaL)), not integrated native source at every solver step.",
                    "Saved-time trapezoids omit substep history, pressure/kinetic work and any other terms outside these diagnostics.",
                    "Endpoint spread is a quadrature sensitivity, not a bound on actual heat flux or a residual correction."])
    return rows,summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metal-postprocessing",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--source-sha",required=True)
    a=p.parse_args();root=a.metal_postprocessing.resolve();out=a.out.resolve()
    need(root.is_dir() and not out.exists() and not out.is_relative_to(root) and not root.is_relative_to(out),"fresh independent output required")
    rows,result=audit(root);result["source_sha"]=a.source_sha
    out.mkdir(parents=True,exist_ok=False)
    with (out/"energy_budget.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
