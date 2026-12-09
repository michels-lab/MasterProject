#include "kinetics.H"
#include <algorithm>
#include <cassert>
#include <utility>
#include <iostream>
#include <iomanip>
#include <limits>
using namespace caseD;
const Parameters p{{1500,12,.002,2,200000},{1400,15,.0005,2,220000},.2}; // SYNTHETIC
struct Result { double gammaRise, eutecticRise, error, g, e; };
Result run(double dt, bool latent) {
    State s{0,0}; double T=1510, removed=0, total=0, gr=0,er=0;
    double lowG=T,lowE=T; const double cp=800, cooling=4000;
    int n=int(160/dt+.5);
    for(int i=0;i<n;i++) {
        Step z=advance(p,s,T,dt);
        double heat=latent?z.releasedJkg:0;
        double old=T; T+=(heat-cooling*dt)/cp; removed+=cooling*dt; total+=heat;
        if(old>1450) {lowG=std::min(lowG,T);gr=std::max(gr,T-lowG);}
        if(old<1430) {lowE=std::min(lowE,T);er=std::max(er,T-lowE);}
        assert(z.state.gamma>=s.gamma && z.state.eutectic>=s.eutectic);
        assert(z.state.gamma<=p.gammaCapacity && z.state.eutectic<=1-p.gammaCapacity);
        s=z.state;
    }
    return {gr,er,std::abs(cp*(T-1510)+removed-total),s.gamma,s.eutectic};
}
int main(){
    auto a=advance(p,{0,0},1501,.1); assert(a.releasedJkg==0);
    a=advance(p,{0,0},1490,.1); assert(a.releasedJkg==0);
    assert(advance(p,{0,0},1488+1e-9,.1).releasedJkg>0);
    assert(advance(p,{0,0},1488+1e-6,.1).releasedJkg==0);
    a=advance(p,{0,0},1487,.1); assert(a.state.gamma>0 && a.state.eutectic==0 && a.releasedJkg>0);
    auto b=advance(p,a.state,1495,.1); assert(b.state.gamma>a.state.gamma);
    b=advance(p,b.state,1501,.1); assert(b.releasedJkg==0);
    b=advance(p,{.2,0},1384,.1); assert(b.state.eutectic>0 && b.state.gamma==.2);
    assert(advance(p,{.2,.8},1300,1).releasedJkg==0);
    assert(advance(p,{0,0},1300,0).releasedJkg==0);
    auto reject=[](auto fn){bool bad=false;try{fn();}catch(const std::invalid_argument&){bad=true;}assert(bad);};
    reject([]{advance(p,{-.01,0},1450,.1);});
    reject([]{advance(p,{0,.81},1450,.1);});
    reject([]{advance(p,{0,0},1450,-.1);});
    reject([]{advance(p,{0,0},std::numeric_limits<double>::quiet_NaN(),.1);});
    reject([]{auto q=p;q.eutectic.k=0;advance(q,{0,0},1450,.1);});
    auto x=run(.02,true),y=run(.01,true),z=run(.005,true),off=run(.005,false);
    assert(x.gammaRise>0 && x.eutecticRise>0 && z.gammaRise>0 && z.eutecticRise>0);
    assert(off.gammaRise==0 && off.eutecticRise==0);
    assert(std::abs(y.gammaRise-z.gammaRise)<.15 && std::abs(y.eutecticRise-z.eutecticRise)<.15);
    assert(x.error<1e-5 && y.error<1e-5 && z.error<1e-5 && off.error<1e-5);
    std::cout<<std::setprecision(10)<<"mode,dt,gammaRiseK,eutecticRiseK,energyResidualJkg,gammaFinal,eutecticFinal\n";
    for(auto entry:{std::pair<double,Result>{.02,x},{.01,y},{.005,z},{0,off}}){auto r=entry.second;std::cout<<(entry.first==0?"latent_off":"latent_on")<<','<<(entry.first==0?.005:entry.first)<<','<<r.gammaRise<<','<<r.eutecticRise<<','<<r.error<<','<<r.g<<','<<r.e<<'\n';}
}
