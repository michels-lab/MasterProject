import unittest
import math
from pathlib import Path
from fs_c08_equilibrium_energy import Table,EquilibriumEnergy,material

ROOT=Path(__file__).resolve().parents[2]
MATERIAL=ROOT/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"

class EquilibriumStorageTests(unittest.TestCase):
    def test_piecewise_integral_and_derivatives(self):
        t=Table([(0,1),(2,3),(3,5)])
        self.assertEqual(t.integral(0,3),8)
        self.assertEqual(t.integral(3,0),-8)
        self.assertEqual(t.slope(2,"left"),1)
        self.assertEqual(t.slope(2,"right"),2)
        self.assertAlmostEqual(t.integral(2,2.000001),3.000001e-6,places=13)
    def test_exact_storage_reference_and_inverse(self):
        m,sha=material(MATERIAL);self.assertEqual(len(sha),64)
        self.assertAlmostEqual(m.state(1422.5)["equilibrium_cv"],183493.817705258,places=6)
        self.assertAlmostEqual(m.state(1500)["equilibrium_cv"],827)
        self.assertGreater(m.max_tangent/827,220)
        for t in (293.15,1422,1422.001,1422.5,1423,1423.5,1472.9,1473,1500,2273.15):
            a=m.inverse(m.energy(t))
            self.assertAlmostEqual(a["T_K"],t,places=9)
            self.assertLess(abs(a["residual_J_kg"]),1e-6)
        target=m.energy(1422.5)
        self.assertLess(m.frozen_inverse(1423.5,target),1320)
        with self.assertRaisesRegex(ValueError,"outside supported"):
            m.inverse(m.energy(m.lo)-1)
    def test_unequal_cv_derivative(self):
        m=EquilibriumEnergy(Table([(100,1),(200,0)]),Table([(100,2),(200,3)]),Table([(100,1),(200,4)]),150,300,100,200)
        for t in (105,150,199):
            numerical=(m.energy(t+.0001)-m.energy(t-.0001))/.0002
            self.assertAlmostEqual(numerical,m.state(t)["equilibrium_cv"],places=7)
    def test_nonmonotone_energy_rejected(self):
        with self.assertRaisesRegex(ValueError,"nonmonotone"):
            EquilibriumEnergy(Table([(100,0),(200,1)]),Table([(100,1),(200,1)]),Table([(100,1),(200,1)]),150,1000,100,200)
if __name__=="__main__":unittest.main()
