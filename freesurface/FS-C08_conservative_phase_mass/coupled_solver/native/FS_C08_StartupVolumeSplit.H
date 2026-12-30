#ifndef FS_C08_StartupVolumeSplit_H
#define FS_C08_StartupVolumeSplit_H
#include <cmath>

namespace Foam { namespace fsC08 {
// Exact partition of the OLD metal inventory forcing at a fixed pressure
// linearization. All outputs are dimensionless cell-volume increments,
// NOT rates. Convention: geometry -> pressure at old T -> temperature at
// trial p -> equilibrium repartition at trial T,p. The order is explicit
// because a T,p decomposition is path dependent. No solver state changes.
template<class S> struct StartupVolumeSplit
{
    S geometry, pressure, thermal, conversion, reference, total;
};

template<class S> bool startupVolumeSplit
(
    S ml0, S ms0, S rl0, S rs0, S rl, S rs, S rhoEq,
    S alpha0, S p0, S p, S K, bool trialHasMetal,
    StartupVolumeSplit<S>& out
)
{
    const S args[]={ml0,ms0,rl0,rs0,rl,rs,rhoEq,alpha0,p0,p,K};
    for (S x: args) if (!std::isfinite(x)) return false;
    if (ml0<0 || ms0<0 || rl0<=0 || rs0<=0 || rl<=0 || rs<=0
        || rhoEq<=0 || alpha0<0 || alpha0>1 || p0<=0 || p<=0 || K<0)
        return false;
    out=StartupVolumeSplit<S>{};
    const S mass=ml0+ms0;
    const S v0=ml0/rl0+ms0/rs0;
    const S equilibrium=mass/rhoEq;
    out.geometry=v0-alpha0;
    out.total=equilibrium-alpha0;
    if (mass>0)
    {
        if (!trialHasMetal)
        {
            // An evacuated row can use an inert reference rhoEq.
            // Do not mislabel that extrapolation as material conversion.
            out.reference=equilibrium-v0;
        }
        else
        {
            const S dpOverK=K>0 ? -(p-p0)/K : S(0);
            const S ratio=std::exp(dpOverK);
            if (!std::isfinite(ratio) || ratio<=0) return false;
            // expm1 retains very small volume changes.
            out.pressure=v0*std::expm1(dpOverK);
            const S vAtTrialP=v0*ratio;
            const S vFixedMass=ml0/rl+ms0/rs;
            out.thermal=vFixedMass-vAtTrialP;
            out.conversion=equilibrium-vFixedMass;
        }
    }
    const S results[]={out.geometry,out.pressure,out.thermal,
        out.conversion,out.reference,out.total};
    for (S x: results) if (!std::isfinite(x)) return false;
    return true;
}
}}
#endif
