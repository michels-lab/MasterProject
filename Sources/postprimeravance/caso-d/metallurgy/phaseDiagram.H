#ifndef MASTERPROJECT_METALLURGY_PHASE_DIAGRAM_H
#define MASTERPROJECT_METALLURGY_PHASE_DIAGRAM_H
#include "microMacro.H"
#include <vector>
#include <string>
namespace metallurgy {
struct EquilibriumRow{double carbon,Tliquidus,kPrimary,kEutectic;};
class PhaseDiagram {
    double silicon_,eutecticK_;
    std::vector<EquilibriumRow> rows_;
    std::string provenance_;
public:
    PhaseDiagram(double silicon,double eutecticK,std::vector<EquilibriumRow> rows,std::string provenance):
        silicon_(silicon),eutecticK_(eutecticK),rows_(std::move(rows)),provenance_(std::move(provenance)){
        require(finite(silicon_)&&silicon_>=0&&silicon_<1&&finite(eutecticK_)&&eutecticK_>0&&!provenance_.empty()&&rows_.size()>=2,"invalid diagram metadata");
        for(std::size_t i=0;i<rows_.size();i++){
            const auto r=rows_[i];
            require(finite(r.carbon)&&r.carbon>0&&r.carbon<1&&finite(r.Tliquidus)&&r.Tliquidus>=eutecticK_&&
                finite(r.kPrimary)&&r.kPrimary>0&&r.kPrimary<1&&finite(r.kEutectic)&&r.kEutectic>0&&r.kEutectic<1,"invalid diagram row");
            if(i)require(rows_[i-1].carbon<r.carbon&&rows_[i-1].Tliquidus>=r.Tliquidus,"invalid hypoeutectic liquidus ordering");
        }
        require(rows_.back().Tliquidus==eutecticK_,"eutectic endpoint mismatch");
    }
    EquilibriumRow at(double carbon,double silicon) const{
        require(silicon==silicon_,"nominal silicon slice mismatch; no interpolation in Si");
        require(finite(carbon)&&carbon>=rows_.front().carbon&&carbon<=rows_.back().carbon+2e-11,"carbon outside phase diagram");
        // Roundoff at the exact terminal composition only, never extrapolate.
        carbon=std::min(carbon,rows_.back().carbon);
        for(std::size_t i=1;i<rows_.size();i++)if(carbon<=rows_[i].carbon){
            const auto a=rows_[i-1],b=rows_[i];double w=(carbon-a.carbon)/(b.carbon-a.carbon);
            return {carbon,a.Tliquidus+w*(b.Tliquidus-a.Tliquidus),a.kPrimary+w*(b.kPrimary-a.kPrimary),
                a.kEutectic+w*(b.kEutectic-a.kEutectic)};
        }
        throw std::logic_error("diagram lookup");
    }
    double eutecticK()const{return eutecticK_;}
    double eutecticCarbon()const{return rows_.back().carbon;}
};
inline Reaction reactV2(Material p,const PhaseDiagram& diagram,double nominalSi,const MicroState& old,double T,double dt){
    require(p.carbonEutectic==diagram.eutecticCarbon()&&p.eutecticK==diagram.eutecticK(),"diagram material endpoint mismatch");
    check(p,old);
    if(old.liquid<=1e-14||dt==0)return react(p,old,T,dt);
    const auto eq=diagram.at(liquidCarbon(old),nominalSi);
    // Local partition coefficients frozen over the step; temporal convergence
    // required. Nominal Si is a parameter, not a transported Si inventory.
    p.partitionPrimary=eq.kPrimary;p.partitionEutectic=eq.kEutectic;
    return reactAtLiquidus(p,old,T,dt,eq.Tliquidus);
}
// Conservative fixed-density mixing for a two-cell equal-mass exchange.
// Exact per-field mass fractions and moment density proxy; mixing creates no
// reaction heat. A graph solver must generalize face flux and continuity.
inline MicroState blend(const MicroState& a,const MicroState& b,double w){
    require(finite(w)&&w>=0&&w<=1,"invalid mass exchange fraction");
    auto z=a;auto mix=[&](double x,double y){return (1-w)*x+w*y;};
    z.liquid=mix(a.liquid,b.liquid);z.primary=mix(a.primary,b.primary);
    z.eutecticAustenite=mix(a.eutecticAustenite,b.eutecticAustenite);z.graphite=mix(a.graphite,b.graphite);
    z.carbonLiquid=mix(a.carbonLiquid,b.carbonLiquid);z.carbonPrimary=mix(a.carbonPrimary,b.carbonPrimary);
    z.carbonEutecticAustenite=mix(a.carbonEutecticAustenite,b.carbonEutecticAustenite);
    for(int j=0;j<4;j++){z.primaryMoments[j]=mix(a.primaryMoments[j],b.primaryMoments[j]);z.eutecticMoments[j]=mix(a.eutecticMoments[j],b.eutecticMoments[j]);}
    return z;
}
}
#endif
