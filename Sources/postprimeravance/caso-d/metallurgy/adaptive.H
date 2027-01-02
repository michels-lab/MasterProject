#ifndef MASTERPROJECT_METALLURGY_ADAPTIVE_H
#define MASTERPROJECT_METALLURGY_ADAPTIVE_H
#include "models.H"
namespace metallurgy {
struct Tolerance {double temperatureK,phaseFraction,carbonMass,momentRelative;};
struct Work {unsigned long accepted=0,rejected=0,trialSteps=0;double minAcceptedDt=1e99,maxAcceptedError=0;};
inline double scaled(double a,double b,double absTol,double relTol=0){
    return std::abs(a-b)/(absTol+relTol*std::max(std::abs(a),std::abs(b)));
}
inline double localError(const Config& p,const State& a,const State& b,const Tolerance& t){
    double e=std::max(scaled(a.T,b.T,t.temperatureK),scaled(a.solid,b.solid,t.phaseFraction));
    auto moments=[&](const Moments& x,const Moments& y,double sites){
        for(int j=0;j<4;j++)e=std::max(e,scaled(x[j],y[j],t.phaseFraction*sites*std::pow(.001,j),t.momentRelative));
    };
    if(a.model==Model::M2){
        for(int j=0;j<2;j++){
            e=std::max(e,scaled(a.population[8+j],b.population[8+j],t.phaseFraction));
            moments(caseDFluid::moments(a.population,j),caseDFluid::moments(b.population,j),p.pop[j].sitesM3);
        }
    }else if(a.model==Model::M3){
        const auto& x=a.micro;const auto& y=b.micro;
        for(auto v:std::array<std::array<double,2>,4>{{{{x.liquid,y.liquid}},{{x.primary,y.primary}},{{x.eutecticAustenite,y.eutecticAustenite}},{{x.graphite,y.graphite}}}})
            e=std::max(e,scaled(v[0],v[1],t.phaseFraction));
        for(auto v:std::array<std::array<double,2>,3>{{{{x.carbonLiquid,y.carbonLiquid}},{{x.carbonPrimary,y.carbonPrimary}},{{x.carbonEutecticAustenite,y.carbonEutecticAustenite}}}})
            e=std::max(e,scaled(v[0],v[1],t.carbonMass));
        moments(x.primaryMoments,y.primaryMoments,p.micro.primary.sites);
        moments(x.eutecticMoments,y.eutecticMoments,p.micro.eutectic.sites);
    }
    return e;
}
inline Step combine(const Step& a,const Step& b){return {b.state,a.heat+b.heat,a.primaryHeat+b.primaryHeat,a.eutecticHeat+b.eutecticHeat};}
inline Step adaptiveCached(const Config& p,const State& s,double dt,double loss,const Tolerance& tol,Work& w,const Step* cached){
    require(s.model==Model::M2||s.model==Model::M3,"adaptive step only for kinetic models");
    require(finite(dt)&&dt>=1e-8,"adaptive minimum dt reached");
    for(double x:{tol.temperatureK,tol.phaseFraction,tol.carbonMass,tol.momentRelative})require(finite(x)&&x>0,"invalid tolerance");
    const auto whole=cached?*cached:advance(p,s,dt,loss),first=advance(p,s,dt/2,loss),second=advance(p,first.state,dt/2,loss);
    w.trialSteps+=cached?2:3;
    const double e=localError(p,whole.state,second.state,tol);
    require(finite(e),"nonfinite local error");
    if(e<=1){
        ++w.accepted;w.minAcceptedDt=std::min(w.minAcceptedDt,dt/2);w.maxAcceptedError=std::max(w.maxAcceptedError,e);
        return combine(first,second);
    }
    ++w.rejected;
    auto a=adaptiveCached(p,s,dt/2,loss,tol,w,&first);
    auto b=adaptiveCached(p,a.state,dt/2,loss,tol,w,nullptr);
    return combine(a,b);
}
inline Step adaptive(const Config& p,const State& s,double dt,double loss,const Tolerance& tol,Work& w){return adaptiveCached(p,s,dt,loss,tol,w,nullptr);}
}
#endif
