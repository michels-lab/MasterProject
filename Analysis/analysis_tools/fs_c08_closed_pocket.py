#!/usr/bin/env python3
"""Closed rigid 0D metal + pre-existing ideal-gas pocket reference for C1.

Metal is pressure-independent with sourced equilibrium specific volume and
internal energy; gas has fixed mass and constant R/Cv, at common temperature.
Heat is prescribed into the closed system. No external work, flow, nucleation,
surface tension, dissolved gas, or spatial prediction. This is not CFD.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from fs_c08_equilibrium_volume import load
from fs_c08_feeding_network import require,positive,finite

def gasless_gap(model,metal_mass,vessel_volume,T):
    require(positive(metal_mass) and positive(vessel_volume),"invalid sealed volume")
    v=metal_mass*model.state(T)["specific_volume_m3_kg"]
    gap=vessel_volume-v
    return dict(metal_volume_m3=v,signed_unoccupied_volume_m3=gap,gas_mass_kg=0.,
        pressure_Pa=None,status="GASLESS_NO_PRESSURE_OR_NUCLEATION_CLOSURE",
        porosity_predicted=False)

class ClosedPocket:
    def __init__(self,model,metal_mass,gas_mass,vessel_volume,R,Cv):
        require(all(positive(x) for x in (metal_mass,gas_mass,vessel_volume,R,Cv)),
                "closed pocket requires strictly positive existing gas and metal mass, volume, R and Cv")
        self.model=model;self.mm=metal_mass;self.mg=gas_mass;self.V=vessel_volume
        self.R=R;self.Cv=Cv;self.ref=model.energy.ref
    @classmethod
    def from_seed(cls,model,metal_mass,T0,gas_fraction,p0,R,Cv):
        require(positive(metal_mass) and positive(p0) and positive(R) and positive(Cv)
                and positive(T0) and finite(gas_fraction) and 0<gas_fraction<1,
                "explicit positive initial gas volume and pressure required")
        vm=metal_mass*model.state(T0)["specific_volume_m3_kg"]
        V=vm/(1-gas_fraction)
        vg=V-vm
        require(positive(vg),"initial gas volume not representable")
        return cls(model,metal_mass,p0*vg/(R*T0),V,R,Cv)
    def energy(self,T):
        return math.fsum((self.mm*self.model.energy.energy(T),self.mg*self.Cv*(T-self.ref)))
    def state(self,T):
        z=self.model.state(T)
        vm=self.mm*z["specific_volume_m3_kg"];vg=self.V-vm
        require(positive(vg),"no positive volume for existing gas at requested equilibrium")
        p=self.mg*self.R*T/vg
        require(positive(p),"invalid gas pressure")
        return dict(T_K=T,metal_mass_kg=self.mm,gas_mass_kg=self.mg,
            vessel_volume_m3=self.V,metal_volume_m3=vm,gas_volume_m3=vg,
            gas_fraction=vg/self.V,gas_pressure_Pa=p,solid_mass_fraction=z["solid_mass_fraction"],
            metal_internal_energy_J=self.mm*z["u_eq_J_kg"],
            gas_internal_energy_J=self.mg*self.Cv*(T-self.ref),
            total_internal_energy_J=self.energy(T),
            volume_closure_residual_m3=math.fsum((vm,vg,-self.V)))
    def advance(self,T0,heat_J):
        require(finite(heat_J),"finite heat required")
        a=self.state(T0);target=a["total_internal_energy_J"]+heat_J
        lo,hi=self.model.energy.lo,self.model.energy.hi
        require(self.energy(lo)<=target<=self.energy(hi),"energy outside supported material range")
        # E is strictly increasing: the equilibrium metal reference has
        # positive verified tangent, and ideal gas Cv is positive.
        for _ in range(150):
            mid=lo+(hi-lo)/2
            if mid in (lo,hi):break
            if self.energy(mid)<target:lo=mid
            else:hi=mid
        T=min((lo,hi),key=lambda t:abs(self.energy(t)-target))
        b=self.state(T)
        shrink=a["metal_volume_m3"]-b["metal_volume_m3"]
        gas_growth=b["gas_volume_m3"]-a["gas_volume_m3"]
        return dict(initial=a,final=b,heat_into_system_J=heat_J,
            energy_balance_J=math.fsum((b["total_internal_energy_J"],-a["total_internal_energy_J"],-heat_J)),
            metal_contraction_m3=shrink,existing_gas_expansion_m3=gas_growth,
            volume_exchange_residual_m3=gas_growth-shrink,
            metal_mass_residual_kg=b["metal_mass_kg"]-a["metal_mass_kg"],
            gas_mass_residual_kg=b["gas_mass_kg"]-a["gas_mass_kg"],
            gas_pressure_ratio=b["gas_pressure_Pa"]/a["gas_pressure_Pa"],
            gas_nucleated=False,porosity_predicted=False,native_solver_executed=False,
            scope="RIGID_CLOSED_LTE_EXISTING_GAS_POCKET_REFERENCE")

def examples(path):
    model,sha=load(path)
    rows=[]
    # Synthetic gas and geometry; only metal tables come from B14.
    for seed in (.001,.01,.05):
        m=ClosedPocket.from_seed(model,.01,1500.,seed,100000.,287.,718.)
        old=1500.
        for T in (1473.,1423.,1422.,1400.):
            heat=m.energy(T)-m.energy(old)
            r=m.advance(old,heat);b=r["final"]
            rows.append(dict(seed_gas_fraction=seed,T0_K=old,target_T_K=T,T1_K=b["T_K"],
                gas_pressure_Pa=b["gas_pressure_Pa"],gas_fraction=b["gas_fraction"],
                gas_volume_m3=b["gas_volume_m3"],metal_contraction_m3=r["metal_contraction_m3"],
                gas_expansion_m3=r["existing_gas_expansion_m3"],heat_J=heat,
                energy_residual_J=r["energy_balance_J"],
                volume_residual_m3=r["volume_exchange_residual_m3"],
                gas_mass_residual_kg=r["gas_mass_residual_kg"],metal_mass_residual_kg=r["metal_mass_residual_kg"]))
            old=b["T_K"]
    # Independently prescribed energy extraction, not manufactured from T.
    m=ClosedPocket.from_seed(model,.01,1500.,.01,100000.,287.,718.)
    independent=m.advance(1500.,-500.)
    return dict(scope="C1_CLOSED_EXISTING_GAS_POCKET_REFERENCE_NOT_NUCLEATION",
        material_sha256=sha,rows=rows,independent_heat_case=independent,
        zero_seed_diagnostic=gasless_gap(model,.01,.01*model.state(1500.)["specific_volume_m3_kg"],1422.),
        gas_nucleation_model=False,native_solver_executed=False,physical_validation=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--material",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();src=a.material.resolve();out=a.out.resolve()
    require(not out.exists() and not src.is_relative_to(out),"fresh output required")
    result=examples(src);out.mkdir(parents=True,exist_ok=False)
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    rows=result["rows"]
    with (out/"cooling.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
