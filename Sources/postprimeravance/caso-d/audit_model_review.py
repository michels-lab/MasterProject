#!/usr/bin/env python3
"""Read-only audit of independently produced synthetic D01-D03 evidence."""
import argparse
import csv
import json
import math
from pathlib import Path
import hashlib

MODES=('v1','norm','norm_birth','norm_midpoint')
PHASES=('gamma','eutectic')
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def need(x,msg):
    if not x:raise ValueError(msg)
def close(a,b,atol=1e-7,rtol=1e-8):return math.isclose(float(a),float(b),abs_tol=atol,rel_tol=rtol)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit(out,historical):
    campaign=rows(out/'campaign.csv')
    index={(x['variant'],x['mode'],float(x['dt_s']),x['phase']):x for x in campaign}
    need(len(campaign)==len(index)==80,'expected 80 unique event records')
    variants={'baseline'}|{f'{p}_{k}_{m}' for p in PHASES for k in ('sitesM3','barrierK','growth') for m in ('half','double')}
    expected={('baseline',m,d,p) for m in MODES for d in (.02,.01,.005,.0025) for p in PHASES}|{(v,m,.005,p) for v in variants-{'baseline'} for m in MODES[:2] for p in PHASES}
    need(set(index)==expected,'campaign coverage')
    for x in campaign:
        need(all(math.isfinite(float(x[k])) for k in ('rise_K','start_s','end_s','Tmin_K','Tmax_K','max_dTdt_K_s','max_energy_residual_Jkg')),'nonfinite event')
        need(0<float(x['rise_K']) and 0<=float(x['start_s'])<float(x['end_s'])<=100 and float(x['max_dTdt_K_s'])>0,'event bounds')
        need(close(float(x['Tmax_K'])-float(x['Tmin_K']),x['rise_K'],atol=2e-8),'event rise')
        need(0<=float(x['max_energy_residual_Jkg'])<1e-5,'global energy')
    hist=rows(historical);need(len(hist)==26,'historical sensitivity coverage')
    errors=[]
    for x in hist:
        y=index[x['variant'],'v1',.005,x['event_phase']]
        need(x['found']=='yes','historical event missing')
        for k in ('rise_K','start_s','end_s','Tmin_K','Tmax_K'):
            need(close(x[k],y[k],atol=1e-5),'historical baseline mismatch: '+k)
        errors.append(abs(float(x['rise_K'])-float(y['rise_K'])))
    order=rows(out/'order.csv');need(len(order)==8,'order coverage')
    orders={}
    for m in ('norm','norm_midpoint'):
        a=[x for x in order if x['mode']==m]
        need([float(x['dt_s']) for x in a]==[.05,.025,.0125,.00625],'order clock')
        e=[float(x['error_K']) for x in a];need(all(math.isfinite(x) and x>0 for x in e),'order errors')
        orders[m]=[math.log(e[i]/e[i+1],2) for i in range(3)]
    need(all(.9<x<1.2 for x in orders['norm']),'explicit order gate')
    need(all(1.8<x<2.2 for x in orders['norm_midpoint']),'smooth midpoint order gate')
    traces={}
    for i,m in enumerate(MODES):
        p=out/f'trace_{i}.csv';a=rows(p)
        need(len(a)==20001,'trace coverage')
        prev=None;prior_rate=None;maxr=0.
        for j,x in enumerate(a):
            need(x['mode']==m and close(x['dt_s'],.005) and close(x['t_s'],j*.005,atol=1e-10,rtol=0),'trace clock')
            T,g,e=map(float,(x['T_K'],x['fGamma'],x['fEutectic']))
            need(math.isfinite(T) and T>0 and 0<=g<=.2+1e-12 and 0<=e<=.8+1e-12,'trace bounds')
            need(abs(800*(T-1510)+4000*j*.005-200000*g-220000*e)<2e-5,'trace global energy')
            if j==0:
                need(not x['dTdt_backward_K_s'] and not x['d2Tdt2_backward_K_s'],'unsupported initial derivative')
            else:
                T0,g0,e0=prev
                rate=float(x['dTdt_backward_K_s'])
                qg,qe=map(float,(x['latentGamma_Jkg'],x['latentEutectic_Jkg']))
                need(g>=g0-1e-12 and e>=e0-1e-12 and qg>=0 and qe>=0,'reaction monotonicity')
                need(close(rate,(T-T0)/.005,atol=3e-6),'first derivative')
                need(close(qg,200000*(g-g0),atol=1e-6) and close(qe,220000*(e-e0),atol=1e-6),'phase energy')
                need(abs(800*(T-T0)+20-qg-qe)<2e-5,'step energy')
                if j==1:need(not x['d2Tdt2_backward_K_s'],'unsupported second derivative')
                else:need(close(x['d2Tdt2_backward_K_s'],(rate-prior_rate)/.005,atol=1e-7),'second derivative')
                prior_rate=rate;maxr=max(maxr,rate)
            prev=(T,g,e)
        traces[m]={'samples':len(a),'peak_rate_K_s':maxr,'final_T_K':T,'sha256':digest(p)}
    ranges={}
    for ph in PHASES:
        deltas=[float(index[v,'norm',.005,ph]['rise_K'])-float(index[v,'v1',.005,ph]['rise_K']) for v in variants]
        ranges[ph]=[min(deltas),max(deltas)]
    return {'scope':'synthetic independent 0D references; no native CFD, calibration, TAS or model approval','campaign_runs':40,'events':80,'historical_max_rise_error_K':max(errors),'max_global_energy_residual_Jkg':max(float(x['max_energy_residual_Jkg']) for x in campaign),'order':orders,'normalization_rise_delta_K':ranges,'traces':traces,'campaign_sha256':digest(out/'campaign.csv'),'order_sha256':digest(out/'order.csv')}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('historical',type=Path);a=p.parse_args()
    print(json.dumps(audit(a.directory,a.historical),indent=2))
