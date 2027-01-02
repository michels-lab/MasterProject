import unittest
from pathlib import Path
import tempfile
from native_energy_audit import inventory,vectors
class Energy(unittest.TestCase):
    def test_pressure_kinetic_and_phase_balance(self):
        a=inventory([1.],1000.,[1500.],[1e5],[(2.,0.,0.)],[0.],[0.])
        # 2000 J/kg gamma release, kinetic change -2 J and pressure-volume change -3 J.
        b=inventory([1.],1000.,[1500.+2005./800],[103000.],[(0.,0.,0.)],[.01],[0.])
        self.assertAlmostEqual(a['total_endpoint_J'],b['total_endpoint_J'],places=8)
        self.assertEqual(b['minus_gamma_latent_J'],-2000.)
    def test_invalid_state(self):
        with self.assertRaises(ValueError):inventory([1.],1000.,[1500.],[1e5],[(0.,0.,0.)],[.3],[0.])
    def test_vector_parser(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'U';p.write_text('internalField uniform (1 2 3);')
            self.assertEqual(vectors(p,2),[(1.,2.,3.)]*2)
            p.write_text('internalField nonuniform List<vector> 2 ((1 2 3) (0 0 0));')
            self.assertEqual(vectors(p,2),[(1.,2.,3.),(0.,0.,0.)])
            with self.assertRaises(ValueError):vectors(p,3)
if __name__=='__main__':unittest.main(verbosity=2)
