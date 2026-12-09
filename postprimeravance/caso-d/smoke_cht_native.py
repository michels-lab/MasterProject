#!/usr/bin/env python3
"""D4: closed, two-cell CHT with kinetic latent heat in metal only. Synthetic."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from smoke_native import dictionary, native, read_scalar, rises
from smoke_population_native import NAMES, fraction

END=100.
LENGTH=.01
V=LENGTH**3
AREA=LENGTH**2
RHO={"metal":1000., "mold":4000.}
CP=800.
K=.33
CAP={"metal":RHO["metal"]*V*CP,"mold":RHO["mold"]*V*CP}
G=K*AREA/LENGTH
EQ=(1500.,1400.)
F=(.2,.8)
LAT=(200000.,220000.)
INITIAL=(1510.,300.)
MODELS=("kinetic","control","restart","fine")
DT={"kinetic":.02,"control":.02,"restart":.02,"fine":.01}

def grid(region):
    a=0 if region=="metal" else LENGTH
    b=a+LENGTH
    verts=[(a,0,0),(b,0,0),(b,LENGTH,0),(a,LENGTH,0),
           (a,0,LENGTH),(b,0,LENGTH),(b,LENGTH,LENGTH),(a,LENGTH,LENGTH)]
    points="\n".join("    (%g %g %g)"%x for x in verts)
    other="mold" if region=="metal" else "metal"
    interface="(1 2 6 5)" if region=="metal" else "(0 4 7 3)"
    outside="(0 4 7 3)" if region=="metal" else "(1 2 6 5)"
    return dictionary("blockMeshDict",f"""
scale 1;
vertices ({points});
blocks (hex (0 1 2 3 4 5 6 7) (1 1 1) simpleGrading (1 1 1));
edges ();
boundary (
    contact {{ type mappedWall; neighbourRegion {other}; neighbourPatch contact; faces ({interface}); }}
    walls {{ type wall; faces ({outside} (0 3 2 1) (4 5 6 7) (0 1 5 4) (2 3 7 6)); }}
);
mergePatchPairs ();
""")

def control(dt,end,restart=False):
    return dictionary("controlDict",f"""
application foamMultiRun;
regionSolvers {{ metal solid; mold solid; }}
startFrom {"latestTime" if restart else "startTime"};
startTime 0;
stopAt endTime;
endTime {end};
deltaT {dt};
adjustTimeStep no;
writeControl timeStep;
writeInterval {round(.1/dt)};
purgeWrite 0;
writeFormat ascii;
writePrecision 14;
writeCompression off;
timeFormat general;
timePrecision 12;
runTimeModifiable false;
libs ("libcaseDRecalescence.so");
""")

def field(name,dim,value,coupled=False):
    bc="type coupledTemperature; value $internalField;" if coupled else "type zeroGradient;"
    return dictionary(name,f"dimensions {dim};\ninternalField uniform {value};\nboundaryField {{ walls {{ type zeroGradient; }} contact {{ {bc} }} }}","volScalarField")

def prepare(case,mode,end=END):
    case.mkdir()
    dt=DT[mode]
    files={"system/controlDict":control(dt,end),
           "system/fvSolution":dictionary("fvSolution","PIMPLE { nOuterCorrectors 8; }")}
    for i,region in enumerate(("metal","mold")):
        files[f"system/{region}/blockMeshDict"]=grid(region)
        files[f"system/{region}/fvSchemes"]=dictionary("fvSchemes","""
ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
        files[f"system/{region}/fvSolution"]=dictionary("fvSolution","""
solvers { e { solver PCG; preconditioner DIC; tolerance 1e-13; relTol 0; } eFinal { $e; } }
PIMPLE { nNonOrthogonalCorrectors 0; }
""")
        files[f"constant/{region}/physicalProperties"]=dictionary("physicalProperties",f"""
thermoType {{ type heSolidThermo; mixture pureMixture; transport constIsoSolid; thermo eConst; equationOfState rhoConst; specie specie; energy sensibleInternalEnergy; }}
mixture {{ specie {{ molWeight 56; }} equationOfState {{ rho {RHO[region]}; }} transport {{ kappa {K}; }} thermodynamics {{ hf 0; Cv {CP}; }} }}
""")
        files[f"0/{region}/T"]=field("T","[0 0 0 1 0 0 0]",INITIAL[i],True)
    if mode!="control":
        files["constant/metal/fvModels"]=dictionary("fvModels",f"""
recalescence {{
 type caseDPopulationRecalescence;
 rhoRef {RHO['metal']}; dtLimit {dt+1e-9};
 gamma {{ equilibriumK 1500; sitesM3 1e10; barrierK 60; growth 1e-6; exponent 2; latentJkg 200000; capacity .2; }}
 eutectic {{ equilibriumK 1400; sitesM3 1e10; barrierK 60; growth 1e-6; exponent 2; latentJkg 220000; capacity .8; }}
}}
""")
        for i,n in enumerate(NAMES):
            name="recalescence:"+n
            files["0/metal/"+name]=field(name,f"[0 {i%4-3} 0 0 0 0 0]",0)
    for name,body in files.items():
        p=case/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(body,encoding="utf-8")
    # Fail closed: no heat source, no second phase-change source, no latent in Cv.
    assert not (case/"constant/mold/fvModels").exists()
    if mode!="control":
        body=(case/"constant/metal/fvModels").read_text()
        assert body.count("type caseDPopulationRecalescence;")==1 and "heatSource" not in body

