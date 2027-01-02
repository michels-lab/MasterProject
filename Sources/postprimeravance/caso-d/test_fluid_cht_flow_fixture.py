import tempfile
from pathlib import Path
import unittest
from fluid_cht_flow_fixture import prepare,control
from fluid_native_fixture import scalar_values,FIELDS,N,DT
from native_energy_audit import vectors
class FlowCHT(unittest.TestCase):
    def test_prepared_multicell_regions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'case';prepare(p)
            for region in ('metal','mold'):
                s=(p/'system'/region/'blockMeshDict').read_text()
                self.assertIn('(2 2 1) simpleGrading',s)
                self.assertIn('type mappedWall',s)
            self.assertEqual(scalar_values(p/'0/metal/T',N),[1388.]*N)
            self.assertEqual(scalar_values(p/'0/mold/T',N),[300.]*N)
            u=vectors(p/'0/metal/U',N)
            self.assertTrue(all(sum(x*x for x in v)>0 for v in u))
            for f in FIELDS:
                s=(p/'0/metal'/('recalescence:'+f)).read_text()
                self.assertIn('contact { type zeroGradient; }',s)
                self.assertEqual(len(scalar_values(p/'0/metal'/('recalescence:'+f),N)),N)
            self.assertIn('contact { type noSlip; }',(p/'0/metal/U').read_text())
            self.assertIn('coupledTemperature',(p/'0/metal/T').read_text())
            self.assertFalse((p/'constant/mold/fvModels').exists())
            self.assertIn('writeInterval 1;', (p/'system/controlDict').read_text())
    def test_restart_control(self):
        s=control(.2,True)
        self.assertIn('startFrom latestTime;',s)
        self.assertIn('deltaT '+str(DT)+';',s)
        self.assertIn('metal fluid; mold solid;',s)
if __name__=='__main__':unittest.main(verbosity=2)
