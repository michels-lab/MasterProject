#ifndef FS_C08_PRESSURE_SUPPORT_H
#define FS_C08_PRESSURE_SUPPORT_H
#include <cmath>
#include <cstddef>
#include <vector>
#include <utility>
#include <stdexcept>
#include <limits>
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
// One gauge per connected component with no pressure boundary or storage.
// Edges are only nonzero phase conductances, never mesh adjacency alone.
// The removed equation must still be audited against the original fluxes.
class PressureComponents
{
    std::vector<std::size_t> parent_;
    std::vector<bool> anchored_;
public:
    explicit PressureComponents(std::size_t n):parent_(n),anchored_(n,false)
    {for(std::size_t i=0;i<n;++i)parent_[i]=i;}
    std::size_t root(std::size_t i)
    {
        if(i>=parent_.size())throw std::out_of_range("pressure graph cell");
        while(parent_[i]!=i){parent_[i]=parent_[parent_[i]];i=parent_[i];}
        return i;
    }
    void connect(std::size_t i,std::size_t j)
    {
        i=root(i);j=root(j);
        if(i==j)return;
        if(i>j)std::swap(i,j);
        parent_[j]=i;anchored_[i]=anchored_[i]||anchored_[j];
    }
    void anchor(std::size_t i){anchored_[root(i)]=true;}
    std::vector<std::size_t> references
    (
        std::size_t preferred=std::numeric_limits<std::size_t>::max()
    )
    {
        const auto none=std::numeric_limits<std::size_t>::max();
        const auto preferredRoot=preferred==none ? none : root(preferred);
        std::vector<std::size_t> r;
        for(std::size_t i=0;i<parent_.size();++i)
            if(root(i)==i&&!anchored_[i])
                r.push_back(i==preferredRoot?preferred:i);
        return r;
    }
};
}}
#endif