def reference(dt,on):
    T,S=INITIAL
    m=[[0.]*4 for _ in range(2)]
    f=[0.,0.]
    rows={0:(T,S,*f)}
    for i in range(1,round(END/dt)+1):
        q=0.
        for j in range(2):
            dT=EQ[j]-T
            if on and dT>0 and f[j]<F[j]:
                n,a,b,c=m[j]
                n=max(n,1e10*math.exp(-60/dT))
                dr=1e-6*dT*dT*dt
                m[j]=[n,a+dr*n,b+2*dr*a+dr*dr*n,c+3*dr*b+3*dr*dr*a+dr**3*n]
                new=fraction(m[j],F[j])
                q+=LAT[j]*(new-f[j])
                f[j]=new
        star=T+q/CP
        flux=G*(star-S)/(1+dt*G*(1/CAP["metal"]+1/CAP["mold"]))
        T=star-dt*flux/CAP["metal"]
        S+=dt*flux/CAP["mold"]
        if i%round(.1/dt)==0:
            rows[round(i*dt*10)]=(T,S,*f)
    return rows

def read_case(case,on):
    rows={}
    for p in case.iterdir():
        if not p.is_dir():continue
        try:t=float(p.name)
        except ValueError:continue
        i=round(t*10)
        if abs(t-i/10)>1e-8 or i in rows:raise AssertionError("bad clock")
        T=read_scalar(p/"metal/T")
        S=read_scalar(p/"mold/T")
        f=[0.,0.]
        if on:
            moments=[read_scalar(p/"metal"/("recalescence:"+n)) for n in NAMES]
            f=[fraction(moments[:4],F[0]),fraction(moments[4:],F[1])]
            if i:
                for j,n in enumerate(("fGamma","fEutectic")):
                    if abs(read_scalar(p/"metal"/("recalescence:"+n))-f[j])>1e-8:
                        raise AssertionError("moment-fraction mismatch")
                if abs(read_scalar(p/"metal/recalescence:alpha1")-(1-sum(f)))>1e-8:
                    raise AssertionError("liquid inventory mismatch")
        rows[i]=(T,S,*f)
    return dict(sorted(rows.items()))

