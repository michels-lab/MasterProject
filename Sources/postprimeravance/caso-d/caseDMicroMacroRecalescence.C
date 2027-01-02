// Independent M3 candidate: stationary serial fixed-density solid only.
// No flow, no carbon transport, no simultaneous solidificationMelting.
#include "fvModel.H"
#include "fvMesh.H"
#include "fvMatrices.H"
#include "solidThermo.H"
#include "volFields.H"
#include "zeroGradientFvPatchFields.H"
#include "addToRunTimeSelectionTable.H"
#include "Pstream.H"
#include "PtrList.H"
#include "metallurgy/phaseDiagram.H"
#include "FixedList.H"
#include <memory>
#include <vector>
namespace Foam { namespace fv {
class caseDMicroMacroRecalescence : public fvModel
{
    metallurgy::Material p_;
    scalar rhoRef_,dtLimit_,nominalSi_;
    std::unique_ptr<metallurgy::PhaseDiagram> diagram_;
    mutable PtrList<volScalarField> fields_;
    mutable volScalarField latent_,gammaHeat_,eutecticHeat_,alpha_;
    mutable label last_;
    const solidThermo& thermo() const {return mesh().lookupObject<solidThermo>(physicalProperties::typeName);}
    static metallurgy::Growth growth(const dictionary& d){
        return {d.lookup<scalar>("sites"),d.lookup<scalar>("barrier"),d.lookup<scalar>("mu"),d.lookup<scalar>("exponent")};
    }
    static metallurgy::Material material(const dictionary& d){
        return {d.lookup<scalar>("cp"),d.lookup<scalar>("carbon0"),d.lookup<scalar>("carbonEutectic"),
            d.lookup<scalar>("partitionPrimary"),d.lookup<scalar>("partitionEutectic"),d.lookup<scalar>("eutecticK"),
            d.lookup<scalar>("liquidusSlope"),d.lookup<scalar>("eutecticBand"),d.lookup<scalar>("latentPrimary"),
            d.lookup<scalar>("latentEutectic"),growth(d.subDict("primary")),growth(d.subDict("eutectic"))};
    }
    metallurgy::MicroState state(label i) const {
        metallurgy::MicroState s;
        s.liquid=fields_[0][i];s.primary=fields_[1][i];s.eutecticAustenite=fields_[2][i];s.graphite=fields_[3][i];
        s.carbonLiquid=fields_[4][i];s.carbonPrimary=fields_[5][i];s.carbonEutecticAustenite=fields_[6][i];
        for(int j=0;j<4;j++){s.primaryMoments[j]=fields_[7+j][i];s.eutecticMoments[j]=fields_[11+j][i];}
        return s;
    }
    void store(label i,const metallurgy::MicroState& s) const {
        fields_[0][i]=s.liquid;fields_[1][i]=s.primary;fields_[2][i]=s.eutecticAustenite;fields_[3][i]=s.graphite;
        fields_[4][i]=s.carbonLiquid;fields_[5][i]=s.carbonPrimary;fields_[6][i]=s.carbonEutecticAustenite;
        for(int j=0;j<4;j++){fields_[7+j][i]=s.primaryMoments[j];fields_[11+j][i]=s.eutecticMoments[j];}
        alpha_[i]=s.liquid;
    }
    void update() const {
        const label index=mesh().time().timeIndex();if(index==last_)return;
        const scalar dt=mesh().time().deltaTValue();
        if(index!=last_+1||!metallurgy::finite(dt)||dt<=0||dt>dtLimit_*(1+1e-10))
            FatalErrorInFunction<<"M3 requires consecutive steps within dtLimit"<<exit(FatalError);
        const auto& T=thermo().T().oldTime();
        std::vector<metallurgy::Reaction> next(mesh().nCells());
        forAll(alpha_,i){
            try{next[i]=diagram_?metallurgy::reactV2(p_,*diagram_,nominalSi_,state(i),T[i],dt):metallurgy::react(p_,state(i),T[i],dt);}
            catch(const std::exception& e){FatalErrorInFunction<<"M3 cell "<<i<<": "<<e.what()<<exit(FatalError);}
        }
        forAll(alpha_,i){
            store(i,next[i].state);gammaHeat_[i]=next[i].primaryHeat/dt;eutecticHeat_[i]=next[i].eutecticHeat/dt;
            latent_[i]=gammaHeat_[i]+eutecticHeat_[i];
        }
        forAll(fields_,i)fields_[i].correctBoundaryConditions();
        alpha_.correctBoundaryConditions();latent_.correctBoundaryConditions();gammaHeat_.correctBoundaryConditions();eutecticHeat_.correctBoundaryConditions();
        last_=index;
    }
public:
    TypeName("caseDMicroMacroRecalescence");
    caseDMicroMacroRecalescence(const word& name,const word& modelType,const fvMesh& mesh,const dictionary& dict)
    :fvModel(name,modelType,mesh,dict),
     p_(material(coeffs(dict))),rhoRef_(coeffs(dict).lookup<scalar>("rhoRef")),dtLimit_(coeffs(dict).lookup<scalar>("dtLimit")),
     nominalSi_(0),diagram_(nullptr),fields_(15),
     latent_(IOobject(name+":latentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
     gammaHeat_(IOobject(name+":gammaLatentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
     eutecticHeat_(IOobject(name+":eutecticLatentRate",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),mesh,dimensionedScalar(dimEnergy/dimMass/dimTime,0),zeroGradientFvPatchScalarField::typeName),
     alpha_(IOobject(name+":alpha1",mesh.time().name(),mesh,IOobject::NO_READ,IOobject::AUTO_WRITE),mesh,dimensionedScalar(dimless,1),zeroGradientFvPatchScalarField::typeName),last_(mesh.time().timeIndex())
    {
        if(Pstream::parRun()||mesh.moving()||!metallurgy::finite(rhoRef_)||rhoRef_<=0||!metallurgy::finite(dtLimit_)||dtLimit_<=0)
            FatalErrorInFunction<<"M3 supports stationary serial fixed-density solid only"<<exit(FatalError);
        const wordList labels({"fLiquid","fGammaPrimary","fGammaEutectic","fGraphite","carbonLiquid","carbonPrimary","carbonEutecticAustenite",
            "primaryM0","primaryM1","primaryM2","primaryM3","eutecticM0","eutecticM1","eutecticM2","eutecticM3"});
        forAll(labels,j){
            fields_.set(j,new volScalarField(IOobject(name+":"+labels[j],mesh.time().name(),mesh,IOobject::MUST_READ,IOobject::AUTO_WRITE),mesh));
            const dimensionSet dims(0,j<7?0:(j-7)%4-3,0,0,0,0,0);
            if(fields_[j].dimensions()!=dims)FatalErrorInFunction<<"M3 field dimensions "<<labels[j]<<exit(FatalError);
        }
        if(coeffs(dict).found("phaseDiagram")){
            const auto& d=coeffs(dict).subDict("phaseDiagram");
            nominalSi_=d.lookup<scalar>("nominalSi");
            const List<FixedList<scalar,4>> input(d.lookup("rows"));
            std::vector<metallurgy::EquilibriumRow> rows;
            for(const auto& r:input)rows.push_back({r[0],r[1],r[2],r[3]});
            try{
                diagram_.reset(new metallurgy::PhaseDiagram(nominalSi_,p_.eutecticK,rows,d.lookup<word>("provenance").c_str()));
                metallurgy::require(diagram_->eutecticCarbon()==p_.carbonEutectic,"diagram endpoint mismatch");
                diagram_->at(p_.carbon0,nominalSi_);
            }catch(const std::exception& e){FatalErrorInFunction<<e.what()<<exit(FatalError);}
        }
        thermo().T().oldTime();
        try{metallurgy::validate(p_);forAll(alpha_,i){auto s=state(i);metallurgy::check(p_,s);alpha_[i]=s.liquid;}}
        catch(const std::exception& e){FatalErrorInFunction<<e.what()<<exit(FatalError);}
        alpha_.correctBoundaryConditions();
    }
    wordList addSupFields() const override{return wordList({thermo().he().name()});}
    scalar maxDeltaT() const override{return dtLimit_;}
    void addSup(const volScalarField& rho,const volScalarField& he,fvMatrix<scalar>& eqn) const override{
        if(he.name()!=thermo().he().name()||he.dimensions()!=dimEnergy/dimMass)
            FatalErrorInFunction<<"M3 requires sensible specific energy"<<exit(FatalError);
        forAll(rho,i)if(!metallurgy::finite(rho[i])||mag(rho[i]-rhoRef_)>1e-9*rhoRef_)
            FatalErrorInFunction<<"M3 rejects variable density"<<exit(FatalError);
        update();eqn+=rho*latent_;
    }
    bool movePoints() override {if(mesh().moving())FatalErrorInFunction<<"M3 rejects moving mesh"<<exit(FatalError);return true;}
    void topoChange(const polyTopoChangeMap&) override{FatalErrorInFunction<<"M3 rejects topology change"<<exit(FatalError);}
    void mapMesh(const polyMeshMap&) override{FatalErrorInFunction<<"M3 rejects mesh mapping"<<exit(FatalError);}
    void distribute(const polyDistributionMap&) override{FatalErrorInFunction<<"M3 rejects redistribution"<<exit(FatalError);}
    bool read(const dictionary&) override{FatalErrorInFunction<<"M3 parameters immutable"<<exit(FatalError);return false;}
};
defineTypeNameAndDebug(caseDMicroMacroRecalescence,0);
addToRunTimeSelectionTable(fvModel,caseDMicroMacroRecalescence,dictionary);
}}
