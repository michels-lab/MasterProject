import unittest
from decimal import Decimal
from case_a_courant_alignment import parse_courant,parse_timeline,compare_explicit
class TestCourantAlignment(unittest.TestCase):
    def test_unknown_not_assigned(self):
        r,u=parse_courant(b"\t0\n0.001s\t0.2\n")
        self.assertEqual(u,[0])
        self.assertNotIn(Decimal(0),r)
    def test_exact_grid_and_count(self):
        self.assertEqual(parse_timeline(b"0.001s\t0.001s\n0.002s\t0.002s\n",Decimal(".002"),Decimal(".001")),2)
    def test_timeline_missing_fails(self):
        with self.assertRaises(ValueError):
            parse_timeline(b"0.002s\t0.002s\n",Decimal(".002"),Decimal(".001"))
    def test_duplicate_bad_label_or_negative_fails(self):
        for data in (b".1s\t.1\n.1s\t.2\n",b".2s\t.1\n.1s\t.2\n",b".1s\t-1\n",b".1s\tnan\n"):
            with self.subTest(data=data),self.assertRaises(ValueError):parse_courant(data)
    def test_no_interpolation_or_shift(self):
        r=compare_explicit([(0,0),(.1,.3),(.2,.5)],{Decimal(".1"):.25},{Decimal(".1"):.1})
        self.assertEqual(r["common_labeled_samples"],1)
        self.assertEqual(r["unmatched_saved_times_s"],[0,.2])
        self.assertAlmostEqual(r["max_abs_difference"],.05)
    def test_mismatched_max_mean_fails(self):
        with self.assertRaises(ValueError):
            compare_explicit([(.1,.3)],{Decimal(".1"):.25},{Decimal(".2"):.1})
    def test_mean_above_max_fails(self):
        with self.assertRaises(ValueError):
            compare_explicit([(.1,.3)],{Decimal(".1"):.25},{Decimal(".1"):.3})
if __name__=="__main__":
    unittest.main()
