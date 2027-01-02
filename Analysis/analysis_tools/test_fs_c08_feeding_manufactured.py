import math
import unittest
from fs_c08_feeding_manufactured import slab,bypass
class ManufacturedFeedingTests(unittest.TestCase):
    def test_2d_slab_refines_second_order(self):
        rows=[slab(n,n//2) for n in (4,8,16)]
        for r in rows:
            self.assertEqual(r["unmet_m3_s"],0)
            self.assertLess(abs(r["reservoir_in_m3_s"]-r["exact_reservoir_in_m3_s"]),1e-15)
            self.assertLess(r["max_face_flux_error_m3_s"],1e-15)
        for a,b in zip(rows,rows[1:]):
            self.assertAlmostEqual(math.log2(a["pressure_rmse_Pa"]/b["pressure_rmse_Pa"]),2,places=6)
    def test_lateral_path_keeps_feeding(self):
        r=bypass()
        self.assertEqual(r["lateral_path"]["unmet_m3_s"],0)
        self.assertEqual(len(r["lateral_path"]["components"]),1)
        self.assertEqual(r["all_necks_closed"]["unmet_m3_s"],2)
        self.assertIsNone(r["all_necks_closed"]["rows"][1]["pressure_Pa"])
if __name__=="__main__":unittest.main()
