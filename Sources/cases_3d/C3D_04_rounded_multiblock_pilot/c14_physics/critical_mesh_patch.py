"""Read-only local topology extraction from native ASCII polyMesh.
No thermal coefficient inferred from geometry. Static serial mesh only."""
import argparse,json,re,math,hashlib
from pathlib import Path
def require(ok,msg):
    if not ok:raise ValueError(msg)
def body(path):
    s=re.sub(r'/\*.*?\*/|//[^\n]*','',path.read_text(),flags=re.S)
    require(re.search(r'format\s+ascii\s*;',s),'ASCII required')
    m=re.search(r'\}\s*(\d+)\s*\((.*)\)\s*$',s,re.S)
    require(m is not None,'invalid list '+str(path))
    return int(m[1]),m[2]
def mesh(p):
    n,s=body(p/'points');points=[tuple(map(float,x.split())) for x in re.findall(r'\(([^()]*)\)',s)]
    require(len(points)==n and all(len(x)==3 and all(map(math.isfinite,x)) for x in points),'points')
    n,s=body(p/'faces');faces=[]
    for k,x in re.findall(r'(\d+)\s*\(([^()]*)\)',s):
        f=list(map(int,x.split()));require(len(f)==int(k)>=3 and len(set(f))==len(f) and all(0<=i<len(points) for i in f),'face');faces.append(f)
    require(len(faces)==n,'face count')
    def labels(k):
        n,s=body(p/k);v=list(map(int,s.split()));require(len(v)==n and min(v,default=0)>=0,'labels');return v
    owner,nei=labels('owner'),labels('neighbour')
    require(len(owner)==len(faces) and len(nei)<=len(owner),'incidence')
    nc=max(owner+nei)+1;cf=[[] for _ in range(nc)];adj=[set() for _ in cf]
    for i,o in enumerate(owner):
        cf[o].append(i)
        if i<len(nei):
            j=nei[i];require(j!=o,'self face');cf[j].append(i);adj[o].add(j);adj[j].add(o)
    require(all(cf),'cell labels not contiguous')
    return points,faces,owner,nei,cf,adj
def extract(p,seed,rings):
    pts,faces,owner,nei,cf,adj=mesh(p)
    require(0<=seed<len(cf) and 0<=rings<=4,'seed/rings')
    selected={seed}
    for _ in range(rings):selected|=set().union(*(adj[i] for i in selected))
    rows=[]
    for i in sorted(selected):
        vertices=sorted({j for f in cf[i] for j in faces[f]})
        center=[math.fsum(pts[j][k] for j in vertices)/len(vertices) for k in range(3)]
        rows.append(dict(cell=i,vertex_mean_m=center,vertices=vertices,faces=cf[i],neighbours=sorted(adj[i])))
    fs=sorted({f for i in selected for f in cf[i]})
    return dict(scope='actual mesh topology; vertex mean is not volume centroid',seed=seed,rings=rings,cells=rows,
        faces=[dict(face=f,owner=owner[f],neighbour=nei[f] if f<len(nei) else None,points=faces[f]) for f in fs],
        sha256={k:hashlib.sha256((p/k).read_bytes()).hexdigest() for k in ('points','faces','owner','neighbour')},
        assembled_coefficients_available=False,root_cause_verified=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--mesh',type=Path,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--rings',type=int,default=1);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    with a.out.open('x') as f:json.dump(extract(a.mesh,a.seed,a.rings),f,indent=2)
if __name__=='__main__':main()
