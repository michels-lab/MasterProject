#!/usr/bin/env python3
"""Compare pinned saved energy diagnostics without calling them closure.
Ten published campaigns; matched windows and geometry normalization only.
"""
import argparse,csv,hashlib,json,math
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def campaign(root):
    rows=[]
    for p in sorted(root.glob('*.json')):
        data=p.read_bytes();v=json.loads(data)
        need(v['scope']=='SAVED_TIME_METAL_SENSIBLE_LATENT_BOUNDARY_DIAGNOSTIC_NOT_DISCRETE_CLOSURE','wrong diagnostic scope')
        need(v['window_s']==[0,200] and v['discrete_energy_conservation_verified'] is False,'incompatible scope/window')
        f=v['final'];first=v['first_interval'];V=v['metal_native_volume_m3'];Q=f['Q_out_J']
        need(V>0 and Q>0,'invalid normalization')
        need(math.isclose(f['delta_H_J']+Q-f['L_diagnostic_J'],f['residual_J'],abs_tol=1e-7),'energy identity drift')
        drift=f['residual_J']-first['residual_J']
        need(math.isclose(drift,v['residual_drift_after_first_interval_J'],abs_tol=1e-7),'drift identity')
        rows.append(dict(run=p.stem,source_sha=v['source_sha'],report_sha256=hashlib.sha256(data).hexdigest(),
            final_alphaL=f['alphaL_mean'],volume_m3=V,area_per_volume_m_inv=v['native_geometry_metadata']['Q']['Area']/V,
            Q_out_Jm3=Q/V,whole_diagnostic_pct=100*f['residual_J']/Q,after_first_interval_pct=100*drift/(Q-first['Q_out_J']),
            quadrature_range_J=max(x['residual_J'] for x in v['quadrature_sensitivity'])-min(x['residual_J'] for x in v['quadrature_sensitivity'])))
    need(len(rows)==10,'expected ten pinned campaigns')
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    need(not a.out.exists(),'fresh output');rows=campaign(a.root);a.out.mkdir()
    with (a.out/'comparisons.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    b=[r for r in rows if r['run'].startswith('B14-2D')];c=[r for r in rows if r['run'].startswith('C14-2D')]
    s=dict(scope='saved-state energy diagnostic, not discrete closure or causal attribution',
        B14_2D_post_first_interval_pct=[r['after_first_interval_pct'] for r in b],
        C14_2D_post_first_interval_pct=[r['after_first_interval_pct'] for r in c],
        A_B_3D_post_first_interval_pct={r['run']:r['after_first_interval_pct'] for r in rows if r['run'].startswith(('A-fixed','B-fixed','B-adaptive'))},
        physical_validation=False)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
