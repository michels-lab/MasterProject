#include "models.H"
#include <iostream>
#include <sstream>
using namespace metallurgy;
void close(double a,double b,double tol,const char* msg){require(std::abs(a-b)<=tol,msg);}
int main(){
    Config p;auto m=p.micro;auto s=initial(m);
    auto q=react(m,s,1510.,.1);require(q.primaryHeat==0&&q.eutecticHeat==0,"above liquidus");
    auto a=react(m,s,1450.,.01);
    require(a.state.primary>0&&a.state.graphite==0&&liquidCarbon(a.state)>m.carbon0,"primary enrichment");
    const double expected=m.carbon0*std::pow(a.state.liquid,m.partitionPrimary-1);
    close(liquidCarbon(a.state),expected,1e-12,"analytic Scheil");
    // A large step reaches but must not cross the declared eutectic composition.
    auto b=react(m,s,1450.,1.);
    close(liquidCarbon(b.state),m.carbonEutectic,1e-12,"eutectic composition cap");
    close(b.state.liquid,std::pow(m.carbon0/m.carbonEutectic,1/(1-m.partitionPrimary)),1e-12,"analytic primary cap");
    auto c=react(m,b.state,1350.,.1);
    require(c.state.graphite>0&&c.state.eutecticAustenite>0&&c.eutecticHeat>0,"stable eutectic transformation");
    close(carbon(c.state),m.carbon0,1e-12,"carbon closure");
    if(c.state.liquid>1e-14)close(liquidCarbon(c.state),m.carbonEutectic,1e-12,"eutectic parent composition");
    auto d=react(m,c.state,1600.,1.);
    require(d.primaryHeat==0&&d.eutecticHeat==0&&d.state.graphite==c.state.graphite,"no reverse reaction in scoped model");
    bool rejected=false;try{auto bad=m;bad.carbon0=.05;initial(bad);}catch(const std::invalid_argument&){rejected=true;}require(rejected,"hypereutectic rejection");
    rejected=false;try{Table bad({{1000,0,0},{1100,-1,0}});}catch(const std::invalid_argument&){rejected=true;}require(rejected,"table monotonicity");
    rejected=false;try{p.table.inverse(1e30);}catch(const std::invalid_argument&){rejected=true;}require(rejected,"table extrapolation");
    for(Model id:{Model::control,Model::M0,Model::M1,Model::M2,Model::M3}){
        auto state=initial(id,p,1510.);
        for(int i=0;i<10000;i++)state=advance(p,state,.005,4000.).state;
        std::stringstream stream;write(stream,state);auto restored=read(stream,p);
        std::stringstream x,y;write(x,advance(p,state,.005,4000.).state);write(y,advance(p,restored,.005,4000.).state);
        require(x.str()==y.str(),"exact restart");
        close(state.H,p.micro.cp*1510-200000,1e-6,"closed extraction inventory");
    }
    std::cout<<"METALLURGY_CORE_PASS: analytic Scheil cap, graphite partition, conservation, thermal closure, five model restart and invalid states\n";
}
