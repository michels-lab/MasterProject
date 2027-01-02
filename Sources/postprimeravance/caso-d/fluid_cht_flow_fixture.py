#!/usr/bin/env python3
"""Candidate 4+4-cell native fluid/solid CHT with initial circulation.
Prepare/audit only; explicit researcher WSL runner owns every solver call.
"""
import math
import re
from fluid_cht_fixture import prepare as zero_flow_prepare
from smoke_cht_native import control as cht_control,field as uniform_field
from fluid_native_fixture import field as list_field,scalar_values,FIELDS,DT,END,N,RHO
from transport_reference import cohort,from_moments
from flux_evidence import audit as audit_flux,require_coupled
from native_energy_audit import audit as audit_energy,vectors
from pathlib import Path

def control(end=END,restart=False):
    s=cht_control(DT,end,restart).replace('metal solid; mold solid;','metal fluid; mold solid;')
    s,n=re.subn(r'writeInterval\s+\d+\s*;','writeInterval 1;',s)
    if n!=1:raise ValueError('invalid control template')
    return s

def field(name,dim,values,bc='zeroGradient',vector=False):
    s=list_field(name,dim,values,bc,vector)
    old=f'walls {{ type {bc}; }}'
    if s.count(old)!=1:raise ValueError('invalid boundary template')
    return s.replace(old,old+f' contact {{ type {bc}; }}')

def prepare(case,end=END):
    zero_flow_prepare(case,'kinetic',end)
    for region in ('metal','mold'):
        p=case/'system'/region/'blockMeshDict';s=p.read_text()
        if s.count('(1 1 1) simpleGrading')!=1:raise ValueError('invalid mesh template')
        p.write_text(s.replace('(1 1 1) simpleGrading','(2 2 1) simpleGrading'))
    (case/'system/controlDict').write_text(control(end))
    p=case/'constant/metal/fvModels';s,n=re.subn(r'dtLimit\s+[^;]+;',f'dtLimit {DT+1e-9};',p.read_text())
    if n!=1:raise ValueError('invalid kinetic step cap template')
    p.write_text(s)
    (case/'0/metal/T').write_text(uniform_field('T','[0 0 0 1 0 0 0]',1388.,True))
    u=.01
    (case/'0/metal/U').write_text(field('U','[0 1 -1 0 0 0 0]',[(u,-u,0),(u,u,0),(-u,-u,0),(-u,u,0)],'noSlip',True))
    states=[from_moments(cohort(1e8*(i+1),.0001)+cohort(1e8*(N-i),.0001),1388.) for i in range(N)]
    for j,name in enumerate(FIELDS):
        fname='recalescence:'+name
        vals=[s.moments[j] if j<8 else s.fractions[j-8] for s in states]
        (case/'0/metal'/fname).write_text(field(fname,f'[0 {j%4-3 if j<8 else 0} 0 0 0 0 0]',vals))
    # Existing pressure, coupled T and mold dictionaries remain unchanged.
    if (case/'constant/mold/fvModels').exists():raise ValueError('unexpected mold source')

def audit(case):
    masses=[RHO*.01**3/N]*N;mold_mass=[4000.*.01**3/N]*N
    result=audit_flux(case,DT,END,masses,region='metal')
    require_coupled(result)
    s0=scalar_values(case/'0/mold/T',N)
    sf=scalar_values(case/format(END,'.12g')/'mold/T',N)
    rise=math.fsum(m*(b-a)*800 for m,a,b in zip(mold_mass,s0,sf))
    if not math.isfinite(rise) or rise<=0:raise AssertionError('no mold thermal gain')
    result['mold_sensible_gain_J']=rise
    result['endpoint_energy']=audit_energy(case,DT,END,masses,RHO,case/'endpoint_energy.csv',region='metal',mold_mass=mold_mass)
    result['scope']='4+4 native candidate; concurrent reaction/flow and mold warming; direct interface energy flux not certified'
    return result

def compare_restart(case,ref):
    times=sorted(float(p.name) for p in case.iterdir() if p.is_dir() and re.fullmatch(r'\d+(?:\.\d+)?',p.name))
    if len(times)!=round(END/DT)+1 or any(abs(t-i*DT)>1e-10 for i,t in enumerate(times)):
        raise AssertionError('incomplete restart clock')
    for t in times:
        label=format(t,'.12g')
        for region,fields in [('metal',('T','p',*('recalescence:'+f for f in FIELDS))),('mold',('T',))]:
            for f in fields:
                a=scalar_values(case/label/region/f,N);b=scalar_values(ref/label/region/f,N)
                atol=1e-7 if f in ('T','p') else 1e-12
                if any(not math.isclose(x,y,rel_tol=1e-9,abs_tol=atol) for x,y in zip(a,b)):
                    raise AssertionError(f'CHT restart mismatch {label} {region} {f}')
        a=vectors(case/label/'metal/U',N);b=vectors(ref/label/'metal/U',N)
        if any(not math.isclose(x,y,rel_tol=1e-8,abs_tol=1e-10) for u,v in zip(a,b) for x,y in zip(u,v)):
            raise AssertionError(f'CHT restart velocity mismatch {label}')
