#ifndef MASTERPROJECT_METALLURGY_MODELS_H
#define MASTERPROJECT_METALLURGY_MODELS_H
#include "microMacro.H"
#include "../fluidTransport.H"
#include <vector>
#include <string>
#include <ostream>
#include <istream>
#include <iomanip>
#include <limits>
namespace metallurgy {
enum class Model { control, M0, M1, M2, M3 };
inline const char* name(Model m){
    switch(m){case Model::control:return "control";case Model::M0:return "M0";case Model::M1:return "M1";case Model::M2:return "M2";case Model::M3:return "M3";}
    throw std::invalid_argument("unknown model");
}
inline constexpr double totalL=216000.;
struct TableRow {double T,H,solid;};
class Table {
    std::vector<TableRow> rows_;
public:
    explicit Table(std::vector<TableRow> rows):rows_(std::move(rows)){
        require(rows_.size()>=2,"enthalpy table needs two rows");
        for(std::size_t i=0;i<rows_.size();i++){
            auto r=rows_[i];require(finite(r.T)&&r.T>0&&finite(r.H)&&finite(r.solid)&&r.solid>=0&&r.solid<=1,"invalid table row");
            if(i){auto a=rows_[i-1];require(a.T<r.T&&a.H<r.H&&a.solid>=r.solid,"nonmonotone enthalpy table");}
        }
    }
    TableRow inverse(double H)const{
        require(finite(H)&&H>=rows_.front().H&&H<=rows_.back().H,"enthalpy outside table; no extrapolation");
        for(std::size_t i=1;i<rows_.size();i++)if(H<=rows_[i].H){
            auto a=rows_[i-1],b=rows_[i];const double w=(H-a.H)/(b.H-a.H);
            return {a.T+w*(b.T-a.T),H,a.solid+w*(b.solid-a.solid)};
        }
        throw std::logic_error("unreachable table lookup");
    }
};
inline Table syntheticTable(double cp){
    std::vector<TableRow> rows;
    for(auto tf:std::array<std::array<double,2>,7>{{{{700,1}},{{1390,1}},{{1400,.65}},{{1410,.2}},{{1450,.1}},{{1500,0}},{{1800,0}}}})
        rows.push_back({tf[0],cp*tf[0]-totalL*tf[1],tf[1]});
    return Table(rows);
}
struct Config {
    Material micro=synthetic();
    caseDPopulation::Parameters pop{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
    double solidus=1400,liquidus=1500,alphaE=.8,relax=.9;
    Table table=syntheticTable(micro.cp);
};
struct State {
    Model model=Model::control;
    double H=0,T=0,solid=0;
    caseDFluid::Vec population{};
    MicroState micro{};
};
struct Step {State state;double heat=0,primaryHeat=0,eutecticHeat=0;};
inline State initial(Model model,const Config& p,double T){
    require(finite(T)&&T>=p.liquidus,"initial state must be fully liquid");
    State s;s.model=model;s.H=p.micro.cp*T;s.T=T;s.population[10]=s.H;s.micro=initial(p.micro);
    if(model==Model::M1){auto r=p.table.inverse(s.H);require(std::abs(r.T-T)<1e-10&&r.solid==0,"table initial state incompatible");}
    return s;
}
inline Step advance(const Config& p,const State& old,double dt,double extractionWkg){
    require(finite(dt)&&dt>0&&finite(extractionWkg)&&extractionWkg>=0,"invalid extraction clock");
    require(finite(old.H)&&finite(old.T)&&old.T>0&&old.solid>=0&&old.solid<=1+1e-12,"invalid old state");
    Step r{old,0,0,0};auto& s=r.state;const double cp=p.micro.cp;s.H-=extractionWkg*dt;
    switch(s.model){
        case Model::control:s.T=s.H/cp;break;
        case Model::M0:{
            // Foundation14 solidificationMelting update transcribed as a local
            // comparison under frozen pre-step T, NOT a native solver result.
            require(p.relax>0&&p.relax<=1&&p.alphaE>=0&&p.alphaE<1&&p.liquidus>p.solidus,"invalid conventional settings");
            const double a=1-old.solid;
            const double eq=std::max(p.solidus,p.solidus+(p.liquidus-p.solidus)*(a-p.alphaE)/(1-p.alphaE));
            const double next=std::clamp(a+p.relax*cp*(old.T-eq)/totalL,0.,1.);
            s.solid=1-next;r.heat=totalL*(s.solid-old.solid);s.T=(s.H+totalL*s.solid)/cp;break;
        }
        case Model::M1:{
            auto row=p.table.inverse(s.H);s.T=row.T;s.solid=row.solid;
            // Diagnostic sensible-energy difference; NOT an extra heat source.
            r.heat=cp*(s.T-old.T)+(old.H-s.H);break;
        }
        case Model::M2:{
            auto& v=s.population;const auto g=v[8],e=v[9];
            r.heat=caseDFluid::react(p.pop,v,old.T,dt);v[10]=s.H;
            r.primaryHeat=p.pop[0].latentJkg*(v[8]-g);r.eutecticHeat=p.pop[1].latentJkg*(v[9]-e);
            s.solid=v[8]+v[9];s.T=(s.H+caseDFluid::latentInventory(p.pop,v))/cp;break;
        }
        case Model::M3:{
            auto q=react(p.micro,old.micro,old.T,dt);s.micro=q.state;
            r.primaryHeat=q.primaryHeat;r.eutecticHeat=q.eutecticHeat;r.heat=r.primaryHeat+r.eutecticHeat;
            s.solid=s.micro.primary+eutecticMass(s.micro);s.T=(s.H+latent(p.micro,s.micro))/cp;break;
        }
        default:throw std::invalid_argument("unknown model");
    }
    require(finite(s.T)&&s.T>0&&s.solid>=0&&s.solid<=1+1e-12,"invalid next thermal state");
    require(std::abs(cp*(s.T-old.T)+extractionWkg*dt-r.heat)<1e-7,"thermal increment closure");
    return r;
}
// Text restart with model identity and full persistent state, round-trip exact
// at max_digits10. Config must be independently preserved by the caller.
inline void write(std::ostream& o,const State& s){
    o<<std::setprecision(std::numeric_limits<double>::max_digits10)<<int(s.model)<<' '<<s.H<<' '<<s.T<<' '<<s.solid;
    for(double x:s.population)o<<' '<<x;
    const auto& m=s.micro;
    for(double x:{m.liquid,m.primary,m.eutecticAustenite,m.graphite,m.carbonLiquid,m.carbonPrimary,m.carbonEutecticAustenite})o<<' '<<x;
    for(auto a:{m.primaryMoments,m.eutecticMoments})for(double x:a)o<<' '<<x;
    o<<'\n';require(bool(o),"restart write");
}
inline State read(std::istream& i,const Config& p){
    int id=-1;State s;i>>id>>s.H>>s.T>>s.solid;
    require(id>=0&&id<=4,"restart model identity");s.model=Model(id);
    for(auto& x:s.population)i>>x;
    auto& m=s.micro;i>>m.liquid>>m.primary>>m.eutecticAustenite>>m.graphite>>m.carbonLiquid>>m.carbonPrimary>>m.carbonEutecticAustenite;
    for(auto* a:{&m.primaryMoments,&m.eutecticMoments})for(auto& x:*a)i>>x;
    require(bool(i)&&finite(s.H)&&finite(s.T)&&s.T>0&&finite(s.solid)&&s.solid>=0&&s.solid<=1+1e-12,"bad restart");
    i>>std::ws;require(i.eof(),"trailing restart data");
    const double cp=p.micro.cp;
    double H=cp*s.T;
    switch(s.model){
        case Model::control:require(s.solid==0,"control restart phase");break;
        case Model::M0:H-=totalL*s.solid;break;
        case Model::M1:{auto q=p.table.inverse(s.H);require(std::abs(q.T-s.T)<1e-10&&std::abs(q.solid-s.solid)<1e-12,"table restart mismatch");H=s.H;break;}
        case Model::M2:caseDFluid::check(p.pop,s.population);require(std::abs(s.solid-s.population[8]-s.population[9])<1e-12&&s.population[10]==s.H,"population restart mismatch");H-=caseDFluid::latentInventory(p.pop,s.population);break;
        case Model::M3:check(p.micro,m);require(std::abs(s.solid-m.primary-eutecticMass(m))<1e-12,"micro restart mismatch");H-=latent(p.micro,m);break;
    }
    require(std::abs(H-s.H)<1e-7,"restart enthalpy mismatch");
    return s;
}
}
#endif
