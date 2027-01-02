import unittest
from pathlib import Path
from fs_c08_equilibrium_energy import Table,EquilibriumEnergy
from fs_c08_equilibrium_volume import EquilibriumVolume,load
from fs_c08_closed_pocket import ClosedPocket,gasless_gap,examples
MATERIAL=Path(__file__).resolve().parents[2]/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"

class ClosedPocketTests(unittest.TestCase):
    def test_constant_density_exact_energy_and_pressure(self):
        def tab(x):return Table([(300.,x),(2000.,x)])
        e=EquilibriumEnergy(tab(0.),tab(1000.),tab(1000.),1000.,100000.,300.,2000.)
        m=EquilibriumVolume(e,tab(7000.),tab(7000.))
        p=ClosedPocket.from_seed(m,.01,1500.,.01,100000.,287.,718.)
        heat=-100*(p.mm*1000+p.mg*718)
        r=p.advance(1500.,heat)
        self.assertAlmostEqual(r["final"]["T_K"],1400.,places=9)
        self.assertAlmostEqual(r["gas_pressure_ratio"],1400/1500,places=12)
        self.assertEqual(r["existing_gas_expansion_m3"],0)
        self.assertAlmostEqual(r["energy_balance_J"],0,places=9)
    def test_sourced_B14_cooling_and_conservation(self):
        r=examples(MATERIAL)
        self.assertEqual(len(r["rows"]),12)
        for v in r["rows"]:
            self.assertAlmostEqual(v["T1_K"],v["target_T_K"],places=9)
            self.assertLess(abs(v["energy_residual_J"]),1e-8)
            self.assertLess(abs(v["volume_residual_m3"]),1e-20)
            self.assertEqual(v["gas_mass_residual_kg"],0)
            self.assertEqual(v["metal_mass_residual_kg"],0)
        ends=[x for x in r["rows"] if x["target_T_K"]==1422.]
        self.assertTrue(all(x["gas_pressure_Pa"]<100000 for x in ends))
        self.assertTrue(all(a["gas_pressure_Pa"]<b["gas_pressure_Pa"] for a,b in zip(ends,ends[1:])))
        self.assertGreater(r["zero_seed_diagnostic"]["signed_unoccupied_volume_m3"],0)
        self.assertIsNone(r["zero_seed_diagnostic"]["pressure_Pa"])
        self.assertFalse(r["gas_nucleation_model"])
        self.assertLess(abs(r["independent_heat_case"]["energy_balance_J"]),1e-8)
    def test_incompatible_gas_volume_and_missing_seed_refused(self):
        m,_=load(MATERIAL)
        with self.assertRaisesRegex(ValueError,"initial gas"):
            ClosedPocket.from_seed(m,.01,1500.,0,100000.,287.,718.)
        p=ClosedPocket(m,.01,1e-9,.005*m.state(1500.)["specific_volume_m3_kg"],287.,718.)
        with self.assertRaisesRegex(ValueError,"no positive volume"):p.state(1500.)
        p=ClosedPocket.from_seed(m,.01,1500.,.01,100000.,287.,718.)
        with self.assertRaisesRegex(ValueError,"outside supported"):p.advance(1500.,-1e12)
    def test_gasless_gap_not_void_prediction(self):
        m,_=load(MATERIAL)
        v=.01*m.state(1500.)["specific_volume_m3_kg"]
        g=gasless_gap(m,.01,v,1422.)
        self.assertGreater(g["signed_unoccupied_volume_m3"],0)
        self.assertIsNone(g["pressure_Pa"])
        self.assertFalse(g["porosity_predicted"])
if __name__=="__main__":unittest.main()
