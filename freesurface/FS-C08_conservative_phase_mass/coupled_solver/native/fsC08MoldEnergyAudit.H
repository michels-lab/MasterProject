/* FS-C08, GPL-3.0-or-later. Read-only accepted-state audit of the
 * native OpenFOAM Foundation14 solid region, not a replacement PDE.
 */
#ifndef fsC08MoldEnergyAudit_H
#define fsC08MoldEnergyAudit_H
#include "solid.H"

namespace Foam { namespace solvers {
class fsC08MoldEnergyAudit : public solid
{
    scalarField previousEnergyDensity_;
    label previousTimeIndex_;
    void checkContract();
    void snapshot();
public:
    TypeName("fsC08MoldEnergyAudit");
    explicit fsC08MoldEnergyAudit(fvMesh& mesh);
    virtual ~fsC08MoldEnergyAudit() = default;
    virtual void preSolve() override;
    virtual void postSolve() override;
};
}}
#endif
