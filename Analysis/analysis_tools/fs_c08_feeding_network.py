#!/usr/bin/env python3
"""C1 reduced conservative feeding model: finite-volume graph, fixed geometry.

Positive demand is intrinsic contraction in m3/s, not a mass sink.
Solve pressure-driven volume fluxes with a declared lower pressure bound.
Any unmet demand is a diagnostic, NOT a new void/gas source or porosity.
No OpenFOAM execution, no alloy/permeability calibration.
"""
import argparse
import csv
import json
import math
from pathlib import Path

def require(ok,msg):
    if not ok: raise ValueError(msg)

def finite(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)

def positive(x):
    return finite(x) and x>0

def nonnegative(x):
    return finite(x) and x>=0

def series_conductance(area,segments):
    """Darcy conductance m3/(s Pa), resistance summed in series.
    segments=(length_m, permeability_m2, dynamic_viscosity_Pa_s).
    A truly impermeable layer closes the path, even beside highly mobile liquid.
    No permeability floor. All parameters must be supplied by caller.
    """
    require(positive(area) and segments,"invalid face geometry")
    terms=[];blocked=False
    for length,k,mu in segments:
        require(positive(length) and nonnegative(k) and positive(mu),"invalid Darcy segment")
        if k==0:blocked=True
        else:
            term=length*mu/(k*area)
            require(positive(term),"nonrepresentable Darcy resistance")
            terms.append(term)
    if blocked:return 0.
    result=1/math.fsum(terms)
    require(positive(result),"nonrepresentable Darcy conductance")
    return result

def _linear(A,b):
    """Small dense SPD reference solve, not a production sparse solver."""
    n=len(b);a=[r[:] for r in A];b=list(b)
    for i in range(n):
        pivot=a[i][i]
        require(positive(pivot),"singular or invalid free pressure system")
        for j in range(i+1,n):
            if a[j][i]==0:continue
            factor=a[j][i]/pivot
            for k in range(i+1,n):a[j][k]-=factor*a[i][k]
            b[j]-=factor*b[i]
    x=[0.]*n
    for i in reversed(range(n)):
        x[i]=(b[i]-math.fsum(a[i][j]*x[j] for j in range(i+1,n)))/a[i][i]
    require(all(finite(v) for v in x),"invalid pressure solution")
    return x

