"""Run ONLY generated one-cell synthetic M3 and cooling control in F14."""
import os,json,csv,argparse,math
from pathlib import Path
from prepare_m3_native import prepare_m3,NAMES,check_initial
from smoke_native import prepare,control,native,read_scalar,DT,CP,LOSS
END=100.
def high_precision_control(end,restart=False):
    return control(end,restart).replace('writePrecision 12;','writePrecision 17;').replace('timePrecision 12;','timePrecision 17;')

def compare_restart(reference,rows):
    assert len(reference)==len(rows)
    maxdiff=[0.] * 17
    for x,y in zip(reference,rows):
        for i,(u,v) in enumerate(zip(x[:17],y[:17])):
            maxdiff[i]=max(maxdiff[i],abs(u-v))
            atol=1e-8 if i<2 else 1e-12
            assert math.isclose(u,v,rel_tol=1e-10 if i>=9 else 0.,abs_tol=atol),(i,x,y)
        # Derived residuals are independently checked by audit().
    return dict(zip(['time_s','T_K',*NAMES],maxdiff))

def audit(case,active):
    rows=[]
    for t,d in sorted((float(d.name),d) for d in case.iterdir() if d.is_dir() and d.name.replace('.','',1).isdigit()):
        T=read_scalar(d/'T')
        s=[read_scalar(d/('recalescence:'+n)) for n in NAMES] if active else [1,0,0,0,.035,0,0]+[0]*8
        mass=sum(s[:4])-1
        carbon=sum(s[4:7])+s[3]-.035
        energy=CP*(T-1510)+LOSS*t-200000*s[1]-220000*(s[2]+s[3])
        assert abs(mass)<1e-8 and abs(carbon)<1e-8 and min(s)>=-1e-12,(t,s)
        assert abs(energy)<2,(t,energy)
        if active and t:
            assert abs(read_scalar(d/'recalescence:alpha1')-s[0])<1e-8
        rows.append([t,T,*s,mass,carbon,energy])
    assert len(rows)==1001 and all(abs(r[0]-i*.1)<1e-8 for i,r in enumerate(rows))
    rise=max(b[1]-a[1] for a,b in zip(rows,rows[1:]))
    if active:assert rise>0 and rows[-1][3]>0 and rows[-1][5]>0
    else:assert rise<0
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    assert os.environ.get('WM_PROJECT_VERSION')=='14'
    a.out.mkdir()
    results={}
    for name in ('active','control','restart','tabulated','tabulated_restart'):
        case=a.out/name
        if name=='control':prepare(case,False,END)
        else:prepare_m3(case,50 if 'restart' in name else END);check_initial(case)
        if name.startswith('tabulated'):
            f=case/'constant/fvModels'
            s=f.read_text()
            s=s.replace(' eutecticBand .0005;', ''' eutecticBand .0005;
 phaseDiagram {
 nominalSi .02;
 provenance synthetic_curved;
 rows ((.035 1500 .4 .55) (.039 1465 .45 .5) (.043 1400 .5 .45));
 }''')
            f.write_text(s)
        (case/'system/controlDict').write_text(high_precision_control(50 if 'restart' in name else END))
        native(case,['blockMesh']);native(case,['foamRun','-solver','solid'])
        if 'restart' in name:
            (case/'system/controlDict').write_text(high_precision_control(END,True))
            native(case,['foamRun','-solver','solid'])
        rows=audit(case,name!='control')
        if name=='active':reference=rows
        if name=='tabulated':
            reference_table=rows
            assert max(abs(x[1]-y[1]) for x,y in zip(reference,rows))>.01
        restart_diff=compare_restart(reference_table if name.startswith('tabulated') else reference,rows) if 'restart' in name else None
        with (a.out/(name+'.csv')).open('x') as f:
            w=csv.writer(f);w.writerow(['time_s','T_K',*NAMES,'phase_residual','carbon_residual','energy_residual_Jkg']);w.writerows(rows)
        results[name]={'states':len(rows),'restart_max_abs_by_field':restart_diff,'max_energy_residual_Jkg':max(abs(r[-1]) for r in rows),'max_carbon_residual':max(abs(r[-2]) for r in rows),'max_phase_residual':max(abs(r[-3]) for r in rows)}
    (a.out/'summary.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
