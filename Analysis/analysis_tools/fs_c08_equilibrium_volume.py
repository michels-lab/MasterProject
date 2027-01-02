#!/usr/bin/env python3
"""C1 equilibrium specific-volume benchmark from the exact source tables.
No porosity or feeding prediction. Pressure is prescribed, not solved here."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from fs_c08_equilibrium_energy import Table,material,NUM,need

class EquilibriumVolume:
    def __init__(self,energy,rho_l,rho_s):
        self.energy=energy;self.l=rho_l;self.s=rho_s
        for table in (rho_l,rho_s):
            need(table.x[0]<=energy.lo and table.x[-1]>=energy.hi and min(table.y)>0,"invalid density support")
    def state(self,t,p=1e5,K=0.,side="right"):
        need(math.isfinite(p) and p>0 and math.isfinite(K) and K>=0,"invalid pressure or modulus")
        e=self.energy.state(t,side)
        f=e["solid_mass_fraction"];df=self.energy.solid.slope(t,side)
        scale=math.exp(-(p-1e5)/K) if K else 1.
        rl,rs=self.l.value(t),self.s.value(t)
        vl,vs=scale/rl,scale/rs
        v=(1-f)*vl+f*vs
        thermal=-(1-f)*scale*self.l.slope(t,side)/rl**2-f*scale*self.s.slope(t,side)/rs**2
        conversion=df*(vs-vl)
        return dict(T_K=t,p_Pa=p,bulk_modulus_Pa=K,solid_mass_fraction=f,u_eq_J_kg=e["u_eq_J_kg"],
                    specific_volume_m3_kg=v,liquid_specific_volume_m3_kg=vl,solid_specific_volume_m3_kg=vs,
                    dv_dT_thermal_m3_kgK=thermal,dv_dT_conversion_m3_kgK=conversion,
                    dv_dT_total_m3_kgK=thermal+conversion,dv_dp_m3_kgPa=-v/K if K else 0.,
                    dv_du_fixed_p_m3_J=(thermal+conversion)/e["equilibrium_cv"],derivative_side=side)
    def transition(self,t0,t1,p0=1e5,p1=1e5,K=0.):
        """Exact finite increment: pressure first, thermal at old phase
        fraction, then conversion. The partition is path-order dependent."""
        a=self.state(t0,p0,K);b=self.state(t1,p1,K);q=self.state(t0,p1,K)
        f0=a["solid_mass_fraction"];f1=b["solid_mass_fraction"]
        pressure=q["specific_volume_m3_kg"]-a["specific_volume_m3_kg"]
        thermal=((1-f0)*(b["liquid_specific_volume_m3_kg"]-q["liquid_specific_volume_m3_kg"])
                   +f0*(b["solid_specific_volume_m3_kg"]-q["solid_specific_volume_m3_kg"]))
        conversion=(f1-f0)*(b["solid_specific_volume_m3_kg"]-b["liquid_specific_volume_m3_kg"])
        total=b["specific_volume_m3_kg"]-a["specific_volume_m3_kg"]
        residual=math.fsum((pressure,thermal,conversion,-total))
        return dict(T0_K=t0,T1_K=t1,p0_Pa=p0,p1_Pa=p1,K_Pa=K,
            fs0=f0,fs1=f1,delta_u_J_kg=b["u_eq_J_kg"]-a["u_eq_J_kg"],
            v0_m3_kg=a["specific_volume_m3_kg"],v1_m3_kg=b["specific_volume_m3_kg"],
            delta_v_m3_kg=total,pressure_delta_v_m3_kg=pressure,thermal_delta_v_m3_kg=thermal,
            conversion_delta_v_m3_kg=conversion,partition_residual_m3_kg=residual,
            delta_volume_percent=100*total/a["specific_volume_m3_kg"])

def load(path):
    e,sha=material(path)
    raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==sha,"material changed while reading")
    s=re.sub(r"/\*[\s\S]*?\*/|//[^\n]*","",raw.decode())
    def table(name):
        blocks=re.findall(r"\b"+name+r"\s+table\s*\(([\s\S]*?)\)\s*;",s)
        need(len(blocks)==1,"missing or ambiguous density table")
        pair=r"\(\s*("+NUM+r")\s+("+NUM+r")\s*\)"
        need(not re.sub(pair,"",blocks[0]).strip(),"unexpected density table syntax")
        return Table([(float(a),float(b)) for a,b in re.findall(pair,blocks[0])])
    return EquilibriumVolume(e,table("rhoLiquidT"),table("rhoSolidT")),sha

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--material",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    src=a.material.resolve();out=a.out.resolve();need(not out.exists() and not src.is_relative_to(out),"fresh output required")
    model,sha=load(src)
    knots=sorted({*model.energy.knots,*[t for tab in (model.l,model.s) for t in tab.x if model.energy.lo<=t<=model.energy.hi]})
    states=[model.state(t,side=side) for t in knots for side in ("left","right")]
    intervals=[(1500,1473),(1473,1423),(1423,1422),(1500,1422),(1423.5,1422.5),(1422,293.15)]
    intervals=[x for x in intervals if model.energy.lo<=min(x)<=max(x)<=model.energy.hi]
    changes=[model.transition(*x) for x in intervals]
    # Piecewise path partition avoids attributing all later solid cooling
    # to phase conversion by evaluating a single large finite interval.
    path=[1500,*sorted((t for t in knots if 293.15<t<1500),reverse=True),293.15]
    pieces=[model.transition(a,b) for a,b in zip(path,path[1:])] if model.energy.lo<=293.15 and model.energy.hi>=1500 else []
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in (("equilibrium_volume_curve",states),("intervals",changes),("cooling_path_partition",pieces)):
        if rows:
            with (out/(name+".csv")).open("x",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(scope="B14_REFERENCE_EQUILIBRIUM_SPECIFIC_VOLUME_NOT_POROSITY",material_sha256=sha,
        intervals=changes,piecewise_cooling_partition_m3_kg={k:math.fsum(x[k] for x in pieces) for k in (
            "delta_v_m3_kg","thermal_delta_v_m3_kg","conversion_delta_v_m3_kg","pressure_delta_v_m3_kg","partition_residual_m3_kg")} if pieces else None,
        feeding_solved=False,pressure_solved=False,native_solver_executed=False,physical_validation=False,
        limitations="Fixed mass reference table; no graphite expansion calibration; local material contraction is not cavity volume.")
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n");print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
