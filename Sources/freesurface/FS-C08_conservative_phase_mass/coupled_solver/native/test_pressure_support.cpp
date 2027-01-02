#include "FS_C08_PressureSupport.H"
#include <cassert>
#include <limits>
#include <iostream>
using Foam::fsC08::pressureRow;
using Foam::fsC08::PressureRow;
int main()
{
    assert(pressureRow(0.,false)==PressureRow::isolatedGauge);
    assert(pressureRow(0.,true)==PressureRow::invalid);
    assert(pressureRow(1e-300,true)==PressureRow::active);
    assert(pressureRow(1.,false)==PressureRow::active); // explicit gauge reference
    assert(pressureRow(-1.,true)==PressureRow::invalid);
    assert(pressureRow(std::numeric_limits<double>::quiet_NaN(),false)==PressureRow::invalid);
    assert(pressureRow(std::numeric_limits<double>::infinity(),true)==PressureRow::invalid);
    std::cout<<"FS_C08_PRESSURE_SUPPORT_CLASSIFICATION_PASS__NO_CFD\n";
}
