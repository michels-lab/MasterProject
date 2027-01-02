#!/usr/bin/env python3
"""Pinned compact preview audit: 0.1s stored central probe and net top phi.
A/B 3D share absolute coordinates. 2D/3D compare homologated center at
20 mm above their respective nominal bottom; not equal domains or convergence.
"""
import argparse,csv,hashlib,json,math,re
from pathlib import Path
from thermal_curve_sensor import compare,sensor,deriv,need
def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def read(path,key,sha):
    data=path.read_bytes();need(blob(data)==sha,'pinned Git blob mismatch: '+str(path))
    lines=data.decode().splitlines();coords=None;times=[];values=[];header=False
    for l in lines:
        if l.startswith('#'):
            m=re.fullmatch(r'# Probe 0\s*\(([^()]+)\)\s*',l)
            if m:coords=tuple(map(float,m[1].split()));need(len(coords)==3,'probe coordinates')
            if re.match(r'#\s*Time\b',l):
                need(not header,'duplicate time header')
                tokens=l[1:].split();need(tokens==(['Time','sum(phi)'] if key=='phi' else ['Time','0']),'wrong column semantics');header=True
            continue
        if not l.strip():continue
        need(header,'missing column header')
        row=list(map(float,l.split()));need(len(row)==2 and all(math.isfinite(v) for v in row),'invalid preview row')
        times.append(row[0]);values.append(row[1])
    need(len(times)==2001 and all(math.isclose(t,i/10,abs_tol=1e-10,rel_tol=0) for i,t in enumerate(times)),'unexpected 0.1s preview axis')
    if key!='phi':need(coords is not None,'missing physical probe coordinates')
    return dict(t=times,T=values,xyz=coords)
def run(manifest,source,out):
    groups={};rows=[];summary={}
    for name,case in manifest['cases'].items():
        data={k:read(source/name/k,k,v['blob_sha']) for k,v in case['files'].items()}
        T,rho,a,phi=[data[k] for k in ('T','rho','alphaL','phi')]
        expect=(.02,.02,.005) if case['geometry']=='2D' else (.0259,-.02,.0259)
        need(T['xyz']==rho['xyz']==a['xyz']==expect,'not nominal central station')
        need(min(T['T'])>0 and min(rho['T'])>0 and min(a['T'])>=-1e-10 and max(a['T'])<=1+1e-10,'nonphysical preview value')
        need(all(data[k]['t']==T['t'] for k in data),'preview clocks differ')
        groups[name]=T
        r,d=deriv(T['t'],T['T'])
        S=sensor(T['t'],T['T'],.5);sr,sd=deriv(T['t'],S)
        for i,t in enumerate(T['t']):
            rows.append(dict(run=name,time_s=t,x_m=expect[0],y_m=expect[1],z_m=expect[2],height_mm=20,T_K=T['T'][i],
                rho_probe_kg_m3=rho['T'][i],alphaL_probe=a['T'][i],net_top_phi_native=phi['T'][i],
                dTdt_K_s=r[i],d2Tdt2_K_s2=d[i],sensor_tau_s=.5,sensor_T_K=S[i],sensor_dTdt_K_s=sr[i],sensor_d2Tdt2_K_s2=sd[i]))
        integral=math.fsum((b-a)*(u+v)/2 for a,b,u,v in zip(phi['t'],phi['t'][1:],phi['T'],phi['T'][1:]))
        summary[name]=dict(source_sha=case['sha'],xyz_m=expect,preview_states=len(T['t']),final_T_K=T['T'][-1],
            min_rho_probe_kg_m3=min(rho['T']),max_rho_probe_kg_m3=max(rho['T']),max_abs_net_top_phi_native=max(map(abs,phi['T'])),
            integrated_saved_net_top_phi_native_times_s=integral,max_sensor_difference_K=max(abs(x-y) for x,y in zip(S,T['T'])))
    pairs=[]
    for a,b in [('A-fixed','B-fixed'),('B-fixed','B-adaptive-capped'),('B-fixed','B-adaptive-uncapped'),
                ('C14-2D-fixed','B14-2D-fixed'),('C14-2D-fixed','A-fixed'),('C14-2D-fixed','B-fixed'),
                ('B14-2D-fixed','B14-2D-adaptive-capped'),('B14-2D-fixed','B14-2D-adaptive-uncapped')]:
        pairs.append(dict(left=a,right=b,**compare(groups[a],groups[b])))
    out.mkdir()
    with (out/'native_preview_curves.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    s=dict(scope='0.1s compact preview; central nominal height 20 mm in each geometry; no mass or energy closure from net top phi',
        runs=summary,pairs=pairs,rows=len(rows),physical_validation=False,installed_position_selected=False)
    (out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    need(not a.out.exists(),'fresh output');run(json.loads(a.manifest.read_text()),a.source,a.out)
