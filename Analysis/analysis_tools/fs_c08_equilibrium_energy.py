#!/usr/bin/env python3
"""Exact piecewise-linear-table equilibrium energy inversion for C1.

Specific internal energy uses the same latent reference as PhaseMassTransport.
Fixed total metal mass, no transport, no pressure work, no gas energy. This
isolates the thermal/phase storage block, not the whole coupled CFD system.
"""
import argparse
from bisect import bisect_left,bisect_right
import csv
import hashlib
import json
import math
from pathlib import Path
import re

def need(ok,msg):
    if not ok:raise ValueError(msg)

class Table:
    def __init__(self,points):
        self.x,self.y=map(tuple,zip(*points))
        need(len(self.x)>=2 and all(math.isfinite(v) for v in (*self.x,*self.y))
             and all(b>a for a,b in zip(self.x,self.x[1:])),"invalid property table")
        self.area=[0.]
        for i in range(1,len(self.x)):
            self.area.append(self.area[-1]+(self.x[i]-self.x[i-1])*(self.y[i]+self.y[i-1])/2)
    def index(self,t,side="right"):
        need(math.isfinite(t) and self.x[0]<=t<=self.x[-1],"temperature outside sourced table")
        need(side in ("left","right"),"invalid derivative side")
        pos=bisect_right(self.x,t) if side=="right" else bisect_left(self.x,t)
        return max(0,min(len(self.x)-2,pos-1))
    def slope(self,t,side="right"):
        i=self.index(t,side)
        return (self.y[i+1]-self.y[i])/(self.x[i+1]-self.x[i])
    def value(self,t):
        i=self.index(t);return self.y[i]+self.slope(t)*(t-self.x[i])
    def primitive(self,t):
        i=self.index(t);d=t-self.x[i]
        return self.area[i]+d*(self.y[i]+self.value(t))/2
    def integral(self,a,b):
        # Integrate only intersected segments to avoid subtracting large
        # cumulative integrals for a small temperature increment.
        if b<a:return -self.integral(b,a)
        self.index(a);self.index(b)
        xs=[a]+[x for x in self.x if a<x<b]+[b]
        return math.fsum((q-p)*(self.value(p)+self.value(q))/2 for p,q in zip(xs,xs[1:]))

class EquilibriumEnergy:
    def __init__(self,solid,cv_l,cv_s,t_ref,latent,t_min,t_max):
        self.solid=solid;self.cv_l=cv_l;self.cv_s=cv_s;self.ref=t_ref;self.latent=latent
        self.lo=t_min;self.hi=t_max
        need(all(math.isfinite(x) for x in (t_min,t_max,t_ref,latent)) and t_min<t_max and t_min<=t_ref<=t_max and latent>0,"invalid energy reference")
        for table in (solid,cv_l,cv_s):
            need(table.x[0]<=t_min and table.x[-1]>=t_max,"property support incomplete")
        need(all(0<=v<=1 for v in solid.y),"invalid solid mass fractions")
        need(all(v>0 for v in (*cv_l.y,*cv_s.y)),"nonpositive phase heat capacity")
        self.knots=sorted({t_min,t_max,*[v for table in (solid,cv_l,cv_s) for v in table.x if t_min<v<t_max]})
        self.min_tangent=math.inf;self.max_tangent=0.
        # On each merged interval, u_i is quadratic, fs linear, and
        # d(u_eq)/dT is quadratic. Check its analytic extrema, not a grid.
        for a,b in zip(self.knots,self.knots[1:]):
            left=self.state(a,"right")["equilibrium_cv"]
            right=self.state(b,"left")["equilibrium_cv"]
            mid=self.state((a+b)/2)["equilibrium_cv"]
            A=2*(left+right-2*mid);B=right-left-A
            vals=[left,right]
            if A!=0 and 0<-B/(2*A)<1:
                x=-B/(2*A);vals.append(A*x*x+B*x+left)
            self.min_tangent=min(self.min_tangent,*vals)
            self.max_tangent=max(self.max_tangent,*vals)
        need(self.min_tangent>0 and math.isfinite(self.max_tangent),"nonmonotone equilibrium energy; unique inversion not justified")
    def state(self,t,side="right"):
        need(self.lo<=t<=self.hi,"temperature outside declared material range")
        f=self.solid.value(t)
        ul=self.latent+self.cv_l.integral(self.ref,t);us=self.cv_s.integral(self.ref,t)
        sensible=(1-f)*self.cv_l.value(t)+f*self.cv_s.value(t)
        phase=(us-ul)*self.solid.slope(t,side)
        return dict(T_K=t,solid_mass_fraction=f,u_liquid_J_kg=ul,u_solid_J_kg=us,
                    u_eq_J_kg=(1-f)*ul+f*us,sensible_cv=sensible,phase_cv=phase,
                    equilibrium_cv=sensible+phase,derivative_side=side)
    def energy(self,t):return self.state(t)["u_eq_J_kg"]
    def inverse(self,target):
        need(math.isfinite(target),"nonfinite target energy")
        a,b=self.lo,self.hi
        need(self.energy(a)<=target<=self.energy(b),"target energy outside supported alloy range")
        # Unique monotone root, bracketed through all eutectic table knots.
        for _ in range(100):
            m=a+(b-a)/2
            if m==a or m==b:break
            e=self.energy(m)
            if e==target:a=b=m;break
            if e<target:a=m
            else:b=m
        t=min((a,b),key=lambda x:abs(self.energy(x)-target))
        return self.state(t)|{"target_u_J_kg":target,"residual_J_kg":self.energy(t)-target}
    def frozen_inverse(self,t_old,target):
        # Same caloric phase tables but phase fractions remain at old T.
        f=self.solid.value(t_old)
        def u(t):
            return (1-f)*(self.latent+self.cv_l.integral(self.ref,t))+f*self.cv_s.integral(self.ref,t)
        a,b=self.lo,self.hi
        if not u(a)<=target<=u(b):return None
        for _ in range(100):
            m=a+(b-a)/2
            if m==a or m==b:break
            if u(m)<target:a=m
            else:b=m
        return min((a,b),key=lambda t:abs(u(t)-target))

