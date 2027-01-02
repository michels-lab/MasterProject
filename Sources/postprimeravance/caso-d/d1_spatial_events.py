#!/usr/bin/env python3
"""D1 spatial event and virtual probe analysis; fixed topology, SI, no solver launch.
Input is explicit per-cell interval energy, not f differences (which contain transport).
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from thermal_probe_engine import Candidate,Study,export_candidates,write_points,write_pvd,require

Q=('Qgamma_J','Qeutectic_J','Qadvection_J','Qconduction_J','Qcontact_J','Qresidual_J')
FIELDS=('T_K','mold_T_K','fGamma','fEutectic',*Q)

def number(x):
    v=float(x);require(math.isfinite(v),'nonfinite input');return v

def read(path):
    with path.open(newline='') as f:
        rd=csv.DictReader(f)
        required={'variant','cells','dt_s','latent_enabled','flow_enabled','time_s','cell','x_m','y_m','z_m',*FIELDS}
        require(rd.fieldnames and len(set(rd.fieldnames))==len(rd.fieldnames) and required<=set(rd.fieldnames),'bad columns')
        groups={}
        for r in rd:
            key=r['variant'];require(key and key.replace('_','').isalnum(),'bad variant')
            n=int(r['cells']);i=int(r['cell']);t=number(r['time_s']);dt=number(r['dt_s'])
            flags=tuple(int(r[k]) for k in ('latent_enabled','flow_enabled'))
            require(n>0 and 0<=i<n and t>=0 and dt>0 and all(x in (0,1) for x in flags),'bad cell/clock')
            group=groups.setdefault(key,dict(n=n,dt=dt,flags=flags,frames={}))
            require((n,dt,flags)==(group['n'],group['dt'],group['flags']),'metadata changed')
            xyz=tuple(number(r[k]) for k in ('x_m','y_m','z_m'))
            vals={k:number(r[k]) for k in FIELDS}
            require(min(vals['T_K'],vals['mold_T_K'])>0,'nonpositive T')
            g,e=vals['fGamma'],vals['fEutectic']
            require(g>=-1e-12 and e>=-1e-12 and g<=.2+1e-12 and e<=.8+1e-12 and g+e<=1+1e-12,'invalid phase')
            vals['alphaL']=min(1.,max(0.,1-g-e))
            require(min(vals['Qgamma_J'],vals['Qeutectic_J'])>=-1e-12,'negative reaction heat')
            frame=group['frames'].setdefault(t,{})
            require(i not in frame,'duplicate cell/time')
            frame[i]=(xyz,vals)
        require(groups,'empty input')
        return groups

def extrema(values,coords,weights,tol=1e-9):
    best=max(values);ix=[i for i,v in enumerate(values) if best-v<=tol]
    total=math.fsum(weights[i] for i in ix)
    return dict(value=best,ids=ix,count=len(ix),centroid_m=[math.fsum(coords[i][j]*weights[i] for i in ix)/total for j in range(3)])

def csvout(path,rows):
    require(rows,'empty output')
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def analyze(key,g,out):
    n=g['n'];frames=g['frames'];times=sorted(frames)
    require(len(times)>=3 and times[0]==0,'missing initial state')
    require(all(len(f)==n for f in frames.values()),'incomplete cell coverage')
    require(all(math.isclose(b-a,.5,abs_tol=1e-10,rel_tol=0) for a,b in zip(times,times[1:])),'missing interval or unexpected sample clock')
    require(math.isclose(times[-1],100.,abs_tol=1e-10,rel_tol=0),'incomplete campaign')
    coords=[frames[0][i][0] for i in range(n)];require(len(set(coords))==n,'duplicate coordinate')
    weights=[1/n]*n # uniform-volume synthetic fixture, not arbitrary native grids
    candidates=[Candidate('cell_'+str(i),c,'synthetic fixed cell centre') for i,c in enumerate(coords)]
    study=Study(candidates,{'full':[times[0],times[-1]]})
    out.mkdir(parents=True,exist_ok=False)
    metal=out/'postProcessing'/'metal'/'recalescenceSpatial';metal.mkdir(parents=True)
    tracks=[];curve=[];events=[];vtk=[];previous=None;prev_rate=None
    max_res=0.;last_liquid=[None]*n;crossing=[None]*n;maxrise=[0.]*n;running=[None]*n
    for k,t in enumerate(times):
        frame=frames[t];require([frame[i][0] for i in range(n)]==coords,'moving or reordered topology')
        vals=[frame[i][1] for i in range(n)]
        temp=[v['T_K'] for v in vals];alpha=[v['alphaL'] for v in vals]
        study.observe(t,max(temp),max(alpha),list(zip(temp,alpha)))
        for i,a in enumerate(alpha):
            if a>.001:last_liquid[i]=t;crossing[i]=None
            elif last_liquid[i] is not None and crossing[i] is None:crossing[i]=t
        rate=[None]*n if k==0 else [(temp[i]-previous[i])/(t-times[k-1]) for i in range(n)]
        rate2=[None]*n if k<2 else [(rate[i]-prev_rate[i])/(t-times[k-1]) for i in range(n)]
        power=[None]*n if k==0 else [(v['Qgamma_J']+v['Qeutectic_J'])/(t-times[k-1]) for v in vals]
        if k==0:require(all(abs(v[q])<1e-14 for v in vals for q in Q),'nonzero initial interval')
        for label,a in [('T_K',temp),('alphaL',alpha),('dTdt_K_s',rate),('latent_W_per_cell',power)]:
            if a[0] is None:continue
            x=extrema(a,coords,weights);c=x['centroid_m']
            tracks.append(dict(time_s=t,indicator=label,maximum=x['value'],tie_count=x['count'],ids=';'.join(map(str,x['ids'])),x_m=c[0],y_m=c[1],z_m=c[2]))
        for i,v in enumerate(vals):
            b=0. if k==0 else .001/n*800*(temp[i]-previous[i])-sum(v[q] for q in Q[:-1])
            max_res=max(max_res,abs(b))
            require(abs(b-v['Qresidual_J'])<1e-9,'interval energy ledger mismatch')
            if not g['flags'][0]:require(abs(v['Qgamma_J'])+abs(v['Qeutectic_J'])<1e-12,'latent in disabled control')
            # A positive temperature interval alone is not necessarily reaction-driven.
            # Preserve transport/conduction/contact attribution separately.
            positive=k>0 and rate[i]>=.1 and max(alpha[i],frames[times[k-1]][i][1]['alphaL'])>.001
            if positive:
                if running[i] is None:running[i]=dict(cell=i,start_s=times[k-1],end_s=t,rise_K=0.,**{q:0. for q in Q})
                e=running[i];e['end_s']=t;e['rise_K']+=temp[i]-previous[i]
                for q in Q:e[q]+=v[q]
            if (not positive or k==len(times)-1) and running[i] is not None:
                e=running[i];running[i]=None
                if e['rise_K']>=.2 and e['end_s']-e['start_s']>=.1:
                    e['reaction_heat_present']=e['Qgamma_J']+e['Qeutectic_J']>1e-12
                    e['latent_dominant_reaction']='gamma' if e['Qgamma_J']>e['Qeutectic_J'] else 'eutectic' if e['Qeutectic_J']>e['Qgamma_J'] else 'tie_or_none'
                    maxrise[i]=max(maxrise[i],e['rise_K']);events.append(e)
            curve.append(dict(time_s=t,cell=i,x_m=coords[i][0],T_K=temp[i],alphaL=alpha[i],dTdt_K_s=rate[i],d2Tdt2_K_s=rate2[i],**{q:v[q] for q in Q}))
        name=f'frame_{k:04d}.vtp';write_points(out/name,coords,{'T_K':temp,'alphaL':alpha,'dTdt_K_s':rate,'d2Tdt2_K_s':rate2,'latent_W_per_cell':power})
        vtk.append((t,name))
        target=metal/format(t,'.12g');target.mkdir()
        with (target/'cell_centres.xy').open('x') as f:
            f.write('# x_m y_m z_m T_K alphaL fGamma fEutectic dTdt_K_s latent_W_per_cell\n')
            for i,c in enumerate(coords):
                f.write(' '.join(str(x) if x is not None else 'nan' for x in (*c,temp[i],alpha[i],vals[i]['fGamma'],vals[i]['fEutectic'],rate[i],power[i]))+'\n')
        previous=temp;prev_rate=rate
    write_pvd(out/'spatial.pvd',vtk)
    csvout(out/'trajectory.csv',tracks);csvout(out/'fixed_cell_curves.csv',curve)
    if events:csvout(out/'events.csv',events)
    phase_rows=[dict(cell=i,x_m=coords[i][0],last_above_s=last_liquid[i],first_below_after_last_s=crossing[i],
                     status='RIGHT_CENSORED' if alpha[i]>.001 else 'OBSERVED_LAST_CROSSING' if crossing[i] is not None else 'NO_LIQUID_ABOVE_THRESHOLD',
                     largest_positive_event_K=maxrise[i]) for i in range(n)]
    csvout(out/'solidification_brackets.csv',phase_rows)
    probes=study.finish();export_candidates(out,probes)
    summary=dict(variant=key,cells=n,states=len(times),scope='synthetic fixed cell centre ring CHT, prescribed circulation',phase_basis='mass',
                 positive_events=len(events),events_with_reaction_heat=sum(e['reaction_heat_present'] for e in events),
                 max_rise_K=max(maxrise),max_interval_residual_J=max_res,probe_rank_rms=probes['windows']['full']['rank_rms'],
                 right_censored=sum(r['status']=='RIGHT_CENSORED' for r in phase_rows),
                 distinct_Tmax_sets=len({r['ids'] for r in tracks if r['indicator']=='T_K'}),
                 installed_position_selected=False,physical_validation=False,foamlens_import_verified=False)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    require(a.input.is_file() and not a.out.exists(),'require source and fresh output')
    groups=read(a.input);a.out.mkdir()
    results=[analyze(k,g,a.out/k) for k,g in sorted(groups.items())]
    require(len(results)==7,'expected seven variants')
    require(all(r['events_with_reaction_heat']>0 for r in results if groups[r['variant']]['flags'][0]),'active event missing')
    require(all(r['events_with_reaction_heat']==0 for r in results if not groups[r['variant']]['flags'][0]),'control mislabeled')
    doc=dict(source_sha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),variants=results)
    (a.out/'summary.json').write_text(json.dumps(doc,indent=2)+'\n');print(json.dumps(doc,indent=2))
if __name__=='__main__':main()
