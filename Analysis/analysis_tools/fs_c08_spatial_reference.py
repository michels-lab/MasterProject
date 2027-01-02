#!/usr/bin/env python3
"""Independent 3D frozen liquid pressure/volume oracle; NOT OpenFOAM or porosity.
All conductances are volume rates per pressure; residual and storage are integrated
per cell (m3, m3/Pa). One liquid density for conservative mass replay only.
"""
import argparse
import json
import math
import csv
from pathlib import Path
from fs_c08_equilibrium_volume import load

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def projection(residual, storage, edges, outlets, dt):
    """Solve C dp + dt div(q) = residual, q=g(dp_i-dp_j).
    Reservoir dp=0; zero mobility is exact. Preserve ungauged equations.
    """
    n=len(residual)
    require(n>0 and len(storage)==n and math.isfinite(dt) and dt>0, "invalid domain")
    require(all(math.isfinite(x) for x in residual) and all(math.isfinite(x) and x>=0 for x in storage), "invalid storage/source")
    a=[[0.0]*n for _ in range(n)]
    links=[set() for _ in range(n)]
    anchor=set()
    for i,c in enumerate(storage):
        a[i][i]=c
        if c>0: anchor.add(i)
    for i,j,g in edges:
        require(0<=i<n and 0<=j<n and i!=j and math.isfinite(g) and g>=0,"invalid face")
        if g==0: continue
        links[i].add(j);links[j].add(i)
        w=dt*g
        a[i][i]+=w;a[j][j]+=w;a[i][j]-=w;a[j][i]-=w
    for i,g in outlets:
        require(0<=i<n and math.isfinite(g) and g>=0,"invalid reservoir")
        if g>0:
            a[i][i]+=dt*g;anchor.add(i)
    remaining=set(range(n));components=[];gauges=[]
    b=list(residual)
    while remaining:
        todo=[min(remaining)];component=set()
        while todo:
            i=todo.pop()
            if i in component: continue
            component.add(i);todo.extend(links[i]-component)
        remaining-=component
        anchored=bool(component & anchor)
        components.append(dict(cells=sorted(component),anchored=anchored,
            reservoir_connected=any(i in component and g>0 for i,g in outlets),
            source_m3=math.fsum(residual[i] for i in component)))
        if not anchored:
            i=min(component);gauges.append(i)
            for j in range(n): a[i][j]=a[j][i]=0.
            a[i][i]=1.;b[i]=0.
    # Small independent dense reference, not a scalable CFD solver.
    for i in range(n):
        require(math.isfinite(a[i][i]) and a[i][i]>0,"singular pressure operator")
        for j in range(i+1,n):
            if a[j][i]==0: continue
            f=a[j][i]/a[i][i]
            for k in range(i+1,n): a[j][k]-=f*a[i][k]
            b[j]-=f*b[i];a[j][i]=0.
    dp=[0.]*n
    for i in reversed(range(n)):
        dp[i]=(b[i]-math.fsum(a[i][j]*dp[j] for j in range(i+1,n)))/a[i][i]
    require(all(math.isfinite(x) for x in dp),"nonfinite pressure")
    rates=[g*(dp[i]-dp[j]) for i,j,g in edges]
    boundary=[g*dp[i] for i,g in outlets]
    div=[[] for _ in range(n)]
    for (i,j,_),q in zip(edges,rates):
        div[i].append(q);div[j].append(-q)
    for (i,_),q in zip(outlets,boundary): div[i].append(q)
    net=[math.fsum(q) for q in div]
    defect=[math.fsum((residual[i],-storage[i]*dp[i],-dt*net[i])) for i in range(n)]
    for c in components:
        c["unresolved_m3"]=math.fsum(defect[i] for i in c["cells"])
    return dict(dp_Pa=dp,face_volume_rate_m3_s=rates,reservoir_volume_rate_m3_s=boundary,
        net_outflow_m3_s=net,defect_m3=defect,components=components,gauges=gauges,
        max_defect_m3=max(map(abs,defect)))

