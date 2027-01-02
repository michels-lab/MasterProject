#!/usr/bin/env python3
"""Independent 1D finite-volume pressure/volume reference for C1.

Solves the frozen row-scaled phase-mass pressure equation, not the full
OpenFOAM momentum equation. Separate local nonlinear EOS reference.
All inputs SI; example constants are synthetic, never alloy calibration.
"""
import argparse
import csv
import json
import math
from pathlib import Path

def need(ok,msg):
    if not ok: raise ValueError(msg)

def finite(x):return isinstance(x,(int,float)) and math.isfinite(x)

def pressure_projection(faces,area,dt,rho_l,rho_g,storage,residual,conductance_l,conductance_g):
    """Left impermeable; right zero pressure increment; face rates kg/(s Pa).
    storage = -d(occupied volume fraction)/dp at fixed masses [1/Pa].
    Residual = occupied fraction minus one, at current trial.
    Solve dt div(delta F_l)/rho_l + dt div(delta F_g)/rho_g + storage*dp = residual.
    Internal face mass increments are shared exactly by neighbouring cells.
    """
    n=len(faces)-1
    need(n>0 and finite(area) and area>0 and finite(dt) and dt>0,"invalid domain")
    need(all(finite(x) for x in faces) and all(b>a for a,b in zip(faces,faces[1:])),"invalid mesh")
    need(all(len(v)==n and all(finite(x) for x in v) for v in (rho_l,rho_g,storage,residual)),"invalid cell array")
    need(all(x>0 for x in (*rho_l,*rho_g)) and all(x>=0 for x in storage),"invalid EOS coefficients")
    need(all(len(v)==n+1 and all(finite(x) and x>=0 for x in v) and v[0]==0
             for v in (conductance_l,conductance_g)),"invalid face conductance or closed left face")
    volume=[area*(b-a) for a,b in zip(faces,faces[1:])]
    lo=[];diag=[];hi=[]
    for i in range(n):
        left=dt/volume[i]*(conductance_l[i]/rho_l[i]+conductance_g[i]/rho_g[i])
        right=dt/volume[i]*(conductance_l[i+1]/rho_l[i]+conductance_g[i+1]/rho_g[i])
        lo.append(-left);hi.append(-right if i+1<n else 0.)
        diag.append(left+right+storage[i])
    # One gauge per floating component, including isolated zero rows.
    # Preserve original row residuals: compatibility is a result, not
    # a consequence of pinning pressure. No fictitious compliance.
    isolated=[i for i,x in enumerate(diag) if x==0]
    references=[];start=0
    for i in range(n):
        if i==n-1 or conductance_l[i+1]+conductance_g[i+1]==0:
            anchored=any(x>0 for x in storage[start:i+1]) or (
                i==n-1 and conductance_l[-1]+conductance_g[-1]>0)
            if not anchored:references.append(start)
            start=i+1
    b=list(residual);d=list(diag)
    scale=max(diag) or 1.
    # Eliminate each gauge row and its column at dp=0. Original face
    # conductance and closure evaluation below remain unchanged.
    for i in references:
        lo[i]=hi[i]=0.
        if i>0:hi[i-1]=0.
        if i+1<n:lo[i+1]=0.
        if d[i]==0:d[i]=scale
        b[i]=0.
    for i in range(1,n):
        need(finite(d[i-1]) and d[i-1]>0,"singular pressure matrix")
        factor=lo[i]/d[i-1]
        d[i]-=factor*hi[i-1];b[i]-=factor*b[i-1]
    p=[0.]*n
    for i in range(n-1,-1,-1):
        need(finite(d[i]) and d[i]>0,"singular pressure matrix")
        p[i]=(b[i]-(hi[i]*p[i+1] if i+1<n else 0.))/d[i]
    need(all(finite(x) for x in p),"nonfinite pressure")
    def flux(c):
        return [0.]+[c[i]*(p[i-1]-p[i]) for i in range(1,n)]+[c[n]*p[-1]]
    fl,fg=flux(conductance_l),flux(conductance_g)
    dl=[-dt*(fl[i+1]-fl[i])/volume[i] for i in range(n)]
    dg=[-dt*(fg[i+1]-fg[i])/volume[i] for i in range(n)]
    closure=[math.fsum((residual[i],dl[i]/rho_l[i],dg[i]/rho_g[i],-storage[i]*p[i])) for i in range(n)]
    return dict(dp_Pa=p,liquid_flux_kg_s=fl,gas_flux_kg_s=fg,delta_liquid_kg_m3=dl,delta_gas_kg_m3=dg,
        max_linear_volume_residual=max(map(abs,closure)),volume_residual=closure,
        isolated_gauge_cells=isolated,floating_reference_cells=references,
        max_original_gauge_row_residual=max((abs(closure[i]) for i in references),default=0.),
        max_unresolved_isolated_volume=max((abs(residual[i]) for i in isolated),default=0.),
        liquid_mass_balance_kg=math.fsum(v*x for v,x in zip(volume,dl))+dt*fl[-1],
        gas_mass_balance_kg=math.fsum(v*x for v,x in zip(volume,dg))+dt*fg[-1])

