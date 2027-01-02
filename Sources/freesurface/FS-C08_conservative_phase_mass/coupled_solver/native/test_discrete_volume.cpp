#include "FS_C08_DiscreteVolumeBudget.H"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <limits>
using Foam::fsC08::discreteVolumeBudget;
using Foam::fsC08::DiscreteVolumeBudget;
int main() {
    DiscreteVolumeBudget<double> b{};
    auto close=[](double x,double y){return std::abs(x-y)<1e-12;};
    // Pure conversion, including contraction and reverse melting.
    assert(discreteVolumeBudget(7000.,0.,3500.,3500.,7000.,7300.,7000.,7300.,0.,3500.,b));
    assert(b.conversion<0 && close(b.residual,0) && close(b.liquidMassResidual,0));
    assert(discreteVolumeBudget(3500.,3500.,7000.,0.,7000.,7300.,7000.,7300.,0.,-3500.,b));
    assert(b.conversion>0 && close(b.residual,0));
    // Transport + conversion + simultaneous change in phase densities.
    assert(discreteVolumeBudget(4000.,1000.,4300.,1700.,7000.,7300.,7100.,7400.,1000.,700.,b));
    assert(close(b.residual,0) && close(b.solidMassResidual,0) && b.transport>0 && b.density<0);
    // Newly filled / emptied cell; inert missing-metal density not used for evacuation.
    assert(discreteVolumeBudget(0.,0.,50.,50.,1.,1.,7000.,7300.,100.,50.,b));
    assert(close(b.residual,0) && close(b.density,0));
    assert(discreteVolumeBudget(100.,0.,0.,0.,7000.,7300.,1.,1.,-100.,0.,b));
    assert(close(b.residual,0) && close(b.density,0) && close(b.transport,-100./7000.));
    // A conservation defect is reported, not cancelled or clipped.
    assert(discreteVolumeBudget(100.,0.,90.,0.,7000.,7300.,7000.,7300.,0.,0.,b));
    assert(b.liquidMassResidual==-10 && std::abs(b.residual)>1e-4);
    const double nan=std::numeric_limits<double>::quiet_NaN(), inf=std::numeric_limits<double>::infinity();
    assert(!discreteVolumeBudget(nan,0.,0.,0.,1.,1.,1.,1.,0.,0.,b));
    assert(!discreteVolumeBudget(0.,0.,0.,0.,0.,1.,1.,1.,0.,0.,b));
    assert(!discreteVolumeBudget(0.,0.,-1.,0.,1.,1.,1.,1.,0.,0.,b));
    assert(!discreteVolumeBudget(0.,0.,0.,0.,1.,1.,1.,1.,inf,0.,b));
    assert(!discreteVolumeBudget(1e300,0.,1e300,0.,1e-300,1.,1e-300,1.,0.,0.,b));
    assert(std::max(0.,std::abs(nan))==0.);
    std::cout<<"PASS: 12 discrete volume/finite-arithmetic scenarios; standalone C++17, NO OpenFOAM CFD\n";
}
