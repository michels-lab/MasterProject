#include "adaptive.H"
#include <sstream>
#include <iostream>
using namespace metallurgy;
Step legacy(const Config& p,const State& s,double dt,double loss,const Tolerance& t,Work& w){
    auto a=advance(p,s,dt,loss),b=advance(p,s,dt/2,loss),c=advance(p,b.state,dt/2,loss);
    w.trialSteps+=3;
    if(localError(p,a.state,c.state,t)<=1){++w.accepted;return combine(b,c);}
    ++w.rejected;
    auto left=legacy(p,s,dt/2,loss,t,w);auto right=legacy(p,left.state,dt/2,loss,t,w);
    return combine(left,right);
}
int main(){
    Config p;Tolerance t{.002,2e-6,2e-8,2e-4};
    for(auto id:{Model::M2,Model::M3}){
        auto a=initial(id,p,1510.),b=a;Work x,y;
        for(int i=0;i<1000;i++){
            auto u=legacy(p,a,.1,4000,t,x),v=adaptive(p,b,.1,4000,t,y);
            std::stringstream sa,sb;write(sa,u.state);write(sb,v.state);
            require(sa.str()==sb.str()&&u.heat==v.heat&&u.primaryHeat==v.primaryHeat&&u.eutecticHeat==v.eutecticHeat,"cached integrator changed result");
            a=u.state;b=v.state;
        }
        require(x.accepted==y.accepted&&x.rejected==y.rejected&&x.trialSteps-y.trialSteps==y.rejected&&y.rejected>0,"cache work count");
        std::cout<<name(id)<<" legacy_evals="<<x.trialSteps<<" cached_evals="<<y.trialSteps<<" exact_state=true\n";
    }
}
