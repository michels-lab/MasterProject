import unittest
from pathlib import Path
from fs_c08_equilibrium_volume import load,EquilibriumVolume
from fs_c08_equilibrium_energy import Table
MATERIAL=Path(__file__).resolve().parents[2]/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"
class VolumeTests(unittest.TestCase):
    def setUp(self):self.model,_=load(MATERIAL)
    def test_actual_table_reference(self):
        m=self.model
        a=m.transition(1500,1422)
        self.assertAlmostEqual(a["delta_volume_percent"],-1.47400883738656,places=10)
        a=m.transition(1423,1422)
        self.assertAlmostEqual(a["delta_volume_percent"],-.46699892612296,places=10)
        self.assertGreater(abs(a["conversion_delta_v_m3_kg"]),100*abs(a["thermal_delta_v_m3_kg"]))
        self.assertLess(abs(a["partition_residual_m3_kg"]),1e-18)
    def test_derivatives_and_pressure(self):
        m=self.model
        for t in (1422.5,1450.3,1500):
            d=(m.state(t+1e-4)["specific_volume_m3_kg"]-m.state(t-1e-4)["specific_volume_m3_kg"])/2e-4
            self.assertAlmostEqual(d,m.state(t)["dv_dT_total_m3_kgK"],places=13)
        a=m.transition(1500,1422,1e5,2e5,1e8)
        self.assertLess(a["pressure_delta_v_m3_kg"],0)
        self.assertLess(abs(a["partition_residual_m3_kg"]),1e-18)
        self.assertAlmostEqual(m.state(1500,1e5,1e8)["dv_dp_m3_kgPa"],-m.state(1500)["specific_volume_m3_kg"]/1e8)
    def test_no_density_contrast_no_conversion_volume(self):
        m=EquilibriumVolume(self.model.energy,Table([(293.15,7000),(2273.15,7000)]),Table([(293.15,7000),(2273.15,7000)]))
        a=m.transition(1423,1422)
        self.assertEqual(a["conversion_delta_v_m3_kg"],0)
        self.assertAlmostEqual(a["delta_v_m3_kg"],0,places=18)
if __name__=="__main__":unittest.main()