def closed_cell_pressure(ml,ms,mg,rl,rs,rg,p_ref,K,lo,hi):
    """Exact fixed-T pressure-only volume closure in a rigid cell.
    Metal rho=rho_ref*exp((p-p_ref)/K) (K=0 incompressible);
    gas rho=rg*p/p_ref (perfect gas at fixed T).
    Return no solution for an inadmissible bracket, not a pressure clip.
    """
    need(all(finite(x) for x in (ml,ms,mg,rl,rs,rg,p_ref,K,lo,hi)) and
         min(ml,ms,mg,K)>=0 and min(rl,rs,rg,p_ref,lo)>0 and hi>lo,"invalid closed cell")
    vm=ml/rl+ms/rs;vg=mg/rg
    if K==0 and vg==0:
        return dict(status="PRESSURE_INDETERMINATE" if vm==1 else "NO_PRESSURE_ONLY_CLOSURE",
                    pressure_Pa=None,volume_residual=vm-1)
    def volume(p):
        return vm*(math.exp(-(p-p_ref)/K) if K else 1.)+vg*p_ref/p
    a,b=lo,hi
    fa,fb=volume(a)-1,volume(b)-1
    if fa<0 or fb>0:return dict(status="NO_ROOT_IN_POSITIVE_PRESSURE_BRACKET",pressure_Pa=None,
                                 endpoint_volume_residual=[fa,fb])
    for _ in range(150):
        m=a+(b-a)/2
        if m==a or m==b:break
        f=volume(m)-1
        if f==0:a=b=m;break
        if f>0:a=m
        else:b=m
    p=min((a,b),key=lambda x:abs(volume(x)-1))
    return dict(status="CLOSED",pressure_Pa=p,volume_residual=volume(p)-1)

