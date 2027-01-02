#!/usr/bin/env python3
"""D5 WSL synthetic fluid fixture. Construction does not execute a solver."""
import math
import re
from pathlib import Path
from smoke_native import dictionary
from transport_reference import PHASES, from_moments, cohort

N=4
DT=.005
RHO=1000.
CP=800.
END=.2
FIELDS=[f'{phase}M{j}' for phase in ('gamma','eutectic') for j in range(4)]+['fGamma','fEutectic']

def control(end=END,restart=False):
    return dictionary('controlDict',f"""
application foamRun;
solver fluid;
startFrom {'latestTime' if restart else 'startTime'};
startTime 0;
stopAt endTime;
endTime {end};
deltaT {DT};
adjustTimeStep no;
writeControl timeStep;
writeInterval 1;
purgeWrite 0;
writeFormat ascii;
writePrecision 14;
writeCompression off;
timeFormat general;
timePrecision 12;
runTimeModifiable false;
libs ("libcaseDRecalescence.so");
""")

def field(name,dim,values,bc='zeroGradient',vector=False):
    def fmt(x):
        return '('+' '.join(str(y) for y in x)+')' if vector else repr(x)
    typ='vector' if vector else 'scalar'
    internal=f"nonuniform List<{typ}> {len(values)} ({' '.join(fmt(x) for x in values)})"
    return dictionary(name,f"dimensions {dim};\ninternalField {internal};\nboundaryField {{ walls {{ type {bc}; }} }}",
                      'volVectorField' if vector else 'volScalarField')

def prepare(case,mode,end=END,cu=100.):
    if mode not in ('mix','reaction','coupled','bad-scheme','missing-phase'):raise ValueError('unknown synthetic scenario')
    case.mkdir()
    mix=mode!='reaction'
    T=1388. if mode=='coupled' else 1510. if mix else 1480.
    u=.01
    # x-fastest blockMesh order. Four-cell closed circulation; fixture checks
    # actual written phi, not just these intended initial values.
    U=[(u,-u,0),(u,u,0),(-u,-u,0),(-u,u,0)] if mix else [(0,0,0)]*N
    raw=[cohort(1e9,.001)+(0.,)*4]+[(0.,)*8]*3 if mix else [(0.,)*8]*N
    if mode=='coupled':
        # Both populations active and spatially heterogeneous, with the same
        # circulating velocity as the mixing fixture. Synthetic only.
        raw=[cohort(1e8*(i+1),.0001)+cohort(1e8*(N-i),.0001) for i in range(N)]
    state=[from_moments(m,T) for m in raw]
    data={
        'system/controlDict':control(end),
        'system/blockMeshDict':dictionary('blockMeshDict',"""
scale .01;
vertices ((0 0 0) (1 0 0) (1 1 0) (0 1 0) (0 0 1) (1 0 1) (1 1 1) (0 1 1));
blocks (hex (0 1 2 3 4 5 6 7) (2 2 1) simpleGrading (1 1 1));
edges ();
boundary (walls { type wall; faces ((0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); });
mergePatchPairs ();
"""),
        'system/fvSchemes':dictionary('fvSchemes',f"""
ddtSchemes {{ default Euler; }}
gradSchemes {{ default Gauss linear; }}
divSchemes {{
 default none;
 div(phi,U) Gauss upwind;
 div(phi,h) Gauss {'linear' if mode=='bad-scheme' else 'upwind'};
 div(phi,K) Gauss upwind;
 div(phi,rho) Gauss upwind;
 div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}}
laplacianSchemes {{ default Gauss linear corrected; }}
interpolationSchemes {{ default linear; }}
snGradSchemes {{ default corrected; }}
wallDist {{ method meshWave; }}
"""),
        'system/fvSolution':dictionary('fvSolution',"""
solvers {
 "rho.*" { solver diagonal; }
 p { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; }
 pFinal { $p; }
 U { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; }
 UFinal { $U; }
 h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; }
 hFinal { $h; }
}
PIMPLE { momentumPredictor yes; nOuterCorrectors 3; nCorrectors 2; nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue 100000; }
"""),
        'constant/physicalProperties':dictionary('physicalProperties',"""
thermoType { type heRhoThermo; mixture pureMixture; transport const; thermo hConst; equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }
mixture {
 specie { molWeight 56; }
 equationOfState { rho 1000; }
 thermodynamics { Cp 800; hf 0; }
 transport { mu .001; Pr 2.42424242424242; }
}
"""),
        'constant/momentumTransport':dictionary('momentumTransport','simulationType laminar;'),
        'constant/fvModels':dictionary('fvModels',f"""
recalescence {{
 type caseDFluidRecalescence;
 rhoRef {RHO}; dtLimit {DT+1e-9}; Cu {cu}; epsilon .001;
 gamma {{ equilibriumK 1500; sitesM3 1e10; barrierK 60; growth 1e-6; exponent 2; latentJkg 200000; capacity .2; }}
 eutectic {{ equilibriumK 1400; sitesM3 1e10; barrierK 60; growth 1e-6; exponent 2; latentJkg 220000; capacity .8; }}
}}
"""),
        '0/T':field('T','[0 0 0 1 0 0 0]',[T]*N),
        '0/p':field('p','[1 -1 -2 0 0 0 0]',[1e5]*N),
        '0/U':field('U','[0 1 -1 0 0 0 0]',U,'noSlip',True),
    }
    for j,n in enumerate(FIELDS):
        if mode=='missing-phase' and n=='fGamma':continue
        name='recalescence:'+n
        vals=[s.moments[j] if j<8 else s.fractions[j-8] for s in state]
        data['0/'+name]=field(name,f'[0 {j%4-3 if j<8 else 0} 0 0 0 0 0]',vals)
    for name,body in data.items():
        dest=case/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(body,encoding='utf-8')
    assert data['constant/fvModels'].count('type caseDFluidRecalescence;')==1

