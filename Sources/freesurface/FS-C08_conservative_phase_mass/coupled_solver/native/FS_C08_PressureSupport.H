#ifndef FS_C08_PRESSURE_SUPPORT_H
#define FS_C08_PRESSURE_SUPPORT_H
#include <cmath>
namespace Foam { namespace fsC08 {
// A zero operator row has no pressure response. Choosing dp=0 there
// fixes only an undetermined increment, NOT the local volume residual.
// A zero assembled diagonal with physical conductance/storage is an
// inconsistent or underflowed operator and must never be regularised.
enum class PressureRow { active, isolatedGauge, invalid };
template<class S> PressureRow pressureRow(S assembledDiagonal, bool physicalSupport)
{
    if (!std::isfinite(assembledDiagonal) || assembledDiagonal<0)
        return PressureRow::invalid;
    if (assembledDiagonal>0)
        return PressureRow::active;
    return physicalSupport ? PressureRow::invalid : PressureRow::isolatedGauge;
}
}}
#endif
