import unittest
from run_m3_native import compare_restart,high_precision_control
class Restart(unittest.TestCase):
    def test_derived_residual_not_state(self):
        row=[50.,1390.,*([.1]*15),0.,0.,1e-6]
        alt=row.copy();alt[-1]+=3e-7
        self.assertEqual(max(compare_restart([row],[alt]).values()),0)
        alt[2]+=1e-8
        with self.assertRaises(AssertionError):compare_restart([row],[alt])
    def test_precision(self):
        self.assertIn('writePrecision 17;',high_precision_control(50))
        self.assertIn('timePrecision 12;',high_precision_control(50))
        self.assertIn('latestTime',high_precision_control(100,True))
if __name__=='__main__':unittest.main()
