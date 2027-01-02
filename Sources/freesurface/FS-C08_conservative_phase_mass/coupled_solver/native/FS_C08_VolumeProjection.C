/* FS-C08 | native FV pressure-volume Newton/Picard building block.
 * This file is deliberately NOT invoked by the legacy split solver yet:
 * the caller must reassemble momentum, energy and gas EOS and iterate
 * before accepting VOF. No standalone projection is a shrinkage result.
 * GPL-3.0-or-later.
 */
#include "FS_C08_VolumeProjection.H"
#include "FS_C08_DonorCapacity.H"
#include "FS_C08_PressureSupport.H"
#include <vector>
#include "DynamicList.H"
#include <algorithm>
#include "fvcDiv.H"
#include "fvmLaplacian.H"
#include "fvmSup.H"
#include "fvMatrices.H"
#include "PstreamReduceOps.H"
#include <cmath>

namespace Foam { namespace fsC08 {

tmp<volScalarField> trialVolumeResidual
(
    const volScalarField& mL, const volScalarField& mS,
    const volScalarField& mG, const volScalarField& rhoL,
    const volScalarField& rhoS, const volScalarField& rhoG
)
{
    forAll(mL,i)
    {
        if (!std::isfinite(mL[i]) || !std::isfinite(mS[i])
            || !std::isfinite(mG[i]) || mL[i]<0 || mS[i]<0 || mG[i]<0
            || !std::isfinite(rhoL[i]) || rhoL[i]<=0
            || !std::isfinite(rhoS[i]) || rhoS[i]<=0
            || !std::isfinite(rhoG[i]) || rhoG[i]<=0)
        {
            FatalErrorInFunction << "Invalid FS-C08 trial mass/density cell "
                << i << " mL=" << mL[i] << " mS=" << mS[i]
                << " mG=" << mG[i] << " rhoL=" << rhoL[i]
                << " rhoS=" << rhoS[i] << " rhoG=" << rhoG[i]
                << exit(FatalError);
        }
    }
    return mL/rhoL + mS/rhoS + mG/rhoG
         - dimensionedScalar(dimless,1);
}

void solveVolumePressureIncrement
(
    const volScalarField& residual,
    const volScalarField& mG, const volScalarField& rhoL,
    const volScalarField& rhoG, const volScalarField& psiG,
    const surfaceScalarField& liquidMobility,
    const surfaceScalarField& gasMobility,
    volScalarField& dp,
    surfaceScalarField& deltaLiquidMassFlux,
    surfaceScalarField& deltaGasMassFlux,
    const label referenceCell,
    const volScalarField* diagnosticMetalStorage
)
{
    const fvMesh& mesh=dp.mesh();
    const dimensionedScalar dt=mesh.time().deltaT();
    if (!std::isfinite(dt.value()) || dt.value()<=0)
        FatalErrorInFunction << "Invalid FS-C08 projection dt" << exit(FatalError);
    forAll(residual,i)
    {
        if (!std::isfinite(residual[i]) || !std::isfinite(mG[i])
            || mG[i]<0 || !std::isfinite(psiG[i]) || psiG[i]<0
            || !std::isfinite(rhoL[i]) || rhoL[i]<=0
            || !std::isfinite(rhoG[i]) || rhoG[i]<=0)
            FatalErrorInFunction << "Invalid FS-C08 pressure Jacobian cell "
                << i << exit(FatalError);
    }
    // Mobilities are nonnegative; zero is the admissible closed phase
    // support. Reject invalid coefficients before constructing fvMatrix.
    forAll(liquidMobility,facei)
        if (!std::isfinite(liquidMobility[facei]) || liquidMobility[facei]<0
            || !std::isfinite(gasMobility[facei]) || gasMobility[facei]<0)
            FatalErrorInFunction << "FS-C08 invalid internal projection mobility face="
                << facei << exit(FatalError);
    forAll(liquidMobility.boundaryField(),patchi)
        forAll(liquidMobility.boundaryField()[patchi],facei)
        {
            const scalar a=liquidMobility.boundaryField()[patchi][facei];
            const scalar b=gasMobility.boundaryField()[patchi][facei];
            if (!std::isfinite(a) || a<0 || !std::isfinite(b) || b<0)
                FatalErrorInFunction << "FS-C08 invalid boundary projection mobility"
                    << " patch=" << patchi << " face=" << facei << exit(FatalError);
        }
    // Exact linearisation at frozen T, densities and face mobilities:
    // delta(m_i)=-dt div(deltaF_i), deltaF_i=-M_i grad(dp).S
    // delta(mG/rhoG)=delta(mG)/rhoG-mG*psiG*dp/rhoG^2
    // Therefore [ -div(M_L grad)/rhoL -div(M_G grad)/rhoG
    //             + mG psiG/(rhoG^2 dt) ] dp = residual/dt.
    // Row scaling by rho_i is important with unequal phase densities.
    // It can make the combined matrix asymmetric even if each diffusion
    // matrix is symmetric. Use an asymmetric-capable solver.
    if (dp.name()!="pVolumeCorrection.fsC08")
        FatalErrorInFunction << "Use dedicated FS-C08 pressure increment field"
            << exit(FatalError);
    // Foundation fvMatrix cannot row-scale a matrix containing a
    // nonorthogonal faceFluxCorrection. Use a named orthogonal
    // projection operator here; the full momentum/pressure iteration
    // must handle nonorthogonality and re-evaluate the exact residual.
    const word scheme("laplacian(fsC08VolumeMobility,pVolumeCorrection.fsC08)");
    mesh.schemes().setFluxRequired(dp.name());
    fvScalarMatrix liquidEqn(-fvm::laplacian(liquidMobility,dp,scheme));
    fvScalarMatrix gasEqn(-fvm::laplacian(gasMobility,dp,scheme));
    const volScalarField gasCompressibility
    (
        "fsC08VolumeGasCompressibility",
        mG*psiG/(sqr(rhoG)*dt)
    );
    fvScalarMatrix volumeEqn
    (
        (scalar(1)/rhoL)*liquidEqn + (scalar(1)/rhoG)*gasEqn
      + fvm::Sp(gasCompressibility,dp)
     == residual/dt
    );
    if (diagnosticMetalStorage)
        volumeEqn += fvm::Sp(*diagnosticMetalStorage,dp);
    // Only supply a reference when the pressure BC and EOS require it.
    // The caller must check closed-domain compatibility; a reference
    // cannot repair a nonzero net expansion in a rigid sealed cavity.
    if (referenceCell < -1 || referenceCell>=dp.size())
        FatalErrorInFunction << "FS-C08 invalid pressure reference cell" << exit(FatalError);
    // Fully stationary incompressible metal, without any mobile phase
    // on incident faces, may have exactly zero pressure support. The
    // native matrix then contains 0*dp=R/dt. Do not insert artificial
    // phase compressibility or mobility to invert that row. If R is
    // nonzero it remains unresolved in the exact nonlinear residual;
    // the existing physical acceptance gate is unchanged.
    boolList physicalSupport(dp.size(),false);
    PressureComponents components(dp.size());
    const auto& own=mesh.owner();
    const auto& nei=mesh.neighbour();
    forAll(nei,facei)
        if (liquidMobility[facei]>0 || gasMobility[facei]>0)
        {
            physicalSupport[own[facei]]=true;
            physicalSupport[nei[facei]]=true;
            components.connect(own[facei],nei[facei]);
        }
    forAll(mesh.boundary(),patchi)
        if (dp.boundaryField()[patchi].fixesValue())
        {
            const auto& cells=mesh.boundary()[patchi].faceCells();
            forAll(cells,facei)
                if (liquidMobility.boundaryField()[patchi][facei]>0
                    || gasMobility.boundaryField()[patchi][facei]>0)
                {
                    physicalSupport[cells[facei]]=true;
                    components.anchor(cells[facei]);
                }
        }
    forAll(dp,i)
        if (gasCompressibility[i]>0
            || (diagnosticMetalStorage && (*diagnosticMetalStorage)[i]>0))
        {
            physicalSupport[i]=true;
            components.anchor(i);
        }
    const scalarField assembledDiagonal(volumeEqn.D()());
    scalar gaugeScale=0;
    forAll(assembledDiagonal,i)
    {
        if (pressureRow(assembledDiagonal[i],physicalSupport[i])
            == PressureRow::invalid)
            FatalErrorInFunction << "FS-C08 invalid pressure matrix diagonal cell="
                << i << " diagonal=" << assembledDiagonal[i]
                << " physicalSupport=" << physicalSupport[i] << exit(FatalError);
        gaugeScale=max(gaugeScale,assembledDiagonal[i]);
    }
    // The scale has no physical meaning and multiplies only dp=0 in an
    // isolated row. Match the active diagonal scale for conditioning.
    if (gaugeScale==0) gaugeScale=1;
    label gaugeRows=0;
    scalar unresolvedVolume=0;
    forAll(assembledDiagonal,i)
        if (pressureRow(assembledDiagonal[i],physicalSupport[i])
            == PressureRow::isolatedGauge)
        {
            // Neither phase matrix has any incident active flux here.
            // Leave those matrices and all conserved fields untouched.
            volumeEqn.diag()[i]=gaugeScale;
            volumeEqn.source()[i]=0;
            dp[i]=0;
            ++gaugeRows;
            unresolvedVolume=max(unresolvedVolume,mag(residual[i]));
        }
    if (gaugeRows)
        Info<< "FS_C08_PRESSURE_ISOLATED_GAUGE"
            << " time_s=" << mesh.time().value()
            << " rows=" << gaugeRows
            << " maxUnresolvedVolumeResidual=" << unresolvedVolume
            << " physicalResidualModified=0" << nl;
    // A liquid pocket may be disconnected from the vent by immobile
    // solid, yet still have internal pressure gradients. Gauge each such
    // component once. A single global vent does not anchor every block.
    // Keep the previous absolute pressure at its reference cell (dp=0).
    // Honour a requested reference only for its own unanchored component;
    // never impose a second gauge or pin a component with physical storage.
    const auto references=components.references(referenceCell>=0
        ? static_cast<std::size_t>(referenceCell)
        : std::numeric_limits<std::size_t>::max());
    DynamicList<label> connectedReferences;
    for (const auto cell:references)
        if (pressureRow(assembledDiagonal[cell],physicalSupport[cell])
            == PressureRow::active)
            connectedReferences.append(static_cast<label>(cell));
    if (connectedReferences.size())
    {
        const labelList cells(connectedReferences);
        const scalarField zero(cells.size(),0);
        volumeEqn.setValues(cells,zero);
    }
    volumeEqn.solve();

    // Use the exact assembled per-phase matrix flux, not an unrelated
    // interpolation of grad(dp). These are face mass rates, NOT phi.
    deltaLiquidMassFlux=liquidEqn.flux();
    deltaGasMassFlux=gasEqn.flux();
    // Audit the omitted original equation with unmodified phase
    // operators, including its row-specific density. No incompatible
    // closed-pocket residual can be erased by fixing the pressure gauge.
    if (references.size())
    {
        const tmp<volScalarField> liquidDivergence=fvc::div(deltaLiquidMassFlux);
        const tmp<volScalarField> gasDivergence=fvc::div(deltaGasMassFlux);
        scalar worst=0;
        label worstCell=-1;
        for (const auto cell:references)
        {
            const scalar defect=residual[cell]
                -dt.value()*(liquidDivergence()[cell]/rhoL[cell]
                    +gasDivergence()[cell]/rhoG[cell])
                -dt.value()*gasCompressibility[cell]*dp[cell]
                -(diagnosticMetalStorage
                    ? dt.value()*(*diagnosticMetalStorage)[cell]*dp[cell] : 0);
            if (!std::isfinite(defect))
                FatalErrorInFunction << "FS-C08 nonfinite gauge compatibility defect"
                    << exit(FatalError);
            if (mag(defect)>worst){worst=mag(defect);worstCell=cell;}
        }
        Info<< "FS_C08_PRESSURE_COMPONENT_GAUGE"
            << " time_s=" << mesh.time().value()
            << " floatingComponents=" << references.size()
            << " isolatedRows=" << gaugeRows
            << " connectedReferences=" << connectedReferences.size()
            << " maxOriginalGaugeRowVolumeResidual=" << worst
            << " worstCell=" << worstCell
            << " physicalResidualModified=0" << nl;
    }
}

void limitPredictorMassFlux
(
    surfaceScalarField& massFlux,
    const volScalarField& availableMass,
    const char* stage
)
{
    const fvMesh& mesh=availableMass.mesh();
    const scalar dt=mesh.time().deltaTValue();
    if (Pstream::parRun() || !std::isfinite(dt) || dt<=0)
        FatalErrorInFunction << "FS-C08 predictor limiter requires serial positive dt"
            << exit(FatalError);
    const auto& own=mesh.owner();
    const auto& nei=mesh.neighbour();
    std::vector<long double> outgoing(availableMass.size(),0);
    forAll(nei,facei)
    {
        const scalar q=massFlux[facei];
        if (!std::isfinite(q))
            FatalErrorInFunction << "Nonfinite FS-C08 predictor flux" << exit(FatalError);
        outgoing[q>=0 ? own[facei] : nei[facei]]+=static_cast<long double>(mag(q));
    }
    forAll(mesh.boundary(),patchi)
    {
        if (mesh.boundary()[patchi].coupled())
            FatalErrorInFunction << "FS-C08 predictor limiter cannot use coupled patch"
                << exit(FatalError);
        const auto& cells=mesh.boundary()[patchi].faceCells();
        forAll(cells,facei)
        {
            const scalar q=massFlux.boundaryField()[patchi][facei];
            if (!std::isfinite(q))
                FatalErrorInFunction << "Nonfinite FS-C08 boundary predictor flux"
                    << exit(FatalError);
            outgoing[cells[facei]]+=static_cast<long double>(max(scalar(0),q));
        }
    }
    scalarField scale(availableMass.size(),1);
    label limited=0, firstLimited=-1;
    scalar minScale=1, maxRequestedRatio=0;
    forAll(scale,i)
    {
        if (!std::isfinite(availableMass[i]) || availableMass[i]<0)
            FatalErrorInFunction << "FS-C08 invalid predictor inventory cell=" << i
                << " mass=" << availableMass[i] << " stage=" << stage << exit(FatalError);
        const long double inventory=static_cast<long double>(availableMass[i])*mesh.V()[i];
        const long double factor=donorCapacityScale
            (availableMass[i],mesh.V()[i],dt,outgoing[i],0.95L,1.0L);
        if (factor<1)
        {
            scale[i]=static_cast<scalar>(factor);
            minScale=min(minScale,scale[i]);
            if (firstLimited<0) firstLimited=i;
            if (inventory>0)
                maxRequestedRatio=max(maxRequestedRatio,static_cast<scalar>(std::min(
                    static_cast<long double>(GREAT),dt*outgoing[i]/inventory)));
            ++limited;
        }
    }
    scalar removedOutgoingKg=0;
    forAll(nei,facei)
    {
        const scalar q=massFlux[facei];
        const scalar factor=scale[q>=0 ? own[facei] : nei[facei]];
        removedOutgoingKg+=dt*mag(q)*(1-factor);
        massFlux.primitiveFieldRef()[facei]=q*factor;
    }
    forAll(mesh.boundary(),patchi)
    {
        const auto& cells=mesh.boundary()[patchi].faceCells();
        forAll(cells,facei)
        {
            const scalar q=massFlux.boundaryField()[patchi][facei];
            if (q>0)
            {
                const scalar factor=scale[cells[facei]];
                removedOutgoingKg+=dt*q*(1-factor);
                massFlux.boundaryFieldRef()[patchi][facei]=q*factor;
            }
        }
    }
    Info<< "FS_C08_PREDICTOR_DONOR_CAPACITY time_s=" << mesh.time().value()
        << " stage=" << stage << " limitedCells=" << limited
        << " firstLimitedCell=" << firstLimited
        << " minScale=" << minScale
        << " maxRequestedRatioNonzeroInventory=" << maxRequestedRatio
        << " withheldOutgoingTransfer_kg=" << removedOutgoingKg
        << " inventoryClipped=0" << nl;
}


tmp<volScalarField> correctedTrialMass
(
    const volScalarField& candidateMass,
    const surfaceScalarField& deltaMassFlux
)
{
    tmp<volScalarField> result =
        candidateMass-candidateMass.mesh().time().deltaT()
                     *fvc::div(deltaMassFlux);
    const volScalarField& mass=result();
    forAll(mass,i)
    {
        if (!std::isfinite(mass[i]) || mass[i]<0)
            FatalErrorInFunction
                << "FS-C08 pressure increment produced inadmissible trial "
                << "mass cell=" << i << " mass=" << mass[i]
                << "; use a bounded nonlinear flux correction, never clip"
                << exit(FatalError);
    }
    return result;
}

tmp<volScalarField> trialMassFromOldTime
(
    const volScalarField& oldMass,
    const surfaceScalarField& massFlux,
    const volScalarField& massSource
)
{
    // A signed FV divergence cancels internal face transfers globally.
    return oldMass + oldMass.mesh().time().deltaT()
                   *(massSource-fvc::div(massFlux));
}

namespace
{
scalar residualNorm(const volScalarField& field)
{
    scalar result=0;
    forAll(field,i)
    {
        if (!std::isfinite(field[i]))
            FatalErrorInFunction << "FS-C08 nonfinite volume projection residual cell="
                << i << exit(FatalError);
        result=max(result,mag(field[i]));
    }
    return returnReduce(result,maxOp<scalar>());
}

bool admissibleTrial
(
    const volScalarField& l, const volScalarField& s,
    const volScalarField& g, const volScalarField& rl,
    const volScalarField& rs, const volScalarField& rg,
    const volScalarField& p, const bool requireVolumeClosure
)
{
    label bad=0;
    forAll(l,i)
    {
        if
        (
            !std::isfinite(l[i]) || l[i]<0
         || !std::isfinite(s[i]) || s[i]<0
         || !std::isfinite(g[i]) || g[i]<0
         || !std::isfinite(rl[i]) || rl[i]<=0
         || !std::isfinite(rs[i]) || rs[i]<=0
         || !std::isfinite(rg[i]) || rg[i]<=0
         || !std::isfinite(p[i]) || p[i]<=0
        )
        {
            ++bad;
            continue;
        }
        const scalar al=l[i]/rl[i], as=s[i]/rs[i], ag=g[i]/rg[i];
        if (!std::isfinite(al) || !std::isfinite(as) || !std::isfinite(ag)
            || !std::isfinite(al+as+ag))
        {
            ++bad;
            continue;
        }
        // Stationary solid overfill cannot be solved by displacing liquid.
        if (as>1+1e-12) ++bad;
        if (requireVolumeClosure && (al+as>1+1e-12 || ag>1+1e-12))
            ++bad;
    }
    return returnReduce(bad,sumOp<label>())==0;
}
}

bool projectTrialInventories
(
    volScalarField& mL, const volScalarField& mS,
    volScalarField& mG,
    const volScalarField& initialRhoL, const volScalarField& initialRhoS,
    volScalarField& rhoG, const volScalarField& psiG,
    volScalarField& pressure,
    const surfaceScalarField& liquidMobility,
    const surfaceScalarField& gasMobility,
    surfaceScalarField& liquidMassFlux,
    surfaceScalarField& gasMassFlux,
    volScalarField& dp,
    const label referenceCell,
    const PtrList<volScalarField>* startupResidualComponents,
    const scalar metalBulkModulusPa
)
{
    // Local transaction: a failed Newton trial cannot poison the
    // conservative inventories or the caller's physical pressure.
    volScalarField rhoL("fsC08ProjectionTrialRhoL",initialRhoL);
    volScalarField rhoS("fsC08ProjectionTrialRhoS",initialRhoS);
    if (!std::isfinite(metalBulkModulusPa) || metalBulkModulusPa<0)
        FatalErrorInFunction << "Invalid FS-C08 metal bulk modulus" << exit(FatalError);
    const bool finiteK=metalBulkModulusPa>0;
    volScalarField l("fsC08ProjectionTrialL",mL);
    volScalarField g("fsC08ProjectionTrialG",mG);
    volScalarField rg("fsC08ProjectionTrialRhoG",rhoG);
    volScalarField p("fsC08ProjectionTrialP",pressure);
    surfaceScalarField fl("fsC08ProjectionTrialFL",liquidMassFlux);
    surfaceScalarField fg("fsC08ProjectionTrialFG",gasMassFlux);
    surfaceScalarField dfl("fsC08ProjectionDeltaFL",liquidMassFlux*scalar(0));
    surfaceScalarField dfg("fsC08ProjectionDeltaFG",gasMassFlux*scalar(0));
    const fvMesh& mesh=dp.mesh();
    const dimensionedScalar dt=mesh.time().deltaT();
    const scalar tolerance=1e-12;
    const label maxIterations=30;
    const label maxBacktracks=24;

    if (!std::isfinite(dt.value()) || dt.value()<=0)
        FatalErrorInFunction << "FS-C08 invalid nonlinear projection dt"
            << exit(FatalError);
    if (Pstream::parRun())
        FatalErrorInFunction << "FS-C08 first active-set projection is serial only"
            << exit(FatalError);
    if (!admissibleTrial(l,mS,g,rhoL,rhoS,rg,p,false))
        return false;

    for (label iter=0;iter<=maxIterations;++iter)
    {
        const tmp<volScalarField> residual=
            trialVolumeResidual(l,mS,g,rhoL,rhoS,rg);
        const scalar norm=residualNorm(residual());
        if (norm<=tolerance &&
            admissibleTrial(l,mS,g,rhoL,rhoS,rg,p,true))
        {
            // Only a converged, bounded trial reaches the caller.
            dp=p-pressure;
            mL=l; mG=g; rhoG=rg; pressure=p;
            liquidMassFlux=fl; gasMassFlux=fg;
            Info<< "FS_C08_FIXED_T_VOLUME_PROJECTION_CONVERGED"
                << " iterations=" << iter << " maxResidual=" << norm
                << " fullEnergyMomentumCouplingVerified=0" << nl;
            return true;
        }
        if (iter==maxIterations) break;

        dp=dimensionedScalar(dp.dimensions(),0);
        dp.correctBoundaryConditions();
        // Capacity-constrained active set. An arbitrarily small positive
        // phase inventory is not an unlimited donor. Bound aggregate
        // outgoing correction mass over the entire dt, not each face
        // separately. Reduce the mobility BEFORE reassembling the FV
        // Jacobian; the exact matrix face flux remains conservative.
        // The bound deliberately ignores simultaneous incoming mass,
        // making it sufficient but possibly restrictive. No trace mass
        // is deleted and no phase-presence threshold is introduced.
        surfaceScalarField mlFace("fsC08ActiveLiquidMobility",liquidMobility);
        surfaceScalarField mgFace("fsC08ActiveGasMobility",gasMobility);
        const dimensionedScalar modulus("fsC08BulkModulus",dimPressure,
            finiteK ? metalBulkModulusPa : scalar(1));
        const volScalarField metalStorage
        (
            "fsC08ActiveMetalStorage",
            (l/rhoL+mS/rhoS)/(modulus*dt)
        );
        bool activeSetStable=false;
        const auto& own=mesh.owner();
        const auto& nei=mesh.neighbour();
        for (label sweep=0;sweep<64;++sweep)
        {
            dp=dimensionedScalar(dp.dimensions(),0);
            dp.correctBoundaryConditions();
            solveVolumePressureIncrement
            (
                residual(),g,rhoL,rg,psiG,mlFace,mgFace,
                dp,dfl,dfg,referenceCell,finiteK ? &metalStorage : nullptr
            );

            std::vector<long double> outL(l.size(),0), outG(g.size(),0);
            forAll(nei,facei)
            {
                const label donorL=dfl[facei]>=0 ? own[facei] : nei[facei];
                const label donorG=dfg[facei]>=0 ? own[facei] : nei[facei];
                outL[donorL]+=static_cast<long double>(mag(dfl[facei]));
                outG[donorG]+=static_cast<long double>(mag(dfg[facei]));
            }
            forAll(mesh.boundary(),patchi)
            {
                const auto& cells=mesh.boundary()[patchi].faceCells();
                forAll(cells,facei)
                {
                    outL[cells[facei]]+=static_cast<long double>
                        (max(scalar(0),dfl.boundaryField()[patchi][facei]));
                    outG[cells[facei]]+=static_cast<long double>
                        (max(scalar(0),dfg.boundaryField()[patchi][facei]));
                }
            }

            scalarField scaleL(l.size(),1), scaleG(g.size(),1);
            label limitedL=0,limitedG=0;
            scalar minScaleL=1,minScaleG=1;
            forAll(l,i)
            {
                const long double factorL=donorCapacityScale
                    (l[i],mesh.V()[i],dt.value(),outL[i],0.95L,0.8L);
                const long double factorG=donorCapacityScale
                    (g[i],mesh.V()[i],dt.value(),outG[i],0.95L,0.8L);
                if (factorL<1)
                {
                    scaleL[i]=static_cast<scalar>(factorL);
                    minScaleL=min(minScaleL,scaleL[i]);
                    ++limitedL;
                }
                if (factorG<1)
                {
                    scaleG[i]=static_cast<scalar>(factorG);
                    minScaleG=min(minScaleG,scaleG[i]);
                    ++limitedG;
                }
            }
            if (!limitedL && !limitedG)
            {
                activeSetStable=true;
                break;
            }
            forAll(nei,facei)
            {
                const label donorL=dfl[facei]>=0 ? own[facei] : nei[facei];
                const label donorG=dfg[facei]>=0 ? own[facei] : nei[facei];
                if (dfl[facei]!=0)
                    mlFace.primitiveFieldRef()[facei]*=scaleL[donorL];
                if (dfg[facei]!=0)
                    mgFace.primitiveFieldRef()[facei]*=scaleG[donorG];
            }
            forAll(mesh.boundary(),patchi)
            {
                const auto& cells=mesh.boundary()[patchi].faceCells();
                forAll(cells,facei)
                {
                    if (dfl.boundaryField()[patchi][facei]>0)
                        mlFace.boundaryFieldRef()[patchi][facei]*=
                            scaleL[cells[facei]];
                    if (dfg.boundaryField()[patchi][facei]>0)
                        mgFace.boundaryFieldRef()[patchi][facei]*=
                            scaleG[cells[facei]];
                }
            }
            Info<< "FS_C08_VOLUME_DONOR_CAPACITY"
                << " iteration=" << iter << " sweep=" << sweep
                << " limitedLiquidCells=" << limitedL
                << " limitedGasCells=" << limitedG
                << " minLiquidMobilityScale=" << minScaleL
                << " minGasMobilityScale=" << minScaleG << nl;
        }
        if (!activeSetStable)
        {
            Info<< "FS_C08_VOLUME_PROJECTION_REJECTED"
                << " reason=donor_capacity_active_set_limit" << nl;
            return false;
        }

        // Attribute the first accepted ACTIVE-SET linear operator's
        // response to the separate volume forcing terms. These additional
        // linear solves are observational: restore the original dp and
        // both face increments before computing the Newton line search.
        if (iter==0 && startupResidualComponents)
        {
            const auto& components=*startupResidualComponents;
            if (components.size()!=8)
                FatalErrorInFunction << "FS-C08 expected eight startup residual components"
                    << exit(FatalError);
            const volScalarField fullDp("fsC08DiagnosticFullDp",dp);
            const surfaceScalarField fullL("fsC08DiagnosticFullL",dfl);
            const surfaceScalarField fullG("fsC08DiagnosticFullG",dfg);
            scalarField sumDp(dp.size(),scalar(0));
            label minCell=0;
            forAll(dp,i)
                if (dp[i]<dp[minCell]) minCell=i;
            scalar sourceClosure=0;
            forAll(dp,i)
            {
                scalar sum=0;
                forAll(components,k) sum+=components[k][i];
                if (!std::isfinite(sum))
                    FatalErrorInFunction << "FS-C08 nonfinite sum of startup sources"
                        << exit(FatalError);
                sourceClosure=max(sourceClosure,mag(sum-residual()[i]));
            }
            forAll(components,k)
            {
                dp=dimensionedScalar(dp.dimensions(),0);
                dp.correctBoundaryConditions();
                solveVolumePressureIncrement
                (
                    components[k],g,rhoL,rg,psiG,mlFace,mgFace,
                    dp,dfl,dfg,referenceCell,finiteK ? &metalStorage : nullptr
                );
                scalar signedVolume=0,absVolume=0,maxCellResidual=0;
                label worstCell=0;
                forAll(dp,i)
                {
                    if (!std::isfinite(dp[i]) || !std::isfinite(components[k][i]))
                        FatalErrorInFunction << "FS-C08 nonfinite startup diagnostic cell="
                            << i << exit(FatalError);
                    sumDp[i]+=dp[i];
                    const scalar local=components[k][i];
                    signedVolume+=mesh.V()[i]*local;
                    absVolume+=mesh.V()[i]*mag(local);
                    if (mag(local)>maxCellResidual)
                    {
                        maxCellResidual=mag(local);
                        worstCell=i;
                    }
                }
                if (!std::isfinite(signedVolume) || !std::isfinite(absVolume))
                    FatalErrorInFunction << "FS-C08 nonfinite startup volume integral"
                        << exit(FatalError);
                Info<< "FS_C08_STARTUP_PRESSURE_COMPONENT"
                    << " dt_s=" << dt.value()
                    << " source=" << components[k].name()
                    << " minDpCell=" << minCell
                    << " dpAtMinCell_Pa=" << dp[minCell]
                    << " minDp_Pa=" << min(dp).value()
                    << " maxDp_Pa=" << max(dp).value()
                    << " localResidual=" << components[k][minCell]
                    << " signedVolumeIncrement_m3=" << signedVolume
                    << " absoluteVolumeIncrement_m3=" << absVolume
                    << " maxCellVolumeIncrement=" << maxCellResidual
                    << " worstVolumeCell=" << worstCell
                    << " diagnosticOnly=1" << nl;
            }
            scalar pressureClosure=0;
            forAll(dp,i)
            {
                if (!std::isfinite(sumDp[i]) || !std::isfinite(fullDp[i]))
                    FatalErrorInFunction << "FS-C08 nonfinite startup pressure superposition"
                        << exit(FatalError);
                pressureClosure=max(pressureClosure,mag(sumDp[i]-fullDp[i]));
            }
            Info<< "FS_C08_STARTUP_PRESSURE_ATTRIBUTION"
                << " dt_s=" << dt.value()
                << " minDpCell=" << minCell
                << " fullDpAtMinCell_Pa=" << fullDp[minCell]
                << " sumComponentDpAtMinCell_Pa=" << sumDp[minCell]
                << " maxResidualDecompositionError=" << sourceClosure
                << " maxPressureSuperpositionError_Pa=" << pressureClosure
                << " diagnosticOnly=1" << nl;
            // Auxiliary linear acoustic-compliance experiment ONLY.
            // Pure Fe reference, not measured cast-iron K_T:
            // Anderson & Ahrens 1994, doi:10.1029/93JB03158, K_S=109.7 GPa.
            // Sanloup et al. 2004 doi:10.1029/2004GL019526:
            // K_S/K_T=1+alpha*gamma*T, alpha=9e-5, gamma=1.9, T=1811 K.
            // Apply equivalent equilibrium metal volume storage on the
            // frozen operator. No change to the accepted metal EOS.
            const scalar kt=109.7e9/(1+9e-5*1.9*1811);
            for (label trial=0;!finiteK && trial<3;++trial)
            {
                const scalar K=kt*(trial==0 ? 0.5 : (trial==1 ? 1.0 : 2.0));
                const dimensionedScalar modulus("diagnosticBulkModulus",dimPressure,K);
                const volScalarField storage
                (
                    "fsC08DiagnosticMetalStorage",
                    (l/rhoL+mS/rhoS)/(modulus*dt)
                );
                dp=dimensionedScalar(dp.dimensions(),0);
                dp.correctBoundaryConditions();
                solveVolumePressureIncrement
                (
                    residual(),g,rhoL,rg,psiG,mlFace,mgFace,
                    dp,dfl,dfg,referenceCell,&storage
                );
                const volScalarField testDL("fsC08DiagnosticDL",-dt*fvc::div(dfl));
                const volScalarField testDG("fsC08DiagnosticDG",-dt*fvc::div(dfg));
                scalar defect=0, minTrialP=GREAT;
                forAll(dp,i)
                {
                    const scalar balance=residual()[i]+testDL[i]/rhoL[i]
                        +testDG[i]/rg[i]-g[i]*psiG[i]*dp[i]/sqr(rg[i])
                        -dt.value()*storage[i]*dp[i];
                    defect=max(defect,mag(balance));
                    minTrialP=min(minTrialP,p[i]+dp[i]);
                }
                Info<< "FS_C08_STARTUP_COMPLIANCE_DIAGNOSTIC"
                    << " dt_s=" << dt.value()
                    << " bulkModulus_Pa=" << K
                    << " dpAtOriginalMinCell_Pa=" << dp[minCell]
                    << " minDp_Pa=" << min(dp).value()
                    << " maxDp_Pa=" << max(dp).value()
                    << " minLinearTrialPressure_Pa=" << minTrialP
                    << " maxLinearizedVolumeDefect=" << defect
                    << " diagnosticOnly=1" << nl;
            }
            dp=fullDp;
            dfl=fullL;
            dfg=fullG;
        }

        // Uniform damping of all pressure and face mass increments:
        // no cell-local mass clipping, no independent phase scaling.
        // The same factor multiplies both sides of every internal face.
        const volScalarField dl("fsC08ProjectionDL",-dt*fvc::div(dfl));
        const volScalarField dg("fsC08ProjectionDG",-dt*fvc::div(dfg));
        const volScalarField drg("fsC08ProjectionDRhoG",psiG*dp);
        // Audit the actual assembled matrix flux against the local
        // linearized volume equation, including gas EOS. Distinguish
        // a stiff incompressible startup from a wrong FV Jacobian.
        if (iter==0)
        {
            scalar maxLinearDefect=0, maxMetalResidual=0;
            label metalCell=-1, minDpCell=-1;
            scalar minDp=GREAT;
            forAll(l,i)
            {
                const scalar linearDefect=residual()[i]
                    +dl[i]/rhoL[i]+dg[i]/rg[i]
                    -g[i]*drg[i]/sqr(rg[i])
                    -(finiteK ? dt.value()*metalStorage[i]*dp[i] : scalar(0));
                maxLinearDefect=max(maxLinearDefect,mag(linearDefect));
                if (g[i]==0 && l[i]+mS[i]>0
                    && mag(residual()[i])>maxMetalResidual)
                {
                    maxMetalResidual=mag(residual()[i]);
                    metalCell=i;
                }
                if (dp[i]<minDp)
                {
                    minDp=dp[i];
                    minDpCell=i;
                }
            }
            Info<< "FS_C08_VOLUME_JACOBIAN_AUDIT"
                << " dt_s=" << dt.value()
                << " maxLinearizedDefect=" << maxLinearDefect
                << " maxPureMetalResidual=" << maxMetalResidual
                << " pureMetalCell=" << metalCell;
            if (metalCell>=0)
                Info<< " signedMetalResidual=" << residual()[metalCell];
            if (minDpCell>=0)
                Info<< " minDpCell=" << minDpCell
                    << " minDp_Pa=" << minDp
                    << " residualAtMinDp=" << residual()[minDpCell]
                    << " gasMassAtMinDp=" << g[minDpCell]
                    << " metalVolumeAtMinDp="
                    << l[minDpCell]/rhoL[minDpCell]+mS[minDpCell]/rhoS[minDpCell]
                    << " liquidMassIncrementAtMinDp=" << dl[minDpCell];
            Info<< nl;
        }
        bool advanced=false;
        label inadmissibleBacktracks=0, nonDescentBacktracks=0;
        // A finite but tiny donor inventory can make repeated halvings
        // insufficient. Compute the admissible global step directly
        // from the actual conservative mass/pressure increments.
        // Never modify the conserved fields or individual face fluxes.
        scalar step=1;
        label limitingCell=-1;
        word limitingField("none");
        const auto boundStep=[&](scalar value, scalar increment,
                                 label celli, const word& name)
        {
            if (increment<0 && value < -increment)
            {
                const scalar bound=value/(-increment);
                if (bound<step)
                {
                    step=max(scalar(0),scalar(0.99)*bound);
                    limitingCell=celli;
                    limitingField=name;
                }
            }
        };
        forAll(l,i)
        {
            boundStep(l[i],dl[i],i,"liquidMass");
            boundStep(g[i],dg[i],i,"gasMass");
            boundStep(rg[i],drg[i],i,"gasDensity");
            boundStep(p[i],dp[i],i,"pressure");
        }
        if (step<1)
        {
            Info<< "FS_C08_VOLUME_STEP_BOUND"
                << " iteration=" << iter
                << " cell=" << limitingCell
                << " field=" << limitingField
                << " boundStep=" << step;
            if (limitingCell>=0)
            {
                const label i=limitingCell;
                Info<< " liquidMass=" << l[i]
                    << " liquidIncrement=" << dl[i]
                    << " gasMass=" << g[i]
                    << " gasIncrement=" << dg[i]
                    << " gasDensity=" << rg[i]
                    << " gasDensityIncrement=" << drg[i]
                    << " pressure=" << p[i]
                    << " pressureIncrement=" << dp[i];
            }
            Info<< nl;
        }
        if (step<=0)
        {
            Info<< "FS_C08_VOLUME_PROJECTION_REJECTED"
                << " reason=zero_admissible_step"
                << " maxResidual=" << norm << nl;
            return false;
        }
        for (label back=0;back<maxBacktracks;++back,step*=0.5)
        {
            const volScalarField lc("fsC08ProjectionCandidateL",l+step*dl);
            const volScalarField gc("fsC08ProjectionCandidateG",g+step*dg);
            const volScalarField rc("fsC08ProjectionCandidateRhoG",rg+step*drg);
            const volScalarField pc("fsC08ProjectionCandidateP",p+step*dp);
            volScalarField rlc("fsC08CandidateRhoL",rhoL);
            volScalarField rsc("fsC08CandidateRhoS",rhoS);
            if (finiteK)
            {
                forAll(rlc,i)
                {
                    // Re-evaluate from the fixed-T input reference to
                    // avoid accumulating roundoff over Newton steps.
                    const scalar scale=std::exp((pc[i]-pressure[i])/metalBulkModulusPa);
                    rlc[i]=initialRhoL[i]*scale;
                    rsc[i]=initialRhoS[i]*scale;
                }
                rlc.correctBoundaryConditions();
                rsc.correctBoundaryConditions();
            }
            if (!admissibleTrial(lc,mS,gc,rlc,rsc,rc,pc,false))
            {
                ++inadmissibleBacktracks;
                continue;
            }
            const tmp<volScalarField> candidate=
                trialVolumeResidual(lc,mS,gc,rlc,rsc,rc);
            const scalar nextNorm=residualNorm(candidate());
            if (nextNorm>=norm && nextNorm>tolerance)
            {
                ++nonDescentBacktracks;
                continue;
            }
            Info<< "FS_C08_VOLUME_PROJECTION_ITER"
                << " iteration=" << iter
                << " residualBefore=" << norm
                << " residualAfter=" << nextNorm
                << " acceptedStep=" << step
                << " inadmissibleBacktracks=" << inadmissibleBacktracks
                << " nonDescentBacktracks=" << nonDescentBacktracks << nl;
            l=lc; g=gc; rg=rc; p=pc;
            rhoL=rlc; rhoS=rsc;
            fl+=step*dfl; fg+=step*dfg;
            advanced=true;
            break;
        }
        if (!advanced)
        {
            Info<< "FS_C08_VOLUME_PROJECTION_REJECTED"
                << " reason=no_admissible_descent"
                << " iteration=" << iter
                << " maxResidual=" << norm
                << " inadmissibleBacktracks=" << inadmissibleBacktracks
                << " nonDescentBacktracks=" << nonDescentBacktracks
                << " minLiquidMass=" << min(l).value()
                << " minGasMass=" << min(g).value()
                << " minGasDensity=" << min(rg).value()
                << " minPressure=" << min(p).value()
                << " dpMin=" << min(dp).value()
                << " dpMax=" << max(dp).value() << nl;
            return false;
        }
    }
    Info<< "FS_C08_VOLUME_PROJECTION_REJECTED"
        << " reason=iteration_limit" << nl;
    return false;
}

}} // namespace Foam::fsC08
