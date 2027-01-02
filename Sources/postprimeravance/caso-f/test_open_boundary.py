import unittest
from open_boundary import reconstruct,advective_energy
class Test(unittest.TestCase):
    def test_balance(self):
        q,r=reconstruct([2,3,4],[2.1,3.2,4.3],.1,6)
        self.assertLess(max(map(abs,r)),1e-14)
        self.assertAlmostEqual(q[-1],0)
        f,e=advective_energy(q,[10,20,30],5,40)
        self.assertAlmostEqual(sum(e),f[0]-f[-1])
    def test_reverse(self):
        q,r=reconstruct([2,3],[3,4],1,0)
        self.assertEqual(q,[0,-1,-2])
        f,e=advective_energy(q,[10,20],5,40)
        self.assertEqual(f,[0,-20,-80])
        self.assertEqual(sum(e),80)
if __name__=='__main__':unittest.main()
