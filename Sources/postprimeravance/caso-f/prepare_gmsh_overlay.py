#!/usr/bin/env python3
"""Prepare two-file controlled F1 Gmsh overlay; NEVER launch a solver.
Baseline Gmsh staging remains its existing verified geometry-only tool.
Rigid impermeable baseline remains a deliberately incompatible cooling control,
not a production F1 configuration. An actual mass-compatible boundary or EOS
must be approved before native thermal transient execution.
"""
import argparse,json,re,hashlib
from pathlib import Path
from reference import load,require
BASE='Sources/cases_controlled_buoyancy/C14_topFixedFlux_explicitRef'
MAT='constant/metal/materials/castIron';FV='constant/metal/fvModels'
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def overlay(cast,fv,rows):
    def once(s,pattern,rep):
        r,n=re.subn(pattern,rep,s,flags=re.M);require(n==1,'ambiguous/missing baseline field '+pattern);return r
    cast1=once(cast,r'(^\s*equationOfState\s+)rhoConst(\s*;)',r'\g<1>icoTabulated\2')
    body='        rho\n        {\n            values\n            (\n'+''.join(f'                ({T:.2f} {rho:.12g})\n' for T,rho in rows)+'            );\n        }'
    cast1=once(cast1,r'^\s*rho\s+6820\s*;',lambda _: '\n'+body)
    fv1=once(fv,r'(^\s*beta\s+)1\.13e-04(\s*;)',r'\g<1>0\2')
    require(cast1.count('icoTabulated;')==1 and len(rows)==7,'invalid original-range EOS')
    return {MAT:cast1,FV:fv1}
def prepare(root,out):
    require(not out.exists(),'fresh overlay output required')
    m,t=load(root);src=root/BASE
    old={k:(src/k).read_bytes().decode() for k in (MAT,FV)}
    new=overlay(old[MAT],old[FV],t.rows)
    out.mkdir(parents=True)
    for k,v in new.items():
        p=out/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v.encode())
    report=dict(scope='two-file overlay only, not materialized or native parsed',baseline=BASE,
        geometry_stage_source='Sources/cases_3d/C3D_05_step_gmsh_conformal/c14_physics/stage_c14_3d_case_b.py',
        expected_geometry_cells={'metal':92200,'mold':178588},reference_source=m['source_commit'],
        original_range_K=[t.x[0],t.x[-1]],old_sha256={k:digest(v) for k,v in old.items()},new_sha256={k:digest(v) for k,v in new.items()},
        unchanged=['Cp','mu','Pr','latent','rhoRef','relax','BC','schemes','geometry'],
        physical_boundary_compatibility='BLOCKED: rho(T) with psi=0 cannot accommodate net density change in sealed fixed volume',
        pressure_enthalpy_note='Foundation14 icoTabulated::h adds p/rho; independent sensible integral is not total native h',
        native_materialized=False,native_solver_run=False,physical_validation=False)
    (out/'overlay_manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    print(json.dumps(prepare(Path(__file__).resolve().parents[3],a.out),indent=2))
