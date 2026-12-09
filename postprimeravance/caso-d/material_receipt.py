#!/usr/bin/env python3
"""D1 candidate input receipt; structural/hash gate, not authentication or approval.
Reads private local inputs only. Does not launch OpenFOAM or generate dictionaries.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re

PARAMS=('equilibriumK','sitesM3','barrierK','growth','exponent','latentJkg','capacity')
COLS=('T_K','rho_kg_m3','Cp_sensible_J_kgK','k_W_mK')

def number(x,positive=True):
    if isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x) or (positive and x<=0):
        raise ValueError('invalid numeric input')
    return float(x)

def file_ref(root,ref):
    if not isinstance(ref,dict) or set(ref)!={'path','sha256'}:raise ValueError('invalid source reference')
    p=Path(ref['path'])
    if p.is_absolute() or '..' in p.parts or not p.parts or not re.fullmatch(r'[0-9a-f]{64}',ref['sha256']):raise ValueError('unsafe or invalid source reference')
    candidate=root/p
    if candidate.resolve()!=candidate or not candidate.is_file():raise ValueError('missing or redirected source')
    if hashlib.sha256(candidate.read_bytes()).hexdigest()!=ref['sha256']:raise ValueError('source hash mismatch')
    return candidate

def table(path,lo,hi):
    with path.open(newline='',encoding='utf-8-sig') as f:
        r=csv.DictReader(f)
        if not r.fieldnames or len(set(r.fieldnames))!=len(r.fieldnames) or not set(COLS)<=set(r.fieldnames):raise ValueError('required thermophysical columns missing')
        rows=[[number(float(row[k])) for k in COLS] for row in r]
    if len(rows)<2 or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])) or rows[0][0]>lo or rows[-1][0]<hi:
        raise ValueError('temperature coverage/order invalid; no extrapolation')
    return len(rows)

def validate(root,m,fixture=False):
    root=root.resolve()
    if m.get('schema')!='D1-input-receipt-v1':raise ValueError('schema mismatch')
    if m.get('dataset_kind')!=('synthetic_fixture' if fixture else 'declared_research_data'):
        raise ValueError('synthetic or unspecified data rejected by research gate')
    if not str(m.get('composition_id','')).strip():raise ValueError('composition identity missing')
    c=m['chemistry_wt_pct']
    for k in ('C','Si','Mn','S'):
        if not 0<=number(c[k],False)<=100:raise ValueError('invalid chemical mass percent')
    if sum(c[k] for k in ('C','Si','Mn','S'))>=100:raise ValueError('invalid chemical inventory')
    if not str(m.get('CE_definition','')).strip():raise ValueError('CE definition missing')
    number(m['CE_wt_pct']);file_ref(root,m['chemistry_source'])
    lo,hi=map(number,m['operating_T_K'])
    if not lo<hi:raise ValueError('invalid operating range')
    th=m['thermophysical']
    if th['cp_basis']!='sensible_only' or th['latent_basis']!='J_per_kg_transformed_mass' or th['phase_basis']!='mass_fraction_of_initial_metal':
        raise ValueError('latent double counting or incompatible phase basis')
    file_ref(root,th['original_export'])
    if not str(th.get('export_tool_version','')).strip() or not str(th.get('conversion_notes','')).strip():raise ValueError('export provenance missing')
    count=table(file_ref(root,th['normalized_table']),lo,hi)
    p=m['reactions']
    phases=[]
    for name in ('gamma','eutectic'):
        phase=p[name];vals={k:number(phase[k]) for k in PARAMS}
        if not lo<vals['equilibriumK']<hi or vals['capacity']>1:raise ValueError('phase equilibrium or inventory invalid')
        if phase['growth_units']!='m s^-1 K^-n' or phase['sites_units']!='m^-3' or phase['barrier_units']!='K':raise ValueError('kinetics units mismatch')
        file_ref(root,phase['thermodynamic_source']);file_ref(root,phase['kinetic_source'])
        if not str(phase.get('kinetic_method','')).strip():raise ValueError('kinetics method missing')
        phases.append(vals)
    if phases[0]['equilibriumK']<=phases[1]['equilibriumK'] or abs(sum(p['capacity'] for p in phases)-1)>1e-12:
        raise ValueError('phase ordering/capacity invalid')
    all_ids=set();all_curve_hashes=set();counts={}
    for role in ('calibration','validation'):
        melts=m['melts'][role]
        if not isinstance(melts,list) or not melts:raise ValueError('independent melt sets required')
        for melt in melts:
            mid=melt['melt_id'];curve=melt['curve_source']
            if not isinstance(mid,str) or not mid.strip() or mid in all_ids or curve['sha256'] in all_curve_hashes:
                raise ValueError('duplicate melt or reused curve between roles')
            if melt['composition_id']!=m['composition_id']:raise ValueError('composition identity mismatch')
            all_ids.add(mid);all_curve_hashes.add(curve['sha256']);file_ref(root,curve);file_ref(root,melt['chemistry_source'])
            if not str(melt.get('thermocouple_position_and_units','')).strip():raise ValueError('thermocouple provenance missing')
        counts[role]=len(melts)
    return {'state':'STRUCTURE_PASS_NOT_AUTHENTICATED','dataset_kind':m['dataset_kind'],'temperature_rows':count,
            'melt_counts':counts,'physical_model_approved':False,'production_ready':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('receipt',type=Path);p.add_argument('--fixture-only',action='store_true');a=p.parse_args()
    result=validate(a.receipt.resolve().parent,json.loads(a.receipt.read_text()),a.fixture_only)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
