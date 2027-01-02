#!/usr/bin/env python3
"""Read-only native D1 spatial recalescence and fixed-probe analysis.
Requires actual static mesh C/V and phase-specific sources written by D5.
Snapshot rates are NOT integrated across output intervals.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from thermal_probe_native import native_run,discover_states,region_path,geometry,scalar,field_name,weighted,D0,DT
from thermal_probe_engine import require,write_points,write_pvd
from quickcup_hotspot import digest

RATE=(0,2,-3,0,0,0,0)

def validate_state(T,g,e,a,qg,qe,q,capacities):
    cg,ce=capacities
    require(all(math.isfinite(x) and x>0 for x in capacities) and abs(cg+ce-1)<=1e-12,'invalid phase capacities')
    require(len(T)>0 and all(len(x)==len(T) for x in (g,e,a,qg,qe,q)),'D1 state width')
    for t,fg,fe,alpha,rg,re,rt in zip(T,g,e,a,qg,qe,q):
        require(all(math.isfinite(x) for x in (t,fg,fe,alpha,rg,re,rt)) and t>0,'D1 invalid temperature/state')
        require(fg>=-1e-12 and fe>=-1e-12 and fg<=cg+1e-12 and fe<=ce+1e-12 and 0-1e-12<=alpha<=1+1e-12,'D1 invalid phase')
        require(abs(alpha-(1-fg-fe))<=1e-10,'D1 mass fraction identity mismatch')
        require(min(rg,re,rt)>=0 and abs(rg+re-rt)<=1e-7*max(1.,abs(rt)),'D1 phase heat identity mismatch')

def maximum(a,coords,vol):
    v=max(a);ids=[i for i,x in enumerate(a) if x==v]
    c=weighted(ids,coords,vol)
    return v,len(ids),c

def derivatives(T,old,prev_rate,t,tprev,tprevprev):
    if old is None:return [None]*len(T),[None]*len(T)
    dt=t-tprev;require(dt>0,'invalid derivative clock')
    rate=[(v-u)/dt for v,u in zip(T,old)]
    second=[None]*len(T) if prev_rate is None else [2*(v-u)/(t-tprevprev) for v,u in zip(rate,prev_rate)]
    return rate,second

def run(case,out,cfg):
    require(cfg['mesh_mode']=='static' and cfg['domain_convention']=='metal_only','D1 requires fixed metal-only mesh')
    require(cfg['phase_basis']=='mass' and cfg['phase_convention']=='liquid_fraction_in_metal','D1 requires liquid mass fraction')
    model=field_name(cfg['model_name']);region=cfg['region'];prefix=model+':'
    require(cfg.get('phase_field')==prefix+'alpha1','D1 requires derived alpha1')
    require(cfg.get('temperature_field')=='T','D1 requires T')
    # Existing general native instrumentation engine is authoritative for spatial
    # support, mapping radius, phase censoring and candidate comparisons.
    report=native_run(case,out,cfg)
    hashes=report['input_sha256']
    states=cfg['states'] if 'states' in cfg else discover_states(case,region,cfg,'static')
    n=states[0]['cells'];coords,vol=geometry(case,cfg['geometry_label'],region,n,hashes)
    stride=cfg.get('vtk_stride',0)
    # Stream states; store only previous T/rate and per-cell aggregate extrema.
    previous=None;prev_rate=None;tprev=None;tprevprev=None
    maxrate=[None]*n;peak_latent=[0.]*n;peak_gamma=[0.]*n;peak_eutectic=[0.]*n
    count_positive=[0]*n;count_with_source=[0]*n
    tracks=[];vtk=[];positive_states=0
    for k,s in enumerate(states):
        t=s['time_s'];p=region_path(case,s['label'],region)
        T=scalar(p/'T',n,DT,case,hashes)
        g,e,a=[scalar(p/(prefix+x),n,D0,case,hashes) for x in ('fGamma','fEutectic','alpha1')]
        qg,qe,q=[scalar(p/(prefix+x),n,RATE,case,hashes) for x in ('gammaLatentRate','eutecticLatentRate','latentRate')]
        validate_state(T,g,e,a,qg,qe,q,cfg['phase_capacities'])
        rate,second=derivatives(T,previous,prev_rate,t,tprev,tprevprev)
        if previous is not None and any(v>0 for v in rate):positive_states+=1
        for label,values in [('T_K',T),('alphaL',a),('dTdt_K_s',rate),('gammaLatentRate_Jkg_s',qg),('eutecticLatentRate_Jkg_s',qe),('latentRate_Jkg_s',q)]:
            if values[0] is None:continue
            v,count,c=maximum(values,coords,vol)
            tracks.append(dict(time_s=t,indicator=label,maximum=v,tie_count=count,centroid_x_m=c[0],centroid_y_m=c[1],centroid_z_m=c[2]))
        for i in range(n):
            peak_latent[i]=max(peak_latent[i],q[i]);peak_gamma[i]=max(peak_gamma[i],qg[i]);peak_eutectic[i]=max(peak_eutectic[i],qe[i])
            if previous is not None:
                maxrate[i]=rate[i] if maxrate[i] is None else max(maxrate[i],rate[i])
                if rate[i]>0:
                    count_positive[i]+=1
                    if q[i]>0:count_with_source[i]+=1
        if stride and (k%stride==0 or k==len(states)-1):
            name=f'd1_source_{k:06d}.vtp'
            write_points(out/name,coords,{'T_K':T,'alphaL':a,'dTdt_K_s':rate,'d2Tdt2_K_s2':second,
                         'gammaLatentRate_Jkg_s':qg,'eutecticLatentRate_Jkg_s':qe,'latentRate_Jkg_s':q})
            vtk.append((t,name))
        tprevprev,tprev=tprev,t;previous=T;prev_rate=None if k==0 else rate
    with (out/'d1_extrema_trajectory.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(tracks[0]));w.writeheader();w.writerows(tracks)
    write_points(out/'d1_peak_source.vtp',coords,{'max_dTdt_K_s':maxrate,'peakLatentRate_Jkg_s':peak_latent,
        'peakGammaLatentRate_Jkg_s':peak_gamma,'peakEutecticLatentRate_Jkg_s':peak_eutectic,
        'positive_saved_intervals':count_positive,'positive_intervals_with_sampled_source':count_with_source})
    if vtk:write_pvd(out/'d1_source_series.pvd',vtk)
    report.update(d1_source_scope='instantaneous saved source fields; no interval energy attribution from sparse outputs',
                  d1_positive_saved_intervals_with_any_cell=positive_states,d1_source_snapshot_count=len(states),
                  d1_cells_with_positive_saved_intervals=sum(v>0 for v in count_positive),
                  d1_cells_with_positive_interval_and_sampled_source=sum(v>0 for v in count_with_source),
                  d1_source_field_names=[prefix+x for x in ('gammaLatentRate','eutecticLatentRate','latentRate')],
                  native_solver_executed_by_analysis=False,physical_validation=False,installed_position_selected=False)
    # Keep original general-engine summary and separate D1 result.
    (out/'d1_summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',type=Path,required=True);p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    case=a.case.resolve();out=a.out.resolve()
    require(case.is_dir() and not out.exists() and not out.is_relative_to(case) and not case.is_relative_to(out),'fresh external output required')
    cfg=json.loads(a.config.read_text());r=run(case,out,cfg)
    (out/'d1_config.json').write_text(json.dumps(dict(config=cfg,sha256=digest(a.config)),indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k.startswith('d1_')},indent=2))
if __name__=='__main__':main()
