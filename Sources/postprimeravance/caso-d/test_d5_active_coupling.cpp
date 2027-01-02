// D5 active reaction/advection reference: synthetic, no native OpenFOAM.
#include "fluidTransport.H"
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace caseDFluid;
namespace {
const Parameters p{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
constexpr double pi=3.14159265358979323846, cp=800., loss=4000., speed=.01, end=100.;
void require(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
double initial(double x){return 1510.+2.*std::sin(2*pi*x);}
double temperature(const Vec& v){return (v[10]+latentInventory(p,v))/cp;}
long double inventory(const Graph& g,const std::vector<Vec>& a,int k){
    long double s=0;for(std::size_t i=0;i<a.size();i++)s+=static_cast<long double>(g.mass[i])*a[i][k];return s;
}
double probe(const std::vector<Vec>& a,int j){
    const int i=int(a.size())*(j?3:1)/4;
    return (temperature(a[i-1])+temperature(a[i]))*.5;
}
struct Ref {double T;State s{};};
using Refs=std::array<std::vector<Ref>,8>;
// Independent material trajectories: no graph, no transport update, only the
// already verified stationary D1 population law on a much finer clock.
Refs reference(int n,double dt){
    Refs r;std::vector<Ref> a;
    for(int i=0;i<n;i++)a.push_back({initial((i+.5)/n),{}});
    const int steps=int(std::lround(end/dt));
    require(steps%8==0,"reference clock");
    for(int k=1;k<=steps;k++){
        for(auto& v:a){
            const auto next=advance(p,v.s,v.T,dt);
            v.T+=(next.releasedJkg-loss*dt)/cp;v.s=next.state;
        }
        if(k%(steps/8)==0)r[k/(steps/8)-1]=a;
    }
    return r;
}
struct Metrics{double T=0,g=0,e=0,heatError=0,HError=0,controlRate=-1e99;
    std::array<double,2> release{};std::array<double,4> rise{};};
Metrics run(int n,double dt,std::ostream& trace){
    const auto ref=reference(n,.0025), fine=reference(n,.00125);
    double refGap=0;
    for(int j=0;j<8;j++)for(int i=0;i<n;i++)refGap=std::max(refGap,std::abs(ref[j][i].T-fine[j][i].T));
    Graph graph;graph.mass.assign(n,1./n);
    for(int i=0;i<n;i++)graph.faces.push_back({std::size_t(i),std::size_t((i+1)%n),speed});
    std::vector<Vec> a(n);
    for(int i=0;i<n;i++)a[i][10]=cp*initial((i+.5)/n);
    auto control=a;const auto H0=inventory(graph,a,10);
    Metrics m;std::array<double,2> prev{},prevControl{},prevRate{},minimum{};
    for(int j=0;j<2;j++){prev[j]=probe(a,j);prevControl[j]=prev[j];minimum[j]=prev[j];
        trace<<n<<','<<dt<<','<<0<<','<<(j?.75:.25)<<','<<prev[j]<<','<<prev[j]<<",,,\n";}
    const int steps=int(std::lround(end/dt)),sample=int(std::lround(.5/dt));
    require(steps%8==0&&sample>0&&std::abs(sample*dt-.5)<1e-12,"coupled clock");
    for(int k=1;k<=steps;k++){
        std::vector<double> T;for(const auto& v:a)T.push_back(temperature(v));
        const auto oldG=inventory(graph,a,8),oldE=inventory(graph,a,9);
        const auto b=step(p,graph,a,T,dt);
        long double Q=0;for(int i=0;i<n;i++){require(b.heatJkg[i]>=0,"negative latent");Q+=graph.mass[i]*b.heatJkg[i];}
        const long double dg=inventory(graph,b.cells,8)-oldG,de=inventory(graph,b.cells,9)-oldE;
        require(dg>=-1e-12&&de>=-1e-12,"global reaction lost phase");
        m.release[0]+=double(dg)*p[0].latentJkg;m.release[1]+=double(de)*p[1].latentJkg;
        m.heatError=std::max(m.heatError,double(std::abs(Q-p[0].latentJkg*dg-p[1].latentJkg*de)));
        a=b.cells;control=transport(graph,control,dt);
        for(auto& v:a)v[10]-=loss*dt;
        for(auto& v:control)v[10]-=loss*dt;
        const double t=k*dt;
        m.HError=std::max(m.HError,double(std::abs(inventory(graph,a,10)-H0+loss*t)));
        for(const auto& v:a){check(p,v);require(temperature(v)>0&&v[8]+v[9]<=1+1e-12,"invalid thermal phase state");}
        if(k%(steps/8)==0){
            const int j=k/(steps/8)-1,shift=n*(j+1)/8;
            for(int i=0;i<n;i++){
                const auto& v=fine[j][(i-shift+n)%n];
                m.T+=std::pow(temperature(a[i])-v.T,2)/(8*n);
                m.g+=std::pow(a[i][8]-fraction(p[0],v.s[0]),2)/(8*n);
                m.e+=std::pow(a[i][9]-fraction(p[1],v.s[1]),2)/(8*n);
            }
        }
        if(k%sample==0){
            for(int j=0;j<2;j++){
                const double v=probe(a,j),c=probe(control,j),rate=(v-prev[j])/.5;
                const double controlRate=(c-prevControl[j])/.5;
                m.controlRate=std::max(m.controlRate,controlRate);
                if(std::abs(t-30.)<1e-10)minimum[j]=v;
                minimum[j]=std::min(minimum[j],v);
                const int window=t<=30.?0:1;
                m.rise[2*j+window]=std::max(m.rise[2*j+window],v-minimum[j]);
                trace<<n<<','<<dt<<','<<t<<','<<(j?.75:.25)<<','<<v<<','<<c<<','<<rate<<','<<controlRate<<',';
                if(k>sample)trace<<(rate-prevRate[j])/.5;
                trace<<'\n';prev[j]=v;prevControl[j]=c;prevRate[j]=rate;
            }
        }
    }
    m.T=std::sqrt(m.T);m.g=std::sqrt(m.g);m.e=std::sqrt(m.e);
    require(m.heatError<1e-5&&m.HError<1e-3,"discrete latent/enthalpy inventory");
    require(m.release[0]>1000&&m.release[1]>1000,"both reaction inventories must evolve");
    require(m.controlRate<0,"no-latent control must cool at fixed probes");
    for(double rise:m.rise)require(rise>0.1,"missing active rise in a predeclared window");
    std::cout<<n<<','<<dt<<','<<speed*dt*n<<','<<m.T<<','<<m.g<<','<<m.e<<','<<refGap<<','<<m.heatError<<','<<m.HError<<','<<m.release[0]<<','<<m.release[1]<<','<<m.controlRate;
    for(double rise:m.rise)std::cout<<','<<rise;
    std::cout<<'\n';return m;
}
}
int main(int argc,char** argv){
    require(argc==2,"provide fresh trace CSV path");
    std::ofstream trace(argv[1]);require(bool(trace),"open trace output");
    trace<<std::setprecision(15)<<"cells,dt_s,t_s,x_normalized,T_K,T_control_K,dTdt_K_s,dTdt_control_K_s,d2Tdt2_K_s\n";
    std::cout<<std::setprecision(15)<<"cells,dt_s,cfl,T_rmse_K,gamma_rmse,eutectic_rmse,reference_dt_gap_K,max_latent_residual_J,max_H_residual_J,gamma_release_J,eutectic_release_J,max_control_dTdt_K_s,rise_x25_early_K,rise_x25_late_K,rise_x75_early_K,rise_x75_late_K\n";
    Metrics first{},last{};
    for(int n:{8,16,32,64}){last=run(n,.8/n,trace);if(n==8)first=last;}
    require(last.T<first.T&&last.g<first.g&&last.e<first.e,"coupled refinement did not reduce aggregate error");
    require(bool(trace),"trace write failure");
}
