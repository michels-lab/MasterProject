#!/usr/bin/env python3
"""Common physical-coordinate thermal curves, including virtual sensor inertia.
No extrapolation, no gap bridging, no hardware selection or solver launch.
Input CSV columns: candidate,x_m,y_m,z_m,time_s,T_K. Each curve must be
ordered and complete within its declared native window and sampling support.
"""
import argparse,csv,json,math,hashlib
from pathlib import Path
from bisect import bisect_right
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(path,max_gap):
    need(math.isfinite(max_gap) and max_gap>0,'positive maximum observed interval required')
    curves={}
    with path.open(newline='') as f:
        rd=csv.DictReader(f);need(rd.fieldnames==['candidate','x_m','y_m','z_m','time_s','T_K'],'unexpected curve columns')
        for r in rd:
            name=r['candidate'];xyz=tuple(float(r[k]) for k in ('x_m','y_m','z_m'));t,T=(float(r[k]) for k in ('time_s','T_K'))
            need(name and all(math.isfinite(x) for x in (*xyz,t,T)) and T>0,'bad curve row')
            c=curves.setdefault(name,dict(xyz=xyz,t=[],T=[]))
            need(c['xyz']==xyz,'moving probe coordinate')
            need(not c['t'] or 0<t-c['t'][-1]<=max_gap*(1+1e-12),'invalid clock or unsupported gap')
            c['t'].append(t);c['T'].append(T)
    need(curves and all(len(c['t'])>=2 for c in curves.values()),'insufficient curve coverage')
    return curves
def match(a,b,tol):
    need(math.isfinite(tol) and tol>0,'invalid coordinate tolerance')
    pairs=[];used=set()
    for k,x in a.items():
        near=[j for j,y in b.items() if math.dist(x['xyz'],y['xyz'])<=tol]
        need(len(near)==1 and near[0] not in used,'missing, ambiguous or nonbijective physical coordinate')
        pairs.append((k,near[0]));used.add(near[0])
    need(len(used)==len(b),'unmatched right-side curves')
    return pairs
def interp(c,t):
    ts=c['t'];ys=c['T'];need(ts[0]<=t<=ts[-1],'no extrapolation')
    i=min(bisect_right(ts,t)-1,len(ts)-2)
    return ys[i]+(ys[i+1]-ys[i])*(t-ts[i])/(ts[i+1]-ts[i])
def compare(a,b):
    need(a['t'][0]==b['t'][0] and a['t'][-1]==b['t'][-1],'different physical windows')
    clock=sorted(set(a['t']+b['t']))
    d=[interp(a,t)-interp(b,t) for t in clock]
    # Exact integral for the declared piecewise-linear reconstruction.
    I=math.fsum((v-u)*(x*x+x*y+y*y)/3 for u,v,x,y in zip(clock,clock[1:],d,d[1:]))
    return dict(window_s=[clock[0],clock[-1]],left_native_states=len(a['t']),right_native_states=len(b['t']),
                T_rmse_K=math.sqrt(I/(clock[-1]-clock[0])),T_max_abs_K=max(map(abs,d)),interpolation='linear within declared observed support only')
def sensor(t,T,tau,initial=None):
    need(len(t)==len(T) and len(t)>=2 and all(math.isfinite(x) for x in (*t,*T)) and min(T)>0,'invalid sensor series')
    need(math.isfinite(tau) and tau>=0 and all(a<b for a,b in zip(t,t[1:])),'invalid sensor time/constant')
    if tau==0:return list(T)
    s=T[0] if initial is None else initial;need(math.isfinite(s) and s>0,'invalid initial sensor')
    out=[s]
    for a,b,x,y in zip(t,t[1:],T,T[1:]):
        dt=b-a;z=dt/tau
        # Exact first-order response to a linear input over each actual interval.
        # Series near z=0 avoids cancellation in ramp weight.
        w=-math.expm1(-z)
        ramp=z/2-z*z/6+z*z*z/24 if z<1e-4 else 1-w/z
        s+=w*(x-s)+(y-x)*ramp
        out.append(s)
    return out
def deriv(t,v):
    r=[None]+[(b-a)/(y-x) for x,y,a,b in zip(t,t[1:],v,v[1:])]
    d=[None,None]+[2*(r[i]-r[i-1])/(t[i]-t[i-2]) for i in range(2,len(t))]
    return r,d
def export(out,curves,taus):
    rows=[]
    for name,c in curves.items():
        t,T=c['t'],c['T'];r,d=deriv(t,T)
        for tau in taus:
            S=sensor(t,T,tau);sr,sd=deriv(t,S)
            for i,time in enumerate(t):
                rows.append(dict(candidate=name,x_m=c['xyz'][0],y_m=c['xyz'][1],z_m=c['xyz'][2],tau_s=tau,time_s=time,
                    T_K=T[i],sensor_T_K=S[i],dTdt_K_s=r[i],d2Tdt2_K_s2=d[i],sensor_dTdt_K_s=sr[i],sensor_d2Tdt2_K_s2=sd[i]))
    with (out/'sensor_curves.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # Standard OpenFOAM-style per-time point profiles; separate tau families,
    # only actual sample times, no artificial spatial coverage.
    for tau in taus:
        by={}
        for r in rows:
            if r['tau_s']==tau:by.setdefault(r['time_s'],[]).append(r)
        for t,rr in sorted(by.items()):
            p=out/'postProcessing'/'metal'/('virtualSensorTau_'+format(tau,'.17g'))/format(t,'.17g')
            p.mkdir(parents=True)
            with (p/'probe_points.xy').open('x') as f:
                f.write('# x_m y_m z_m T_K sensor_T_K\n')
                for r in rr:f.write(' '.join(format(r[k],'.17g') for k in ('x_m','y_m','z_m','T_K','sensor_T_K'))+'\n')
    return len(rows)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--left',type=Path,required=True);p.add_argument('--right',type=Path,required=True)
    p.add_argument('--frame-id',required=True);p.add_argument('--max-gap-s',type=float,required=True);p.add_argument('--coord-tol-m',type=float,default=1e-9)
    p.add_argument('--tau-s',type=float,nargs='+',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    need(a.frame_id.strip() and not a.out.exists(),'declared common frame and fresh output')
    need(len(set(a.tau_s))==len(a.tau_s) and all(math.isfinite(x) and x>=0 for x in a.tau_s),'invalid sensor variants')
    l,r=[read(p,a.max_gap_s) for p in (a.left,a.right)]
    pairs=match(l,r,a.coord_tol_m)
    metrics=[dict(left=k,right=j,xyz_m=l[k]['xyz'],**compare(l[k],r[j])) for k,j in pairs]
    a.out.mkdir()
    n=0
    for key,curves in [('left',l),('right',r)]:
        d=a.out/key;d.mkdir();n+=export(d,curves,a.tau_s)
    s=dict(scope='common declared coordinate and saved-time linear reconstruction; first-order sensor sensitivity',frame_id=a.frame_id,
        input_sha256={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in [('left',a.left),('right',a.right)]},
        matched=len(pairs),metrics=metrics,curve_rows=n,tau_s=a.tau_s,initial_condition='first sampled metal temperature',
        installed_position_selected=False,physical_validation=False,foamlens_import_verified=False)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
