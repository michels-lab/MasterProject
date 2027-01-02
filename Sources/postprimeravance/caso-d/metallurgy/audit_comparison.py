#!/usr/bin/env python3
"""Independent CSV audit and model comparison, all synthetic."""
import argparse
import csv
import json
import math
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def num(r,k):
    v=float(r[k]);require(math.isfinite(v),'nonfinite '+k);return v
def load(path):
    with path.open(newline='') as f:
        r=csv.DictReader(f);rows=list(r)
        require(rows and len(set(r.fieldnames))==len(r.fieldnames) and all(None not in x and None not in x.values() for x in rows),'malformed CSV')
        return rows
def audit(traces,metrics,events):
    groups={}
    for r in traces:groups.setdefault(r['variant'],[]).append(r)
    by={r['variant']:r for r in metrics}
    require(len(by)==len(metrics)==26 and set(groups)==set(by),'variant coverage')
    ev={k:[] for k in by}
    for r in events:ev[r['variant']].append(r)
    maxima=dict(energy_Jkg=0.,mass=0.,carbon=0.,phase_heat_Jkg=0.)
    for key,rows in groups.items():
        m=by[key];model=m['model'];require(len(rows)==1001,'sample coverage '+key)
        q=0.;old=None;active=None;detected=[]
        for i,r in enumerate(rows):
            require(r['model']==model and num(r,'time_s')==i*.1,'sample clock/model')
            T,H,fs,fl=(num(r,k) for k in ('T_K','H_Jkg','fSolid','fLiquid'))
            require(T>0 and -1e-12<=fs<=1+1e-12 and -1e-12<=fl<=1+1e-12,'state bounds')
            maxima['mass']=max(maxima['mass'],abs(fs+fl-1))
            q+=num(r,'Q_Jkg')
            energy=800*(T-1510)+4000*i*.1-q
            maxima['energy_Jkg']=max(maxima['energy_Jkg'],abs(energy),abs(H-800*1510+4000*i*.1))
            if model in ('M2','M3'):
                fp,fe=(num(r,k) for k in ('fPrimary','fEutectic'))
                require(abs(fp+fe-fs)<1e-10,'reaction phase sum')
                require(min(num(r,'Qprimary_Jkg'),num(r,'Qeutectic_Jkg'))>=0,'negative kinetic heat')
                maxima['phase_heat_Jkg']=max(maxima['phase_heat_Jkg'],abs(num(r,'Q_Jkg')-num(r,'Qprimary_Jkg')-num(r,'Qeutectic_Jkg')))
            if model=='M3':
                ea,g,cl,cp,ce=(num(r,k) for k in ('fEutecticAustenite','fGraphite','C_liquid_inventory','C_primary_inventory','C_eutectic_austenite_inventory'))
                require(abs(ea+g-fe)<1e-10 and min(ea,g,cl,cp,ce)>=0,'micro phase partition')
                maxima['carbon']=max(maxima['carbon'],abs(cl+cp+ce+g-num(r,'C0_mass')))
                require(cl<=fl+1e-10 and cp<=fp+1e-10 and ce<=ea+1e-10,'carbon host')
                if r['C_liquid_mass']:require(abs(num(r,'C_liquid_mass')*fl-cl)<1e-10,'liquid composition')
            else:require(not r['fGraphite'] and not r['C_liquid_inventory'],'unsupported chemistry reported')
            if i:
                rise=T-num(old,'T_K');rate=rise/.1
                require(abs(rate-num(r,'dTdt_K_s'))<1e-9,'first derivative')
                if i>=2:require(abs((rate-num(old,'dTdt_K_s'))/.1-num(r,'d2Tdt2_K_s2'))<1e-8,'second derivative')
                positive=rate>=.1 and min(fs,num(old,'fSolid'))<.999
                if positive:
                    if active is None:active=[num(old,'time_s'),num(r,'time_s'),0.]
                    active[1]=num(r,'time_s');active[2]+=rise
                if active is not None and (not positive or i==1000):
                    if active[2]>=.2:detected.append(active)
                    active=None
            old=r
        require(len(detected)==len(ev[key])==int(m['events']),'event count '+key)
        for a,b in zip(detected,ev[key]):
            require(all(abs(x-num(b,k))<1e-9 for x,k in zip(a,('start_s','end_s','rise_K'))),'event mismatch')
        require(abs(max((a[2] for a in detected),default=0.)-num(m,'max_rise_K'))<1e-9,'peak mismatch')
        require(abs(num(rows[-1],'T_K')-num(m,'final_T_K'))<1e-9,'final T mismatch')
    require(maxima['energy_Jkg']<1e-4 and maxima['mass']<2e-11 and maxima['carbon']<2e-11 and maxima['phase_heat_Jkg']<1e-8,'conservation failed')
    def rms(a,b):
        return math.sqrt(math.fsum((num(x,'T_K')-num(y,'T_K'))**2 for x,y in zip(groups[a],groups[b]))/1001)
    comparisons={m:{f'dt{i}_vs_finest_K':rms(f'{m}_dt{i}',f'{m}_dt3') for i in range(4)} for m in ('M0','M1','M2','M3')}
    for m in ('M2','M3'):
        comparisons[m]['adaptive1_vs_adaptive2_K']=rms(m+'_adaptive1',m+'_adaptive2')
        comparisons[m]['fixed_finest_vs_adaptive2_K']=rms(m+'_dt3',m+'_adaptive2')
    summary=dict(scope='synthetic 0D fixed extraction, not native CFD or material calibration',variants=len(by),trace_rows=len(traces),event_rows=len(events),maxima=maxima,
                 comparison=comparisons,physical_validation=False,model_selected=False)
    return summary
def main():
    p=argparse.ArgumentParser();p.add_argument('traces',type=Path);p.add_argument('metrics',type=Path);p.add_argument('events',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    r=audit(load(a.traces),load(a.metrics),load(a.events))
    with a.out.open('x') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
