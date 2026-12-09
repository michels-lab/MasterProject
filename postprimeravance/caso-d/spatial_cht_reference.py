#!/usr/bin/env python3
"""Synthetic 1D metal/mold finite-volume reference, insulated external walls.
Explicit local D1 kinetics and implicit conservative diffusion; no CFD of thesis.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from transport_reference import CP, PHASES, from_moments, react

LENGTH=.01
AREA=1e-4
RHO_METAL=1000.
RHO_MOLD=4000.
K=.33
END=100.


def solve_tridiagonal(lo,diag,hi,rhs):
    b=list(diag); d=list(rhs); n=len(b)
    if n<2 or any(not math.isfinite(x) or x<=0 for x in b):raise ValueError('invalid diagonal')
    for i in range(1,n):
        factor=lo[i-1]/b[i-1]
        b[i]-=factor*hi[i-1];d[i]-=factor*d[i-1]
        if b[i]<=0:raise ValueError('invalid pivot')
    x=[0.]*n;x[-1]=d[-1]/b[-1]
    for i in range(n-2,-1,-1):x[i]=(d[i]-hi[i]*x[i+1])/b[i]
    return x


def run(n,dt,kinetic=True):
    if n<1 or dt<=0 or abs(round(END/dt)*dt-END)>1e-10 or abs(round(.1/dt)*dt-.1)>1e-10:
        raise ValueError('grid/time must divide end and sample interval')
    dx=LENGTH/n;v=AREA*dx;g=K*AREA/dx
    cap=[RHO_METAL*v*CP]*n+[RHO_MOLD*v*CP]*n
    T=[1510.]*n+[300.]*n
    states=[from_moments((0.,)*8,1510.) for _ in range(n)]
    off=[-g]*(2*n-1)
    diag=[c/dt+g*(1 if i in (0,2*n-1) else 2) for i,c in enumerate(cap)]
    E0=math.fsum(c*t for c,t in zip(cap,T));max_residual=0.;max_local=0.
    rows={0:(tuple(T),tuple(s.fractions for s in states))}
    for step in range(1,round(END/dt)+1):
        old=T[:];source=[0.]*(2*n)
        if kinetic:
            for i,c in enumerate(states):
                # Replace sensible temperature consistently before advancing local chemistry.
                assert abs(c.temperature()-old[i])<1e-9
                states[i],latent=react(c,dt)
                source[i]=RHO_METAL*v*latent/dt
        rhs=[c*t/dt+q for c,t,q in zip(cap,old,source)]
        T=solve_tridiagonal(off,diag,off,rhs)
        for i,c in enumerate(states):
            states[i]=type(c)(c.moments,c.fractions,CP*T[i]-sum(p.latent*f for p,f in zip(PHASES,c.fractions)))
        E=math.fsum(c*t for c,t in zip(cap,T))-RHO_METAL*v*math.fsum(p.latent*f for c in states for p,f in zip(PHASES,c.fractions))
        max_residual=max(max_residual,abs(E-E0))
        for i in range(2*n):
            exchange=(g*(T[i-1]-T[i]) if i else 0)+(g*(T[i+1]-T[i]) if i+1<2*n else 0)
            max_local=max(max_local,abs(cap[i]*(T[i]-old[i])/dt-exchange-source[i]))
        if not all(math.isfinite(x) and x>0 for x in T):raise AssertionError('invalid temperature')
        if step%round(.1/dt)==0:rows[round(step*dt*10)]=(tuple(T),tuple(s.fractions for s in states))
    if max_residual>1e-6 or max_local>1e-7:raise AssertionError('energy closure')
    return rows,{'n_per_region':n,'dt_s':dt,'kinetic':kinetic,'max_global_residual_J':max_residual,'max_cell_residual_W':max_local}


def rise_metrics(rows,n):
    # contiguous positive sampled increments; no bridging cooling intervals.
    def max_rise(ts):
        best=running=0.
        for a,b in zip(ts,ts[1:]):
            running=running+b-a if b>a else 0.
            best=max(best,running)
        return best
    cols=list(zip(*(r[0] for r in rows.values())))
    metal_mean=[math.fsum(r[0][:n])/n for r in rows.values()]
    return {'local_metal_rise_K':[max_rise(x) for x in cols[:n]],'mean_metal_rise_K':max_rise(metal_mean),
            'metal_final_K':list(rows[1000][0][:n]),'mold_final_K':list(rows[1000][0][n:]),
            'final_mean_fGamma':math.fsum(x[0] for x in rows[1000][1])/n,
            'final_mean_fEutectic':math.fsum(x[1] for x in rows[1000][1])/n}


def campaign(out=None):
    result=[]
    for n,dt,on in ((1,.02,True),(1,.02,False),(2,.02,True),(4,.02,True),(4,.01,True),(8,.02,True),(4,.02,False)):
        rows,metrics=run(n,dt,on);metrics.update(rise_metrics(rows,n));result.append(metrics)
        if n==1 and on:
            assert abs(metrics['metal_final_K'][0]-1343.4756472319784)<1e-7
            assert abs(metrics['mold_final_K'][0]-409.131088192008)<1e-7
        if n==1 and not on:assert metrics['mean_metal_rise_K']<1e-9
        if out:
            with (out/f'n{n}_dt{dt:g}_latent{int(on)}.csv').open('x',newline='') as f:
                w=csv.writer(f);w.writerow(['time_s']+[f'{r}_x{i}_T_K' for r in ('metal','mold') for i in range(n)]+[f'metal_x{i}_{phase}' for i in range(n) for phase in ('fGamma','fEutectic')])
                for j,(T,fr) in rows.items():w.writerow([j/10,*T,*(v for x in fr for v in x)])
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path);a=p.parse_args()
    if a.out:a.out.mkdir(parents=True,exist_ok=False)
    result=campaign(a.out)
    body=json.dumps({'scope':'synthetic one-dimensional FV reference, not native CFD','results':result},indent=2)+'\n'
    if a.out:(a.out/'summary.json').write_text(body)
    print(body)
