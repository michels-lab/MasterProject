import unittest
from decimal import Decimal
from case_a_fixed_200s_preview import read_series
from case_a_fixed_200s_overlap import compare_exact, compare_hashes

class TestOverlap(unittest.TestCase):
    def test_native_millisecond_grid(self):
        data=b"# Time 0\n0 1\n0.001 2\n0.002 3\n"
        self.assertEqual(len(read_series(data,2,"0",count=3,step=Decimal(".001"))),3)
    def test_missing_common_time_fails(self):
        with self.assertRaises(ValueError):
            compare_exact([(0,1),(.100001,2)],[(0,1),(.1,2)])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            compare_exact([(0,1),(0,1)],[(0,1)])
    def test_width_mismatch_fails(self):
        with self.assertRaises(ValueError):
            compare_exact([(0,1,2)],[(0,1)])
    def test_catches_location_and_cell_not_just_value(self):
        r=compare_exact([(0,1,2,3,4,5)],[(0,1,2,3,4,6)])
        self.assertEqual(r["different_rows"],1)
        self.assertEqual(r["max_abs_by_column"],[0,0,0,0,1])
    def test_exact_subsample(self):
        r=compare_exact([(0,1),(.001,999),(.1,2)],[(0,1),(.1,2)])
        self.assertEqual(r["different_rows"],0)
        self.assertEqual(r["common_rows"],2)
    def test_report_layers_not_confused(self):
        left={"input_sha256":{"system/metal/fvSolution":"runtime"}}
        right={k:{"system/metal/fvSolution":"runtime"} for k in ("source_sha256","source_input_sha256","input_sha256","mesh_sha256")}
        right["source_sha256"]["system/metal/fvSolution"]="old"
        r=compare_hashes(left,right)
        self.assertEqual(r["source_sha256"]["equal"],0)
        self.assertEqual(r["input_sha256"]["equal"],1)
if __name__=="__main__":
    unittest.main()
