#!/usr/bin/env python3
"""Local thermal-operator sensitivity, not an OpenFOAM assembly extractor.
Inputs are an exported frozen linearized operator with actual SI units:
C [J/K], implicit conductance G [W/K], explicit face correction derivative
E [W/K]. For an isolated patch solve (C/dt+L_G)Tnew=(C/dt-L_E)Told.
No inferred E from angle alone; no universal stability limit or change of mesh.
"""
import argparse,csv,json,math,hashlib
from pathlib import Path
def need(b,m):
    if not b:raise ValueError(m)
def solve(A,b):
    n=len(b);a=[list(r)+[v] for r,v in zip(A,b)]
    for j in range(n):
        k=max(range(j,n),key=lambda i:abs(a[i][j]));a[j],a[k]=a[k],a[j]
        d=a[j][j];need(abs(d)>1e-30,'singular operator')
        a[j]=[v/d for v in a[j]]
        for i in range(n):
            if i==j:continue
            q=a[i][j];a[i]=[v-q*w for v,w in zip(a[i],a[j])]
    return [r[-1] for r in a]

def matrix(cells,faces,dt,explicit_scale=1.):
    need(0<len(cells)<=128 and math.isfinite(dt) and dt>0,'isolated patch max 128 cells and positive dt')
    need(math.isfinite(explicit_scale) and explicit_scale>=0,'invalid correction scale')
    ids=list(cells);ix={k:i for i,k in enumerate(ids)};n=len(ids)
    need(all(math.isfinite(v) and v>0 for v in cells.values()),'positive thermal capacity required')
    A=[[0.]*n for _ in ids];B=[[0.]*n for _ in ids];g=[0.]*n;e=[0.]*n
    for i,k in enumerate(ids):A[i][i]=B[i][i]=cells[k]/dt
    seen=set()
    for face,o,p,G,E in faces:
        need(face not in seen and o in ix and p in ix and o!=p,'invalid face topology');seen.add(face)
        need(math.isfinite(G) and G>=0 and math.isfinite(E),'invalid conductance')
        i,j=ix[o],ix[p];E*=explicit_scale
        for a,b in [(i,j),(j,i)]:
            A[a][a]+=G;A[a][b]-=G;B[a][a]-=E;B[a][b]+=E;g[a]+=G;e[a]+=abs(E)
    cols=[solve(A,[r[j] for r in B]) for j in range(n)]
    M=[list(r) for r in zip(*cols)]
    return ids,M,g,e

def diagnose(cells,faces,dt,scale=1.):
    ids,M,g,e=matrix(cells,faces,dt,scale)
    rows=[]
    for i,c in enumerate(ids):
        r=M[i]
        rows.append(dict(cell=c,dt_s=dt,implicit_Fo_sum=dt*g[i]/cells[c],explicit_Fo_sum=dt*e[i]/cells[c],
                         row_sum=math.fsum(r),min_coefficient=min(r),row_abs_sum=math.fsum(map(abs,r))))
    # Constant-temperature mode is conserved; a negative coefficient permits
    # new extrema, not necessarily an unstable eigenmode. Infinity norm >1
    # is not a proof of spectral instability.
    need(max(abs(r['row_sum']-1) for r in rows)<1e-9,'constant mode preservation')
    return rows,dict(dt_s=dt,explicit_scale=scale,patch_cells=len(ids),negative_rows=sum(r['min_coefficient']<-1e-12 for r in rows),
                     infinity_norm=max(r['row_abs_sum'] for r in rows),max_implicit_Fo=max(r['implicit_Fo_sum'] for r in rows),
                     max_explicit_Fo=max(r['explicit_Fo_sum'] for r in rows))
def read(p):
    v=json.loads(p.read_text())
    need(v['scope']=='isolated_closed_linearized_thermal_patch','explicit isolated scope required')
    need(len(v['cells'])==len({r['cell'] for r in v['cells']}),'duplicate cell')
    cells={r['cell']:float(r['capacity_J_K']) for r in v['cells']}
    faces=[(r['face'],r['owner'],r['neighbour'],float(r['implicit_W_K']),float(r['explicit_correction_W_K'])) for r in v['faces']]
    return cells,faces

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--operator',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--dt',type=float,nargs='+',required=True);a=p.parse_args()
    need(not a.out.exists(),'fresh output required')
    cells,faces=read(a.operator);rows=[];summary=[]
    for dt in a.dt:
        for scale in (0.,1.):
            r,s=diagnose(cells,faces,dt,scale);rows.extend(dict(explicit_scale=scale,**x) for x in r);summary.append(s)
    a.out.mkdir()
    with (a.out/'cell_operator_diagnostic.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    s=dict(scope='frozen isolated thermal patch only',operator_sha256=hashlib.sha256(a.operator.read_bytes()).hexdigest(),
           cases=summary,root_cause_of_A1_verified=False,physical_validation=False)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
