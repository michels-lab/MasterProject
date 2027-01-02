import unittest
from pathlib import Path
from reference import load,Table
from pressure_compatibility import pressure_for_mass
class Pressure(unittest.TestCase):
    def test_analytic_compatible(self):
        t=Table([(1000,7000),(2000,6000)])
        r=pressure_for_mass(t,[1500,1600],[1.,2.],19300.,1e5,1e9,1e4,1e6)
        self.assertTrue(r['feasible_within_declared_range']);self.assertAlmostEqual(r['required_uniform_pressure_Pa'],1e5)
        self.assertAlmostEqual(r['mass_residual_kg'],0)
    def test_historical_cooling_incompatible(self):
        _,t=load(Path(__file__).resolve().parents[3])
        r=pressure_for_mass(t,[1373.15],[1e-6],.00674,1e5,1e11,1e4,1e8)
        self.assertFalse(r['feasible_within_declared_range'])
        self.assertLess(r['required_uniform_pressure_Pa'],0)
        self.assertIsNone(r['mass_residual_kg'])
        print('F1 synthetic bulk modulus pressure requirement:',r['required_uniform_pressure_Pa'])
    def test_invalid_range(self):
        t=Table([(1000,7000),(2000,6000)])
        with self.assertRaises(ValueError):pressure_for_mass(t,[1500],[1.],6500,1e5,1e9,-1,1e6)
if __name__=='__main__':unittest.main(verbosity=2)
