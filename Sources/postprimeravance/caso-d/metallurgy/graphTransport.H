#pragma once
#include "phaseDiagram.H"
#include "../fluidTransport.H"
namespace metallurgy {
// Conservative shared-weight SSPRK2 transport; all inventories use the same
// convex weights. Closed stationary graph, prescribed balanced mass flux.
// No claim of second-order space; less time diffusion than backward Euler.
template<class V> std::vector<V> eulerGraph(const caseDFluid::Graph& g,const std::vector<V>& x,double dt){
    const auto n=x.size();require(n>0&&g.mass.size()==n&&finite(dt)&&dt>0,"graph size or clock");
    std::vector<double> in(n),out(n);
    for(auto m:g.mass)require(finite(m)&&m>0,"cell mass");
    for(auto f:g.faces){
        require(f.owner<n&&f.neighbour<n&&f.owner!=f.neighbour&&finite(f.massFlux),"face");
        auto a=f.massFlux>=0?f.owner:f.neighbour,b=f.massFlux>=0?f.neighbour:f.owner;
        out[a]+=std::abs(f.massFlux);in[b]+=std::abs(f.massFlux);
    }
    auto y=x;
    for(std::size_t i=0;i<n;i++){
        require(std::abs(in[i]-out[i])*dt/g.mass[i]<1e-12&&dt*out[i]/g.mass[i]<=.8,"mass balance or CFL");
        for(std::size_t k=0;k<x[i].size();k++){require(finite(x[i][k]),"state");y[i][k]=(1-dt*out[i]/g.mass[i])*x[i][k];}
    }
    for(auto f:g.faces){
        auto a=f.massFlux>=0?f.owner:f.neighbour,b=f.massFlux>=0?f.neighbour:f.owner;
        for(std::size_t k=0;k<x[a].size();k++)y[b][k]+=dt*std::abs(f.massFlux)/g.mass[b]*x[a][k];
    }
    return y;
}
template<class V> std::vector<V> rkGraph(const caseDFluid::Graph& g,const std::vector<V>& x,double dt){
    auto y=eulerGraph(g,eulerGraph(g,x,dt),dt);
    for(std::size_t i=0;i<x.size();i++)for(std::size_t k=0;k<x[i].size();k++)y[i][k]=.5*x[i][k]+.5*y[i][k];
    return y;
}
using MicroVector=std::array<double,16>;
inline MicroVector pack(const MicroState& s,double H){
    MicroVector v{{s.liquid,s.primary,s.eutecticAustenite,s.graphite,s.carbonLiquid,s.carbonPrimary,s.carbonEutecticAustenite}};
    for(int j=0;j<4;j++){v[7+j]=s.primaryMoments[j];v[11+j]=s.eutecticMoments[j];}v[15]=H;return v;
}
inline MicroState unpack(const MicroVector& v){
    MicroState s;s.liquid=v[0];s.primary=v[1];s.eutecticAustenite=v[2];s.graphite=v[3];s.carbonLiquid=v[4];s.carbonPrimary=v[5];s.carbonEutecticAustenite=v[6];
    for(int j=0;j<4;j++){s.primaryMoments[j]=v[7+j];s.eutecticMoments[j]=v[11+j];}return s;
}
}
