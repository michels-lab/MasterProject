#!/usr/bin/env python3
"""Mass-conservative C1 feeding reference with varying specific volume.

The numerical pressure complementarity solver is reused on a mass basis:
conductances kg/(s Pa), cell demand kg/s, and shared signed face mass rates.
Target is the OLD occupied metal volume, not total mesh-cell volume.
No phase/pressure-dependent density feedback, gas, or predicted cavity.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from fs_c08_feeding_network import solve,require,positive,nonnegative
from fs_c08_equilibrium_volume import load

def inventory_step(m0,v0,v1,edges,reservoirs,p_floor,dt,*,mobile_mass=None,abs_tol=1e-14,rel_tol=1e-9):
    n=len(m0)
    require(n and len(v0)==len(v1)==n,"invalid inventory shapes")
    require(all(nonnegative(m) for m in m0) and all(positive(v) for v in (*v0,*v1)),"invalid mass or specific volume")
    require(positive(dt),"invalid step")
    # This reference solves contraction only; expansion needs a reversible
    # signed-demand model with spill or free-surface response.
    require(all(b<=a for a,b in zip(v0,v1)),"expansion is outside contraction-only reference")
    if mobile_mass is not None:
        require(len(mobile_mass)==n and all(nonnegative(m) and m<=m0[i] for i,m in enumerate(mobile_mass)),"invalid old liquid inventory")
    demand=[m*(a-b)/b/dt for m,a,b in zip(m0,v0,v1)]
    # solve() uses unit-independent linear flux arithmetic. The numeric
    # inputs here are mass rates and its result is immediately translated.
    graph=solve(demand,edges,reservoirs,p_floor,dt,abs_tol=abs_tol,rel_tol=rel_tol)
    outgoing=[0.]*n
    faces=[]
    for f in graph["face_fluxes"]:
        i,j,q=f["owner"],f["neighbour"],f["volume_flux_out_owner_m3_s"]
        outgoing[i if q>=0 else j]+=abs(q)
        faces.append(dict(owner=i,neighbour=j,mass_flux_out_owner_kg_s=q))
    boundary=[]
    for f in graph["reservoir_fluxes"]:
        i,q=f["cell"],f["volume_flux_into_cell_m3_s"]
        outgoing[i]+=max(0.,-q)
        boundary.append(dict(cell=i,mass_flux_into_cell_kg_s=q))
    rows=[]
    for i,g in enumerate(graph["rows"]):
        q=g["net_in_m3_s"];missing=g["unmet_m3_s"]
        mass1=m0[i]+dt*q
        require(nonnegative(mass1),"negative final mass")
        target=m0[i]*v0[i]
        actual=mass1*v1[i]
        deficit=dt*missing*v1[i]
        residual=math.fsum((target,-actual,-deficit))
        scale=abs(target)+abs(actual)+abs(deficit)
        require(abs(residual)<=dt*abs_tol*v1[i]+rel_tol*scale,"variable-density volume identity failed")
        gross=dt*outgoing[i]
        donor_ok=None if mobile_mass is None else gross<=mobile_mass[i]+dt*abs_tol
        rows.append(dict(cell=i,component=g["component"],pressure_Pa=g["pressure_Pa"],
             old_metal_mass_kg=m0[i],final_metal_mass_kg=mass1,required_feed_kg_s=demand[i],
             net_feed_kg_s=q,unmet_feed_kg_s=missing,old_specific_volume_m3_kg=v0[i],
             final_specific_volume_m3_kg=v1[i],target_metal_volume_m3=target,
             final_metal_volume_m3=actual,unfed_material_volume_m3=m0[i]*(v0[i]-v1[i]),
             remaining_volume_deficit_m3=deficit,volume_identity_residual_m3=residual,
             gross_outgoing_mass_kg=gross,old_liquid_donor_capacity_pass=donor_ok))
    mass_delta=math.fsum(r["final_metal_mass_kg"]-r["old_metal_mass_kg"] for r in rows)
    boundary_mass=dt*math.fsum(r["mass_flux_into_cell_kg_s"] for r in boundary)
    balance=mass_delta-boundary_mass
    require(abs(balance)<=n*dt*abs_tol+rel_tol*max(abs(mass_delta),abs(boundary_mass),sum(m0)),"global mass balance failed")
    donor_status=("NOT_CHECKED" if mobile_mass is None else
        "PASS" if all(r["old_liquid_donor_capacity_pass"] for r in rows) else "REJECT_EXPLICIT_STEP")
    return dict(scope="VARIABLE_DENSITY_MASS_FEEDING_REFERENCE_NOT_NATIVE_CFD",rows=rows,
        components=[dict(component=g["component"],cells=g["cells"],has_reservoir=g["has_reservoir"],
                         demand_kg_s=g["demand_m3_s"],unmet_kg_s=g["unmet_m3_s"],
                         reservoir_in_kg_s=g["reservoir_in_m3_s"]) for g in graph["components"]],
        face_mass_fluxes=faces,reservoir_mass_fluxes=boundary,global_mass_balance_kg=balance,
        reservoir_added_mass_kg=boundary_mass,
        material_contraction_without_feeding_m3=math.fsum(r["unfed_material_volume_m3"] for r in rows),
        remaining_volume_deficit_m3=math.fsum(r["remaining_volume_deficit_m3"] for r in rows),
        max_volume_identity_residual_m3=max(abs(r["volume_identity_residual_m3"]) for r in rows),
        max_mass_complementarity_residual_kg_s=graph["max_complementarity_residual_m3_s"],
        explicit_old_liquid_donor_capacity=donor_status,void_created=False,
        accepted_native_time_step=False,physical_validation=False)

def material_examples(path):
    mat,sha=load(path)
    mass=[.01,.01,.01];T0=[1500.,1473.,1423.];T1=[1473.,1423.,1422.]
    v0=[mat.state(t)["specific_volume_m3_kg"] for t in T0]
    v1=[mat.state(t)["specific_volume_m3_kg"] for t in T1]
    mobile=[m*(1-mat.state(t)["solid_mass_fraction"]) for m,t in zip(mass,T0)]
    results=[]
    for conductance in (1e-4,1e-7,1e-8,1e-9,0.):
        r=inventory_step(mass,v0,v1,[(0,1,conductance),(1,2,1e-4)],
            [(0,1e-4,100000.)],99000.,1.,mobile_mass=mobile)
        r.update(material_sha256=sha,synthetic_neck_mass_conductance_kg_s_Pa=conductance,
                 initial_T_K=T0,final_T_K=T1)
        results.append(r)
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--material",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    src=a.material.resolve();out=a.out.resolve();require(not out.exists() and not src.is_relative_to(out),"fresh output")
    results=material_examples(src)
    rows=[dict(neck_mass_conductance_kg_s_Pa=r["synthetic_neck_mass_conductance_kg_s_Pa"],
        added_mass_kg=r["reservoir_added_mass_kg"],unfed_m3=r["material_contraction_without_feeding_m3"],
        deficit_m3=r["remaining_volume_deficit_m3"],mass_balance_kg=r["global_mass_balance_kg"],
        volume_residual_m3=r["max_volume_identity_residual_m3"],donor_capacity=r["explicit_old_liquid_donor_capacity"]) for r in results]
    out.mkdir(parents=True,exist_ok=False)
    (out/"summary.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    with (out/"comparison.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(dict(scope="SYNTHETIC_FEEDING_WITH_SOURCED_B14_SPECIFIC_VOLUME",cases=rows,
        material_sha256=results[0]["material_sha256"],physical_validation=False),indent=2))
if __name__=="__main__":main()
