#!/usr/bin/env python3
"""Native Foundation14 synthetic mesh/field read test; no CFD, no real-case writes."""
import argparse
import json
import subprocess
from pathlib import Path
from thermal_probe_native import native_run

def header(cls,name):
    return "FoamFile { version 2.0; format ascii; class "+cls+"; object "+name+"; }\n"

def field(path,dim,values):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(header("volScalarField",path.name)+"dimensions ["+dim+"];\ninternalField nonuniform List<scalar> 2 ("+" ".join(map(str,values))+");\nboundaryField { walls { type zeroGradient; } }\n")

def fixture(case):
    (case/"system").mkdir(parents=True)
    (case/"system/controlDict").write_text(header("dictionary","controlDict")+"""
application foamRun;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime 2;
deltaT 1;
writeControl timeStep;
writeInterval 1;
""")
    (case/"system/fvSchemes").write_text(header("dictionary","fvSchemes")+"ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
    (case/"system/fvSolution").write_text(header("dictionary","fvSolution")+"solvers {}\n")
    (case/"system/blockMeshDict").write_text(header("dictionary","blockMeshDict")+"""
convertToMeters 1;
vertices ((0 0 0) (2 0 0) (2 1 0) (0 1 0) (0 0 1) (2 0 1) (2 1 1) (0 1 1));
blocks (hex (0 1 2 3 4 5 6 7) (2 1 1) simpleGrading (1 1 1));
edges ();
boundary (walls { type wall; faces ((0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); });
mergePatchPairs ();
""")
    subprocess.run(["blockMesh","-case",str(case)],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    for t,T,a,o in [(0,[1500,1490],[1,1],[1,1]),(1,[1480,1510],[.2,.9],[0,1]),(2,[1400,1450],[0,0],[0,1])]:
        p=case/str(t);field(p/"T","0 0 0 1 0 0 0",T);field(p/"alphaL","0 0 0 0 0 0 0",a);field(p/"alphaMetal","0 0 0 0 0 0 0",o)

def main():
    p=argparse.ArgumentParser();p.add_argument("--extractor",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();root=a.out.resolve();root.mkdir(parents=True,exist_ok=False);case=root/"fixture";fixture(case)
    cfg=dict(region="",mesh_mode="static",temperature_field="T",phase_field="alphaL",
             phase_convention="liquid_fraction_in_metal",phase_basis="volume",domain_convention="mixed_cells",
             metal_occupancy_field="alphaMetal",discover_states=dict(start_s=0,end_s=2,step_s=1),
             candidates=[dict(id="inside_lost",xyz_m=[.1,.5,.5]),dict(id="inside_stable",xyz_m=[1.99,.5,.5]),
                         dict(id="just_outside",xyz_m=[2.0001,.5,.5])],vtk_stride=1)
    r=native_run(case,root/"analysis",cfg,a.extractor)
    assert r["mapping_method"]=="foundation14_meshSearch_findCell" and r["source_unchanged_verified"]
    rows={x["candidate"]:x for x in r["windows"]["full"]["candidates"]}
    assert rows["inside_stable"]["eligible"] and rows["inside_stable"]["last_liquid_lag_s"]==0
    assert rows["inside_lost"]["coverage_states"]==1
    assert rows["just_outside"]["coverage_states"]==0 and not rows["just_outside"]["eligible"]
    assert r["last_liquid_snapshot"]["time_s"]==1
    print("FOUNDATION14_CONTAINMENT_SYNTHETIC_PASS_NO_CFD",json.dumps({"cells":2,"states":3,"inside_stable":rows["inside_stable"]["coverage_states"],"outside":rows["just_outside"]["coverage_states"],"source_unchanged":True}))
if __name__=="__main__":main()
