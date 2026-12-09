#ifndef FS_C08_DiscreteVolumeBudget_H
#define FS_C08_DiscreteVolumeBudget_H
#include <cmath>

namespace Foam { namespace fsC08 {
// Per-cell volume fractions and increments over one accepted Euler step.
// All masses are kg/m3 of mesh and intrinsic densities are kg/m3.
template<class S> struct DiscreteVolumeBudget
{
    S oldVolume, newVolume, transport, conversion, density, residual;
    S liquidMassResidual, solidMassResidual;
};

template<class S> bool discreteVolumeBudget
(
    S ml0, S ms0, S ml, S ms, S rl0, S rs0, S rl, S rs,
    S transported, S converted, DiscreteVolumeBudget<S>& out
)
{
    const S inputs[]={ml0,ms0,ml,ms,rl0,rs0,rl,rs,transported,converted};
    for (S x: inputs) if (!std::isfinite(x)) return false;
    if (ml0<0 || ms0<0 || ml<0 || ms<0 || rl0<=0 || rs0<=0 || rl<=0 || rs<=0)
        return false;
    // Empty final cells have no physical final metal temperature/density.
    // Attribute complete evacuation at old density, without inventing
    // thermal contraction of absent metal. New cells use final density.
    const bool empty=ml==0 && ms==0;
    const S vl= S(1)/(empty ? rl0 : rl), vs=S(1)/(empty ? rs0 : rs);
    const S vl0=S(1)/rl0, vs0=S(1)/rs0;
    out.oldVolume=ml0*vl0+ms0*vs0;
    out.newVolume=ml/rl+ms/rs;
    out.transport=transported*vl;
    out.conversion=converted*(vs-vl);
    out.density=ml0*(vl-vl0)+ms0*(vs-vs0);
    out.residual=out.newVolume-out.oldVolume-out.transport-out.conversion-out.density;
    out.liquidMassResidual=ml-ml0-transported+converted;
    out.solidMassResidual=ms-ms0-converted;
    const S outputs[]={out.oldVolume,out.newVolume,out.transport,out.conversion,
        out.density,out.residual,out.liquidMassResidual,out.solidMassResidual};
    for (S x: outputs) if (!std::isfinite(x)) return false;
    return true;
}
}}
#endif
