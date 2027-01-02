import math
import unittest
from fs_c08_feeding_network import solve,series_conductance,examples

class FeedingNetworkTests(unittest.TestCase):
    def test_unlimited_one_cell_exact(self):
        r=solve([2.],[],[(0,1.,10.)],1.,.5)
        self.assertEqual(r["rows"][0]["pressure_Pa"],8)
        self.assertEqual(r["unmet_m3_s"],0)
        self.assertEqual(r["reservoir_in_m3_s"],2)
    def test_pressure_limited_exact(self):
        r=solve([12.],[],[(0,1.,10.)],1.,.5)
        self.assertEqual(r["rows"][0]["pressure_Pa"],1)
        self.assertEqual(r["unmet_m3_s"],3)
        self.assertEqual(r["unmet_volume_m3"],1.5)
        self.assertFalse(r["void_created"])
    def test_series_and_closed_neck(self):
        self.assertAlmostEqual(series_conductance(2,[(1,3,4),(2,6,4)]),.75)
        self.assertEqual(series_conductance(2,[(1,0,4),(2,6,4)]),0)
        r=solve([0,2,1],[(0,1,0),(1,2,1)],[(0,1,10)],1,1)
        self.assertEqual(r["unmet_m3_s"],3)
        self.assertIsNone(r["rows"][1]["pressure_Pa"])
        self.assertEqual(len(r["components"]),2)
    def test_branching_and_conservation(self):
        r=solve([0,1,3,2],[(0,1,2),(0,2,1),(2,3,1)],[(0,2,5)],1,1)
        self.assertLess(abs(r["global_balance_m3_s"]),1e-12)
        self.assertGreater(r["unmet_m3_s"],0)
        self.assertLess(r["max_complementarity_residual_m3_s"],1e-12)
        for row in r["rows"]:
            self.assertGreaterEqual(row["pressure_Pa"],1)
            self.assertAlmostEqual(row["unmet_m3_s"]*row["pressure_above_floor_Pa"],0)
    def test_uniform_line_manufactured_pressure(self):
        # Three internal cells with same conductance and uniform sink.
        r=solve([1,1,1],[(0,1,1),(1,2,1)],[(0,1,20)],1,1)
        for row,expected in zip(r["rows"],[17,15,14]):
            self.assertAlmostEqual(row["pressure_Pa"],expected,places=13)
        self.assertEqual(r["unmet_m3_s"],0)
    def test_pressure_floor_equality_and_zero_demand(self):
        r=solve([0,0],[(0,1,1)],[(0,1,1)],1,1)
        self.assertEqual(r["reservoir_in_m3_s"],0)
        self.assertEqual(r["unmet_m3_s"],0)
        r=solve([0,0],[(0,1,1)],[],1,1)
        self.assertEqual([x["pressure_Pa"] for x in r["rows"]],[None,None])
    def test_neck_sweep_monotone(self):
        r=examples()
        self.assertTrue(all(a["unmet_m3_s"]<=b["unmet_m3_s"]+1e-15 for a,b in zip(r,r[1:])))
        self.assertAlmostEqual(r[-1]["unmet_m3_s"],5e-8)
        self.assertEqual(r[0]["unmet_m3_s"],0)
    def test_invalid_inputs(self):
        for args in [([-1],[],[],1,1),([1],[(0,0,1)],[],1,1),([1],[],[(0,1,0)],1,1),
                     ([1,1],[(0,1,1),(1,0,1)],[],1,1)]:
            with self.assertRaises(ValueError):solve(*args)
if __name__=="__main__":unittest.main()
