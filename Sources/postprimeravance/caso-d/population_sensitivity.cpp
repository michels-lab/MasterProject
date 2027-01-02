#include "populationKinetics.H"
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace caseDPopulation;
constexpr double dt=.005, cp=800, loss=4000, end=100;
const Parameters base{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}}; // synthetic
struct Event { bool found=false; double start=0,stop=0,Tmin=0,Tmax=0,peakRate=0; };
struct Outcome { std::array<Event,2> event; std::array<double,2> nuclei; double closure; };
Outcome simulate(const Parameters& p) {
    State s{}; double T=1510,removed=0,released=0;
    std::array<Event,2> best{}; Event active{}; int phase=-1;
    auto close=[&](){if(phase>=0&&(!best[phase].found||active.Tmax-active.Tmin>best[phase].Tmax-best[phase].Tmin))best[phase]=active;phase=-1;};
    for(int i=0;i<int(end/dt+.5);i++) {
        const double time=i*dt;
        const Step next=advance(p,s,T,dt);
        const double q0=p[0].latentJkg*(next.fraction[0]-fraction(p[0],s[0]));
        const double q1=p[1].latentJkg*(next.fraction[1]-fraction(p[1],s[1]));
        const double newT=T+(next.releasedJkg-loss*dt)/cp;
        const double rise=newT-T;
        if(rise>1e-12) {
            const int dominant=q0>=q1?0:1;
            if(phase!=dominant){close();phase=dominant;active={true,time,time,T,T,0};}
            active.stop=time+dt;active.Tmax=newT;active.peakRate=std::max(active.peakRate,rise/dt);
        } else close();
        T=newT;s=next.state;removed+=loss*dt;released+=next.releasedJkg;
    }
    close();
    const double closure=std::abs(cp*(T-1510)+removed-released);
    if(closure>1e-5)throw std::runtime_error("energy ledger mismatch");
    return {best,{s[0][0],s[1][0]},closure};
}
int main() {
    std::cout<<std::setprecision(10)<<"variant,changed_phase,parameter,multiplier,event_phase,found,start_s,end_s,Tmin_K,Tmax_K,undercooling_K,rise_K,peak_K_s,nuclei_final_m-3,energy_residual_Jkg\n";
    int n=0;
    auto write=[&](const Parameters& p,const std::string& label,const std::string& phase,const std::string& param,double mult){
        const auto o=simulate(p);for(int j=0;j<2;j++){
            const auto& e=o.event[j];std::cout<<label<<','<<phase<<','<<param<<','<<mult<<','<<(j?"eutectic":"gamma")<<','<<(e.found?"yes":"no")<<',';
            if(e.found)std::cout<<e.start<<','<<e.stop<<','<<e.Tmin<<','<<e.Tmax<<','<<p[j].equilibriumK-e.Tmin<<','<<e.Tmax-e.Tmin<<','<<e.peakRate<<',';
            else std::cout<<",,,,,,,";
            std::cout<<o.nuclei[j]<<','<<o.closure<<'\n';n++;
        }
    };
    write(base,"baseline","none","none",1);
    for(int j=0;j<2;j++)for(const std::string param:{"sitesM3","barrierK","growth"})for(double mult:{.5,2.}){
        Parameters p=base;double* value=param=="sitesM3"?&p[j].sitesM3:param=="barrierK"?&p[j].barrierK:&p[j].growth;*value*=mult;
        write(p,(j?"eutectic_":"gamma_")+param+(mult<1?"_half":"_double"),j?"eutectic":"gamma",param,mult);
    }
    if(n!=26)throw std::runtime_error("incorrect sensitivity coverage");
}
