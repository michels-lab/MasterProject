#!/usr/bin/env python3
"""Closed adiabatic constant-rho native fixture: endpoint total-energy diagnostic.
Foundation14 fluid thermophysicalPredictor solves h+K with -dpdt for sensible h.
Endpoint p and U are NOT necessarily the fields at energy assembly. No gate
closure is inferred from this diagnostic; it cannot replace assembly flux audit.
"""
import csv
import math
import re
from pathlib import Path
from flux_evidence import scalar
from transport_reference import CP,PHASES

def vectors(path,n):
    text=re.sub(r'/\*.*?\*/|//[^\n]*','',path.read_text(),flags=re.S)
    m=re.search(r'internalField\s+uniform\s*\(([^()]+)\)\s*;',text)
    if m:rows=[tuple(map(float,m[1].split()))]*n
    else:
        m=re.search(r'internalField\s+nonuniform\s+List<vector>\s+(\d+)\s*\((.*?)\)\s*;',text,re.S)
        if not m or int(m[1])!=n:raise ValueError('invalid vector field')
        items=re.findall(r'\(([^()]+)\)',m[2])
        rows=[tuple(map(float,x.split())) for x in items]
    if len(rows)!=n or any(len(x)!=3 or not all(math.isfinite(v) for v in x) for x in rows):
        raise ValueError('invalid vector count/value')
    return rows

def inventory(mass,rho,T,p,U,fg,fe):
    n=len(mass)
    if not n or not math.isfinite(rho) or rho<=0 or any(len(x)!=n for x in (T,p,U,fg,fe)):raise ValueError('invalid inventory shape')
    if any(not math.isfinite(m) or m<=0 for m in mass):raise ValueError('invalid mass')
    terms=[[],[],[],[],[]]
    for m,t,pr,u,g,e in zip(mass,T,p,U,fg,fe):
        if not all(math.isfinite(x) for x in (t,pr,g,e,*u)) or t<=0 or len(u)!=3 or not 0<=g<=.2+1e-12 or not 0<=e<=.8+1e-12:raise ValueError('invalid state')
        for a,b in zip(terms,(m*CP*t,m*sum(x*x for x in u)/2,-m*pr/rho,-m*PHASES[0].latent*g,-m*PHASES[1].latent*e)):a.append(b)
    result=dict(zip(('sensible_J','kinetic_J','minus_pressure_volume_J','minus_gamma_latent_J','minus_eutectic_latent_J'),map(math.fsum,terms)))
    result['total_endpoint_J']=math.fsum(result.values())
    return result

def audit(case,dt,end,mass,rho,out,region='',mold_mass=None):
    times={}
    if not math.isfinite(dt) or dt<=0 or not math.isfinite(end) or end<=0:raise ValueError('invalid clock')
    for p in case.iterdir():
        if not p.is_dir():continue
        try:t=float(p.name)
        except ValueError:continue
        if not math.isfinite(t):raise ValueError('nonfinite time')
        i=round(t/dt)
        if abs(t-i*dt)>1e-10 or i in times:raise ValueError('invalid time')
        times[i]=p
    if sorted(times)!=list(range(round(end/dt)+1)):raise ValueError('incomplete energy clock')
    rows=[];base=None;n=len(mass)
    for i,state in sorted(times.items()):
        d=state/region
        r=inventory(mass,rho,scalar(d/'T',n),scalar(d/'p',n),vectors(d/'U',n),
                    scalar(d/'recalescence:fGamma',n),scalar(d/'recalescence:fEutectic',n))
        if mold_mass is not None:
            if not mold_mass or any(not math.isfinite(m) or m<=0 for m in mold_mass):raise ValueError('invalid mold mass')
            mold_T=scalar(state/'mold/T',len(mold_mass))
            if min(mold_T)<=0:raise ValueError('invalid mold T')
            r['mold_sensible_J']=math.fsum(m*CP*t for m,t in zip(mold_mass,mold_T))
            r['total_endpoint_J']=math.fsum(v for k,v in r.items() if k!='total_endpoint_J')
        if base is None:base=r
        # Sum individual changes rather than subtracting two large total values.
        delta={k:v-base[k] for k,v in r.items() if k!='total_endpoint_J'}
        residual=math.fsum(delta.values())
        rows.append(dict(time_s=i*dt,**r,**{'delta_'+k:v for k,v in delta.items()},endpoint_residual_J=residual))
    with out.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return dict(scope='closed adiabatic endpoint energy diagnostic only',samples=len(rows),includes_mold=mold_mass is not None,
                max_endpoint_residual_J=max(abs(r['endpoint_residual_J']) for r in rows),
                max_kinetic_change_J=max(abs(r['delta_kinetic_J']) for r in rows),
                max_pressure_volume_change_J=max(abs(r['delta_minus_pressure_volume_J']) for r in rows),
                assembly_energy_verified=False,physical_validation=False)
