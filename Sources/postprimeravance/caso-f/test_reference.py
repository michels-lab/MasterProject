import unittest
from pathlib import Path
from reference import Table,load,state,interval,mass_residual
ROOT=Path(__file__).resolve().parents[3]
class F1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m,cls.t=load(ROOT)
    def test_original_knots(self):
        for T,r in self.m['rho_table'][:7]:self.assertAlmostEqual(self.t.value_slope(T)[0],r)
    def test_interpolation_and_expansion(self):
        s=state(self.t,1523.15,1e-6,827)
        self.assertAlmostEqual(s['rho_kg_m3'],6780)
        self.assertAlmostEqual(s['beta_per_K'],.8/6780)
    def test_scope_guard(self):
        for T in (293.14,1773.16,float('nan')):
            with self.assertRaises(ValueError):self.t.value_slope(T)
        _,t=load(ROOT,True);self.assertEqual(t.value_slope(2273.15)[0],6180)
    def test_closed_rigid_incompatible(self):
        r=interval(self.t,1573.15,1473.15,1e-6,827,1)
        self.assertAlmostEqual(r['sealed_rigid_mass_defect_kg'],8e-5)
        self.assertLess(r['constant_mass_delta_volume_m3'],0)
        self.assertAlmostEqual(mass_residual(.00674,.00682,[8e-5]),0)
        self.assertAlmostEqual(mass_residual(.00674,.00682,[]),8e-5)
    def test_constant_density_control(self):
        r=interval(Table([(1000,6820),(2000,6820)]),1573.15,1473.15,1e-6,827,1)
        self.assertEqual(r['sealed_rigid_mass_defect_kg'],0)
        self.assertEqual(r['constant_mass_delta_volume_m3'],0)
    def test_reversed_and_bad_table(self):
        a=interval(self.t,1473.15,1573.15,1e-6,827,1)
        self.assertLess(a['required_inflow_kg_s'],0)
        with self.assertRaises(ValueError):Table([(2,1),(1,1)])
        with self.assertRaises(ValueError):interval(self.t,1473.15,1573.15,1e-6,827,0)
if __name__=='__main__':unittest.main(verbosity=2)
