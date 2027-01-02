#ifndef MASTERPROJECT_METALLURGY_MICROMACRO_H
#define MASTERPROJECT_METALLURGY_MICROMACRO_H
// Independent hypoeutectic Fe-C reduced model, synthetic until material receipt.
// Not a reproduction of a published complete microsegregation model.
#include "../populationKinetics.H"
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
namespace metallurgy {
using caseDPopulation::Moments;
inline void require(bool ok,const char* what){if(!ok)throw std::invalid_argument(what);}
inline bool finite(double x){return std::isfinite(x);}
constexpr double sphere=4.1887902047863909846;
struct Growth {double sites,barrier,mu,exponent;};
struct Material {
    double cp, carbon0, carbonEutectic, partitionPrimary, partitionEutectic;
    double eutecticK, liquidusSlope, eutecticBand, latentPrimary, latentEutectic;
    Growth primary,eutectic;
};
inline void validate(const Material& p){
    for(double x:{p.cp,p.carbon0,p.carbonEutectic,p.partitionPrimary,p.partitionEutectic,p.eutecticK,p.liquidusSlope,p.eutecticBand,p.latentPrimary,p.latentEutectic})
        require(finite(x)&&x>0,"invalid positive material parameter");
    require(p.carbon0<=p.carbonEutectic&&p.carbonEutectic<1&&p.partitionPrimary<1&&p.partitionEutectic<1,"hypoeutectic partition domain only");
    require(p.eutecticBand<p.carbonEutectic,"invalid eutectic activation band");
    for(auto g:{p.primary,p.eutectic})for(double x:{g.sites,g.barrier,g.mu,g.exponent})require(finite(x)&&x>0,"invalid growth parameter");
}
inline Material synthetic(){return {800.,.035,.043,.5,.5,1400.,12500.,.0005,200000.,220000.,{1e10,60,1e-6,2},{1e10,60,1e-6,2}};}
struct MicroState {
    double liquid=1,primary=0,eutecticAustenite=0,graphite=0;
    double carbonLiquid=0,carbonPrimary=0,carbonEutecticAustenite=0;
    Moments primaryMoments{},eutecticMoments{};
};
inline double eutecticMass(const MicroState& s){return s.eutecticAustenite+s.graphite;}
inline double carbon(const MicroState& s){return s.carbonLiquid+s.carbonPrimary+s.carbonEutecticAustenite+s.graphite;}
inline double latent(const Material& p,const MicroState& s){return p.latentPrimary*s.primary+p.latentEutectic*eutecticMass(s);}
inline double liquidCarbon(const MicroState& s){return s.liquid>0?s.carbonLiquid/s.liquid:0.;}
inline void check(const Material& p,const MicroState& s){
    validate(p);
    for(double x:{s.liquid,s.primary,s.eutecticAustenite,s.graphite,s.carbonLiquid,s.carbonPrimary,s.carbonEutecticAustenite})
        require(finite(x)&&x>=0&&x<=1+1e-12,"invalid phase/carbon inventory");
    require(std::abs(s.liquid+s.primary+eutecticMass(s)-1)<2e-11,"mass inventory");
    require(std::abs(carbon(s)-p.carbon0)<2e-11,"carbon inventory");
    require(s.carbonLiquid<=s.liquid&&s.carbonPrimary<=s.primary&&s.carbonEutecticAustenite<=s.eutecticAustenite,"carbon outside host phase");
    require(s.liquid==0||liquidCarbon(s)<=p.carbonEutectic+2e-11,"liquid composition outside supported domain");
    for(int j=0;j<2;j++){
        const auto g=j?p.eutectic:p.primary;
        caseDPopulation::validate({p.eutecticK,g.sites,g.barrier,g.mu,g.exponent,1,1},j?s.eutecticMoments:s.primaryMoments);
    }
}
inline MicroState initial(const Material& p){validate(p);MicroState s;s.carbonLiquid=p.carbon0;return s;}
// Advance radial moments for nuclei activated at the beginning of the frozen-T
// interval. No fixed independent phase capacity; both reactions spend liquid.
inline double hazard(Growth g,Moments& m,double undercool,double dt){
    if(undercool<=0||dt==0)return 0.;
    const double n=std::max(m[0],g.sites*std::exp(-g.barrier/undercool));
    const double a=g.mu*std::pow(undercool,g.exponent)*dt;
    require(finite(a)&&a>=0,"invalid radial advance");
    const double delta=3*a*m[2]+3*a*a*m[1]+a*a*a*n;
    Moments next{{n,m[1]+a*n,m[2]+2*a*m[1]+a*a*n,m[3]+delta}};
    for(double x:next)require(finite(x)&&x>=0,"invalid grown moment");
    m=next;
    return -std::expm1(-sphere*delta);
}
struct Reaction {MicroState state;double primaryHeat=0,eutecticHeat=0;};
inline Reaction reactAtLiquidus(const Material& p,const MicroState& old,double T,double dt,double liquidus){
    check(p,old);require(finite(T)&&T>0&&finite(dt)&&dt>=0,"invalid reaction clock");
    Reaction r{old,0,0};auto& s=r.state;
    if(dt==0||s.liquid<=1e-14)return r;
    const double cl=liquidCarbon(s);
    require(finite(liquidus)&&liquidus>=p.eutecticK,"invalid liquidus table value");
    // Analytic Scheil update for perfectly mixed residual liquid, constant k,
    // negligible solid diffusion. Cap at the declared eutectic composition.
    if(cl<p.carbonEutectic-1e-14&&T<liquidus){
        const double avail=s.liquid*(-std::expm1(std::log(cl/p.carbonEutectic)/(1-p.partitionPrimary)));
        const double raw=s.liquid*hazard(p.primary,s.primaryMoments,liquidus-T,dt);
        const double dm=std::min(raw,avail);
        if(dm>0){
            const double logRemaining=std::log1p(-dm/s.liquid);
            const double dc=-s.carbonLiquid*std::expm1(p.partitionPrimary*logRemaining);
            s.liquid-=dm;s.primary+=dm;s.carbonLiquid-=dc;s.carbonPrimary+=dc;
            r.primaryHeat=p.latentPrimary*dm;
        }
    }
    // Reduced stable eutectic closure: consume the same parent-liquid
    // composition as a mixture of austenite and pure graphite. A finite
    // activation band permits overlap; primary-first split converges as dt->0.
    if(s.liquid>1e-14&&liquidCarbon(s)>=p.carbonEutectic-p.eutecticBand&&T<p.eutecticK){
        const double c=liquidCarbon(s),ca=p.partitionEutectic*c;
        const double dm=s.liquid*hazard(p.eutectic,s.eutecticMoments,p.eutecticK-T,dt);
        const double dg=dm*(c-ca)/(1-ca);
        const double da=dm-dg;
        // Debit carbon in proportion to the actual liquid mass consumed.
        const double dc=dm==s.liquid?s.carbonLiquid:dm*c;
        s.liquid-=dm;s.carbonLiquid-=dc;s.eutecticAustenite+=da;s.graphite+=dg;s.carbonEutecticAustenite+=dc-dg;
        r.eutecticHeat=p.latentEutectic*dm;
    }
    check(p,s);
    require(finite(r.primaryHeat)&&finite(r.eutecticHeat)&&r.primaryHeat>=0&&r.eutecticHeat>=0,"invalid reaction heat");
    require(std::abs(latent(p,s)-latent(p,old)-r.primaryHeat-r.eutecticHeat)<1e-7,"latent inventory");
    return r;
}
inline Reaction react(const Material& p,const MicroState& old,double T,double dt){
    const double cl=old.liquid>1e-14?liquidCarbon(old):p.carbonEutectic;
    // check() in reactAtLiquidus still rejects compositions outside its domain.
    // At the eutectic endpoint, suppress only the roundoff-induced negative slope term.
    return reactAtLiquidus(p,old,T,dt,p.eutecticK+p.liquidusSlope*std::max(0.,p.carbonEutectic-cl));
}
}
#endif
