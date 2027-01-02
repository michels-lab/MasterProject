#ifndef FS_C08_EQUILIBRIUM_ENERGY_H
#define FS_C08_EQUILIBRIUM_ENERGY_H
#include <cmath>
namespace Foam { namespace fsC08 {
template<class S> struct EquilibriumEnergyState
{
    S u, sensibleCv, phaseCv, tangent;
};
// Total metal mass is fixed by conservative transport; the phase law
// partitions that mass at trial T. No extra latent source is introduced.
template<class S> bool equilibriumEnergyState
(
    S f, S df, S ul, S us, S cvl, S cvs,
    EquilibriumEnergyState<S>& state
)
{
    const S args[]={f,df,ul,us,cvl,cvs};
    for(S x:args)if(!std::isfinite(x))return false;
    if(f<0||f>1||cvl<=0||cvs<=0)return false;
    state.u=(S(1)-f)*ul+f*us;
    state.sensibleCv=(S(1)-f)*cvl+f*cvs;
    state.phaseCv=(us-ul)*df;
    state.tangent=state.sensibleCv+state.phaseCv;
    return std::isfinite(state.u)&&std::isfinite(state.tangent)
        &&state.sensibleCv>0&&state.tangent>0;
}
}}
#endif
