"""Controlled prescribed cooling, identical clock and volume; no CFD."""
import argparse,csv,json
from pathlib import Path
from reference import load,Table,state,interval,mass_residual,require
def run(root,out):
    m,t=load(root);out.mkdir(parents=True,exist_ok=False)
    rows=[];budgets=[];summaries=[]
    for name,table in [('B14_rhoT',t),('rhoConst_matched',Table([(293.15,6820),(1773.15,6820)]))]:
        previous=None;total=0.;m0=None
        for i in range(201):
            T=1573.15-i
            s=state(table,T,1e-6,m['Cp_JkgK'])
            rows.append(dict(variant=name,time_s=i*.5,**s,dTdt_K_s=None if i==0 else -2.,d2Tdt2_K_s2=None if i<2 else 0.))
            if previous is None:m0=s['mass_kg']
            else:
                r=interval(table,previous['T_K'],T,1e-6,m['Cp_JkgK'],.5)
                total+=r['fixed_volume_required_inflow_kg']
                budgets.append(dict(variant=name,time_s=i*.5,**r))
            previous=s
        residual=mass_residual(m0,s['mass_kg'],[total])
        require(abs(residual)<1e-12,'mass telescoping defect')
        summaries.append(dict(variant=name,initial_mass_kg=m0,final_fixed_volume_mass_kg=s['mass_kg'],
            required_net_inflow_kg=total,net_mass_ledger_residual_kg=residual,
            fixed_mass_volume_change_fraction=m0/s['mass_kg']-1))
    for name,rs in [('prescribed_curves.csv',rows),('mass_compatibility.csv',budgets)]:
        with (out/name).open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    summary=dict(scope='prescribed cooling reference; no momentum, no phase evolution, no physical validation',material_source=m['source_commit'],variants=summaries)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(Path(__file__).resolve().parents[3],a.out)
