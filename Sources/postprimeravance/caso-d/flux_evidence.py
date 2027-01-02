#!/usr/bin/env python3
"""Independent cell-wise audit for D5 native fixture: actual energy assembly flux.
No CFD launches, no edits to native outputs, no inferred flux from final U.
"""
import math
import re
from pathlib import Path
from transport_reference import PHASES, CP, Cell, react

def labels(path):
    s=re.sub(r'/\*.*?\*/|//[^\n]*','',path.read_text(),flags=re.S)
    m=re.search(r'\}\s*(\d+)\s*\((.*?)\)',s,re.S)
    if not m:raise ValueError('invalid addressing '+str(path))
    x=[int(v) for v in m[2].split()]
    if len(x)!=int(m[1]):raise ValueError('address count')
    return x

def scalar(path,n):
    s=path.read_text()
    m=re.search(r'internalField\s+uniform\s+([-+.\dEe]+)\s*;',s)
    if m:a=[float(m[1])]*n
    else:
        m=re.search(r'internalField\s+nonuniform\s+List<scalar>\s+(\d+)\s*\((.*?)\)\s*;',s,re.S)
        if not m or int(m[1])!=n:raise ValueError('invalid field '+str(path))
        a=list(map(float,m[2].split()))
    if len(a)!=n or any(not math.isfinite(x) for x in a):raise ValueError('nonfinite/count '+str(path))
    return a

def check_step(old,new,T,source,mass,faces,dt,phase_source=None):
    """Mass-weighted residual of all ten transported state components.
    old/new: cell vectors [8 moments,2 fractions]. source J/kg/s per cell.
    """
    n=len(mass)
    if not n or any(len(x)!=n for x in (old,new,T,source)) or not math.isfinite(dt) or dt<=0:raise ValueError('invalid clock/shape')
    if any(not math.isfinite(x) or x<=0 for x in mass):raise ValueError('invalid mass')
    staged=[];err_source=0.;reaction_mass=[0.,0.];phase_error=0.
    if phase_source is not None and (len(phase_source)!=2 or any(len(x)!=n for x in phase_source)):raise ValueError('phase source shape')
    for i in range(n):
        if len(old[i])!=10 or len(new[i])!=10:raise ValueError('invalid state shape')
        if any(not math.isfinite(x) or x<0 for x in old[i]+new[i]):raise ValueError('bad state')
        c=Cell(tuple(old[i][:8]),tuple(old[i][8:]),CP*T[i]-sum(p.latent*f for p,f in zip(PHASES,old[i][8:])))
        next,q=react(c,dt)
        expected=q/dt
        if not math.isfinite(source[i]) or source[i]<0 or abs(source[i]-expected)>1e-5+1e-7*abs(expected):raise AssertionError('latent source mismatch')
        err_source=max(err_source,abs(source[i]-expected))
        staged.append(list(next.moments)+list(next.fractions))
        for j in range(2):
            df=next.fractions[j]-old[i][8+j]
            reaction_mass[j]+=mass[i]*df
            if phase_source is not None:
                actual=phase_source[j][i]; expected_phase=PHASES[j].latent*df/dt
                if not math.isfinite(actual) or actual<0 or abs(actual-expected_phase)>1e-5+1e-7*abs(expected_phase):
                    raise AssertionError('phase-specific latent source mismatch')
                phase_error=max(phase_error,abs(actual-expected_phase))
        if phase_source is not None and abs(sum(a[i] for a in phase_source)-source[i])>1e-5+1e-7*abs(source[i]):
            raise AssertionError('phase heat sum mismatch')
    for v in new:
        if any(x>p.capacity+1e-10 for p,x in zip(PHASES,v[8:])):raise AssertionError('phase capacity')
    balance=[0.]*n;out=[0.]*n
    R=[[mass[i]*(new[i][j]-staged[i][j]) for j in range(10)] for i in range(n)]
    S=[[mass[i]*(abs(new[i][j])+abs(staged[i][j])) for j in range(10)] for i in range(n)]
    for o,k,q in faces:
        if not (0<=o<n and 0<=k<n and o!=k and math.isfinite(q)):raise ValueError('invalid face')
        balance[o]+=q;balance[k]-=q
        out[o if q>=0 else k]+=abs(q)
        for j in range(10):
            f=dt*q*new[o if q>=0 else k][j]
            R[o][j]+=f;R[k][j]-=f;S[o][j]+=abs(f);S[k][j]+=abs(f)
    continuity=max(abs(x)*dt/m for x,m in zip(balance,mass))
    cfl=max(x*dt/m for x,m in zip(out,mass))
    if continuity>1.1e-12 or cfl>.8+1e-12:raise AssertionError('invalid energy flux continuity/CFL')
    worst=0.
    for i in range(n):
        for j in range(10):
            scale=S[i][j]
            residual=abs(R[i][j])
            # A scale-relative tolerance; tiny subnormal moments receive only
            # a representable absolute floor, not a macroscopic fraction allowance.
            if residual>1e-7*scale+1e-300:raise AssertionError(f'cell transport residual cell={i} component={j}: {residual} scale={scale}')
            worst=max(worst,residual/max(scale,1e-300))
    max_flux=max((abs(q) for _,_,q in faces),default=0.)
    return {'scaled_cell_residual':worst,'latent_rate_error_J_kg_s':err_source,'continuity_per_step':continuity,'outflow_CFL':cfl,
            'phase_latent_rate_error_J_kg_s':phase_error,'gamma_reacted_kg':reaction_mass[0],'eutectic_reacted_kg':reaction_mass[1],
            'concurrent_reaction_flux_kg_s':max_flux if sum(reaction_mass)>0 else 0.,
            'concurrent_two_phase_flux_kg_s':max_flux if min(reaction_mass)>0 else 0.}

