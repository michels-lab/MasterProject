import unittest
from d1_spatial_events import extrema,read,analyze
from pathlib import Path
import tempfile
class Spatial(unittest.TestCase):
    def test_ties_weighted_not_arbitrary(self):
        r=extrema([5.,5.,4.],[(0,0,0),(2,0,0),(9,0,0)],[1,3,1])
        self.assertEqual(r['ids'],[0,1]);self.assertEqual(r['centroid_m'],[1.5,0.,0.])
    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv';p.write_text('time_s,time_s\n0,0\n')
            with self.assertRaisesRegex(ValueError,'bad columns'):read(p)
    def test_incomplete_and_missing_clock(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'incomplete cell'):
                analyze('test',dict(n=2,frames={0:{0:None},.5:{0:None},1:{0:None}}),Path(d)/'out')
            with self.assertRaisesRegex(ValueError,'missing interval'):
                analyze('test',dict(n=1,frames={0:{0:None},.5:{0:None},1.5:{0:None}}),Path(d)/'out')
if __name__=='__main__':unittest.main(verbosity=2)
