import unittest,tempfile
from pathlib import Path
from prepare_gmsh_overlay import prepare,overlay,MAT,FV
ROOT=Path(__file__).resolve().parents[3]
class Overlay(unittest.TestCase):
    def test_controlled_overlay(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'overlay';r=prepare(ROOT,p)
            a=(p/MAT).read_text();b=(p/FV).read_text()
            self.assertIn('icoTabulated;',a);self.assertIn('(1773.15 6580)',a);self.assertNotIn('2273.15',a)
            self.assertRegex(b,r'beta\s+0;');self.assertRegex(b,r'rhoRef\s+6820;')
            self.assertRegex(b,r'L\s+2.286e5;');self.assertFalse(r['native_solver_run'])
            with self.assertRaises(ValueError):prepare(ROOT,p)
if __name__=='__main__':unittest.main(verbosity=2)
