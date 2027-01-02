#!/usr/bin/env python3
"""Matched-coordinate comparison and one-factor synthetic kinetic sensitivity.
No CFD, no experiment fitting; interpolation only within cell-center support.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from bisect import bisect_left
from d1_spatial_events import read,require,csvout

X=(.0025,.005,.0075)
CP=800.
M=.001
def bracket(coords,x):
    require(len(coords)>=2 and all(a<b for a,b in zip(coords,coords[1:])),'invalid sorted spatial support')
    require(coords[0]<=x<=coords[-1],'no extrapolation')
    j=bisect_left(coords,x)
    if j<len(coords) and coords[j]==x:return j,j,0.
    i=j-1;return i,j,(x-coords[i])/(coords[j]-coords[i])

def extract(group,x):
    n=group['n'];frames=group['frames'];times=sorted(frames)
    require(len(times)==201 and all(math.isclose(t,i*.5,abs_tol=1e-10,rel_tol=0) for i,t in enumerate(times)),'invalid sample clock')
    coords=[frames[times[0]][i][0][0] for i in range(n)]
    i,j,w=bracket(coords,x);rows=[]
    for k,t in enumerate(times):
        f=frames[t];require(len(f)==n and [f[a][0][0] for a in range(n)]==coords,'spatial support changed')
        a,b=f[i][1],f[j][1]
        blend=lambda key:(1-w)*a[key]+w*b[key]
        temp=blend('T_K');g=blend('fGamma');e=blend('fEutectic')
        r=dict(time_s=t,x_m=x,T_K=temp,fGamma=g,fEutectic=e,alphaL=max(0.,1-g-e))
        for field in ('Qgamma_J','Qeutectic_J','Qadvection_J','Qconduction_J','Qcontact_J'):
            r[field.replace('_J','_Jkg')]=blend(field)*n/M
        r['dTdt_K_s']=None if not k else (temp-rows[-1]['T_K'])/(t-times[k-1])
        r['d2Tdt2_K_s2']=None if k<2 else (r['dTdt_K_s']-rows[-1]['dTdt_K_s'])/(t-times[k-1])
        if k:
            energy=sum(r[z] for z in ('Qgamma_Jkg','Qeutectic_Jkg','Qadvection_Jkg','Qconduction_Jkg','Qcontact_Jkg'))
            require(abs(CP*(temp-rows[-1]['T_K'])-energy)<1e-5,'interpolated interval budget')
        rows.append(r)
    return rows

def events(rows):
    result=[];current=None
    for k,r in enumerate(rows[1:],1):
        old=rows[k-1]
        valid=r['dTdt_K_s']>=.1 and max(r['alphaL'],old['alphaL'])>.001
        if valid:
            if current is None:current=dict(start_s=old['time_s'],end_s=r['time_s'],Tmin_K=old['T_K'],Tmax_K=r['T_K'],Qgamma_Jkg=0.,Qeutectic_Jkg=0.)
            current['end_s']=r['time_s'];current['Tmax_K']=r['T_K']
            for key in ('Qgamma_Jkg','Qeutectic_Jkg'):current[key]+=r[key]
        if current is not None and (not valid or k==len(rows)-1):
            current['rise_K']=current['Tmax_K']-current['Tmin_K']
            if current['rise_K']>=.2:result.append(current)
            current=None
    return result

def features(rows):
    es=events(rows)
    peak=max(es,key=lambda a:a['rise_K']) if es else {}
    last=[k for k,r in enumerate(rows) if r['alphaL']>.001]
    phase_status='NO_LIQUID_ABOVE_THRESHOLD' if not last else 'RIGHT_CENSORED' if last[-1]==len(rows)-1 else 'OBSERVED_LAST_CROSSING'
    return dict(events=len(es),max_rise_K=peak.get('rise_K',0.),peak_start_s=peak.get('start_s'),peak_end_s=peak.get('end_s'),
                peak_gamma_Jkg=peak.get('Qgamma_Jkg'),peak_eutectic_Jkg=peak.get('Qeutectic_Jkg'),
                max_rate_K_s=max(r['dTdt_K_s'] for r in rows[1:]),phase_status=phase_status,
                last_liquid_above_s=rows[last[-1]]['time_s'] if last else None,
                first_below_s=rows[last[-1]+1]['time_s'] if phase_status=='OBSERVED_LAST_CROSSING' else None)

def compare(a,b):
    require(len(a)==len(b) and all(x['time_s']==y['time_s'] for x,y in zip(a,b)),'unmatched clocks')
    err=[x['T_K']-y['T_K'] for x,y in zip(a,b)]
    return dict(T_rmse_K=math.sqrt(math.fsum(v*v for v in err)/len(err)),T_max_abs_K=max(map(abs,err)),
                gamma_rmse=math.sqrt(math.fsum((x['fGamma']-y['fGamma'])**2 for x,y in zip(a,b))/len(a)),
                eutectic_rmse=math.sqrt(math.fsum((x['fEutectic']-y['fEutectic'])**2 for x,y in zip(a,b))/len(a)))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('campaign',type=Path);p.add_argument('sensitivity',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    require(not a.out.exists(),'fresh output required');a.out.mkdir()
    campaign=read(a.campaign);sens=read(a.sensitivity)
    require(len(campaign)==7 and len(sens)==13 and 'baseline' in sens,'invalid campaign count')
    require(all(v['n']==16 and v['flags']==(1,1) for v in sens.values()),'sensitivity config mismatch')
    # Original base must match sensitivity baseline exactly; detect changed setup.
    curves=[];metrics=[];deltas=[];sensmetrics=[]
    for x in X:
        base=extract(campaign['16_on_flow'],x);fine=extract(campaign['32_on_flow'],x)
        require(base==extract(sens['baseline'],x),'baseline mismatch')
        for k,g in sorted(campaign.items()):
            rows=extract(g,x)
            curves.extend(dict(variant=k,**r) for r in rows)
            metrics.append(dict(variant=k,x_m=x,**features(rows)))
            if g['flags']==(1,1):
                deltas.append(dict(variant=k,reference='32_on_flow',x_m=x,**compare(rows,fine)))
        fb=features(base)
        for k,g in sorted(sens.items()):
            rows=extract(g,x);f=features(rows)
            sensmetrics.append(dict(variant=k,x_m=x,**f,delta_max_rise_K=f['max_rise_K']-fb['max_rise_K'],**compare(rows,base)))
    csvout(a.out/'matched_curves.csv',curves);csvout(a.out/'matched_features.csv',metrics)
    csvout(a.out/'mesh_comparison.csv',deltas);csvout(a.out/'sensitivity_metrics.csv',sensmetrics)
    summary=dict(scope='synthetic CHT ring; matched physical coordinates, not mesh independence or calibration',
                 positions_m=list(X),matched_variants=len(campaign),sensitivity_variants=len(sens),sensitivity_metrics=len(sensmetrics),
                 max_coarse_rmse_K=max(r['T_rmse_K'] for r in deltas if r['variant']=='8_on_flow'),
                 max_medium_rmse_K=max(r['T_rmse_K'] for r in deltas if r['variant']=='16_on_flow'),
                 largest_sensitivity_rmse_K=max(r['T_rmse_K'] for r in sensmetrics),
                 largest_sensitivity_rise_change_K=max(abs(r['delta_max_rise_K']) for r in sensmetrics),
                 physical_validation=False,installed_position_selected=False)
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
