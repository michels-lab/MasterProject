#!/usr/bin/env python3
"""Energy balance on exact supplied intervals, not reconstructed saved-time q.
All J terms are signed. The input states are sensible inventories; latent
source enters once. Metal kinetic and pressure energy terms are explicit.
The caller must establish actual solver chronology and field provenance.
"""
import argparse,csv,hashlib,json,math
from pathlib import Path
FIELDS=['start_s','end_s','metal_delta_sensible_J','mold_delta_sensible_J','metal_delta_kinetic_J',
        'metal_pressure_term_in_J','metal_latent_in_J','metal_other_in_J','mold_other_in_J',
        'metal_external_out_J','mold_external_out_J','metal_interface_out_J','mold_interface_out_J']
def need(ok,msg):
    if not ok:raise ValueError(msg)
def audit(rows):
    need(rows,'no complete intervals')
    result=[];prev=None
    for row in rows:
        need(set(row)==set(FIELDS),'incomplete/unknown term set')
        r={k:float(row[k]) for k in FIELDS}
        need(all(math.isfinite(v) for v in r.values()),'invalid numeric energy term')
        a,b=r['start_s'],r['end_s'];need(a<b and (prev is None or a==prev),'gapped or overlapping clock');prev=b
        m=math.fsum([r['metal_delta_sensible_J'],r['metal_delta_kinetic_J'],r['metal_external_out_J'],r['metal_interface_out_J'],
                     -r['metal_pressure_term_in_J'],-r['metal_latent_in_J'],-r['metal_other_in_J']])
        s=math.fsum([r['mold_delta_sensible_J'],r['mold_external_out_J'],r['mold_interface_out_J'],-r['mold_other_in_J']])
        pair=r['metal_interface_out_J']+r['mold_interface_out_J']
        result.append(dict(**r,metal_residual_J=m,mold_residual_J=s,interface_pair_residual_J=pair,combined_residual_J=m+s))
    metrics={}
    for name in ['metal','mold','interface_pair','combined']:
        key=name+'_residual_J';values=[r[key] for r in result]
        metrics[name]=dict(signed_sum_J=math.fsum(values),absolute_sum_J=math.fsum(map(abs,values)),max_interval_abs_J=max(map(abs,values)))
    return result,dict(scope='supplied step-integrated energy terms; chronology and assembly provenance not independently certified',
        intervals=len(result),window_s=[result[0]['start_s'],result[-1]['end_s']],metrics=metrics,discrete_energy_conservation_verified=False,physical_validation=False)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    need(not a.out.exists(),'fresh output required')
    data=a.input.read_bytes()
    with a.input.open(newline='') as f:
        rd=csv.DictReader(f);need(rd.fieldnames==FIELDS,'unexpected column semantics');rows,s=audit(list(rd))
    s['input_sha256']=hashlib.sha256(data).hexdigest();a.out.mkdir()
    with (a.out/'interval_energy.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
