#!/usr/bin/env python3
"""Materialize isolated synthetic M3 solid fixture; never run solver.
The existing native smoke provides constant-density cooling and controlDict.
"""
import argparse,tempfile
from pathlib import Path
from smoke_native import prepare,field,RHO,CP,DT,read_scalar
NAMES=('fLiquid','fGammaPrimary','fGammaEutectic','fGraphite','carbonLiquid','carbonPrimary','carbonEutecticAustenite')+tuple(p+'M'+str(j) for p in ('primary','eutectic') for j in range(4))
def prepare_m3(case,end=100.):
    prepare(case,False,end)
    p=case/'constant/fvModels'
    with p.open('a') as f:f.write(f'''
recalescence {{
 type caseDMicroMacroRecalescence;
 rhoRef {RHO};
 dtLimit {DT+1e-9};
 cp {CP};
 carbon0 .035;
 carbonEutectic .043;
 partitionPrimary .5;
 partitionEutectic .5;
 eutecticK 1400;
 liquidusSlope 12500;
 eutecticBand .0005;
 latentPrimary 200000;
 latentEutectic 220000;
 primary {{ sites 1e10; barrier 60; mu 1e-6; exponent 2; }}
 eutectic {{ sites 1e10; barrier 60; mu 1e-6; exponent 2; }}
}}
''')
    for i,name in enumerate(NAMES):
        value=1 if i==0 else .035 if i==4 else 0
        n='recalescence:'+name
        (case/'0'/n).write_text(field(n,f'[0 {0 if i<7 else (i-7)%4-3} 0 0 0 0 0]',value))
def check_initial(case):
    values=[read_scalar(case/'0'/('recalescence:'+n)) for n in NAMES]
    assert values[0]==1 and values[4]==.035 and sum(values[1:4])==0
    assert all(v==0 for v in values[5:])
    assert 'solidificationMelting' not in (case/'constant/fvModels').read_text()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);a=p.parse_args()
    if a.out:prepare_m3(a.out);check_initial(a.out)
    else:
        with tempfile.TemporaryDirectory() as d:case=Path(d)/'case';prepare_m3(case);check_initial(case)
    print('M3_STATIONARY_FIXTURE_PREPARATION_PASS__NO_CFD')
