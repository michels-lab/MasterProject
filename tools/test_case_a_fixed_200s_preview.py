"""Unit/negative tests; real published preview test is separate in CI."""
import unittest
from case_a_fixed_200s_preview import read_series, trap, bracket, rises, git_blob, verified
from pathlib import Path
from tempfile import TemporaryDirectory

class TestPreview(unittest.TestCase):
    def raw(self, rows, header="volAverage(phaseChangeSource:alpha1)"):
        return ("# Time "+header+"\n"+rows).encode()
    def test_exact_grid(self):
        self.assertEqual(read_series(self.raw("0 1\n0.1 .9\n"),2,"volAverage(phaseChangeSource:alpha1)",count=2),[(0.,1.),(.1,.9)])
    def test_missing_duplicate_reordered_rejected(self):
        for rows in ("0 1\n0 .9\n","0 1\n0.2 .9\n","0.1 1\n0 .9\n"):
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                read_series(self.raw(rows),2,"volAverage(phaseChangeSource:alpha1)",count=2)
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            read_series(self.raw("0 nan\n"),2,"volAverage(phaseChangeSource:alpha1)",count=1)
    def test_bad_width_and_header_rejected(self):
        for rows,header in (("0 1 2\n","x"),("0 1\n","y")):
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                read_series(self.raw(rows,header),2,"x",count=1)
    def test_probe_coordinate_required(self):
        with self.assertRaises(ValueError):
            read_series(b"# Probe 0 (0 0 0)\n# Time 0\n0 1500\n",2,"0",probe=True,count=1)
    def test_location_width(self):
        r=read_series(b"# Time max(CoCell) location cell\n0 .4 (0 1 2) 3\n",6,"max(CoCell) location cell",count=1)
        self.assertEqual(r[0][-1],3)
    def test_integral_start_and_decimation(self):
        a=[(0,0),(.1,2),(.2,2),(.3,2)]
        self.assertAlmostEqual(trap(a),.5)
        self.assertAlmostEqual(trap(a,start=1),.4)
        self.assertAlmostEqual(trap(a,stride=2),.4)
    def test_bracket_no_interpolation(self):
        self.assertEqual(bracket([(0,1500),(.1,1400)],lambda v:v<1423),[0,.1])
        self.assertIsNone(bracket([(0,1500)],lambda v:v<1423))
    def test_rises_episodes(self):
        r=rises([(0,1),(.1,2),(.2,3),(.3,2),(.4,2.5)],[(i/10,1) for i in range(5)])
        self.assertEqual(r["positive_increments"],3)
        self.assertEqual(len(r["episodes"]),2)
        self.assertEqual(r["max_episode"]["delta_K"],2)
    def test_blob_pinning(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"a";p.write_bytes(b"original")
            self.assertEqual(verified(p,git_blob(b"original")),b"original")
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError): verified(p,git_blob(b"original"))

if __name__=="__main__":
    unittest.main()
