#include "graphTransport.H"
#include <iostream>
using namespace metallurgy;
int main(){
    auto p=synthetic();caseDFluid::Graph g;g.mass.assign(64,1);
    for(std::size_t i=0;i<64;i++)g.faces.push_back({i,(i+1)%64,1});
    std::vector<MicroVector> x;std::vector<caseDFluid::Vec> m(64);
    for(int i=0;i<64;i++){
        auto s=initial(p);if(i<16)s=react(p,s,1440,.1).state;
        x.push_back(pack(s,1000+i));m[i][10]=i<16?1:0;
    }
    auto y=rkGraph(g,x,.4);auto z=rkGraph(g,m,.4);auto u=caseDFluid::transport(g,m,.4);
    for(auto v:y)check(p,unpack(v));
    for(int k=0;k<16;k++){
        double a=0,b=0;for(int i=0;i<64;i++){a+=x[i][k];b+=y[i][k];}
        require(std::abs(a-b)<1e-10*std::max(1.,std::abs(a)),"conservation");
    }
    double vr=0,vi=0;
    for(int i=0;i<64;i++){vr+=std::pow(z[i][10]-.25,2);vi+=std::pow(u[i][10]-.25,2);}
    require(vr>vi,"expected lower one-step diffusion for this pulse");
    std::cout<<"M2_M3_GRAPH_PASS rk_variance="<<vr<<" implicit_variance="<<vi<<"\n";
}
