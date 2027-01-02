#include "fluidTransport.H"
#include <cassert>
#include <iostream>
#include <iomanip>
using namespace caseDFluid;
const Parameters p{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
constexpr double cp=800;
Vec parcel(double T,double n=0,double radius=0){
    Vec v{};for(int j=0;j<4;j++)v[j]=n*std::pow(radius,j);
    v[8]=fraction(p[0],moments(v,0));v[10]=cp*T-latentInventory(p,v);return v;
}
long double total(const Graph& g,const std::vector<Vec>& a,int k){long double z=0;for(std::size_t i=0;i<a.size();i++)z+=static_cast<long double>(g.mass[i])*a[i][k];return z;}
void same(long double a,long double b,double tol=2e-12){assert(std::abs(a-b)<=tol*std::max(1.L,std::max(std::abs(a),std::abs(b))));}
int main(){
    Graph g{{1.,2.,3.,4.},{{0,1,1.},{1,2,1.},{2,3,1.},{3,0,1.}}};
    auto a=std::vector<Vec>{parcel(1510,1e9,.001),parcel(1510),parcel(1510,1e8,.0008),parcel(1510)};
    // Mixing alone must conserve eleven extensive inventories, no latent source.
    auto result=step(p,g,a,{1510,1510,1510,1510},.3);
    for(auto q:result.heatJkg)assert(q==0);
    for(auto q:result.phaseHeatJkg)assert(q[0]==0&&q[1]==0);
    for(int j=0;j<11;j++)same(total(g,a,j),total(g,result.cells,j));
    for(auto& v:result.cells)same(cp*1510,v[10]+latentInventory(p,v));
    const double naive=fraction(p[0],moments(result.cells[1],0));
    assert(naive-result.cells[1][8]>.01);
    std::cout<<std::setprecision(12)<<"mixing false latent if recomputed J/kg="<<(naive-result.cells[1][8])*p[0].latentJkg<<'\n';
    // Reversing flow and nonuniform cell volumes must preserve inventories.
    for(auto& f:g.faces)f.massFlux=-f.massFlux;
    auto b=transport(g,result.cells,.3);
    for(int j=0;j<11;j++)same(total(g,a,j),total(g,b,j));
    // Reaction-first transport and the same implicit sensible energy flux:
    // H_new = sensible_new - sum L*f_new; no heat from spatial mixing.
    auto old=std::vector<Vec>{parcel(1480,1e9,.0001),parcel(1380),parcel(1450),parcel(1490)};
    auto z=step(p,g,old,{1480,1380,1450,1490},.1);
    auto sensible=old;for(std::size_t i=0;i<old.size();i++)sensible[i][10]+=latentInventory(p,old[i])+z.heatJkg[i];
    auto sh=transport(g,sensible,.1);
    for(std::size_t i=0;i<old.size();i++)same(sh[i][10],z.cells[i][10]+latentInventory(p,z.cells[i]));
    same(total(g,old,10),total(g,z.cells,10));
    assert(z.heatJkg[0]>0&&z.heatJkg[1]>0);
    for(std::size_t i=0;i<old.size();i++){
        auto staged=old[i];react(p,staged, std::array<double,4>{{1480,1380,1450,1490}}[i],.1);
        same(z.phaseHeatJkg[i][0]+z.phaseHeatJkg[i][1],z.heatJkg[i]);
        for(int j=0;j<2;j++)same(z.phaseHeatJkg[i][j],p[j].latentJkg*(staged[8+j]-old[i][8+j]));
    }
    // Repeated PIMPLE evaluation must be idempotent for identical old-time state and flux.
    auto repeat=step(p,g,old,{1480,1380,1450,1490},.1);
    assert(repeat.cells==z.cells&&repeat.heatJkg==z.heatJkg&&repeat.phaseHeatJkg==z.phaseHeatJkg);
    // Zero-flow homogeneous state reduces to verified D1 kinetics, no phase recovery by mixing.
    Graph one{{1.},{}};Vec v=parcel(1510);State s{};double T=1510;
    double maxError=0;
    for(int i=0;i<14000;i++){
        auto d1=advance(p,s,T,.005);s=d1.state;
        auto d2=step(p,one,{v},{T},.005);v=d2.cells[0];
        for(int j=0;j<2;j++)maxError=std::max(maxError,std::abs(v[8+j]-d1.fraction[j]));
        same(d1.releasedJkg,d2.heatJkg[0],1e-8);T+=(d1.releasedJkg-4000*.005)/cp;
    }
    assert(maxError<1e-12);std::cout<<"homogeneous max phase difference="<<maxError<<'\n';
    // Negative tests: fail closed rather than hide mass imbalance or unbounded transport.
    auto reject=[](auto f){bool bad=false;try{f();}catch(const std::invalid_argument&){bad=true;}assert(bad);};
    auto bad=g;bad.faces[0].massFlux=0;reject([&]{transport(bad,old,.1);});
    reject([&]{transport(g,old,1.);});
    bad=g;bad.faces[0].owner=99;reject([&]{transport(bad,old,.1);});
    auto invalid=old;invalid[0][8]=.3;reject([&]{step(p,g,invalid,{1480,1380,1450,1490},.1);});
    reject([&]{step(p,g,old,{1480,1380,1450},.1);});
    reject([&]{drag(-.1,1e5,.001);});
    reject([&]{drag(.1,1e5,0);});
    assert(drag(1,1e5,.001)==0);
    assert(drag(0,1e5,.001)>drag(.5,1e5,.001)&&drag(.5,1e5,.001)>0);
    const double U=1.2,dt=.01;const double damped=U/(1+dt*drag(.5,1e5,.001));
    assert(damped>0&&damped<U&&damped*damped<U*U);
    std::cout<<"D5_GRAPH_CONSERVATION_AND_DARCY_PASS: mixing, reversal, energy, PIMPLE, homogeneous, seven negative cases, dissipative drag\n";
}