def scalar_values(path,n=N):
    s=path.read_text()
    m=re.search(r'internalField\s+uniform\s+([-+.\dEe]+)\s*;',s)
    if m:vals=[float(m[1])]*n
    else:
        m=re.search(r'internalField\s+nonuniform\s+List<scalar>\s+(\d+)\s*\((.*?)\)\s*;',s,re.S)
        if not m or int(m[1])!=n:raise ValueError(f'invalid scalar field {path}')
        vals=list(map(float,m[2].split()))
    if len(vals)!=n or not all(math.isfinite(x) for x in vals):raise ValueError(f'bad field values {path}')
    return vals

def audit(case,mode):
    """Native output audit, called only after a successful explicit WSL run."""
    expected=round(END/DT)
    time_dirs={}
    for d in case.iterdir():
        if not d.is_dir():continue
        try:t=float(d.name)
        except ValueError:continue
        i=round(t/DT)
        if i in time_dirs or abs(t-i*DT)>1e-10:raise AssertionError('invalid native time')
        time_dirs[i]=d
    if set(time_dirs)!=set(range(expected+1)):raise AssertionError('incomplete native clock')
    first=scalar_values(time_dirs[0]/'recalescence:fGamma')
    heat=0.; change=0.; flux=0.; max_energy=0.
    initial_T=scalar_values(time_dirs[0]/'T')
    initial_phase=math.fsum(first)*PHASES[0].latent
    for i in range(1,expected+1):
        d=time_dirs[i]
        T=scalar_values(d/'T')
        fg=scalar_values(d/'recalescence:fGamma')
        fe=scalar_values(d/'recalescence:fEutectic')
        alpha=scalar_values(d/'recalescence:alpha1')
        q=scalar_values(d/'recalescence:latentRate')
        phi=scalar_values(d/'phi',4) # four internal faces of the 2x2x1 mesh
        flux=max(flux,max(abs(x) for x in phi))
        heat=max(heat,max(abs(x) for x in q))
        change=max(change,max(abs(a-b) for a,b in zip(fg,first)))
        if any(not 0<=a<=1 or abs(a-(1-g-e))>1e-8 for a,g,e in zip(alpha,fg,fe)):raise AssertionError('phase inventory')
        if any(g<0 or g>.2+1e-10 or e<0 or e>.8+1e-10 or v<0 for g,e,v in zip(fg,fe,q)):raise AssertionError('negative or unbounded state')
        if mode=='mix' and abs(math.fsum(fg)-math.fsum(first))>1e-9:raise AssertionError('phase mass not conserved')
        # In zero-flow reaction, no pressure work or kinetic change; sensible
        # enthalpy minus the latent inventory must be constant in this closed case.
        if mode=='reaction':
            E=CP*math.fsum(t-u for t,u in zip(T,initial_T))-PHASES[0].latent*math.fsum(fg)-PHASES[1].latent*math.fsum(fe)+initial_phase
            max_energy=max(max_energy,abs(E))
    if mode=='mix' and (heat>1e-9 or flux<1e-9 or change<1e-6):raise AssertionError('not a genuine no-reaction mixing test')
    if mode=='reaction' and (heat<=0 or flux>1e-10 or max_energy>1e-3):raise AssertionError('reaction/energy gate failed')
    if mode=='coupled' and (heat<=0 or flux<1e-9 or change<1e-6):raise AssertionError('coupled reaction/flow gate failed')
    # The coupled case has pressure/kinetic work; the zero-flow thermal-only
    # residual is not an energy certificate for it. See the cellwise flux audit.
    return {'max_latent_rate_J_kg_s':heat,'max_mass_flux_kg_s':flux,'max_phase_change':change,
            'max_unweighted_specific_energy_sum_residual_J_kg':max_energy if mode=='reaction' else None,'samples':expected+1}