NUM=r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
def material(path):
    raw=path.read_bytes()
    s=re.sub(r"/\*[\s\S]*?\*/|//[^\n]*","",raw.decode())
    def scalar(name,dimensions=False):
        dim=r"\s*\[\s*0\s+2\s+-2\s+0\s+0\s+0\s+0\s*\]" if dimensions else ""
        matches=re.findall(r"\b"+name+dim+r"\s+("+NUM+r")\s*;",s)
        need(len(matches)==1,"missing or ambiguous "+name)
        return float(matches[0])
    def table(name):
        matches=re.findall(r"\b"+name+r"\s+table\s*\(([\s\S]*?)\)\s*;",s)
        need(len(matches)==1,"expected one linear table "+name)
        pairs=re.findall(r"\(\s*("+NUM+r")\s+("+NUM+r")\s*\)",matches[0])
        rest=re.sub(r"\(\s*"+NUM+r"\s+"+NUM+r"\s*\)","",matches[0])
        need(not rest.strip() and len(pairs)>=2,"unexpected table syntax "+name)
        return Table([(float(a),float(b)) for a,b in pairs])
    closure=re.findall(r"\bphaseChangeClosure\s+(\w+)\s*;",s)
    need(closure==["equilibrium"],"not an equilibrium material")
    return EquilibriumEnergy(table("solidMassFractionT"),table("cvLiquidT"),table("cvSolidT"),
        scalar("energyReferenceT_K"),scalar("latentHeat",True),scalar("Tmin_K"),scalar("Tmax_K")),hashlib.sha256(raw).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--material",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    src=a.material.resolve();out=a.out.resolve();need(not out.exists() and not src.is_relative_to(out),"fresh output required")
    model,sha=material(src);out.mkdir(parents=True,exist_ok=False)
    rows=[model.state(t,side) for t in model.knots for side in ("left","right")]
    with (out/"equilibrium_tangents.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    cases=[]
    for old,new in ((1500,1472),(1473,1450),(1423.5,1422.5),(1422.5,1423.5),(1422,1400)):
        if model.lo<=min(old,new)<=max(old,new)<=model.hi:
            target=model.energy(new);r=model.inverse(target)
            cases.append(dict(T_initial_K=old,T_target_K=new,delta_u_J_kg=target-model.energy(old),
                coupled_inverse_T_K=r["T_K"],frozen_phase_inverse_T_K=model.frozen_inverse(old,target),
                equilibrium_residual_J_kg=r["residual_J_kg"]))
    report=dict(scope="EXACT_EQUILIBRIUM_PHASE_ENERGY_STORAGE_REFERENCE_NOT_CFD",material_sha256=sha,
        min_equilibrium_cv_J_kgK=model.min_tangent,max_equilibrium_cv_J_kgK=model.max_tangent,
        max_knot_tangent_ratio=max(r["equilibrium_cv"]/r["sensible_cv"] for r in rows),
        examples=cases,pressure_work_included=False,gas_energy_included=False,native_solver_executed=False,physical_validation=False)
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");print(json.dumps(report,indent=2,allow_nan=False))
if __name__=="__main__":main()
