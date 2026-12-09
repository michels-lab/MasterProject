#!/usr/bin/env python3
"""Population-model counterpart to D0; synthetic stationary cell only."""
import math
from pathlib import Path
import os
import tempfile
import sys
from smoke_native import (DT, CP, LOSS, RHO, prepare, control, field, native, read_scalar, rises, compare)

END=70.
PHASES=((1500.,.2,200000.),(1400.,.8,220000.))
SITES,BARRIER,GROWTH=1e10,60.,1e-6
NAMES=tuple(phase+"M"+str(j) for phase in ("gamma","eutectic") for j in range(4))

def fraction(m,cap):
    return cap*(-math.expm1(-4*math.pi/3*m[3]))

def prepare_population(case,end=END,eutectic_barrier=60.):
    prepare(case,False,end)
    p=case/"constant/fvModels"
    s=p.read_text(encoding="utf-8")
    s+=f"""
recalescence {{
    type caseDPopulationRecalescence;
    rhoRef {RHO};
    dtLimit 0.020000001;
    gamma {{ equilibriumK 1500; sitesM3 1e10; barrierK 60; growth 1e-6; exponent 2; latentJkg 200000; capacity .2; }}
    eutectic {{ equilibriumK 1400; sitesM3 1e10; barrierK {eutectic_barrier}; growth 1e-6; exponent 2; latentJkg 220000; capacity .8; }}
}}
"""
    p.write_text(s,encoding="utf-8")
    for i,n in enumerate(NAMES):
        name="recalescence:"+n
        (case/"0"/name).write_text(field(name,f"[0 {i%4-3} 0 0 0 0 0]",0),encoding="utf-8")

def reference(eutectic_barrier=60.):
    T=1510.; m=[[0.]*4 for _ in range(2)]
    rows={0:(T,0.,0.)}; moments={0:tuple([0.]*8)}
    for i in range(1,round(END/DT)+1):
        heat=0.
        for j,(teq,cap,L) in enumerate(PHASES):
            dT=teq-T; old=fraction(m[j],cap)
            if dT>0 and old<cap:
                n,a,b,c=m[j]; n=max(n,SITES*math.exp(-(BARRIER if j==0 else eutectic_barrier)/dT))
                dr=GROWTH*dT*dT*DT
                m[j]=[n,a+dr*n,b+2*dr*a+dr*dr*n,c+3*dr*b+3*dr*dr*a+dr**3*n]
            heat+=L*(fraction(m[j],cap)-old)
        T+=(heat-LOSS*DT)/CP
        if i%5==0:
            rows[i]=(T,*(fraction(m[j],PHASES[j][1]) for j in range(2)))
            moments[i]=tuple(m[0]+m[1])
    return rows,moments

def read_population(case):
    rows={}; moments={}
    for p in case.iterdir():
        if not p.is_dir():continue
        try:t=float(p.name)
        except ValueError:continue
        i=round(t/DT)
        if abs(t-i*DT)>1e-8 or i in rows:raise AssertionError("invalid native time")
        m=tuple(read_scalar(p/("recalescence:"+n)) for n in NAMES)
        f=(fraction(m[:4],.2),fraction(m[4:],.8))
        if i:
            native_f=tuple(read_scalar(p/("recalescence:"+n)) for n in ("fGamma","fEutectic"))
            if any(abs(a-b)>1e-8 for a,b in zip(f,native_f)):raise AssertionError("fraction-moment mismatch")
            alpha=read_scalar(p/"recalescence:alpha1")
            if abs(alpha-(1-sum(f)))>1e-8:raise AssertionError("liquid inventory mismatch")
        rows[i]=(read_scalar(p/"T"),*f);moments[i]=m
    return rows,moments

def check_moments(actual,expected,rel=2e-5):
    if sorted(actual)!=sorted(expected):raise AssertionError("moment clock mismatch")
    worst=0.
    for i,m in actual.items():
        for a,b in zip(m,expected[i]):
            if abs(a-b)>1e-12+rel*max(abs(a),abs(b)):
                raise AssertionError(f"moment mismatch {i}: {a} vs {b}")
            worst=max(worst,abs(a-b)/(1e-12+max(abs(a),abs(b))))
    print("moment worst scaled error:",worst,flush=True)

def main():
    expected,refmom=reference()
    assert min(rises(expected))>1
    if "--reference-only" in sys.argv:
        with tempfile.TemporaryDirectory(prefix="case-d-pop-prepare-") as temp:
            case=Path(temp)/"case";prepare_population(case)
            assert read_population(case)[0][0]==(1510.,0.,0.)
            compare(expected,expected,True);check_moments(refmom,refmom)
        return
    if os.environ.get("WM_PROJECT_VERSION")!="14":raise RuntimeError("Foundation 14 required")
    with tempfile.TemporaryDirectory(prefix="case-d-population-") as temp:
        base=Path(temp); cases=[]
        for name,end in (("population",END),("population-restart",40.)):
            case=base/name;prepare_population(case,end)
            native(case,["blockMesh"]);native(case,["foamRun","-solver","solid"])
            if end!=END:
                (case/"system/controlDict").write_text(control(END,True),encoding="utf-8")
                native(case,["foamRun","-solver","solid"])
            rows,mom=read_population(case)
            compare(rows,expected,True);check_moments(mom,refmom)
            cases.append((rows,mom))
        for i,row in cases[1][0].items():
            if any(abs(a-b)>1e-7 for a,b in zip(row,cases[0][0][i])):
                raise AssertionError(f"population restart thermal discontinuity {i}")
        check_moments(cases[1][1],cases[0][1],1e-8)
        # The sensitivity sweep reproduced a subnormal moment false rejection
        # specifically when the eutectic nucleation barrier doubles.
        extra=base/"population-double-barrier";prepare_population(extra,END,120.)
        native(extra,["blockMesh"]);native(extra,["foamRun","-solver","solid"])
        rows,mom=read_population(extra);ref,refm=reference(120.)
        compare(rows,ref,True);check_moments(mom,refm)
        bad=base/"population-missing-moment";prepare_population(bad,.02)
        (bad/"0/recalescence:gammaM2").unlink()
        native(bad,["blockMesh"]);native(bad,["foamRun","-solver","solid"],True,"gammaM2")
    print("CASE_D_POPULATION_NATIVE_SMOKE_PASS__NOT_QUICKCUP",flush=True)
if __name__=="__main__":main()
