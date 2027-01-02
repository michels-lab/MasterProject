#include "FS_C08_EquilibriumEnergy.H"
#include <cassert>
#include <cmath>
#include <iostream>
using Foam::fsC08::EquilibriumEnergyState;
using Foam::fsC08::equilibriumEnergyState;
int main()
{
    EquilibriumEnergyState<double> r{};
    const double f=.600466277985,df=-.79906744403,cv=827.,latent=228600.;
    const double us=cv*(1422.5-1423.),ul=us+latent;
    assert(equilibriumEnergyState(f,df,ul,us,cv,cv,r));
    assert(std::abs(r.tangent-183493.817705258)<1e-6);
    assert(std::abs(r.u-(us+(1-f)*latent))<1e-8);
    assert(r.sensibleCv==cv);
    assert(equilibriumEnergyState(0.,0.,ul,us,cv,cv,r)&&r.tangent==cv);
    assert(equilibriumEnergyState(1.,0.,ul,us,cv,cv,r)&&r.u==us);
    assert(!equilibriumEnergyState(.5,1.,ul,us,cv,cv,r));
    assert(!equilibriumEnergyState(1.01,0.,ul,us,cv,cv,r));
    std::cout<<"FS_C08_EQUILIBRIUM_STORAGE_JACOBIAN_PASS__NO_CFD\n";
}
