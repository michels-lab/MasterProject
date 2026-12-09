#!/usr/bin/env python3
"""Synthetic 4+4 cell native CHT and cellwise independent reference."""
import math
import json
import os
from pathlib import Path
import re
import tempfile
from smoke_native import native
from smoke_cht_native import prepare
from spatial_cht_reference import run, rise_metrics, PHASES, CP, AREA, LENGTH, RHO_METAL, RHO_MOLD

N=4
def labels(path):
    s=path.read_text()
    s=re.sub(r'/\*.*?\*/|//[^\n]*','',s,flags=re.S)
    m=re.search(r'\}\s*(\d+)\s*\((.*?)\)',s,re.S)
    if not m:raise AssertionError(f'invalid label list {path}')
    v=[int(x) for x in m[2].split()]
    if len(v)!=int(m[1]):raise AssertionError('label count')
    return v

def order(case,region):
    mesh=case/'constant'/region/'polyMesh'
    owner=labels(mesh/'owner');neighbor=labels(mesh/'neighbour')
    bd=(mesh/'boundary').read_text()
    patch=re.search(r'\bcontact\s*\{([^}]+)\}',bd,re.S)
    if not patch or not re.search(r'\bnFaces\s+1\s*;',patch[1]):raise AssertionError('bad contact patch')
    i=int(re.search(r'\bstartFace\s+(\d+)\s*;',patch[1])[1])
    adj=[[] for _ in range(N)]
    if len(neighbor)!=N-1:raise AssertionError('expected chain topology')
    for a,b in zip(owner,neighbor):
        adj[a].append(b);adj[b].append(a)
    chain=[owner[i]]
    while len(chain)<N:
        nxt=[a for a in adj[chain[-1]] if a not in chain]
        if len(nxt)!=1:raise AssertionError('not a unique chain from interface')
        chain.append(nxt[0])
    return chain[::-1] if region=='metal' else chain

def field(path):
    s=path.read_text()
    m=re.search(r'internalField\s+uniform\s+([-+.\dEe]+)\s*;',s)
    if m:a=[float(m[1])]*N
    else:
        m=re.search(r'internalField\s+nonuniform\s+List<scalar>\s+(\d+)\s*\((.*?)\)\s*;',s,re.S)
        if not m:raise AssertionError(f'invalid field {path}')
        a=[float(x) for x in m[2].split()]
        if int(m[1])!=N:raise AssertionError('field count')
    if len(a)!=N or any(not math.isfinite(x) for x in a):raise AssertionError('invalid field data')
    return a

def read(case,on):
    indices={r:order(case,r) for r in ('metal','mold')}
    rows={}
    for p in case.iterdir():
        if not p.is_dir():continue
        try:t=float(p.name)
        except ValueError:continue
        i=round(t*10)
        if abs(t-i/10)>1e-8 or i in rows:raise AssertionError('bad clock')
        T=[]
        for r in ('metal','mold'):
            a=field(p/r/'T');T.extend(a[k] for k in indices[r])
        f=[(0.,0.)]*N
        if on and i:
            g=field(p/'metal/recalescence:fGamma');e=field(p/'metal/recalescence:fEutectic')
            a=field(p/'metal/recalescence:alpha1')
            if any(abs(a[k]-(1-g[k]-e[k]))>1e-8 for k in range(N)):raise AssertionError('phase inventory')
            f=[(g[k],e[k]) for k in indices['metal']]
        rows[i]=(tuple(T),tuple(f))
    return dict(sorted(rows.items()))

def compare(rows,expected,on):
    if sorted(rows)!=list(range(1001)) or rows.keys()!=expected.keys():raise AssertionError('incomplete native clock')
    v=AREA*LENGTH/N; cap=[RHO_METAL*v*CP]*N+[RHO_MOLD*v*CP]*N
    E0=sum(c*t for c,t in zip(cap,rows[0][0]))
    err=errf=res=0.
    for i,(T,f) in rows.items():
        rt,rf=expected[i]
        err=max(err,max(abs(a-b) for a,b in zip(T,rt)))
        errf=max(errf,max(abs(a-b) for x,y in zip(f,rf) for a,b in zip(x,y)))
        E=sum(c*t for c,t in zip(cap,T))-RHO_METAL*v*sum(p.latent*x for z in f for p,x in zip(PHASES,z))
        res=max(res,abs(E-E0))
        if any(not 0<=x<=p.capacity+1e-12 for z in f for p,x in zip(PHASES,z)):raise AssertionError('phase bounds')
    m=rise_metrics(rows,N)
    if err>.15 or errf>.001 or res>.05:raise AssertionError(f'cellwise comparison {err} {errf} {res}')
    if on and min(m['local_metal_rise_K'])<1:raise AssertionError('missing local recalescence')
    if not on and max(m['local_metal_rise_K'])>1e-6:raise AssertionError('false recalescence in control')
    m.update(max_T_error_K=err,max_fraction_error=errf,max_global_residual_J=res)
    return m

def main():
    if os.environ.get('WM_PROJECT_VERSION')!='14':raise RuntimeError('Foundation 14 required')
    with tempfile.TemporaryDirectory(prefix='case-d-spatial-native-') as tmp:
        result={}
        for mode,on in (('kinetic',True),('control',False)):
            case=Path(tmp)/mode;prepare(case,mode)
            for r in ('metal','mold'):
                p=case/'system'/r/'blockMeshDict';s=p.read_text()
                old='(1 1 1) simpleGrading'
                if s.count(old)!=1:raise AssertionError('mesh template changed')
                p.write_text(s.replace(old,f'({N} 1 1) simpleGrading'))
                native(case,['blockMesh','-region',r])
            native(case,['foamMultiRun'])
            expected,_=run(N,.02,on)
            result[mode]=compare(read(case,on),expected,on)
        print('CASE_D_SPATIAL_NATIVE_PASS '+json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
