#!/usr/bin/env python3
"""D0 synthetic one-cell native F14 smoke; never opens a thesis case."""
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import sys

DT, END, CP, RHO, LOSS = .02, 45., 800., 1000., 4000.
PHASES = ((1500., 12., .002, 2., 200000., .2),
          (1400., 15., .0005, 2., 220000., .8))

def dictionary(name, body, cls="dictionary"):
    return f"FoamFile\n{{ version 2.0; format ascii; class {cls}; object {name}; }}\n"+body+"\n"

def field(name, dim, value):
    return dictionary(name,f"dimensions {dim};\ninternalField uniform {value};\nboundaryField {{ walls {{ type zeroGradient; }} }}","volScalarField")

def control(end, restart=False):
    return dictionary("controlDict",f"""
application foamRun;
solver solid;
startFrom {"latestTime" if restart else "startTime"};
startTime 0;
stopAt endTime;
endTime {end};
deltaT {DT};
adjustTimeStep no;
writeControl timeStep;
writeInterval 5;
purgeWrite 0;
writeFormat ascii;
writePrecision 12;
writeCompression off;
timeFormat general;
timePrecision 12;
runTimeModifiable false;
libs ("libcaseDRecalescence.so");
""")

def prepare(case, kinetic=True, end=END, rho_ref=RHO):
    case.mkdir()
    for folder in ("0","constant","system"):
        (case/folder).mkdir()
    files={
        "system/controlDict":control(end),
        "system/blockMeshDict":dictionary("blockMeshDict", """
scale 0.01;
vertices ((0 0 0) (1 0 0) (1 1 0) (0 1 0) (0 0 1) (1 0 1) (1 1 1) (0 1 1));
blocks (hex (0 1 2 3 4 5 6 7) metalZone (1 1 1) simpleGrading (1 1 1));
edges ();
boundary (walls { type wall; faces ((0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); });
mergePatchPairs ();
"""),
        "system/fvSchemes":dictionary("fvSchemes", """
ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
"""),
        "system/fvSolution":dictionary("fvSolution", """
solvers { e { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; } eFinal { $e; } }
PIMPLE { nOuterCorrectors 2; nNonOrthogonalCorrectors 0; }
"""),
        "constant/physicalProperties":dictionary("physicalProperties",f"""
thermoType {{ type heSolidThermo; mixture pureMixture; transport constIsoSolid; thermo eConst; equationOfState rhoConst; specie specie; energy sensibleInternalEnergy; }}
mixture {{ specie {{ molWeight 56; }} equationOfState {{ rho {RHO}; }} transport {{ kappa 1; }} thermodynamics {{ hf 0; Cv {CP}; }} }}
"""),
        "0/T":field("T","[0 0 0 1 0 0 0]",1510)
    }
    model=f"cooling {{ type heatSource; cellZone metalZone; q {-RHO*LOSS}; }}\n"
    if kinetic:
        model+=f"""recalescence
{{
    type caseDRecalescence;
    rhoRef {rho_ref};
    dtLimit 0.020000001;
    gammaCapacity .2;
    gamma {{ equilibriumK 1500; nucleationUndercoolingK 12; k .002; exponent 2; latentJkg 200000; }}
    eutectic {{ equilibriumK 1400; nucleationUndercoolingK 15; k .0005; exponent 2; latentJkg 220000; }}
}}
"""
        for f in ("fGamma","fEutectic"):
            files["0/recalescence:"+f]=field("recalescence:"+f,"[0 0 0 0 0 0 0]",0)
    files["constant/fvModels"]=dictionary("fvModels",model)
    for path, body in files.items():
        (case/path).write_text(body,encoding="utf-8")

def reference(kinetic):
    T=1510.; f=[0.,0.]; rows={0:(T,*f)}
    for i in range(1,round(END/DT)+1):
        heat=0.
        if kinetic:
            for j,(teq,nuc,k,n,L,cap) in enumerate(PHASES):
                dT=teq-T
                if dT>0 and (f[j]>0 or dT+1e-8>=nuc):
                    df=(cap-f[j])*(-math.expm1(-k*dT**n*DT))
                    f[j]=min(cap,f[j]+df)
                    heat+=L*df
        T+=(heat-LOSS*DT)/CP
        if i%5==0:
            rows[i]=(T,*f)
    return rows

def read_scalar(path):
    s=path.read_text(encoding="utf-8")
    match=re.search(r"internalField\s+uniform\s+([-+.\dEe]+)\s*;",s)
    if match is None:
        match=re.search(r"internalField\s+nonuniform\s+List<scalar>\s+1\s*\(\s*([-+.\dEe]+)\s*\)\s*;",s)
    if match is None:
        raise AssertionError(f"Not a scalar single-cell field: {path}")
    v=float(match[1])
    if not math.isfinite(v):
        raise AssertionError(f"Nonfinite field: {path}")
    return v

