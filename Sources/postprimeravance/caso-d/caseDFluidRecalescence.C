// D5 CANDIDATE: stationary, serial, closed fixed-density fluid; not production qualified.
#include "fvModel.H"
#include "fvMesh.H"
#include "fvSchemes.H"
#include "fvMatrices.H"
#include "fluidThermo.H"
#include "surfaceFields.H"
#include "volFields.H"
#include "zeroGradientFvPatchFields.H"
#include "addToRunTimeSelectionTable.H"
#include "Pstream.H"
#include "ITstream.H"
#include "PtrList.H"
#include "fluidTransport.H"
namespace Foam { namespace fv {
class caseDFluidRecalescence : public fvModel
{
    caseDFluid::Parameters params_;
    scalar rhoRef_, dtLimit_, Cu_, epsilon_;
    mutable PtrList<volScalarField> states_;
    mutable volScalarField alpha_, latentRate_, gammaLatentRate_, eutecticLatentRate_, dragRateUsed_;
    mutable surfaceScalarField energyPhi_;
    mutable label index_;
    mutable std::vector<caseDFluid::Vec> start_;
    mutable std::vector<double> startT_;
    const fluidThermo& thermo() const
    {return mesh().lookupObject<fluidThermo>(physicalProperties::typeName);}
    static caseDFluid::Phase phase(const dictionary& d)
    {
        return {d.lookup<scalar>("equilibriumK"),d.lookup<scalar>("sitesM3"),
                d.lookup<scalar>("barrierK"),d.lookup<scalar>("growth"),d.lookup<scalar>("exponent"),
                d.lookup<scalar>("latentJkg"),d.lookup<scalar>("capacity")};
    }
    void density(const volScalarField& rho) const
    {
        if(rho.dimensions()!=dimDensity) FatalErrorInFunction<<"D5 requires mass density"<<exit(FatalError);
        forAll(rho,i)
            if(!std::isfinite(rho[i])||mag(rho[i]-rhoRef_)>1e-12*rhoRef_)
                FatalErrorInFunction<<"D5 rejects variable density"<<exit(FatalError);
    }
    void schemes(const volScalarField& rho,const volScalarField& he,const surfaceScalarField& phi) const
    {
        // The graph uses the same backward Euler and first-order upwind operator
        // as the sensible-energy equation. Reject mismatched schemes, not merely warn.
        ITstream ddt(mesh().schemes().ddt("ddt("+rho.name()+','+he.name()+')'));
        ITstream div(mesh().schemes().div("div("+phi.name()+','+he.name()+')'));
        word a,b,c;
        if(ddt.nRemainingTokens()!=1||div.nRemainingTokens()!=2)
            FatalErrorInFunction<<"D5 requires Euler and Gauss upwind sensible energy"<<exit(FatalError);
        ddt>>a;div>>b>>c;
        if(a!="Euler"||b!="Gauss"||c!="upwind")
            FatalErrorInFunction<<"D5 requires Euler and Gauss upwind sensible energy"<<exit(FatalError);
    }
    caseDFluid::Vec cell(label i,scalar sensible) const
    {
        caseDFluid::Vec v{};
        for(int j=0;j<10;j++)v[j]=states_[j][i];
        v[10]=sensible-caseDFluid::latentInventory(params_,v);
        return v;
    }
    void update(const volScalarField& rho,const volScalarField& he) const
    {
        const label now=mesh().time().timeIndex();
        const scalar dt=mesh().time().deltaTValue();
        if(!std::isfinite(dt)||dt<=0||dt>dtLimit_*(1+1e-10)||now<index_||now>index_+1)
            FatalErrorInFunction<<"D5 invalid time index or time step"<<exit(FatalError);
        const auto& phi=mesh().lookupObject<surfaceScalarField>("phi");
        if(phi.dimensions()!=dimMass/dimTime)
            FatalErrorInFunction<<"D5 requires mass flux phi [kg/s]"<<exit(FatalError);
        schemes(rho,he,phi);
        // Deliberately reject cyclic/processor/open boundaries until conservative
        // coupled patch transport has its own native verification.
        forAll(phi.boundaryField(),p)
        {
            if(phi.boundaryField()[p].coupled())
                FatalErrorInFunction<<"D5 coupled flow patches unsupported"<<exit(FatalError);
            forAll(phi.boundaryField()[p],f)
                if(phi.boundaryField()[p][f]!=0)
                    FatalErrorInFunction<<"D5 requires zero boundary mass flux"<<exit(FatalError);
        }
        if(now==index_+1)
        {
            const auto& oldT=thermo().T().oldTime();
            const auto& oldHe=he.oldTime();
            forAll(rho,i){start_[i]=cell(i,oldHe[i]);startT_[i]=oldT[i];}
            index_=now;
        }
        else if(start_.empty()||startT_.empty())
            FatalErrorInFunction<<"D5 has no previous-time snapshot"<<exit(FatalError);
        caseDFluid::Graph g;
        g.mass.resize(mesh().nCells());
        forAll(rho,i)g.mass[i]=rhoRef_*mesh().V()[i];
        const auto& owner=mesh().owner();
        const auto& neighbour=mesh().neighbour();
        if(owner.size()!=phi.primitiveField().size()||neighbour.size()!=owner.size())
            FatalErrorInFunction<<"D5 internal face addressing mismatch"<<exit(FatalError);
        g.faces.reserve(owner.size());
        forAll(owner,i)g.faces.push_back({std::size_t(owner[i]),std::size_t(neighbour[i]),phi[i]});
        try
        {
            // On each outer correction, repeat from the SAME time-level state,
            // using the current mass flux. The graph H entry is a diagnostic
            // transport only; the native solver owns actual sensible energy.
            const auto next=caseDFluid::step(params_,g,start_,startT_,dt);
            // Persist the actual flux used by this energy assembly, not the
            // subsequently pressure-corrected phi written by the solver.
            energyPhi_.primitiveFieldRef()=phi.primitiveField();
            forAll(rho,i)
            {
                for(int j=0;j<10;j++)states_[j][i]=next.cells[i][j];
                alpha_[i]=min(scalar(1),max(scalar(0),scalar(1)-states_[8][i]-states_[9][i]));
                latentRate_[i]=next.heatJkg[i]/dt;
                gammaLatentRate_[i]=next.phaseHeatJkg[i][0]/dt;
                eutecticLatentRate_[i]=next.phaseHeatJkg[i][1]/dt;
            }
        }
        catch(const std::exception& e){FatalErrorInFunction<<"D5 conservative transport: "<<e.what()<<exit(FatalError);}
        forAll(states_,j)states_[j].correctBoundaryConditions();
        alpha_.correctBoundaryConditions();latentRate_.correctBoundaryConditions();
        gammaLatentRate_.correctBoundaryConditions();eutecticLatentRate_.correctBoundaryConditions();
    }
public:
    TypeName("caseDFluidRecalescence");
    caseDFluidRecalescence(const word& name,const word& modelType,const fvMesh& mesh,const dictionary& dict)
    :
        fvModel(name,modelType,mesh,dict),
        params_{{phase(coeffs(dict).subDict("gamma")),phase(coeffs(dict).subDict("eutectic"))}},
        rhoRef_(coeffs(dict).lookup<scalar>("rhoRef")),
        dtLimit_(coeffs(dict).lookup<scalar>("dtLimit")),
        Cu_(coeffs(dict).lookup<scalar>("Cu")),
        epsilon_(coeffs(dict).lookup<scalar>("epsilon")),
        states_(10),
        alpha_(IOobject(name+":alpha1",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless,1),zeroGradientFvPatchScalarField::typeName),
        latentRate_(IOobject(name+":latentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        gammaLatentRate_(IOobject(name+":gammaLatentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        eutecticLatentRate_(IOobject(name+":eutecticLatentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        dragRateUsed_(IOobject(name+":dragRateUsed",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimless/dimTime,0),zeroGradientFvPatchScalarField::typeName),
        energyPhi_(IOobject(name+":energyPhi",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),
            mesh,dimensionedScalar(dimMass/dimTime,0)),
        index_(mesh.time().timeIndex())
    {
        if(Pstream::parRun()||mesh.moving()||!std::isfinite(rhoRef_)||rhoRef_<=0||
           !std::isfinite(dtLimit_)||dtLimit_<=0)
            FatalErrorInFunction<<"D5 only supports serial stationary constant density"<<exit(FatalError);
        for(int j=0;j<10;j++)
        {
            const word suffix=j<8?word((j<4?"gammaM":"eutecticM")+Foam::name(j%4)):word(j==8?"fGamma":"fEutectic");
            const word fieldName(name+":"+suffix);
            states_.set(j,new volScalarField(IOobject(fieldName,mesh.time().name(),mesh,IOobject::MUST_READ,IOobject::AUTO_WRITE),mesh));
            const dimensionSet dims(0,j<8?j%4-3:0,0,0,0,0,0);
            if(states_[j].dimensions()!=dims)
                FatalErrorInFunction<<"D5 wrong state dimensions "<<fieldName<<exit(FatalError);
        }
        const auto& T=thermo().T();const auto& he=thermo().he();
        T.oldTime();he.oldTime();
        try
        {
            caseDFluid::drag(0,Cu_,epsilon_);
            if(params_[0].equilibriumK<=params_[1].equilibriumK||std::abs(params_[0].capacity+params_[1].capacity-1)>1e-12)
                throw std::invalid_argument("invalid phase ordering/capacity");
            forAll(T,i)
            {
                caseDFluid::check(params_,cell(i,he[i]));
                alpha_[i]=min(scalar(1),max(scalar(0),scalar(1)-states_[8][i]-states_[9][i]));
            }
        }
        catch(const std::exception& e){FatalErrorInFunction<<e.what()<<exit(FatalError);}
        alpha_.correctBoundaryConditions();
    }
    wordList addSupFields() const override{return wordList({"U",thermo().he().name()});}
    scalar maxDeltaT() const override{return dtLimit_;}
    void addSup(const volScalarField& rho,const volScalarField& he,fvMatrix<scalar>& eqn) const override
    {
        density(rho);
        if(he.name()!=thermo().he().name()||he.dimensions()!=dimEnergy/dimMass)
            FatalErrorInFunction<<"D5 requires sensible specific energy"<<exit(FatalError);
        if(mesh().time().timeIndex()==index_+1)
        {
            start_.resize(mesh().nCells());startT_.resize(mesh().nCells());
        }
        update(rho,he);
        eqn += rho*latentRate_;
    }
    void addSup(const volScalarField& rho,const volVectorField& U,fvMatrix<vector>& eqn) const override
    {
        density(rho);
        if(U.name()!="U"||U.dimensions()!=dimVelocity)
            FatalErrorInFunction<<"D5 requires velocity U"<<exit(FatalError);
        // The momentum predictor sees last available phase iterate. Negative
        // diagonal in fvModels source gives positive implicit damping on LHS.
        // No additional buoyancy; native fluid owns g and pressure coupling.
        forAll(U,i)
        {
            dragRateUsed_[i]=caseDFluid::drag(alpha_[i],Cu_,epsilon_);
            eqn.diag()[i]-=mesh().V()[i]*rho[i]*dragRateUsed_[i];
        }
        dragRateUsed_.correctBoundaryConditions();
    }
    bool movePoints() override
    {
        if(mesh().moving()) FatalErrorInFunction<<"D5 rejects mesh motion"<<exit(FatalError);
        return true;
    }
    void topoChange(const polyTopoChangeMap&) override{FatalErrorInFunction<<"D5 rejects topology change"<<exit(FatalError);}
    void mapMesh(const polyMeshMap&) override{FatalErrorInFunction<<"D5 rejects mesh mapping"<<exit(FatalError);}
    void distribute(const polyDistributionMap&) override{FatalErrorInFunction<<"D5 rejects redistribution"<<exit(FatalError);}
    bool read(const dictionary&) override{FatalErrorInFunction<<"D5 rejects runtime parameter changes"<<exit(FatalError);return false;}
};
defineTypeNameAndDebug(caseDFluidRecalescence,0);
addToRunTimeSelectionTable(fvModel,caseDFluidRecalescence,dictionary);
}}
