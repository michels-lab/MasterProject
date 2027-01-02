#!/usr/bin/env python3
"""Compare existing synthetic spatial FV results at identical physical locations.
No reruns, no time interpolation, no extrapolation outside cell-centre support.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re

LENGTH=.01
LOCATIONS=(.0025,.0075)
EXPECTED=(1001,.1)

def weights(n,x):
    if type(n)!=int or n<1 or not math.isfinite(x):raise ValueError('invalid grid or location')
    c=[(i+.5)*LENGTH/n for i in range(n)]
    for i,y in enumerate(c):
        if abs(x-y)<1e-14:return (i,i,0.)
    if not c[0]<=x<=c[-1]:return None
    for i,(a,b) in enumerate(zip(c,c[1:])):
        if a<x<b:return i,i+1,(x-a)/(b-a)
    raise AssertionError('no support')

def events(t,T):
    best=None;start=None
    for i in range(1,len(T)):
        if T[i]>T[i-1]+1e-10:
            if start is None:start=i-1
            if best is None or T[i]-T[start]>best['rise_K']:
                best={'rise_K':T[i]-T[start],'start_s':t[start],'end_s':t[i],
                      'start_T_K':T[start],'end_T_K':T[i]}
        else:start=None
    return best if best is not None else {'rise_K':0.,'start_s':None,'end_s':None,'start_T_K':None,'end_T_K':None}

def inspect(path):
    m=re.fullmatch(r'n(\d+)_dt([\d.]+)_latent([01])\.csv',path.name)
    if not m:raise ValueError('unrecognized reference file')
    n=int(m[1]);dt=float(m[2]);latent=bool(int(m[3]))
    if n<1 or not math.isfinite(dt) or dt<=0:raise ValueError('invalid grid or dt')
    with path.open(newline='') as f:
        reader=csv.DictReader(f);names=[f'metal_x{i}_T_K' for i in range(n)]
        if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames) or not {'time_s',*names}<=set(reader.fieldnames):raise ValueError('invalid headers')
        rows=list(reader)
    if len(rows)!=EXPECTED[0]:raise ValueError('incomplete samples')
    t=[];data=[]
    for j,row in enumerate(rows):
        v=float(row['time_s']);a=[float(row[k]) for k in names]
        if not math.isfinite(v) or abs(v-j*EXPECTED[1])>1e-9 or any(not math.isfinite(x) or x<=0 for x in a):raise ValueError('bad native reference clock or temperature')
        t.append(v);data.append(a)
    out=[]
    for x in LOCATIONS:
        w=weights(n,x)
        if w is None:out.append({'x_m':x,'supported':False});continue
        a,b,q=w;T=[(1-q)*row[a]+q*row[b] for row in data]
        out.append({'x_m':x,'supported':True,'indices':[a,b],'weight_right':q,
                    'event':events(t,T),'final_T_K':T[-1]})
    return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'n_per_region':n,
            'dt_s':dt,'latent':latent,'samples':len(rows),'probes':out}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    expected={(1,.02,False),(1,.02,True),(2,.02,True),(4,.02,True),(4,.01,True),(8,.02,True),(4,.02,False)}
    res=[inspect(x) for x in sorted(a.directory.glob('n*_dt*_latent*.csv'))]
    if len(res)!=7 or {(r['n_per_region'],r['dt_s'],r['latent']) for r in res}!=expected:raise ValueError('unexpected campaign inventory')
    summary={'scope':'read-only analysis of existing synthetic 1D finite-volume reference; not native CFD',
             'sample_s':.1,'support':'piecewise linear between cell centres only; no time resampling',
             'events':'largest contiguous positive increment, threshold 1e-10 K; not automatically TAS',
             'results':res}
    with a.out.open('x') as f:json.dump(summary,f,indent=2);f.write('\n')
    for r in res:
        print(r['file'],[(p['x_m'],p.get('event',{}).get('rise_K'),p.get('event',{}).get('start_s'),p.get('event',{}).get('end_s')) for p in r['probes']])
if __name__=='__main__':main()
