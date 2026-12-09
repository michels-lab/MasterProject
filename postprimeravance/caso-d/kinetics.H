#ifndef MICHEL_CASE_D_KINETICS_H
#define MICHEL_CASE_D_KINETICS_H
#include <cmath>
#include <stdexcept>

namespace caseD {
// All parameters are explicit. Fractions are mass fractions of the original metal.
struct Phase { double equilibriumK, nucleationUndercoolingK, k, exponent, latentJkg; };
struct Parameters { Phase gamma, eutectic; double gammaCapacity; };
struct State { double gamma, eutectic; };
struct Step { State state; double releasedJkg; };
inline bool finite(double x) { return std::isfinite(x); }
inline void validate(const Phase& p) {
    if (!finite(p.equilibriumK) || !finite(p.nucleationUndercoolingK) ||
        !finite(p.k) || !finite(p.exponent) || !finite(p.latentJkg) ||
        p.equilibriumK <= 0 || p.nucleationUndercoolingK <= 0 ||
        p.nucleationUndercoolingK >= p.equilibriumK || p.k <= 0 ||
        p.exponent <= 0 || p.latentJkg <= 0) throw std::invalid_argument("invalid phase parameters");
}
inline void validate(const Parameters& p) {
    validate(p.gamma); validate(p.eutectic);
    if (!finite(p.gammaCapacity) || p.gammaCapacity <= 0 || p.gammaCapacity >= 1 ||
        p.gamma.equilibriumK <= p.eutectic.equilibriumK ||
        p.gamma.equilibriumK-p.gamma.nucleationUndercoolingK <=
        p.eutectic.equilibriumK-p.eutectic.nucleationUndercoolingK)
        throw std::invalid_argument("invalid hypoeutectic phase ordering or capacity");
}
inline double advancePhase(const Phase& p, double cap, double f, double T, double dt) {
    const double dT = p.equilibriumK-T;
    // Phenomenological site activation: once transformed material exists, growth
    // continues below equilibrium, including during recalescence. No remelting.
    // Resolve only roundoff at the activation threshold; never use a thermal-fit tolerance.
    constexpr double activationRoundoffK = 1e-8;
    if (dT <= 0 || (f == 0 && dT + activationRoundoffK < p.nucleationUndercoolingK) || f == cap || dt == 0) return f;
    const double rate = p.k*std::pow(dT,p.exponent);
    if (!finite(rate) || !finite(rate*dt)) throw std::invalid_argument("nonfinite kinetic rate");
    const double df = (cap-f)*(-std::expm1(-rate*dt));
    const double next = f+df;
    return next > cap ? cap : next;
}
inline Step advance(const Parameters& p, State s, double T, double dt) {
    validate(p);
    if (!finite(T) || T <= 0 || !finite(dt) || dt < 0 || !finite(s.gamma) ||
        !finite(s.eutectic) || s.gamma < 0 || s.gamma > p.gammaCapacity ||
        s.eutectic < 0 || s.eutectic > 1-p.gammaCapacity)
        throw std::invalid_argument("invalid kinetic state, temperature or step");
    State n{advancePhase(p.gamma,p.gammaCapacity,s.gamma,T,dt),
            advancePhase(p.eutectic,1-p.gammaCapacity,s.eutectic,T,dt)};
    double q = p.gamma.latentJkg*(n.gamma-s.gamma)+p.eutectic.latentJkg*(n.eutectic-s.eutectic);
    if (!finite(q) || q < 0) throw std::invalid_argument("invalid latent energy");
    return {n,q};
}
} // namespace caseD
#endif
