import unittest
from pathlib import Path
from fs_c08_feeding_inventory import inventory_step,material_examples
MATERIAL=Path(__file__).resolve().parents[2]/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"
class InventoryFeedingTests(unittest.TestCase):
    def test_variable_density_conservation(self):
        r=inventory_step([1.,2.],[.2,.1],[.1,.08],[(0,1,1)],[(0,1,100)],1,1,mobile_mass=[1.,2.])
        self.assertAlmostEqual(r["reservoir_added_mass_kg"],1.5)
        self.assertAlmostEqual(r["rows"][0]["final_metal_mass_kg"],2)
        self.assertAlmostEqual(r["rows"][1]["final_metal_mass_kg"],2.5)
        self.assertAlmostEqual(r["remaining_volume_deficit_m3"],0)
        self.assertLess(abs(r["global_mass_balance_kg"]),1e-12)
        self.assertEqual(r["explicit_old_liquid_donor_capacity"],"PASS")
    def test_closed_component_keeps_mass_and_deficit(self):
        r=inventory_step([1.],[.2],[.1],[],[],1,1)
        self.assertEqual(r["rows"][0]["final_metal_mass_kg"],1)
        self.assertEqual(r["remaining_volume_deficit_m3"],.1)
        self.assertIsNone(r["rows"][0]["pressure_Pa"])
        self.assertFalse(r["void_created"])
    def test_no_fictitious_explicit_donor(self):
        r=inventory_step([1.,1.],[.2,.2],[.2,.1],[(0,1,1)],[(0,1,100)],1,1,mobile_mass=[0.,1.])
        self.assertEqual(r["explicit_old_liquid_donor_capacity"],"REJECT_EXPLICIT_STEP")
        self.assertFalse(r["accepted_native_time_step"])
    def test_expansion_not_silently_clipped(self):
        with self.assertRaisesRegex(ValueError,"expansion"):
            inventory_step([1.],[.1],[.2],[],[],1,1)
    def test_B14_material_neck_sweep(self):
        r=material_examples(MATERIAL)
        self.assertEqual(len(r),5)
        self.assertTrue(all(abs(x["global_mass_balance_kg"])<1e-12 for x in r))
        self.assertTrue(all(x["max_volume_identity_residual_m3"]<1e-15 for x in r))
        self.assertTrue(all(a["remaining_volume_deficit_m3"]<=b["remaining_volume_deficit_m3"]+1e-15 for a,b in zip(r,r[1:])))
        self.assertEqual(r[0]["remaining_volume_deficit_m3"],0)
        self.assertGreater(r[-1]["remaining_volume_deficit_m3"],0)
if __name__=="__main__":unittest.main()