def native(case, cmd, fail=False, marker=None):
    p=subprocess.run(cmd+["-case",str(case)],capture_output=True,text=True,timeout=240)
    out=p.stdout+"\n"+p.stderr
    if fail:
        if p.returncode==0 or (marker and marker.lower() not in out.lower()):
            raise AssertionError(f"Expected specific failure {marker}:\n{out[-6000:]}")
    elif p.returncode or "End" not in out:
        raise AssertionError(f"Failed {cmd}:\n{out[-8000:]}")
    print(f"{case.name}: {'EXPECTED REJECTION' if fail else 'OK'} {' '.join(cmd)}",flush=True)

def read_case(case, kinetic):
    rows={}
    for p in case.iterdir():
        if not p.is_dir():
            continue
        try:
            t=float(p.name)
        except ValueError:
            continue
        i=round(t/DT)
        if abs(t-i*DT)>1e-8 or i in rows:
            raise AssertionError("Invalid or duplicate native time")
        T=read_scalar(p/"T")
        f=[read_scalar(p/("recalescence:"+x)) for x in ("fGamma","fEutectic")] if kinetic else [0.,0.]
        if kinetic and i:
            a=read_scalar(p/"recalescence:alpha1")
            if abs(a-(1-sum(f)))>1e-8:
                raise AssertionError("Liquid/solid inventory mismatch")
        rows[i]=(T,*f)
    return rows

def rises(rows):
    g=e=0.; low_g=low_e=1510.
    for T,_,_ in rows.values():
        if T>1450:
            low_g=min(low_g,T); g=max(g,T-low_g)
        if T<1430:
            low_e=min(low_e,T); e=max(e,T-low_e)
    return g,e

def compare(rows, expected, kinetic):
    if sorted(rows)!=sorted(expected):
        raise AssertionError("Native output clock differs from reference")
    rows=dict(sorted(rows.items()))
    max_delta=0.; max_residual=0.
    for i,(T,g,e) in rows.items():
        ref=expected[i]
        max_delta=max(max_delta,abs(T-ref[0]))
        if abs(T-ref[0])>.35 or abs(g-ref[1])>.002 or abs(e-ref[2])>.002:
            raise AssertionError(f"Reference mismatch {i}: {T,g,e} vs {ref}")
        residual=CP*(T-1510)+LOSS*i*DT-200000*g-220000*e
        max_residual=max(max_residual,abs(residual))
        if abs(residual)>2:
            raise AssertionError(f"Energy closure {i}: {residual} J/kg")
    result=rises(rows)
    if kinetic and (result[0]<1 or result[1]<1):
        raise AssertionError(f"No positive native thermal events {result}")
    if not kinetic and any(x>1e-6 for x in result):
        raise AssertionError(f"Cooling-only control has thermal rise {result}")
    print("native rises K:",result,"max dT vs reference K:",max_delta,"max energy residual J/kg:",max_residual,flush=True)

def main():
    expected=reference(True); off=reference(False)
    assert min(rises(expected))>1 and max(rises(off))==0
    if "--reference-only" in sys.argv:
        with tempfile.TemporaryDirectory(prefix="case-d-materialize-") as temp:
            case=Path(temp)/"case";prepare(case)
            assert "caseDRecalescence" in (case/"constant/fvModels").read_text()
            assert read_scalar(case/"0/T")==1510
            assert read_scalar(case/"0/recalescence:fGamma")==0
            compare(expected,expected,True);compare(off,off,False)
        return
    if os.environ.get("WM_PROJECT_VERSION")!="14":
        raise RuntimeError("Actual Foundation 14 required")
    for exe in ("blockMesh","foamRun"):
        if shutil.which(exe) is None:
            raise RuntimeError("Missing executable "+exe)
    with tempfile.TemporaryDirectory(prefix="case-d-native-synthetic-") as temp:
        base=Path(temp)
        for name,kinetic,end in (("coupled",True,END),("control",False,END),("restart",True,20.)):
            case=base/name;prepare(case,kinetic,end)
            native(case,["blockMesh"]);native(case,["foamRun","-solver","solid"])
            if name=="restart":
                (case/"system/controlDict").write_text(control(END,True),encoding="utf-8")
                native(case,["foamRun","-solver","solid"])
            rows=read_case(case,kinetic);compare(rows,expected if kinetic else off,kinetic)
            if name=="coupled":
                coupled=rows
            if name=="restart":
                for i,row in rows.items():
                    if any(abs(x-y)>1e-7 for x,y in zip(row,coupled[i])):
                        raise AssertionError(f"Restart discontinuity {i}: {row} vs {coupled[i]}")
        bad=base/"wrong-density";prepare(bad,True,.02,RHO*2)
        native(bad,["blockMesh"]);native(bad,["foamRun","-solver","solid"],True,"rejects variable density")
        bad=base/"missing-state";prepare(bad,True,.02)
        (bad/"0/recalescence:fGamma").unlink()
        native(bad,["blockMesh"]);native(bad,["foamRun","-solver","solid"],True,"fGamma")
    print("CASE_D_SYNTHETIC_NATIVE_SMOKE_PASS__NOT_QUICKCUP",flush=True)

if __name__=="__main__":
    main()
