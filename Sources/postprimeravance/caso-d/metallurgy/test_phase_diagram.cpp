#include "phaseDiagram.H"
#include <iostream>
using namespace metallurgy;
void close(double a,double b,double tol,const char* msg){require(std::abs(a-b)<=tol,msg);}
int main(){
    auto p=synthetic();
    PhaseDiagram linear(0.02,1400.,{{.035,1500.,.5,.5},{.039,1450.,.5,.5},{.043,1400.,.5,.5}},"synthetic linear hypothesis");
    PhaseDiagram curved(0.02,1400.,{{.035,1500.,.4,.55},{.039,1465.,.45,.5},{.043,1400.,.5,.45}},"synthetic perturbation");
    // Admissible roundoff slightly above the eutectic composition must not
    // trigger a false liquidus failure; a real domain violation still fails.
    auto edge=initial(p);edge.liquid=p.carbon0/(p.carbonEutectic+1e-14);
    edge.primary=1-edge.liquid;
    auto endpoint=react(p,edge,1390.,.005);
    close(carbon(endpoint.state),p.carbon0,2e-11,"endpoint roundoff");
    auto invalid=edge;invalid.liquid=p.carbon0/(p.carbonEutectic+1e-6);invalid.primary=1-invalid.liquid;
    bool domainRejected=false;try{react(p,invalid,1390.,.005);}catch(const std::invalid_argument&){domainRejected=true;}
    require(domainRejected,"real eutectic domain violation rejected");
    auto a=initial(p),b=a,c=a;double Ta=1510.,Tb=Ta,Tc=Ta,maxDiff=0;
    for(int i=0;i<20000;i++){
        auto x=react(p,a,Ta,.005),y=reactV2(p,linear,.02,b,Tb,.005),z=reactV2(p,curved,.02,c,Tc,.005);
        Ta+=(x.primaryHeat+x.eutecticHeat-20)/p.cp;Tb+=(y.primaryHeat+y.eutecticHeat-20)/p.cp;
        Tc+=(z.primaryHeat+z.eutecticHeat-20)/p.cp;a=x.state;b=y.state;c=z.state;
        close(Ta,Tb,1e-7,"linear reference T parity");close(a.graphite,b.graphite,1e-10,"linear graphite parity");
        close(carbon(c),p.carbon0,2e-11,"curved carbon conservation");
        maxDiff=std::max(maxDiff,std::abs(Ta-Tc));
    }
    require(maxDiff>.01&&c.graphite>0,"table perturbation must affect evolution");
    auto left=react(p,initial(p),1450.,.1).state;auto right=c;
    auto u=blend(left,right,.3),v=blend(right,left,.3);
    close(carbon(u)+carbon(v),carbon(left)+carbon(right),1e-12,"transport carbon conservation");
    close(latent(p,u)+latent(p,v),latent(p,left)+latent(p,right),1e-8,"transport latent inventory conservation");
    close(u.graphite+v.graphite,left.graphite+right.graphite,1e-12,"transport graphite conservation");
    check(p,u);check(p,v);
    bool rejected=false;try{linear.at(.034,.02);}catch(const std::invalid_argument&){rejected=true;}require(rejected,"no C extrapolation");
    rejected=false;try{linear.at(.035,.03);}catch(const std::invalid_argument&){rejected=true;}require(rejected,"no Si extrapolation");
    std::cout<<"M3_V2_TABLE_PASS linear_parity=true curved_max_T_difference_K="<<maxDiff<<" exchange_conservation=true\n";
}
