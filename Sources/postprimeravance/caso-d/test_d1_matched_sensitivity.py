import unittest
from d1_matched_sensitivity import bracket,compare
class Matched(unittest.TestCase):
    def test_no_extrapolation_and_weights(self):
        self.assertEqual(bracket([0.,2.,4.],1.),(0,1,.5))
        self.assertEqual(bracket([0.,2.,4.],2.),(1,1,0.))
        with self.assertRaisesRegex(ValueError,'no extrapolation'):bracket([1.,2.],0.)
    def test_bad_clock(self):
        a=[dict(time_s=0,T_K=1,fGamma=0,fEutectic=0)]
        b=[dict(time_s=1,T_K=1,fGamma=0,fEutectic=0)]
        with self.assertRaisesRegex(ValueError,'unmatched clocks'):compare(a,b)
if __name__=='__main__':unittest.main(verbosity=2)
