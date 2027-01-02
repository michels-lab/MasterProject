/* FS-C08, GPL-3.0-or-later.
 * Preserves the Foundation14 solid::thermophysicalPredictor equation.
 * API verified against OpenFOAM-14 applications/modules/solid/solid.C
 * blob 77b709065c806b2f01a46c6496b3ec1a41376ddb.
 */
#include "fsC08MoldEnergyAudit.H"
#include "addToRunTimeSelectionTable.H"
#include "fvcDdt.H"
#include "fvMatrices.H"
#include "fvModels.H"
#include "Pstream.H"
#include "IOmanip.H"
#include "FS_C08_CHTPatchMap.H"
#include <cmath>

namespace Foam { namespace solvers {
defineTypeNameAndDebug(fsC08MoldEnergyAudit,0);
addToRunTimeSelectionTable(solver,fsC08MoldEnergyAudit,fvMesh);

fsC08MoldEnergyAudit::fsC08MoldEnergyAudit(fvMesh& mesh)
:
    solid(mesh),
    previousEnergyDensity_(mesh.nCells(),0),
    previousTimeIndex_(runTime.timeIndex())
{
    Info<< setprecision(16);
    if (runTime.value()!=0)
        FatalErrorInFunction << "FS-C08 mold audit requires pristine t=0"
            << exit(FatalError);
    checkContract();
    snapshot();
}

void fsC08MoldEnergyAudit::checkContract()
{
    if (Pstream::parRun() || mesh_.moving() || mesh_.topoChanging()
        || previousEnergyDensity_.size()!=mesh_.nCells())
        FatalErrorInFunction << "FS-C08 mold audit requires static serial mesh"
            << exit(FatalError);
    const volScalarField& e=thermo_.he();
    const volScalarField& rho=thermo_.rho();
    const word key("ddt("+rho.name()+','+e.name()+')');
    const word scheme(mesh_.schemes().ddt(key));
    if (scheme!="Euler")
        FatalErrorInFunction << "FS-C08 mold audit requires Euler for " << key
            << ", found " << scheme << exit(FatalError);
    if (fvModels().addsSupToField(e.name()))
        FatalErrorInFunction << "FS-C08 mold volumetric heat source not budgeted"
            << exit(FatalError);
}

void fsC08MoldEnergyAudit::snapshot()
{
    const volScalarField& e=thermo_.he();
    const volScalarField& rho=thermo_.rho();
    forAll(previousEnergyDensity_,i)
    {
        previousEnergyDensity_[i]=rho[i]*e[i];
        if (!std::isfinite(rho[i]) || rho[i]<=0
            || !std::isfinite(previousEnergyDensity_[i]))
            FatalErrorInFunction << "FS-C08 nonfinite mold inventory cell="
                << i << exit(FatalError);
    }
}

void fsC08MoldEnergyAudit::preSolve()
{
    checkContract();
    solid::preSolve();
    checkContract();
}

void fsC08MoldEnergyAudit::postSolve()
{
    solid::postSolve();
    checkContract();
    if (runTime.timeIndex()!=previousTimeIndex_+1)
        FatalErrorInFunction << "FS-C08 mold audit missing or repeated time step"
            << exit(FatalError);
    const scalar dt=runTime.deltaTValue();
    if (!std::isfinite(dt) || dt<=0)
        FatalErrorInFunction << "FS-C08 invalid mold audit dt" << exit(FatalError);
    volScalarField& e=thermo_.he();
    const volScalarField& rho=thermo_.rho();

    // Native accepted-state operator, freshly reassembled WITHOUT solving.
    // fvMatrix::residual() is b-Ax (cell integrated), so -residual()
    // of divq is the signed outward discrete conduction in W.
    const tmp<fvScalarMatrix> tConduction=thermophysicalTransport->divq(e);
    const tmp<scalarField> tConductionResidual=tConduction().residual();
    const auto& conductionResidual=tConductionResidual();
    const tmp<volScalarField> tDdt=fvc::ddt(rho,e);
    const auto& ddt=tDdt();
    const auto& V=mesh_.V();
    scalar oldE=0,newE=0,deltaE=0,ddtW=0,operatorW=0,L1=0,maxCellW=0;
    scalar storageHistoryL1=0;
    forAll(V,i)
    {
        const scalar en=rho[i]*e[i];
        const scalar storage=(en-previousEnergyDensity_[i])*V[i];
        const scalar nativeStorage=ddt[i]*V[i];
        const scalar conduction=-conductionResidual[i];
        const scalar defect=nativeStorage+conduction;
        if (!std::isfinite(en) || !std::isfinite(rho[i]) || rho[i]<=0
            || !std::isfinite(V[i]) || V[i]<=0 || !std::isfinite(storage)
            || !std::isfinite(defect) || !std::isfinite(conduction))
            FatalErrorInFunction << "FS-C08 invalid mold energy ledger cell="
                << i << exit(FatalError);
        oldE+=V[i]*previousEnergyDensity_[i];
        newE+=V[i]*en;
        deltaE+=storage;
        ddtW+=nativeStorage;
        operatorW+=conduction;
        L1+=mag(defect);
        maxCellW=max(maxCellW,mag(defect));
        storageHistoryL1+=mag(storage-dt*nativeStorage);
    }

    // Native transport-model q is a physical boundary flux diagnostic.
    // It need NOT equal divq's discrete operator on a nonorthogonal mesh.
    // Record both and their difference; never call q a cached matrix flux.
    mesh_.schemes().setFluxRequired(T_.name());
    const tmp<surfaceScalarField> tq=thermophysicalTransport->q();
    const auto& q=tq();
    scalar boundaryW=0;
    forAll(mesh_.boundary(),patchi)
    {
        scalar patchW=0;
        const auto& qp=q.boundaryField()[patchi];
        const auto& area=mesh_.magSf().boundaryField()[patchi];
        forAll(qp,facei)
        {
            const scalar flux=qp[facei]*area[facei];
            if (!std::isfinite(flux))
                FatalErrorInFunction << "FS-C08 nonfinite mold boundary heat flux"
                    << exit(FatalError);
            patchW+=flux;
        }
        if (!std::isfinite(patchW))
            FatalErrorInFunction << "FS-C08 mold patch heat overflow" << exit(FatalError);
        boundaryW+=patchW;
        fsC08::logCHTPatchMap(mesh_,patchi,runTime.value());
        Info<< "FS_C08_MOLD_PATCH_BUDGET time_s=" << runTime.value()
            << " region=" << mesh_.name()
            << " patch=" << mesh_.boundary()[patchi].name()
            << " signedNativeHeatOut_W=" << patchW << nl;
    }
    const scalar values[]={oldE,newE,deltaE,ddtW,operatorW,L1,maxCellW,
        storageHistoryL1,boundaryW,deltaE+dt*operatorW,boundaryW-operatorW};
    for (scalar value: values)
        if (!std::isfinite(value))
            FatalErrorInFunction << "FS-C08 nonfinite integrated mold ledger"
                << exit(FatalError);

    Info<< "FS_C08_MOLD_ENERGY_BUDGET time_s=" << runTime.value()
        << " dt_s=" << dt << " region=" << mesh_.name()
        << " energyField=" << e.name()
        << " patchCount=" << mesh_.boundary().size()
        << " previousMoldEnergy_J=" << oldE
        << " moldEnergy_J=" << newE
        << " deltaMoldEnergy_J=" << deltaE
        << " nativeStorageRate_W=" << ddtW
        << " discreteConductionOut_W=" << operatorW
        << " nativeBoundaryHeatOut_W=" << boundaryW
        << " boundaryMinusOperator_W=" << boundaryW-operatorW
        << " moldDiscreteBalance_J=" << deltaE+dt*operatorW
        << " moldCellResidualL1_W=" << L1
        << " maxMoldCellResidual_W=" << maxCellW
        << " storageHistoryL1_J=" << storageHistoryL1
        << " diagnosticOnly=1" << nl;
    snapshot();
    previousTimeIndex_=runTime.timeIndex();
}
}}
