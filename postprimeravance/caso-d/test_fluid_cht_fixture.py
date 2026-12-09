import tempfile
import unittest
from pathlib import Path
from fluid_cht_fixture import prepare, restart_control, velocity

class FluidCHTTests(unittest.TestCase):
    def test_active_and_control(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('kinetic','control','fine','restart'):
                p=Path(d)/mode;prepare(p,mode)
                self.assertIn('metal fluid; mold solid;', (p/'system/controlDict').read_text())
                self.assertIn('sensibleEnthalpy',(p/'constant/metal/physicalProperties').read_text())
                self.assertIn('sensibleInternalEnergy',(p/'constant/mold/physicalProperties').read_text())
                self.assertIn('coupledTemperature',(p/'0/metal/T').read_text())
                self.assertEqual(velocity(p/'0/metal/U'),0.)
                self.assertFalse((p/'constant/mold/fvModels').exists())
                if mode=='control':
                    self.assertFalse((p/'constant/metal/fvModels').exists())
                else:
                    self.assertEqual((p/'constant/metal/fvModels').read_text().count('caseDFluidRecalescence'),1)
                    self.assertTrue((p/'0/metal/recalescence:fGamma').exists())
                    self.assertTrue((p/'0/metal/recalescence:fEutectic').exists())
                with self.assertRaises(FileExistsError):prepare(p,mode)
    def test_restart(self):
        self.assertIn('latestTime',restart_control('restart'))
        self.assertIn('metal fluid; mold solid;',restart_control('restart'))
    def test_velocity_parser(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'U'
            p.write_text('internalField nonuniform List<vector> 1 ((3 4 0));')
            self.assertEqual(velocity(p),5.)
            p.write_text('internalField uniform (nan 0 0);')
            with self.assertRaises(ValueError):velocity(p)
if __name__=='__main__':unittest.main(verbosity=2)
