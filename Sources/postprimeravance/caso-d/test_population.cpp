#include "populationKinetics.H"
#include <cassert>
#include <iomanip>
#include <iostream>
#include <utility>
using namespace caseDPopulation;
const Parameters p{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}}; // SYNTHETIC ONLY
struct Metrics { double g,e,residual,N0,N1; };
Metrics run(double dt,bool coupled) {
    State s{}; double T=1510, removed=0, released=0; std::array<double,2> low{1510,1510},rise{};
    for(int i=0;i<int(70/dt+.5);i++) {
        Step a=advance(p,s,T,dt);
        for(int j=0;j<2;j++) {assert(a.state[j][0]>=s[j][0]);assert(a.fraction[j]>=fraction(p[j],s[j]));}
        s=a.state;
        const double heat=coupled?a.releasedJkg:0;
        T+=(heat-4000*dt)/800; removed+=4000*dt;released+=heat;
        if(T>1450){low[0]=std::min(low[0],T);rise[0]=std::max(rise[0],T-low[0]);}
        if(T<1430){low[1]=std::min(low[1],T);rise[1]=std::max(rise[1],T-low[1]);}
    }
    return {rise[0],rise[1],std::abs(800*(T-1510)+removed-released),s[0][0],s[1][0]};
}
int main() {
    State zero{};
    assert(advance(p,zero,1501,1).releasedJkg==0);
    auto a=advance(p,zero,1480,.01);
    assert(a.state[0][0]>0&&a.fraction[0]>0&&a.fraction[1]==0);
    auto b=advance(p,a.state,1490,.01);
    assert(b.state[0][0]==a.state[0][0]&&b.fraction[0]>a.fraction[0]);
    assert(advance(p,b.state,1501,.01).releasedJkg==0);
    assert(advance(p,b.state,1480,0).state==b.state);
    Phase one{100,1,1,1,1,1,1}; Moments cohort{1,0,0,0};
    auto m=advancePhase(one,cohort,99,2);
    assert((m==Moments{1,2,4,8}));
    auto reject=[](auto fn){bool bad=false;try{fn();}catch(const std::invalid_argument&){bad=true;}assert(bad);};
    reject([]{advancePhase(p[0],{0,1,0,0},1480,.1);});
    reject([]{advancePhase(p[0],{1,2,1,1},1480,.1);});
    reject([]{advancePhase(p[0],{1e11,0,0,0},1480,.1);});
    reject([]{advancePhase(p[0],{},1480,-.1);});
    // Reproduced subnormal moment at the start of the double-barrier sweep.
    validate(p[1],{1.5778658214617393e-288,2.4161070474999613e-298,3.6996639293264097e-308,5.6651098555659437e-318});
    auto x=run(.02,true),y=run(.01,true),z=run(.005,true),off=run(.005,false);
    assert(x.g>1&&x.e>1&&z.g>1&&z.e>1&&off.g==0&&off.e==0);
    assert(std::abs(y.g-z.g)<.15&&std::abs(y.e-z.e)<.15);
    assert(x.residual<1e-5&&y.residual<1e-5&&z.residual<1e-5&&off.residual<1e-5);
    std::cout<<std::setprecision(10)<<"mode,dt,gammaRiseK,eutecticRiseK,energyResidualJkg,N_gamma_m-3,N_eutectic_m-3\n";
    for(auto e:{std::pair<double,Metrics>{.02,x},{.01,y},{.005,z},{0,off}}) {
        auto r=e.second;std::cout<<(e.first==0?"latent_off":"latent_on")<<','<<(e.first==0?.005:e.first)<<','<<r.g<<','<<r.e<<','<<r.residual<<','<<r.N0<<','<<r.N1<<'\n';
    }
}
