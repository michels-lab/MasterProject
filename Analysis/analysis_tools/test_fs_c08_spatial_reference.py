import unittest
from pathlib import Path
from fs_c08_spatial_reference import projection,feeding,column
from fs_c08_equilibrium_volume import load
MATERIAL=Path(__file__).resolve().parents[2]/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"

class SpatialReferenceTests(unittest.TestCase):
    def test_3d_pressure_order_and_mass(self):
        rows=[feeding(n) for n in (4,8,16)]
        for r in rows:
            self.assertLess(abs(r["mass_defect_kg"]),1e-13)
            self.assertLess(r["max_relative_cell_volume_defect"],1e-12)
            self.assertGreater(r["feed_kg"],0.)
        for a,b in zip(rows,rows[1:]):
            self.assertAlmostEqual(a["pressure_RMSE_Pa"]/b["pressure_RMSE_Pa"],4.,places=8)
    def test_isolation_preserves_incompatible_source(self):
        r=feeding(8,blocked=True)
        self.assertEqual(len(r["components"]),2)
        self.assertEqual(len(r["gauges"]),1)
        c=next(c for c in r["components"] if not c["reservoir_connected"])
        self.assertAlmostEqual(c["unresolved_m3"],c["source_m3"],places=14)
        self.assertGreater(r["max_relative_cell_volume_defect"],0.)
        self.assertLess(abs(r["mass_defect_kg"]),1e-13)
    def test_compliance_and_compatible_gauge(self):
        r=projection([-.1,.1,-.2],[0.,0.,.01],[(0,1,1.)],[],.1)
        self.assertEqual(r["gauges"],[0])
        self.assertAlmostEqual(r["dp_Pa"][2],-20.)
        self.assertLess(r["max_defect_m3"],1e-14)
    def test_expansion_and_dt_scaling(self):
        r=feeding(8,rho_s=1.5)
        self.assertLess(r["feed_kg"],0)
        self.assertAlmostEqual(feeding(8,dt=.005)["feed_kg"]*2,feeding(8)["feed_kg"])
        self.assertAlmostEqual(feeding(8,mobility=.1)["min_dp_Pa"],2*feeding(8)["min_dp_Pa"])
        self.assertAlmostEqual(feeding(8,rho_s=2.)["feed_kg"],0.)
    def test_column_b14(self):
        m,_=load(MATERIAL)
        r=column(m,1500,1422)
        self.assertAlmostEqual(r["volume_percent"],-1.47400883738656,places=10)
        self.assertLess(r["height_delta_m"],0.)
        self.assertLess(r["internal_energy_delta_J"],0.)
        self.assertLess(column(m,1500,1422,solid_density_factor=1.01)["volume_percent"],r["volume_percent"])
    def test_invalid_inputs(self):
        for args in [([0.],[-1.],[],[],1.),([0.],[0.],[],[(0,-1.)],1.),([0.],[0.],[],[],0.)]:
            with self.assertRaises(ValueError): projection(*args)
