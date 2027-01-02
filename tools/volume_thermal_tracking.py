"""Fixed-topology volume-aware thermal support at saved physical times.
Cell-centre locations are not interpolated maxima. No hardware selection."""
import json,math,argparse
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def analyze(data,threshold=.001,tol=1e-8):
    need(0<=threshold<1 and tol>=0,'threshold')
    mesh=data['cells'];ids=[c['id'] for c in mesh];need(ids and len(set(ids))==len(ids),'cell ids')
    for c in mesh:need(c['V_m3']>0 and math.isfinite(c['V_m3']) and len(c['xyz_m'])==3 and all(map(math.isfinite,c['xyz_m'])),'geometry')
    rows=[];last={i:None for i in ids};below={i:None for i in ids};prev=None
    for s in data['states']:
        t=s['time_s'];need(math.isfinite(t) and (prev is None or t>prev),'clock');prev=t
        T=s['T_K'];a=s['alphaL'];need(set(T)==set(a)==set(ids),'missing support')
        need(all(math.isfinite(T[i]) and T[i]>0 and math.isfinite(a[i]) and 0<=a[i]<=1 for i in ids),'fields')
        top=max(T.values());hot=[c for c in mesh if top-T[c['id']]<=tol]
        liquid=[c for c in mesh if a[c['id']]>threshold]
        for i in ids:
            if a[i]>threshold:last[i]=t;below[i]=None
            elif last[i] is not None and below[i] is None:below[i]=t
        def centroid(cs,weight):
            w=[weight(c) for c in cs];den=math.fsum(w)
            return [math.fsum(v*c['xyz_m'][k] for c,v in zip(cs,w))/den for k in range(3)] if den else None
        rows.append(dict(time_s=t,Tmax_K=top,hot_cells=[c['id'] for c in hot],hot_centroid_m=centroid(hot,lambda c:c['V_m3']),
            liquid_support_m3=math.fsum(c['V_m3'] for c in liquid),liquid_weighted_volume_m3=math.fsum(c['V_m3']*a[c['id']] for c in mesh),
            liquid_centroid_m=centroid(liquid,lambda c:c['V_m3']*a[c['id']])))
    need(rows,'no states')
    end=rows[-1]['time_s'];latest=max((x for x in last.values() if x is not None),default=None)
    return dict(scope='fixed topology cell-centre maxima and threshold support; alphaL must be volume fraction',states=rows,
        last_liquid_cells=[i for i in ids if latest is not None and last[i]==latest],last_above_s=latest,
        status='RIGHT_CENSORED' if latest==end else 'OBSERVED_LAST_SUPPORT' if latest is not None else 'NO_LIQUID_ABOVE_THRESHOLD',
        cell_crossing={i:dict(last_above_s=last[i],first_below_s=below[i]) for i in ids},
        physical_validation=False,installed_position_selected=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    with a.out.open('x') as f:json.dump(analyze(json.loads(a.input.read_text())),f,indent=2)