def feeding(n,graded=False,gamma=.5,rho_s=3.):
    """Manufactured pressure-driven feeding: stationary solid, incompressible
    liquid, uniform prescribed conversion. Pressure is solved, not prescribed.
    Boundary is a liquid reservoir, NOT the current native gas-only vent.
    """
    A=.03;L=1.;rho_l=2.;dt=.01;mobility=.2
    faces=[L*(i/n)**(1.4 if graded else 1.) for i in range(n+1)]
    centres=[(a+b)/2 for a,b in zip(faces,faces[1:])]
    c=[0.]+[rho_l*mobility*A/(centres[i]-centres[i-1]) for i in range(1,n)]+[rho_l*mobility*A/(L-centres[-1])]
    S=gamma*(1/rho_s-1/rho_l)
    r=pressure_projection(faces,A,dt,[rho_l]*n,[1.]*n,[0.]*n,[dt*S]*n,c,[0.]*(n+1))
    p_exact=[S*(L*L-x*x)/(2*mobility) for x in centres]
    flux_exact=[rho_l*A*S*x for x in faces]
    rmse=math.sqrt(math.fsum((p-q)**2*(faces[i+1]-faces[i])/L for i,(p,q) in enumerate(zip(r["dp_Pa"],p_exact))))
    flux_error=max(abs(a-b) for a,b in zip(r["liquid_flux_kg_s"],flux_exact))
    # Independently replay old liquid inventory, transported mass and phase change.
    ml0=.6*rho_l;ms0=.4*rho_s
    ml=[ml0+x-dt*gamma for x in r["delta_liquid_kg_m3"]];ms=ms0+dt*gamma
    need(min(*ml,ms)>=0,"negative inventory in reference")
    closure=max(abs(x/rho_l+ms/rho_s-1) for x in ml)
    storage_mass=math.fsum(A*(faces[i+1]-faces[i])*(ml[i]+ms-ml0-ms0) for i in range(n))
    feed=-dt*r["liquid_flux_kg_s"][-1]
    return dict(cells=n,graded=graded,gamma=gamma,rho_s=rho_s,pressure_RMSE_Pa=rmse,
                max_flux_error_kg_s=flux_error,max_volume_defect=closure,
                mass_balance_kg=storage_mass-feed,feed_kg=feed,
                min_pressure_increment_Pa=min(r["dp_Pa"]))

def startup(dt,mode,compliance):
    """One-cell frozen pressure response with M proportional to dt:
    fixed initial volume mismatch or continuous conversion rate.
    Compliance is a synthetic linear tangent, not a material property."""
    rho=2.;area=1.;residual=-1e-5 if mode=="fixed_increment" else -1e-2*dt
    c=rho*dt*area/.5
    r=pressure_projection([0.,1.],area,dt,[rho],[1.],[compliance],[residual],[0.,c],[0.,0.])
    exact=residual/(compliance+dt*c/rho)
    need(math.isclose(r["dp_Pa"][0],exact,rel_tol=1e-12),"startup pressure reference disagrees")
    return dict(dt_s=dt,forcing=mode,compliance_Pa_inv=compliance,volume_increment=residual,
                dp_Pa=r["dp_Pa"][0],linear_volume_residual=r["max_linear_volume_residual"])

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    feeds=[feeding(n,g,gamma,rs) for g in (False,True) for n in (8,16,32,64)
           for gamma,rs in ((.5,3.),(-.5,3.),(.5,1.5),(0.,3.))]
    starts=[startup(dt,m,c) for c in (0.,1e-6) for m in ("fixed_increment","continuous_rate")
            for dt in (.01,.005,.0025,.00125)]
    for name,rows in (("feeding",feeds),("startup",starts)):
        with (a.out/(name+".csv")).open("x",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    report=dict(scope="SYNTHETIC_PRESSURE_DRIVEN_FV_REFERENCE_NOT_NATIVE_CFD",feeding=feeds,startup=starts,
                closed_cell_examples={
                    "incompressible_missing_volume":closed_cell_pressure(1.8,0,0,2,3,1,1e5,0,1e3,1e7),
                    "gas_compliance":closed_cell_pressure(1.8,0,.05,2,3,1,1e5,0,1e3,1e7),
                    "finite_metal_compliance":closed_cell_pressure(2.0002,0,0,2,3,1,1e5,1e8,1e3,1e7)},
                native_solver_executed=False,physical_validation=False)
    (a.out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"scope":report["scope"],"feeding_cases":len(feeds),"startup_cases":len(starts),
        "max_volume_defect":max(x["max_volume_defect"] for x in feeds),
        "max_mass_balance_kg":max(abs(x["mass_balance_kg"]) for x in feeds),
        "uniform_contraction": [x for x in feeds if not x["graded"] and x["gamma"]==.5 and x["rho_s"]==3.],
        "closed_cell_examples":report["closed_cell_examples"]},indent=2))
if __name__=="__main__":main()
