#ifndef MICHEL_CASE_D_FLUID_TRANSPORT_H
#define MICHEL_CASE_D_FLUID_TRANSPORT_H
#include "populationKinetics.H"
#include <vector>
#include <cstddef>
#include <algorithm>
#include <stdexcept>
namespace caseDFluid {
using namespace caseDPopulation;
using Vec = std::array<double,11>; // eight moments, two fractions, sensible-minus-latent h [J/kg]
struct Face {std::size_t owner, neighbour; double massFlux;}; // kg/s, signed owner -> neighbour
struct Graph {std::vector<double> mass; std::vector<Face> faces;};
struct Result {std::vector<Vec> cells; std::vector<double> heatJkg; std::vector<std::array<double,2>> phaseHeatJkg;};
inline Moments moments(const Vec& v,int p){return {{v[4*p],v[4*p+1],v[4*p+2],v[4*p+3]}};}
inline void check(const Parameters& p,const Vec& v){
    if(!std::isfinite(v[10])) throw std::invalid_argument("nonfinite enthalpy");
    for(int j=0;j<2;j++){
        validate(p[j],moments(v,j));
        if(!std::isfinite(v[8+j])||v[8+j]<0||v[8+j]>p[j].capacity*(1+1e-12)) throw std::invalid_argument("invalid independent phase fraction");
    }
}
inline double latentInventory(const Parameters& p,const Vec& v){return p[0].latentJkg*v[8]+p[1].latentJkg*v[9];}
inline double react(const Parameters& p,Vec& v,double T,double dt){
    check(p,v);
    if(!std::isfinite(T)||T<=0||!std::isfinite(dt)||dt<=0||p[0].equilibriumK<=p[1].equilibriumK||std::abs(p[0].capacity+p[1].capacity-1)>1e-12) throw std::invalid_argument("invalid reaction step");
    double heat=0;
    for(int j=0;j<2;j++){
        const auto& a=p[j]; auto m=moments(v,j); const double dT=a.equilibriumK-T;
        if(dT<=0||v[8+j]>=a.capacity) continue;
        m[0]=std::max(m[0],a.sitesM3*std::exp(-a.barrierK/dT));
        const double dr=a.growth*std::pow(dT,a.exponent)*dt;
        if(!std::isfinite(dr)) throw std::invalid_argument("nonfinite growth");
        Moments n{{m[0],m[1]+dr*m[0],m[2]+2*dr*m[1]+dr*dr*m[0],m[3]+3*dr*m[2]+3*dr*dr*m[1]+dr*dr*dr*m[0]}};
        validate(a,n);
        const double df=(a.capacity-v[8+j])*(-std::expm1(-4.1887902047863909846*(n[3]-m[3])));
        const double next=std::min(a.capacity,v[8+j]+df);
        heat+=a.latentJkg*(next-v[8+j]);v[8+j]=next;
        for(int k=0;k<4;k++)v[4*j+k]=n[k];
    }
    check(p,v);if(!std::isfinite(heat)||heat<0)throw std::invalid_argument("invalid latent release");
    return heat; // v[10] unchanged by reaction
}
// Implicit first-order upwind. Fixed mass, closed domain, flux-balanced graph.
// Recompute each PIMPLE corrector from same reacted old-time state; no clipping.
inline std::vector<Vec> transport(const Graph& g,const std::vector<Vec>& old,double dt){
    const auto n=g.mass.size();
    if(n==0||old.size()!=n||!std::isfinite(dt)||dt<=0)throw std::invalid_argument("invalid graph or dt");
    std::vector<double> out(n,0),in(n,0);
    std::vector<std::vector<std::pair<std::size_t,double>>> donors(n);
    for(std::size_t i=0;i<n;i++){
        if(!std::isfinite(g.mass[i])||g.mass[i]<=0)throw std::invalid_argument("invalid cell mass");
        for(double x:old[i])if(!std::isfinite(x))throw std::invalid_argument("nonfinite transported state");
    }
    for(const auto& f:g.faces){
        if(f.owner>=n||f.neighbour>=n||f.owner==f.neighbour||!std::isfinite(f.massFlux))throw std::invalid_argument("invalid face");
        const auto a=f.massFlux>=0?f.owner:f.neighbour,b=f.massFlux>=0?f.neighbour:f.owner;
        const double q=std::abs(f.massFlux);out[a]+=q;in[b]+=q;donors[b].emplace_back(a,q);
    }
    for(std::size_t i=0;i<n;i++){
        if(!std::isfinite(out[i])||!std::isfinite(in[i])||std::abs(out[i]-in[i])*dt/g.mass[i]>1e-12)throw std::invalid_argument("unbalanced closed mass flux");
        if(out[i]*dt/g.mass[i]>.8)throw std::invalid_argument("transport CFL exceeds 0.8");
    }
    auto result=old;
    // Contraction <= 0.8/1.8. Fixed 64 positive iterations avoid absolute
    // early-stop erasing a dilute population. Check scaled residual afterwards.
    for(int iter=0;iter<64;iter++)for(std::size_t i=0;i<n;i++){
        const double denom=g.mass[i]+dt*out[i];
        for(int k=0;k<11;k++){
            double x=(g.mass[i]/denom)*old[i][k];
            for(const auto& d:donors[i])x+=(dt*d.second/denom)*result[d.first][k];
            if(!std::isfinite(x))throw std::invalid_argument("nonfinite transported value");
            result[i][k]=x;
        }
    }
    for(std::size_t i=0;i<n;i++)for(int k=0;k<11;k++){
        long double rhs=static_cast<long double>(g.mass[i])*old[i][k];
        long double scale=std::abs(rhs);
        for(const auto& d:donors[i]){const long double x=static_cast<long double>(dt)*d.second*result[d.first][k];rhs+=x;scale+=std::abs(x);}
        const long double lhs=(static_cast<long double>(g.mass[i])+static_cast<long double>(dt)*out[i])*result[i][k];
        if(std::abs(lhs-rhs)>1e-11L*(scale+std::abs(lhs))+1e-300L)throw std::runtime_error("transport residual exceeds tolerance");
    }
    return result;
}
inline Result step(const Parameters& p,const Graph& g,const std::vector<Vec>& old,const std::vector<double>& T,double dt){
    if(T.size()!=old.size())throw std::invalid_argument("temperature size mismatch");
    auto staged=old;std::vector<double> q(old.size());
    std::vector<std::array<double,2>> phaseHeat(old.size());
    for(std::size_t i=0;i<old.size();i++){
        q[i]=react(p,staged[i],T[i],dt);
        for(int j=0;j<2;j++)phaseHeat[i][j]=p[j].latentJkg*(staged[i][8+j]-old[i][8+j]);
    }
    auto advected=transport(g,staged,dt);
    for(const auto& v:advected)check(p,v);
    return {advected,q,phaseHeat};
}
// Darcy/enthalpy-porosity damping; positive rate in s^-1; no buoyancy source.
inline double drag(double alpha,double cu,double epsilon){
    if(!std::isfinite(alpha)||alpha<0||alpha>1||!std::isfinite(cu)||cu<=0||!std::isfinite(epsilon)||epsilon<=0)throw std::invalid_argument("invalid porosity drag");
    const double d=cu*(1-alpha)*(1-alpha)/(alpha*alpha*alpha+epsilon);
    if(!std::isfinite(d)||d<0)throw std::invalid_argument("nonfinite porosity drag");
    return d;
}
}
#endif