def solve(demand,edges,reservoirs,p_floor,dt,*,abs_tol=1e-15,rel_tol=1e-9):
    """Solve lower-bound pressure complementarity on a connected graph.

    Edges are (owner, neighbour, C), reservoirs (node,C,p_abs).
    p>=floor, deficit=demand-net_in>=0, deficit*(p-floor)=0.
    Closed components have no prescribed pressure; pressure is reported
    indeterminate (None), and positive net demand remains unmet.
    Model has no storage, no expansion, no gas, no capillarity, no inertia.
    """
    n=len(demand)
    require(0<n<=512 and all(nonnegative(v) for v in demand),"invalid demand or reference size >512")
    require(positive(p_floor) and positive(dt) and positive(abs_tol) and positive(rel_tol),"invalid floor/time/tolerance")
    adj=[[] for _ in demand];bound=[[] for _ in demand];seen=set()
    for i,j,c in edges:
        require(type(i)==type(j)==int and 0<=i<n and 0<=j<n and i!=j and nonnegative(c),"invalid internal face")
        key=tuple(sorted((i,j)));require(key not in seen,"duplicate internal face");seen.add(key)
        if c>0:adj[i].append((j,c));adj[j].append((i,c))
    for i,c,p in reservoirs:
        require(type(i)==int and 0<=i<n and nonnegative(c) and finite(p) and p>=p_floor,"invalid reservoir")
        if c>0:bound[i].append((c,p-p_floor))
    groups=[];unvisited=set(range(n))
    while unvisited:
        i=min(unvisited);unvisited.remove(i);stack=[i];g=[]
        while stack:
            k=stack.pop();g.append(k)
            for j,_ in adj[k]:
                if j in unvisited:unvisited.remove(j);stack.append(j)
        groups.append(sorted(g))
    x=[0.]*n;pressure=[None]*n;component=[None]*n;component_rows=[]
    def inflow(i):
        return math.fsum([c*(x[j]-x[i]) for j,c in adj[i]]+[c*(p-x[i]) for c,p in bound[i]])
    for group in groups:
        anchored=any(bound[i] for i in group)
        for i in group:component[i]=group[0]
        # Monotone active set for the M-matrix. Start at the floor;
        # releasing a violating bound increases all free pressures.
        # No arbitrary pressure is assigned to disconnected components.
        if anchored:
            free=set()
            for _ in range(len(group)+1):
                violations=[i for i in group if i not in free and inflow(i)>demand[i]]
                if not violations:break
                free.update(violations);ids=sorted(free);index={v:k for k,v in enumerate(ids)}
                A=[[0.]*len(ids) for _ in ids];rhs=[]
                for k,i in enumerate(ids):
                    A[k][k]=math.fsum([c for _,c in adj[i]]+[c for c,_ in bound[i]])
                    for j,c in adj[i]:
                        if j in index:A[k][index[j]]-=c
                    rhs.append(math.fsum(c*p for c,p in bound[i])-demand[i])
                values=_linear(A,rhs)
                require(all(v>=0 for v in values),"active-set monotonicity lost")
                for i,v in zip(ids,values):x[i]=v
            else:raise ValueError("active-set iteration limit")
            for i in group:
                pressure[i]=p_floor+x[i]
                require(finite(pressure[i]),"nonfinite pressure")
        component_rows.append(dict(component=group[0],cells=group,has_reservoir=anchored))
    rows=[];max_kkt=0.
    for i in range(n):
        q=inflow(i);raw=demand[i]-q
        scale=math.fsum([abs(demand[i]),*[abs(c*(x[j]-x[i])) for j,c in adj[i]],
                        *[abs(c*(p-x[i])) for c,p in bound[i]]])
        tol=abs_tol+rel_tol*scale
        kkt=abs(raw) if x[i]>0 else max(0.,-raw)
        require(kkt<=tol,"feeding complementarity residual exceeds stated tolerance")
        max_kkt=max(max_kkt,kkt)
        # Retain signed original residual as well as the nonnegative deficit.
        deficit=max(0.,raw) if x[i]==0 else 0.
        rows.append(dict(cell=i,component=component[i],pressure_Pa=pressure[i],
            pressure_above_floor_Pa=x[i] if pressure[i] is not None else None,
            demand_m3_s=demand[i],net_in_m3_s=q,unmet_m3_s=deficit,
            signed_balance_m3_s=raw-deficit,unmet_volume_m3=deficit*dt))
    reservoir_in=math.fsum(c*(p-x[i]) for i in range(n) for c,p in bound[i])
    total_demand=math.fsum(demand);unmet=math.fsum(r["unmet_m3_s"] for r in rows)
    balance=math.fsum((total_demand,-reservoir_in,-unmet))
    require(abs(balance)<=n*abs_tol+rel_tol*max(total_demand,abs(reservoir_in),unmet),"global feeding balance failed")
    for g in component_rows:
        ids=g["cells"]
        g.update(demand_m3_s=math.fsum(demand[i] for i in ids),
                 unmet_m3_s=math.fsum(rows[i]["unmet_m3_s"] for i in ids),
                 reservoir_in_m3_s=math.fsum(c*(p-x[i]) for i in ids for c,p in bound[i]))
    return dict(scope="PRESSURE_LIMITED_DARCY_FEEDING_REFERENCE_NOT_POROSITY",
        pressure_floor_Pa=p_floor,dt_s=dt,rows=rows,components=component_rows,
        face_fluxes=[dict(owner=i,neighbour=j,volume_flux_out_owner_m3_s=c*(x[i]-x[j])) for i,j,c in edges],
        reservoir_fluxes=[dict(cell=i,volume_flux_into_cell_m3_s=c*(p-p_floor-x[i])) for i,c,p in reservoirs],
        total_demand_m3_s=total_demand,reservoir_in_m3_s=reservoir_in,unmet_m3_s=unmet,
        unmet_volume_m3=unmet*dt,global_balance_m3_s=balance,max_complementarity_residual_m3_s=max_kkt,
        void_created=False,physical_validation=False,solver_executed=False)

def examples():
    """One reservoir, three cells; neck progressively closes."""
    out=[]
    for k in (1e-9,1e-10,1e-11,1e-12,0.):
        c=series_conductance(1e-4,[(.005,k,.006),(.005,1e-9,.006)])
        r=solve([0.,2e-8,3e-8],[(0,1,c),(1,2,1e-8)],[(0,1e-8,100000.)],99000.,1.)
        out.append(dict(neck_permeability_m2=k,neck_conductance_m3_s_Pa=c,
                    demand_m3_s=r["total_demand_m3_s"],fed_m3_s=r["reservoir_in_m3_s"],
                    unmet_m3_s=r["unmet_m3_s"],balance_m3_s=r["global_balance_m3_s"],
                    components=len(r["components"]),pressure_last_Pa=r["rows"][2]["pressure_Pa"]))
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();out=a.out.resolve()
    require(not out.exists() and (not a.config or not a.config.resolve().is_relative_to(out)),"fresh independent output required")
    if a.config:
        cfg=json.loads(a.config.read_text())
        r=solve(**cfg)
        rows=r["rows"]
    else:
        rows=examples();r=dict(scope="SYNTHETIC_NECK_CLOSURE_SWEEP",cases=rows,physical_validation=False,void_created=False)
    out.mkdir(parents=True,exist_ok=False)
    (out/"summary.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    with (out/"results.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(r,indent=2,allow_nan=False))
if __name__=="__main__":main()
