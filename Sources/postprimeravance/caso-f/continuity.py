#!/usr/bin/env python3
"""Read-only native mass ledger from per-solver-step cell masses and signed
integrated face flux. No interpolation or claim based on saved snapshot phi.
Input CSV: time_s,cell,rho_kg_m3,V_m3; flux CSV: start_s,end_s,face,owner,
neighbour (empty on boundary),mass_owner_to_neighbour_kg. All cells/faces
must exist in every state/interval; declare static fixed topology.
"""
import argparse,csv,json,math,hashlib
from pathlib import Path
from reference import require

def f(r,k):
    v=float(r[k]);require(math.isfinite(v),'nonfinite '+k);return v
def load(p,fields):
    with p.open(newline='') as stream:
        rd=csv.DictReader(stream);require(rd.fieldnames==fields,'unexpected CSV semantics')
        rows=list(rd);require(rows and all(None not in r and None not in r.values() for r in rows),'invalid rows')
        return rows

def audit(states,flux):
    times={};edges={};intervals={};topology=None
    for r in states:
        t=f(r,'time_s');c=r['cell'];rho=f(r,'rho_kg_m3');v=f(r,'V_m3')
        require(c and rho>0 and v>0,'bad cell inventory')
        cells=times.setdefault(t,{});require(c not in cells,'duplicate cell');cells[c]=(rho*v,v)
    clock=sorted(times);require(len(clock)>=2,'missing states')
    ids=set(times[clock[0]])
    require(all(set(c)==ids for c in times.values()),'cell coverage changed')
    require(all(times[t][c][1]==times[clock[0]][c][1] for t in clock for c in ids),'fixed volume required')
    for r in flux:
        a,b=f(r,'start_s'),f(r,'end_s');face,o,n=r['face'],r['owner'],r['neighbour']
        require(face and o in ids and (not n or (n in ids and n!=o)),'invalid face incidence')
        require(face not in edges or edges[face]==(o,n),'face incidence changed');edges[face]=(o,n)
        rows=intervals.setdefault((a,b),{});require(face not in rows,'duplicate face');rows[face]=f(r,'mass_owner_to_neighbour_kg')
    require(set(intervals)==set(zip(clock,clock[1:])),'flux intervals do not cover exact clock')
    require(all(set(x)==set(edges) for x in intervals.values()),'face coverage changed')
    require(set(c for e in edges.values() for c in e if c)==ids,'cell absent from incidence')
    rows=[];peak=0.;peak_global=0.
    for (a,b),q in sorted(intervals.items()):
        net={c:[] for c in ids};boundary=[]
        for face,value in q.items():
            o,n=edges[face];net[o].append(-value)
            if n:net[n].append(value)
            else:boundary.append(value)
        for c in sorted(ids):
            dm=times[b][c][0]-times[a][c][0];inward=math.fsum(net[c]);res=dm-inward
            rows.append(dict(start_s=a,end_s=b,cell=c,delta_mass_kg=dm,net_inward_kg=inward,residual_kg=res))
            peak=max(peak,abs(res))
        glob=math.fsum(times[b][c][0]-times[a][c][0] for c in ids)+math.fsum(boundary)
        peak_global=max(peak_global,abs(glob))
    return rows,dict(scope='fixed topology; supplied integrated per-step mass flux ledger',
                     cells=len(ids),faces=len(edges),intervals=len(intervals),
                     max_cell_residual_kg=peak,max_global_residual_kg=peak_global,
                     native_flux_provenance_requires_external_verification=True,physical_validation=False)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--states',type=Path,required=True);p.add_argument('--flux',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    require(not a.out.exists(),'fresh output required')
    rows,s=audit(load(a.states,['time_s','cell','rho_kg_m3','V_m3']),load(a.flux,['start_s','end_s','face','owner','neighbour','mass_owner_to_neighbour_kg']))
    s['input_sha256']={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in [('states',a.states),('flux',a.flux)]}
    a.out.mkdir()
    with (a.out/'mass_ledger.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
