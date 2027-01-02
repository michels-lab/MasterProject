#!/usr/bin/env python3
import tempfile
from pathlib import Path
import unittest
from fluid_native_fixture import prepare,scalar_values,FIELDS

class FixtureTests(unittest.TestCase):
    def test_mix_fields(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'case';prepare(p,'mix')
            self.assertEqual(len(list((p/'0').iterdir())),13)
            self.assertEqual(scalar_values(p/'0/T'),[1510.]*4)
            f=scalar_values(p/'0/recalescence:fGamma')
            self.assertGreater(f[0],0)
            self.assertEqual(f[1:],[0.,0.,0.])
            self.assertIn('div(phi,h) Gauss upwind',(p/'system/fvSchemes').read_text())
            self.assertEqual(len(FIELDS),10)
            with self.assertRaises(FileExistsError):prepare(p,'mix')
    def test_reaction_and_negative(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('reaction','bad-scheme','missing-phase'):
                p=Path(d)/mode;prepare(p,mode)
                if mode=='reaction':self.assertEqual(scalar_values(p/'0/T'),[1480.]*4)
                if mode=='bad-scheme':self.assertIn('div(phi,h) Gauss linear',(p/'system/fvSchemes').read_text())
                if mode=='missing-phase':self.assertFalse((p/'0/recalescence:fGamma').exists())
    def test_malformed_field(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad';p.write_text('internalField nonuniform List<scalar> 4 (1 2 3);')
            with self.assertRaises(ValueError):scalar_values(p)
if __name__=='__main__':unittest.main(verbosity=2)
