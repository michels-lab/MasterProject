#!/usr/bin/env python3
"""D1 synthetic native fluid-module/solid-mold CHT at zero flow.
Configuration and read-only audit only. Runner in researcher WSL launches solver.
This deliberately does not validate buoyancy, convection or production parameters.
"""
import math
import re
from pathlib import Path
import tempfile
from smoke_native import dictionary
from smoke_cht_native import prepare as solid_prepare, control, field, reference, read_case, metrics, END, DT
from fluid_native_fixture import prepare as fluid_prepare

def prepare(case,mode,end=END):
    if mode not in ('kinetic','control','restart','fine'):raise ValueError('invalid fluid CHT mode')
    solid_prepare(case,mode,end)
    # Reuse already-reviewed fixture dictionaries, not the scientific C14 case.
    # Materialize into a temporary sibling only while generating this new case.
    with tempfile.TemporaryDirectory(prefix='d1-fluid-cht-template-',dir=case.parent) as tmp:
        template=Path(tmp)/'fluid'
        fluid_prepare(template,'reaction')
        for f in ('constant/physicalProperties','constant/momentumTransport','system/fvSchemes','system/fvSolution'):
            folder,filename=f.split('/')
            (case/folder/'metal'/filename).write_bytes((template/f).read_bytes())
    cd=case/'system/controlDict'
    cd.write_text(control(DT[mode],end).replace('metal solid; mold solid;','metal fluid; mold solid;'))
    # Impermeable thermal contact: mapped wall couples T, not mass.
    (case/'0/metal/U').write_text(dictionary('U',"""
dimensions [0 1 -1 0 0 0 0];
internalField uniform (0 0 0);
boundaryField { walls { type noSlip; } contact { type noSlip; } }
""",'volVectorField'))
    (case/'0/metal/p').write_text(dictionary('p',"""
dimensions [1 -1 -2 0 0 0 0];
internalField uniform 100000;
boundaryField { walls { type zeroGradient; } contact { type zeroGradient; } }
""",'volScalarField'))
    if mode!='control':
        path=case/'constant/metal/fvModels'
        body=path.read_text().replace('type caseDPopulationRecalescence;','type caseDFluidRecalescence; Cu 100; epsilon .001;')
        path.write_text(body)
        for f in ('fGamma','fEutectic'):
            name='recalescence:'+f
            (case/'0/metal'/name).write_text(field(name,'[0 0 0 0 0 0 0]',0))
    assert 'metal fluid; mold solid;' in cd.read_text()
    assert not (case/'constant/mold/fvModels').exists()
    assert not (case/'constant/g').exists()
    assert (case/'0/metal/T').read_text().count('coupledTemperature')==1

def restart_control(mode,end=END):
    return control(DT[mode],end,True).replace('metal solid; mold solid;','metal fluid; mold solid;')

def velocity(path):
    s=path.read_text()
    m=re.search(r'internalField\s+uniform\s*\(([^)]+)\)\s*;',s)
    if not m:
        m=re.search(r'internalField\s+nonuniform\s+List<vector>\s+1\s*\(\s*\(([^)]+)\)\s*\)\s*;',s)
    if not m:raise ValueError('invalid single-cell U')
    a=list(map(float,m[1].split()))
    if len(a)!=3 or not all(math.isfinite(v) for v in a):raise ValueError('bad U')
    return math.sqrt(sum(v*v for v in a))

def audit(case,mode):
    on=mode!='control'
    rows=read_case(case,on)
    result=metrics(rows,on,reference(DT[mode],on))
    max_u=0.
    for d in case.iterdir():
        if not d.is_dir():continue
        try:t=float(d.name)
        except ValueError:continue
        max_u=max(max_u,velocity(d/'metal/U'))
    if max_u>1e-8:raise AssertionError('zero-flow CHT fixture has motion')
    result.update(max_U_m_s=max_u,scope='synthetic fluid-module/solid-mold CHT; zero-flow; not natural convection')
    return rows,result
