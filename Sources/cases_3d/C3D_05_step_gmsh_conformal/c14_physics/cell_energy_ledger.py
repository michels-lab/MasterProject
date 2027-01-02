"""Cellwise energy ledger for a closed/static mesh, using integrated terms
at solver steps, never reconstructing flux from sparse snapshots.
Positive face energy is owner -> neighbour/outside; source positive inward."""
import math,json,argparse
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def audit(s):
    need(s['scope']=='step_integrated_cell_energy_v1','wrong semantics')
    ids=set(s['cells']);need(ids and len(ids)==len(s['cells']),'cell labels')
    topology=s['faces'];seen=set()
    for f in topology:
        need(f['id'] not in seen and f['owner'] in ids and (f['neighbour'] is None or f['neighbour'] in ids and f['neighbour']!=f['owner']),'face topology');seen.add(f['id'])
    metrics=[];prev=None
    for r in s['steps']:
        a,b=r['start_s'],r['end_s'];need(math.isfinite(a) and math.isfinite(b) and b>a and (prev is None or a==prev),'clock');prev=b
        need(set(r['delta_J'])==set(r['sources_J'])==ids and set(r['face_J'])==seen,'incomplete support')
        net={i:[] for i in ids};boundary=[]
        for f in topology:
            q=r['face_J'][f['id']];need(math.isfinite(q),'face flux');net[f['owner']].append(-q)
            if f['neighbour'] is None:boundary.append(q)
            else:net[f['neighbour']].append(q)
        rows={}
        for i in ids:
            d=r['delta_J'][i];q=r['sources_J'][i];need(math.isfinite(d) and math.isfinite(q),'inventory')
            rows[i]=math.fsum([d,-q,-math.fsum(net[i])])
        glob=math.fsum([*r['delta_J'].values(),*(-x for x in r['sources_J'].values()),*boundary])
        metrics.append(dict(start_s=a,end_s=b,cell_residual_J=rows,global_residual_J=glob,max_abs_cell_J=max(map(abs,rows.values()))))
    need(metrics,'no steps')
    return dict(scope='supplied integrated flux and source ledger; native assembly provenance required',steps=metrics,
                max_abs_cell_J=max(r['max_abs_cell_J'] for r in metrics),max_abs_global_J=max(abs(r['global_residual_J']) for r in metrics),physical_validation=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    with a.out.open('x') as f:json.dump(audit(json.loads(a.input.read_text())),f,indent=2)