FIELDS=[f'{p}M{j}' for p in ('gamma','eutectic') for j in range(4)]+['fGamma','fEutectic']
def audit(case,dt,end,mass,region=''):
    mesh=case/'constant'/region/'polyMesh';o=labels(mesh/'owner');k=labels(mesh/'neighbour')
    if not k or len(o)<len(k):raise ValueError('invalid internal addressing')
    n=len(mass);nf=len(k)
    times={}
    for p in case.iterdir():
        if not p.is_dir():continue
        try:t=float(p.name)
        except ValueError:continue
        i=round(t/dt)
        if not math.isfinite(t) or abs(t-i*dt)>1e-10 or i in times:raise ValueError('invalid native clock')
        times[i]=p/region
    if sorted(times)!=list(range(round(end/dt)+1)):raise ValueError('incomplete native time coverage')
    def state(p):return [list(v) for v in zip(*(scalar(p/('recalescence:'+f),n) for f in FIELDS))]
    metrics={};phi_gap=0.;drag_max=0.;reaction_total=[0.,0.];concurrent_steps=0;both_steps=0
    for i in range(1,len(times)):
        p=times[i];prev=times[i-1]
        phi=scalar(p/'recalescence:energyPhi',nf)
        final_phi=scalar(p/'phi',nf)
        phi_gap=max(phi_gap,max(abs(x-y) for x,y in zip(phi,final_phi)))
        drag=scalar(p/'recalescence:dragRateUsed',n)
        if min(drag)<0:raise AssertionError('negative native drag')
        drag_max=max(drag_max,max(drag))
        result=check_step(state(prev),state(p),scalar(prev/'T',n),
                          scalar(p/'recalescence:latentRate',n),mass,list(zip(o[:nf],k,phi)),dt,
                          [scalar(p/('recalescence:'+x+'LatentRate'),n) for x in ('gamma','eutectic')])
        for key,value in result.items():metrics[key]=max(metrics.get(key,0.),value)
        reaction_total[0]+=result['gamma_reacted_kg'];reaction_total[1]+=result['eutectic_reacted_kg']
        concurrent_steps+=result['concurrent_reaction_flux_kg_s']>1e-9
        both_steps+=result['concurrent_two_phase_flux_kg_s']>1e-9
    return {**metrics,'max_energy_vs_final_phi_gap_kg_s':phi_gap,'max_drag_rate_used_s_inverse':drag_max,'audited_steps':len(times)-1,'total_gamma_reacted_kg':reaction_total[0],
            'total_eutectic_reacted_kg':reaction_total[1],'concurrent_steps':concurrent_steps,
            'concurrent_two_phase_steps':both_steps}


def require_coupled(metrics):
    """Reject separately occurring flow/reaction, even if both maxima are positive."""
    if (metrics['concurrent_two_phase_steps']<1 or metrics['total_gamma_reacted_kg']<=0
            or metrics['total_eutectic_reacted_kg']<=0):
        raise AssertionError('no simultaneous two-phase reaction and audited energy-assembly flux')
