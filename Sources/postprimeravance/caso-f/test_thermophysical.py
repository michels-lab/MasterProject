import unittest
from thermophysical import Material
from continuity import audit
class Physics(unittest.TestCase):
    def test_exact_enthalpy(self):
        m=Material([(1000,7000),(2000,6000)],[(1000,500),(1500,1000),(2000,1500)],[(1000,20),(2000,40)],[(1000,.01),(2000,.005)],1500)
        self.assertAlmostEqual(m.h(1750),281250)
        self.assertAlmostEqual(m.h(1250),-218750)
        for t in (1000,1250,1500,1750,2000):self.assertAlmostEqual(m.temperature(m.h(t)),t)
        self.assertAlmostEqual(m.state(1500)['Pr'],.25)
        with self.assertRaises(ValueError):m.state(2001)
    def test_native_ledger(self):
        states=[dict(time_s=t,cell=c,rho_kg_m3=r,V_m3=1) for t,rs in [(0,(2,2)),(1,(1,3))] for c,r in zip(('a','b'),rs)]
        flux=[dict(start_s=0,end_s=1,face='internal',owner='a',neighbour='b',mass_owner_to_neighbour_kg=1)]
        _,s=audit(states,flux);self.assertEqual(s['max_cell_residual_kg'],0)
        flux[0]['mass_owner_to_neighbour_kg']=0
        _,s=audit(states,flux);self.assertEqual(s['max_global_residual_kg'],0);self.assertEqual(s['max_cell_residual_kg'],1)
        with self.assertRaises(ValueError):audit(states+states[:1],flux)
        flux[0]['end_s']=2
        with self.assertRaises(ValueError):audit(states,flux)
if __name__=='__main__':unittest.main(verbosity=2)
