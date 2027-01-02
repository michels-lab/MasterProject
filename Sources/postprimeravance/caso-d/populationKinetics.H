#ifndef MICHEL_CASE_D_POPULATION_H
#define MICHEL_CASE_D_POPULATION_H
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <stdexcept>

namespace caseDPopulation {
// Nuclei density and radial moments per unit volume; all coefficients explicit.
struct Phase { double equilibriumK, sitesM3, barrierK, growth, exponent, latentJkg, capacity; };
using Moments = std::array<double,4>; // m^-3, m^-2, m^-1, dimensionless
using State = std::array<Moments,2>;
using Parameters = std::array<Phase,2>;
struct Step { State state; std::array<double,2> fraction; double releasedJkg; };
inline bool finite(double x) { return std::isfinite(x); }
inline void validate(const Phase& p) {
    for(double x:{p.equilibriumK,p.sitesM3,p.barrierK,p.growth,p.exponent,p.latentJkg,p.capacity})
        if(!finite(x)||x<=0) throw std::invalid_argument("invalid positive population parameter");
    if(p.capacity>1) throw std::invalid_argument("invalid phase capacity");
}
inline void validate(const Phase& p,const Moments& m) {
    validate(p);
    for(double x:m) if(!finite(x)||x<0) throw std::invalid_argument("invalid moment");
    if(m[0]>p.sitesM3*(1+1e-12) || (m[0]==0 && (m[1]>0||m[2]>0||m[3]>0)))
        throw std::invalid_argument("inconsistent population inventory");
    for(int j=1;j<=2;j++) {
        // Account for one representable rounding interval in each stored moment;
        // subnormal M3 can lose relative precision at negligible nucleation.
        const auto upper=[](double x){const double u=std::nextafter(x,std::numeric_limits<double>::infinity());return finite(u)?u:x;};
        const long double middle=std::nextafter(m[j],0.0);
        const long double lhs=middle*middle;
        const long double rhs=static_cast<long double>(upper(m[j-1]))*upper(m[j+1]);
        if(lhs>rhs*(1+1e-10L)) throw std::invalid_argument("inconsistent population moments");
    }
}
inline double fraction(const Phase& p,const Moments& m) {
    constexpr double sphere=4.1887902047863909846;
    return p.capacity*(-std::expm1(-sphere*m[3]));
}
inline Moments advancePhase(const Phase& p,Moments m,double T,double dt) {
    validate(p,m);
    if(!finite(T)||T<=0||!finite(dt)||dt<0) throw std::invalid_argument("invalid temperature or step");
    const double dT=p.equilibriumK-T;
    if(dt==0||dT<=0||fraction(p,m)==p.capacity) return m;
    // Cumulative activation at the maximum undercooling: no new nuclei on reheating.
    m[0]=std::max(m[0],p.sitesM3*std::exp(-p.barrierK/dT));
    const double a=p.growth*std::pow(dT,p.exponent)*dt;
    if(!finite(a)) throw std::invalid_argument("nonfinite radial advance");
    // New nuclei start at zero radius (critical radius neglected); frozen-T growth.
    Moments next{m[0],m[1]+a*m[0],m[2]+2*a*m[1]+a*a*m[0],
                 m[3]+3*a*m[2]+3*a*a*m[1]+a*a*a*m[0]};
    validate(p,next);
    return next;
}
inline Step advance(const Parameters& p,const State& s,double T,double dt) {
    if(p[0].equilibriumK<=p[1].equilibriumK || std::abs(p[0].capacity+p[1].capacity-1)>1e-12)
        throw std::invalid_argument("invalid two-reaction ordering or inventory");
    Step result{};
    for(int i=0;i<2;i++) {
        result.state[i]=advancePhase(p[i],s[i],T,dt);
        result.fraction[i]=fraction(p[i],result.state[i]);
        result.releasedJkg+=p[i].latentJkg*(result.fraction[i]-fraction(p[i],s[i]));
    }
    if(!finite(result.releasedJkg)||result.releasedJkg<0) throw std::invalid_argument("invalid latent energy");
    return result;
}
} // namespace caseDPopulation
#endif
