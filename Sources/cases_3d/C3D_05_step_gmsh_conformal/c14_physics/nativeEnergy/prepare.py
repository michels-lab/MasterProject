"""Generate a two-cell conduction case for native matrix diagnostics only."""
import sys
from pathlib import Path
def d(name,body,cls='dictionary'):
    return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {name}; }}\n'+body+'\n'
p=Path(sys.argv[1]);p.mkdir()
data={
 'system/controlDict':d('controlDict','application abEnergyCheck; startFrom startTime; startTime 0; stopAt endTime; endTime .1; deltaT .1; writeControl timeStep; writeInterval 1;'),
 'system/blockMeshDict':d('blockMeshDict','scale 1; vertices ((0 0 0) (2 0 0) (2 1 0) (0 1 0) (0 0 1) (2 0 1) (2 1 1) (0 1 1)); blocks (hex (0 1 2 3 4 5 6 7) (2 1 1) simpleGrading (1 1 1)); edges (); boundary (walls { type wall; faces ((0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); }); mergePatchPairs ();'),
 'system/fvSchemes':d('fvSchemes','ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } fluxRequired { default no; T; }'),
 'system/fvSolution':d('fvSolution','solvers { T { solver PCG; preconditioner DIC; tolerance 1e-13; relTol 0; } }'),
 '0/T':d('T','dimensions [0 0 0 1 0 0 0]; internalField nonuniform List<scalar> 2 (1000 300); boundaryField { walls { type zeroGradient; } }','volScalarField')}
for k,v in data.items():
    q=p/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(v)
