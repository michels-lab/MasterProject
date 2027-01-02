#include "fvCFD.H"
#include <cmath>
int main(int argc,char *argv[]){
    #include "setRootCase.H"
    #include "createTime.H"
    #include "createMesh.H"
    using namespace Foam;
    volScalarField T(IOobject("T",runTime.name(),mesh,IOobject::MUST_READ,IOobject::NO_WRITE),mesh);
    if(mesh.nCells()!=2||mesh.nInternalFaces()!=1)return 2;
    const dimensionedScalar C("C",dimensionSet(1,-1,-2,-1,0,0,0),2.);
    const dimensionedScalar k("k",dimensionSet(1,1,-3,-1,0,0,0),3.);
    const scalarField initial(T.primitiveField());
    T.oldTime();
    ++runTime;
    const scalar dt=runTime.deltaTValue();
    fvScalarMatrix eqn(fvm::ddt(C,T)-fvm::laplacian(k,T));
    Info.precision(17);
    Info<<"AB_ASSEMBLY diag "<<eqn.diag()<<" upper "<<eqn.upper()<<" source "<<eqn.source()<<nl;
    eqn.solve();
    const surfaceScalarField q(eqn.flux());
    const label o=mesh.owner()[0],n=mesh.neighbour()[0];
    const scalar J=dt*q[0];
    const scalar dO=C.value()*mesh.V()[o]*(T[o]-initial[o]);
    const scalar dN=C.value()*mesh.V()[n]*(T[n]-initial[n]);
    const scalar ro=dO+J,rn=dN-J;
    scalar boundary=0;
    forAll(q.boundaryField(),patch)forAll(q.boundaryField()[patch],f)boundary+=mag(q.boundaryField()[patch][f]);
    Info<<"AB_NATIVE_ENERGY owner="<<o<<" neighbour="<<n<<" flux_J="<<J<<" delta_owner_J="<<dO<<" delta_neighbour_J="<<dN<<" residual_owner_J="<<ro<<" residual_neighbour_J="<<rn<<" boundary_abs_W="<<boundary<<nl;
    if(std::abs(ro)>1e-9||std::abs(rn)>1e-9||boundary>1e-10||J<=0)return 3;
    Info<<"AB_NATIVE_ASSEMBLY_ENERGY_PASS"<<nl;
    return 0;
}
