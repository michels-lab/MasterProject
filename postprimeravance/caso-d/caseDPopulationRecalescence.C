// Case D population: candidate for OpenFOAM Foundation 14 solid module only.
#include "fvModel.H"
#include "fvMesh.H"
#include "fvMatrices.H"
#include "solidThermo.H"
#include "volFields.H"
#include "zeroGradientFvPatchFields.H"
#include "addToRunTimeSelectionTable.H"
#include "Pstream.H"
#include "populationKinetics.H"
#include "PtrList.H"
#include <vector>

namespace Foam { namespace fv {
class caseDPopulationRecalescence : public fvModel
{
    caseDPopulation::Parameters params_;
    scalar rhoRef_, dtLimit_;
    mutable PtrList<volScalarField> moments_;
    mutable volScalarField gamma_, eutectic_, alpha_, latentRate_;
    mutable label lastIndex_;

    const solidThermo& thermo() const
    {
        return mesh().lookupObject<solidThermo>(physicalProperties::typeName);
    }
    static caseDPopulation::Phase phase(const dictionary& d)
    {
        return {d.lookup<scalar>("equilibriumK"),d.lookup<scalar>("sitesM3"),d.lookup<scalar>("barrierK"),
                d.lookup<scalar>("growth"),d.lookup<scalar>("exponent"),d.lookup<scalar>("latentJkg"),d.lookup<scalar>("capacity")};
    }
    caseDPopulation::State state(label cell) const
    {
        caseDPopulation::State s{};
        for(int i=0;i<2;i++) for(int j=0;j<4;j++) s[i][j]=moments_[i*4+j][cell];
        return s;
    }
    void update() const
    {
        const label index=mesh().time().timeIndex();
        if (index==lastIndex_) return;
        const scalar dt=mesh().time().deltaTValue();
        if (index!=lastIndex_+1 || !caseDPopulation::finite(dt) || dt<=0 || dt>dtLimit_*(1+1e-10))
        {
            FatalErrorInFunction<<"Case D requires consecutive explicit time steps within dtLimit"<<exit(FatalError);
        }
        const volScalarField& T=thermo().T().oldTime();
        // Stage every cell before changing any persistent field.
        std::vector<caseDPopulation::Step> staged(mesh().nCells());
        forAll(gamma_,i)
        {
            try {
                staged[i]=caseDPopulation::advance(params_,state(i),T[i],dt);
            } catch(const std::exception& e) {
                FatalErrorInFunction<<"Case D population cell "<<i<<": "<<e.what()<<exit(FatalError);
            }
        }
        forAll(gamma_,i)
        {
            const auto& s=staged[i];
            for(int p=0;p<2;p++) for(int j=0;j<4;j++) moments_[p*4+j][i]=s.state[p][j];
            gamma_[i]=s.fraction[0]; eutectic_[i]=s.fraction[1];
            alpha_[i]=max(scalar(0),scalar(1)-gamma_[i]-eutectic_[i]); latentRate_[i]=s.releasedJkg/dt;
        }
        forAll(moments_,i) moments_[i].correctBoundaryConditions();
        gamma_.correctBoundaryConditions(); eutectic_.correctBoundaryConditions();
        alpha_.correctBoundaryConditions(); latentRate_.correctBoundaryConditions();
        lastIndex_=index;
    }
public:
    TypeName("caseDPopulationRecalescence");
    caseDPopulationRecalescence(const word& name,const word& modelType,const fvMesh& mesh,const dictionary& dict)
    :
        fvModel(name,modelType,mesh,dict),
        params_{{phase(coeffs(dict).subDict("gamma")),phase(coeffs(dict).subDict("eutectic"))}},
        rhoRef_(coeffs(dict).lookup<scalar>("rhoRef")),
        dtLimit_(coeffs(dict).lookup<scalar>("dtLimit")),
        moments_(8),
        gamma_(IOobject(name+":fGamma",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless,0),zeroGradientFvPatchScalarField::typeName),
        eutectic_(IOobject(name+":fEutectic",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless,0),zeroGradientFvPatchScalarField::typeName),
        alpha_(IOobject(name+":alpha1",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless,1),zeroGradientFvPatchScalarField::typeName),
        latentRate_(IOobject(name+":latentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        lastIndex_(mesh.time().timeIndex())
    {
        if (Pstream::parRun() || mesh.moving() || !caseDPopulation::finite(rhoRef_) || rhoRef_<=0 ||
            !caseDPopulation::finite(dtLimit_) || dtLimit_<=0)
        {
            FatalErrorInFunction<<"D0 supports serial stationary constant-density solid only; invalid fields or parameters"<<exit(FatalError);
        }
        for(int p=0;p<2;p++) for(int j=0;j<4;j++) {
            const word fieldName(name+(p==0?":gammaM":":eutecticM")+Foam::name(j));
            moments_.set(p*4+j,new volScalarField(IOobject(fieldName,mesh.time().name(),mesh,
                IOobject::MUST_READ,IOobject::AUTO_WRITE),mesh));
            if(moments_[p*4+j].dimensions()!=dimensionSet(0,j-3,0,0,0,0,0))
                FatalErrorInFunction<<"Invalid moment dimensions: "<<fieldName<<exit(FatalError);
        }
        const volScalarField& T=thermo().T();
        T.oldTime();
        try {
            forAll(gamma_,i) {
                auto s=caseDPopulation::advance(params_,state(i),T[i],0);
                gamma_[i]=s.fraction[0]; eutectic_[i]=s.fraction[1];
                alpha_[i]=max(scalar(0),scalar(1)-gamma_[i]-eutectic_[i]);
            }
        } catch(const std::exception& e) {
            FatalErrorInFunction<<e.what()<<exit(FatalError);
        }
        gamma_.correctBoundaryConditions(); eutectic_.correctBoundaryConditions();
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
            if (!caseDPopulation::finite(rho[i]) || mag(rho[i]-rhoRef_)>1e-9*rhoRef_)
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
defineTypeNameAndDebug(caseDPopulationRecalescence,0);
addToRunTimeSelectionTable(fvModel,caseDPopulationRecalescence,dictionary);
}}
