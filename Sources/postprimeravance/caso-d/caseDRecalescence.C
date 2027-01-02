// Case D D0: candidate for OpenFOAM Foundation 14 solid module only.
#include "fvModel.H"
#include "fvMesh.H"
#include "fvMatrices.H"
#include "solidThermo.H"
#include "volFields.H"
#include "zeroGradientFvPatchFields.H"
#include "addToRunTimeSelectionTable.H"
#include "Pstream.H"
#include "kinetics.H"

namespace Foam { namespace fv {
class caseDRecalescence : public fvModel
{
    caseD::Parameters params_;
    scalar rhoRef_, dtLimit_;
    mutable volScalarField gamma_, eutectic_, alpha_, latentRate_;
    mutable label lastIndex_;

    const solidThermo& thermo() const
    {
        return mesh().lookupObject<solidThermo>(physicalProperties::typeName);
    }
    static caseD::Phase phase(const dictionary& d)
    {
        return {d.lookup<scalar>("equilibriumK"),d.lookup<scalar>("nucleationUndercoolingK"),
                d.lookup<scalar>("k"),d.lookup<scalar>("exponent"),d.lookup<scalar>("latentJkg")};
    }
    void update() const
    {
        const label index=mesh().time().timeIndex();
        if (index==lastIndex_) return;
        const scalar dt=mesh().time().deltaTValue();
        if (index!=lastIndex_+1 || !caseD::finite(dt) || dt<=0 || dt>dtLimit_*(1+1e-10))
        {
            FatalErrorInFunction<<"Case D requires consecutive explicit time steps within dtLimit"<<exit(FatalError);
        }
        const volScalarField& T=thermo().T().oldTime();
        // Stage every cell before changing any persistent field.
        scalarField ng(mesh().nCells()), ne(mesh().nCells()), heat(mesh().nCells());
        forAll(ng,i)
        {
            try {
                auto s=caseD::advance(params_,{gamma_[i],eutectic_[i]},T[i],dt);
                ng[i]=s.state.gamma; ne[i]=s.state.eutectic; heat[i]=s.releasedJkg/dt;
            } catch(const std::exception& e) {
                FatalErrorInFunction<<"Case D cell "<<i<<": "<<e.what()<<exit(FatalError);
            }
        }
        forAll(ng,i)
        {
            gamma_[i]=ng[i]; eutectic_[i]=ne[i];
            alpha_[i]=max(scalar(0),scalar(1)-ng[i]-ne[i]); latentRate_[i]=heat[i];
        }
        gamma_.correctBoundaryConditions(); eutectic_.correctBoundaryConditions();
        alpha_.correctBoundaryConditions(); latentRate_.correctBoundaryConditions();
        lastIndex_=index;
    }
public:
    TypeName("caseDRecalescence");
    caseDRecalescence(const word& name,const word& modelType,const fvMesh& mesh,const dictionary& dict)
    :
        fvModel(name,modelType,mesh,dict),
        params_{phase(coeffs(dict).subDict("gamma")),phase(coeffs(dict).subDict("eutectic")),
            coeffs(dict).lookup<scalar>("gammaCapacity")},
        rhoRef_(coeffs(dict).lookup<scalar>("rhoRef")),
        dtLimit_(coeffs(dict).lookup<scalar>("dtLimit")),
        gamma_(IOobject(name+":fGamma",mesh.time().name(),mesh,IOobject::MUST_READ,IOobject::AUTO_WRITE),mesh),
        eutectic_(IOobject(name+":fEutectic",mesh.time().name(),mesh,IOobject::MUST_READ,IOobject::AUTO_WRITE),mesh),
        alpha_(IOobject(name+":alpha1",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless,1),zeroGradientFvPatchScalarField::typeName),
        latentRate_(IOobject(name+":latentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        lastIndex_(mesh.time().timeIndex())
    {
        if (Pstream::parRun() || mesh.moving() || !caseD::finite(rhoRef_) || rhoRef_<=0 ||
            !caseD::finite(dtLimit_) || dtLimit_<=0 ||
            gamma_.dimensions()!=dimless || eutectic_.dimensions()!=dimless)
        {
            FatalErrorInFunction<<"D0 supports serial stationary constant-density solid only; invalid fields or parameters"<<exit(FatalError);
        }
        const volScalarField& T=thermo().T();
        T.oldTime();
        try {
            caseD::validate(params_);
            forAll(gamma_,i) {
                caseD::advance(params_,{gamma_[i],eutectic_[i]},T[i],0);
                alpha_[i]=max(scalar(0),scalar(1)-gamma_[i]-eutectic_[i]);
            }
        } catch(const std::exception& e) {
            FatalErrorInFunction<<e.what()<<exit(FatalError);
        }
        alpha_.correctBoundaryConditions();
    }
    wordList addSupFields() const override {return wordList({thermo().he().name()});}
    scalar maxDeltaT() const override {return dtLimit_;}
    void addSup(const volScalarField& rho,const volScalarField& he,fvMatrix<scalar>& eqn) const override
    {
        if (he.name()!=thermo().he().name() || he.dimensions()!=dimEnergy/dimMass)
        {
            FatalErrorInFunction<<"Case D requires sensible specific enthalpy/internal energy"<<exit(FatalError);
        }
        forAll(rho,i)
        {
            if (!caseD::finite(rho[i]) || mag(rho[i]-rhoRef_)>1e-9*rhoRef_)
                FatalErrorInFunction<<"Case D D0 rejects variable density"<<exit(FatalError);
        }
        update();
        eqn += rho*latentRate_;
    }
    bool movePoints() override
    {
        if(mesh().moving()) FatalErrorInFunction<<"Case D rejects moving mesh"<<exit(FatalError);
        return true;
    }
    void topoChange(const polyTopoChangeMap&) override {FatalErrorInFunction<<"Case D rejects topology change"<<exit(FatalError);}
    void mapMesh(const polyMeshMap&) override {FatalErrorInFunction<<"Case D rejects mesh mapping"<<exit(FatalError);}
    void distribute(const polyDistributionMap&) override {FatalErrorInFunction<<"Case D rejects redistribution"<<exit(FatalError);}
    bool read(const dictionary&) override {FatalErrorInFunction<<"Case D parameters cannot change during a run"<<exit(FatalError);return false;}
};
defineTypeNameAndDebug(caseDRecalescence,0);
addToRunTimeSelectionTable(fvModel,caseDRecalescence,dictionary);
}}
