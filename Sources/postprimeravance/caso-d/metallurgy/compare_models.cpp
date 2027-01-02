#include "adaptive.H"
#include <fstream>
#include <iostream>
#include <limits>
using namespace metallurgy;
constexpr double T0=1510., loss=4000., endTime=100., sample=.1;
struct Event {double start=0,end=0,rise=0,qg=0,qe=0;bool open=false;};
struct Case {std::string id;Model model;double dt;Config p;int adaptLevel=0;};
void run(const Case& c,std::ostream& out,std::ostream& events){
    auto s=initial(c.model,c.p,T0);const auto H0=s.H;Work w;
    const Tolerance tol=c.adaptLevel==2?Tolerance{.0002,2e-7,2e-9,2e-5}:Tolerance{.002,2e-6,2e-8,2e-4};
    double previous=T0,previousRate=0,maxH=0,maxCarbon=0,maxMass=0,peak=0,heatSum=0;
    int count=0;Event event;
    const int inner=int(std::lround(sample/c.dt));require(inner>0&&std::abs(inner*c.dt-sample)<1e-12,"sample clock");
    auto emit=[&](double t,double q,double qg,double qe,int k){
        const double rate=k?(s.T-previous)/sample:0.;
        out<<c.id<<','<<name(c.model)<<','<<c.dt<<','<<c.adaptLevel<<','<<c.p.micro.carbon0<<','<<c.p.relax<<','<<t<<','<<s.T<<','<<s.H<<','<<s.solid<<','<<1-s.solid<<',';
        if(c.model==Model::M2)out<<s.population[8]<<','<<s.population[9]<<",,,,,,,";
        else if(c.model==Model::M3){
            const auto& m=s.micro;
            out<<m.primary<<','<<eutecticMass(m)<<','<<m.eutecticAustenite<<','<<m.graphite<<','<<m.carbonLiquid<<','<<m.carbonPrimary<<','<<m.carbonEutecticAustenite<<',';
            if(m.liquid>1e-14)out<<liquidCarbon(m);
            out<<',';
        }else out<<",,,,,,,,";
        out<<q<<',';
        if(c.model==Model::M2||c.model==Model::M3)out<<qg<<','<<qe;else out<<',';
        out<<',';
        if(k)out<<rate;
        out<<',';if(k>1)out<<(rate-previousRate)/sample;
        out<<'\n';
        if(k){previous=s.T;previousRate=rate;}
    };
    auto flush=[&](){
        if(event.open&&event.rise>=.2){
            peak=std::max(peak,event.rise);++count;
            events<<c.id<<','<<name(c.model)<<','<<event.start<<','<<event.end<<','<<event.rise<<',';
            if(c.model==Model::M2||c.model==Model::M3)events<<event.qg<<','<<event.qe;else events<<',';
            events<<'\n';
        }
        event={};
    };
    emit(0,0,0,0,0);
    for(int k=1;k<=int(std::lround(endTime/sample));k++){
        const double oldT=s.T,oldSolid=s.solid;double q=0,qg=0,qe=0;
        for(int i=0;i<inner;i++){
            const auto r=c.adaptLevel?adaptive(c.p,s,c.dt,loss,tol,w):advance(c.p,s,c.dt,loss);
            s=r.state;q+=r.heat;qg+=r.primaryHeat;qe+=r.eutecticHeat;
        }
        heatSum+=q;const double t=k*sample;
        maxH=std::max(maxH,std::abs(s.H-H0+loss*t));
        if(c.model==Model::M3){
            maxCarbon=std::max(maxCarbon,std::abs(carbon(s.micro)-c.p.micro.carbon0));
            maxMass=std::max(maxMass,std::abs(s.micro.liquid+s.micro.primary+eutecticMass(s.micro)-1));
        }
        if((s.T-oldT)/sample>=.1&&std::min(oldSolid,s.solid)<.999){
            if(!event.open)event={t-sample,t,0,0,0,true};
            event.end=t;event.rise+=s.T-oldT;event.qg+=qg;event.qe+=qe;
        }else flush();
        emit(t,q,qg,qe,k);
    }
    flush();
    require(maxH<1e-4&&maxCarbon<2e-11&&maxMass<2e-11,"campaign inventory closure");
    require(std::abs(c.p.micro.cp*(s.T-T0)+loss*endTime-heatSum)<1e-4,"campaign thermal closure");
    if(c.model==Model::control||c.model==Model::M1)require(count==0,"nonkinetic control rise");
    if(c.model==Model::M3)require(s.micro.primary>0&&s.micro.graphite>0&&count>0,"missing M3 transformations or recalescence");
    std::cout<<c.id<<','<<name(c.model)<<','<<c.dt<<','<<c.adaptLevel<<','<<c.p.micro.carbon0<<','<<c.p.relax<<','<<count<<','<<peak<<','<<s.T<<','<<s.solid<<','<<heatSum<<','<<maxH<<','<<maxMass<<','<<maxCarbon<<','<<w.accepted<<','<<w.rejected<<','<<(w.accepted?w.minAcceptedDt:0.)<<','<<w.maxAcceptedError<<'\n';
}
int main(int argc,char** argv){
    require(argc==3,"provide trace and event CSV paths");
    std::ifstream existsA(argv[1]),existsB(argv[2]);require(!existsA.good()&&!existsB.good(),"fresh outputs required");
    std::ofstream out(argv[1]),events(argv[2]);require(bool(out)&&bool(events),"output open");
    out<<std::setprecision(17)<<"variant,model,dt_s,adaptive_level,C0_mass,relax,time_s,T_K,H_Jkg,fSolid,fLiquid,fPrimary,fEutectic,fEutecticAustenite,fGraphite,C_liquid_inventory,C_primary_inventory,C_eutectic_austenite_inventory,C_liquid_mass,Q_Jkg,Qprimary_Jkg,Qeutectic_Jkg,dTdt_K_s,d2Tdt2_K_s2\n";
    events<<std::setprecision(17)<<"variant,model,start_s,end_s,rise_K,Qprimary_Jkg,Qeutectic_Jkg\n";
    std::cout<<std::setprecision(17)<<"variant,model,dt_s,adaptive_level,C0_mass,relax,events,max_rise_K,final_T_K,final_fSolid,total_heat_Jkg,max_H_residual_Jkg,max_mass_residual,max_C_residual,accepted,rejected,min_accepted_dt_s,max_accepted_error\n";
    Config base;
    run({"control",Model::control,.005,base},out,events);
    for(Model m:{Model::M0,Model::M1,Model::M2,Model::M3})for(int i=0;i<4;i++)
        run({std::string(name(m))+"_dt"+std::to_string(i),m,.02/std::pow(2.,i),base},out,events);
    for(Model m:{Model::M2,Model::M3})for(int i:{1,2})
        run({std::string(name(m))+"_adaptive"+std::to_string(i),m,.1,base,i},out,events);
    for(double relax:{.3,.6}){auto p=base;p.relax=relax;run({"M0_relax"+std::to_string(int(relax*10)),Model::M0,.005,p},out,events);}
    for(double carbon0:{.037,.040,.042}){auto p=base;p.micro.carbon0=carbon0;run({"M3_C"+std::to_string(int(std::lround(1000*carbon0))),Model::M3,.1,p,1},out,events);}
    require(bool(out)&&bool(events),"output write failure");
}
