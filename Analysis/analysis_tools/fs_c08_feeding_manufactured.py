"""2D FV manufactured feeding solution for the network kernel.
Uniform contraction, rectangular slab, no flux on x=0 or y faces,
liquid reservoir at x=L. Exact pressure quadratic in x, no y dependence.
A separate 2D path with blocked links tests lateral connectivity.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from fs_c08_feeding_network import solve

def slab(nx,ny):
    L=.04;W=.02;thickness=.005;d=.02;mobility=1e-8
    dx,dy=L/nx,W/ny
    V=dx*dy*thickness
    # Conductance = A_face * (K/mu) / distance.
    cx=dy*thickness*mobility/dx;cy=dx*thickness*mobility/dy
    p_res=100000.;floor=90000.
    edges=[];reservoirs=[]
    for j in range(ny):
        for i in range(nx):
            k=j*nx+i
            if i+1<nx:edges.append((k,k+1,cx))
            else:reservoirs.append((k,2*cx,p_res))
            if j+1<ny:edges.append((k,k+nx,cy))
    r=solve([V*d]*(nx*ny),edges,reservoirs,floor,.1,abs_tol=1e-18)
    exact=lambda x:p_res-d*(L*L-x*x)/(2*mobility)
    rmse=math.sqrt(math.fsum((r["rows"][j*nx+i]["pressure_Pa"]-exact((i+.5)*dx))**2
                              for j in range(ny) for i in range(nx))/(nx*ny))
    exact_flux=lambda x:-d*x*dy*thickness
    error=0.
    for f in r["face_fluxes"]:
        i,j=f["owner"],f["neighbour"]
        expected=exact_flux((i%nx+1)*dx) if j==i+1 else 0.
        error=max(error,abs(f["volume_flux_out_owner_m3_s"]-expected))
    return dict(nx=nx,ny=ny,pressure_rmse_Pa=rmse,max_face_flux_error_m3_s=error,
                reservoir_in_m3_s=r["reservoir_in_m3_s"],exact_reservoir_in_m3_s=d*L*W*thickness,
                unmet_m3_s=r["unmet_m3_s"],balance_m3_s=r["global_balance_m3_s"])

def bypass():
    # 2x2 square. Closing one neck does not isolate bottom-right because
    # a lateral path remains; closing both links isolates the two cells.
    demand=[0.,1.,0.,1.];reservoir=[(0,1.,100.)]
    def run(bottom):
        return solve(demand,[(0,1,0.),(0,2,1.),(2,3,bottom),(1,3,1.)],reservoir,1.,1.)
    return dict(lateral_path=run(1.),all_necks_closed=run(0.))

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    rows=[slab(n,n//2) for n in (4,8,16)]
    for i,r in enumerate(rows):
        r["order"]=None if i==0 else math.log2(rows[i-1]["pressure_rmse_Pa"]/r["pressure_rmse_Pa"])
    with (a.out/"slab_convergence.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    paths=bypass();(a.out/"bypass.json").write_text(json.dumps(paths,indent=2,allow_nan=False)+"\n")
    print(json.dumps(dict(scope="SYNTHETIC_2D_FEEDING_MANUFACTURED_SOLUTION",slab=rows,
        bypass_unmet_m3_s={k:v["unmet_m3_s"] for k,v in paths.items()},physical_validation=False),indent=2))
if __name__=="__main__":main()