def feeding(nx,dt=0.01,mobility=0.2,rho_s=3.,gamma=0.5,blocked=False):
    """Unit-length 3D slab, 2x2 cross section, stationary solid and liquid
    reservoir at x=1. Exact pressure for uniform conversion, no gas or VOF.
    Blocked midplane intentionally creates an incompatible floating component.
    """
    require(nx>=2 and nx%2==0 and mobility>0 and rho_s>0,"invalid manufactured case")
    rho_l=2.;dx=1/nx;dy=dz=0.5;v=dx*dy*dz
    ids=lambda x,y,z: (x*2+y)*2+z
    edges=[];out=[];xs=[]
    for x in range(nx):
        for y in range(2):
            for z in range(2):
                i=ids(x,y,z);xs.append((x+.5)*dx)
                if x+1<nx: edges.append((i,ids(x+1,y,z),0. if blocked and x==nx//2-1 else mobility*dy*dz/dx))
                if y==0: edges.append((i,ids(x,1,z),mobility*dx*dz/dy))
                if z==0: edges.append((i,ids(x,y,1),mobility*dx*dy/dz))
                if x==nx-1: out.append((i,mobility*dy*dz/(dx/2)))
    source=gamma*(1/rho_s-1/rho_l)
    n=len(xs)
    r=projection([dt*source*v]*n,[0.]*n,edges,out,dt)
    # Replay transported liquid and equal/opposite phase conversion independently.
    ml0=.6*rho_l*v;ms0=.4*rho_s*v
    ml=[ml0-dt*gamma*v-dt*rho_l*q for q in r["net_outflow_m3_s"]]
    ms=ms0+dt*gamma*v
    require(min(*ml,ms)>=0,"negative manufactured mass")
    feed=-dt*rho_l*math.fsum(r["reservoir_volume_rate_m3_s"])
    mass=math.fsum(m+ms-ml0-ms0 for m in ml)-feed
    closure=max(abs(m/rho_l+ms/rho_s-v)/v for m in ml)
    exact=[source*(1-x*x)/(2*mobility) for x in xs]
    rmse=None if blocked else math.sqrt(math.fsum((p-q)**2 for p,q in zip(r["dp_Pa"],exact))/n)
    return dict(nx=nx,cells=n,dt_s=dt,mobility=mobility,rho_s=rho_s,gamma=gamma,blocked=blocked,
        pressure_RMSE_Pa=rmse,min_dp_Pa=min(r["dp_Pa"]),feed_kg=feed,mass_defect_kg=mass,
        max_relative_cell_volume_defect=closure,components=r["components"],gauges=r["gauges"],
        max_equation_defect_m3=r["max_defect_m3"])

def column(model,t0,t1,area=0.001,mass=0.01,solid_density_factor=1.):
    """Exact prismatic free-surface HEIGHT reference, fixed metal mass.
    Density perturbation is diagnostic only; no change to source tables.
    Prescribed T, no energy transport or interface dynamics solved.
    """
    require(area>0 and mass>0 and solid_density_factor>0,"invalid column")
    a,b=model.state(t0),model.state(t1)
    def volume(s):
        f=s["solid_mass_fraction"]
        return mass*((1-f)*s["liquid_specific_volume_m3_kg"]+f*s["solid_specific_volume_m3_kg"]/solid_density_factor)
    va,vb=volume(a),volume(b)
    return dict(T0_K=t0,T1_K=t1,metal_mass_kg=mass,area_m2=area,solid_density_factor=solid_density_factor,
        initial_height_m=va/area,final_height_m=vb/area,height_delta_m=(vb-va)/area,
        volume_delta_m3=vb-va,volume_percent=100*(vb-va)/va,
        internal_energy_delta_J=mass*(b["u_eq_J_kg"]-a["u_eq_J_kg"]),
        equilibrium_volume_partition=model.transition(t0,t1) if solid_density_factor==1 else None)

def campaign(material,out):
    model,sha=load(material)
    rows=[feeding(n) for n in (4,8,16)]
    rows += [feeding(8,dt=d) for d in (.005,.0025)]
    rows += [feeding(8,mobility=m) for m in (.1,.4)]
    rows += [feeding(8,rho_s=rs) for rs in (1.5,2.,4.)]
    rows += [feeding(8,blocked=True)]
    columns=[column(model,1500,1422,solid_density_factor=s) for s in (.99,1.,1.01)]
    out.mkdir(parents=True,exist_ok=False)
    report=dict(scope="INDEPENDENT_MANUFACTURED_3D_AND_PRESCRIBED_T_COLUMN_NOT_CFD",
        material_sha256=sha,feeding=rows,columns=columns,physical_validation=False,
        native_solver_executed=False,quickcup_geometry=False,
        limitations="Frozen single liquid density Darcy-like operator; no gas, momentum, VOF dynamics, or mechanical work. dt sweep checks prescribed rate scaling, not transient convergence.")
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    scalar=[{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in rows]
    with (out/"feeding.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(scalar[0]));w.writeheader();w.writerows(scalar)
    print(json.dumps(report,allow_nan=False))
    return report

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--material",type=Path,required=True);ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args();campaign(args.material,args.out)
