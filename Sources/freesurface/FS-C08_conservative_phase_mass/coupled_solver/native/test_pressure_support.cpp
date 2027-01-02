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
    using Foam::fsC08::PressureComponents;
    PressureComponents graph(7);
    graph.connect(0,1);graph.connect(2,3);graph.connect(3,4);
    graph.anchor(4);graph.anchor(6);
    assert((graph.references()==std::vector<std::size_t>{0,5}));
    // Union order and anchor propagation must not affect components.
    graph.connect(6,5);graph.connect(1,2);
    assert(graph.references().empty());
    PressureComponents reversed(3);reversed.connect(2,1);reversed.connect(1,0);
    assert((reversed.references()==std::vector<std::size_t>{0}));
    assert((reversed.references(2)==std::vector<std::size_t>{2}));
    reversed.anchor(1);assert(reversed.references(2).empty());
    std::cout<<"FS_C08_PRESSURE_SUPPORT_CLASSIFICATION_PASS__NO_CFD\n";
}
