import unittest
from thermal_operator_patch import diagnose,matrix
class Patch(unittest.TestCase):
    def test_two_cell_analytic_mode(self):
        C={'a':1.,'b':1.};f=[('f','a','b',1.,20.)]
        for dt in (.001,.02,.1):
            _,M,_,_=matrix(C,f,dt)
            expected=(1-2*20*dt)/(1+2*dt)
            self.assertAlmostEqual(M[0][0]-M[0][1],expected)
        _,s=diagnose(C,f,.1);self.assertGreater(s['infinity_norm'],1)
        _,s=diagnose(C,f,.1,0);self.assertEqual(s['negative_rows'],0);self.assertAlmostEqual(s['infinity_norm'],1)
    def test_invalid_input(self):
        with self.assertRaises(ValueError):matrix({'a':0.,'b':1.},[],.1)
        with self.assertRaises(ValueError):matrix({'a':1.},[('f','a','b',1.,0)],.1)
if __name__=='__main__':unittest.main(verbosity=2)