def metrics(rows,on,expected):
    if sorted(rows)!=list(range(1001)) or sorted(rows)!=sorted(expected):
        raise AssertionError("incomplete clock")
    errors=[0.,0.]
    residual=0.
    local=0.
    last=None
    for i,(T,S,g,e) in rows.items():
        x=expected[i]
        errors=[max(errors[0],abs(T-x[0]),abs(S-x[1])),max(errors[1],abs(g-x[2]),abs(e-x[3]))]
        R=CAP["metal"]*(T-INITIAL[0])+CAP["mold"]*(S-INITIAL[1])-RHO["metal"]*V*(LAT[0]*g+LAT[1]*e)
        residual=max(residual,abs(R))
        if not (T>S and 0<=g<=F[0]+1e-12 and 0<=e<=F[1]+1e-12):raise AssertionError("phase or heat direction")
        if last:
            if S<last[1]-1e-8 or g<last[2]-1e-10 or e<last[3]-1e-10:raise AssertionError("nonmonotone mold or phase")
            q=G*(T-S)
            # Sampled secant only (not discrete face flux): compare mold heating rate to endpoint conductance.
            local=max(local,abs(CAP["mold"]*(S-last[1])/.1-q))
        last=(T,S,g,e)
    peak=rises({i:(r[0],r[2],r[3]) for i,r in rows.items()})
    if (on and min(peak)<1) or (not on and max(peak)>1e-6):raise AssertionError("causal control")
    if errors[0]>.15 or errors[1]>.001 or residual>.05 or local>.05:
        raise AssertionError(f"CHT reference/energy failed: {errors}, residual {residual}, sampled rate difference {local}")
    return {"rise_K":peak,"max_temperature_error_K":errors[0],"max_fraction_error":errors[1],
            "max_closed_energy_residual_J":residual,"max_sampled_mold_rate_minus_conductance_W":local,
            "final_metal_K":last[0],"final_mold_K":last[1],"final_fGamma":last[2],"final_fEutectic":last[3]}

def check_campaign(allrows):
    for i,row in allrows["restart"].items():
        if any(abs(a-b)>1e-6 for a,b in zip(row,allrows["kinetic"][i])):raise AssertionError("CHT restart mismatch")
    a=rises({i:(r[0],r[2],r[3]) for i,r in allrows["kinetic"].items()})
    b=rises({i:(r[0],r[2],r[3]) for i,r in allrows["fine"].items()})
    if max(abs(x-y) for x,y in zip(a,b))>.1:raise AssertionError("CHT dt sensitivity")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--reference-only",action="store_true")
    p.add_argument("--evidence",type=Path)
    a=p.parse_args()
    if not a.reference_only and os.environ.get("WM_PROJECT_VERSION")!="14":raise RuntimeError("Foundation 14 required")
    allrows={}; summary={}
    with tempfile.TemporaryDirectory(prefix="case-d-cht-synthetic-") as temp:
        for mode in MODELS:
            on=mode!="control"; dt=DT[mode]; case=Path(temp)/mode
            prepare(case,mode,40. if mode=="restart" else END)
            expected=reference(dt,on)
            if a.reference_only: rows=expected
            else:
                for region in ("metal","mold"):native(case,["blockMesh","-region",region])
                native(case,["foamMultiRun"])
                if mode=="restart":
                    (case/"system/controlDict").write_text(control(dt,END,True))
                    native(case,["foamMultiRun"])
                rows=read_case(case,on)
            summary[mode]=metrics(rows,on,expected)
            allrows[mode]=rows
        check_campaign(allrows)
    print("CASE_D_CHT_"+("REFERENCE" if a.reference_only else "NATIVE")+"_PASS "+json.dumps(summary,sort_keys=True),flush=True)
    if a.evidence:
        a.evidence.mkdir(parents=True,exist_ok=False)
        for mode,rows in allrows.items():
            with (a.evidence/(mode+".csv")).open("x",newline="") as f:
                w=csv.writer(f);w.writerow(["time_s","metal_T_K","mold_T_K","fGamma_mass","fEutectic_mass"])
                for i,row in rows.items():w.writerow([i/10,*row])
        manifest={"scope":"synthetic closed CHT; no thesis data","native":not a.reference_only,
                  "source_git_sha":os.environ.get("GITHUB_SHA"),"metrics":summary,
                  "files":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in a.evidence.glob("*.csv")}}
        (a.evidence/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
if __name__=="__main__":main()
