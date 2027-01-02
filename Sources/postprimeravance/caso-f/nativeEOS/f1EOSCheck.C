#include "icoTabulated.H"
#include "rhoConst.H"
#include "specie.H"
#include "IStringStream.H"
#include "IOstreams.H"
#include <cmath>
int main(){
    using namespace Foam;
    IStringStream stream("specie { molWeight 56; } equationOfState { rho { values ((293.15 7200) (873.15 7050) (1273.15 6930) (1423.15 6900) (1473.15 6820) (1573.15 6740) (1773.15 6580)); } }");
    dictionary dict(stream);
    icoTabulated<specie> eos("castIron",dict);
    IStringStream cstream("specie { molWeight 56; } equationOfState { rho 6820; }");
    dictionary cd(cstream);
    rhoConst<specie> constant("control",cd);
    const scalar p=1e5,T=1523.15;
    const scalar r=eos.rho(p,T);
    if(std::abs(r-6780)>1e-8||eos.psi(p,T)!=0||eos.rho(2*p,T)!=r||std::abs(eos.h(2*p,T)-eos.h(p,T)-p/r)>1e-10||constant.rho(p,T)!=6820)return 1;
    const scalar volume=1e-6,dt=1;
    const scalar m0=volume*eos.rho(p,1573.15),m1=volume*eos.rho(p,1473.15);
    const scalar inflow=(m1-m0)/dt;
    if(std::abs(inflow-8e-5)>1e-12)return 2;
    Info.precision(17);
    Info<<"F1_NATIVE_EOS_PASS rho="<<r<<" psi="<<eos.psi(p,T)<<" delta_h_pressure="<<p/r<<" required_open_inflow_kg_s="<<inflow<<nl;
    return 0;
}
