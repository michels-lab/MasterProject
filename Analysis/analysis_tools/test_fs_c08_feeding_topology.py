import unittest
from fs_c08_feeding_topology import analyze,components
def cell(i,old_l,new_l,old_s=0,new_s=0,gamma=0):
    return dict(cell_id=i,x_m=float(i),y_m=0.,z_m=0.,volume_m3=1.,
        old_liquid_kg_m3=old_l,old_solid_kg_m3=old_s,liquid_kg_m3=new_l,solid_kg_m3=new_s,
        old_rho_liquid_kg_m3=2.,old_rho_solid_kg_m3=4.,rho_liquid_kg_m3=2.,rho_solid_kg_m3=4.,
        converted_kg_m3=gamma,T_K=1400.,p_Pa=100000.)
def face(i,o,n,q=0,patch=""):
    return dict(face_id=i,owner=o,neighbour=n,patch=patch,liquid_mass_flux_out_owner_kg_s=q)
class TopologyTests(unittest.TestCase):
    def test_split_and_conversion_volume_preserved(self):
        r=analyze([cell(0,1,1),cell(1,1,0,0,1,1),cell(2,1,1)],[face(0,0,1),face(1,1,2)],1,0)
        self.assertEqual(r["previous_liquid_components"],1)
        self.assertEqual(r["liquid_components"],2)
        self.assertEqual(r["splits"],1)
        self.assertEqual(r["global_volume_ledger_residual_m3"],0)
        self.assertEqual(r["max_cell_metal_mass_residual_kg"],0)
        self.assertEqual(r["components"][0]["volume_conversion_m3"],-.25)
        self.assertFalse(r["porosity_predicted"])
    def test_net_transfer_and_no_liquid_bucket(self):
        r=analyze([cell(0,1,0),cell(1,0,1)],[face(0,0,1,1)],1,0)
        self.assertEqual(r["max_cell_liquid_mass_residual_kg"],0)
        self.assertEqual(r["global_volume_ledger_residual_m3"],0)
        self.assertEqual(r["components"][0]["cross_support_liquid_out_kg"],1)
        self.assertEqual(r["components"][1]["cross_support_liquid_in_kg"],1)
    def test_boundary_and_threshold_are_not_physical_claims(self):
        r=analyze([cell(0,0,1)],[face(0,0,-1,-1,"inlet")],1,0)
        self.assertEqual(r["components"][0]["boundary_liquid_in_kg"],1)
        self.assertFalse(r["components"][0]["reservoir_identified"])
        self.assertEqual(r["global_metal_mass_residual_kg"],0)
        self.assertFalse(r["hydraulic_isolation_verified"])
        r=analyze([cell(0,.1,.1,1,1)],[face(0,0,-1,0,"wall")],1,.2)
        self.assertEqual(r["liquid_components"],0)
        self.assertAlmostEqual(r["components"][0]["liquid_mass_kg"],.1)
    def test_inflow_compensates_intrinsic_contraction(self):
        r=analyze([cell(0,1,.5,0,1,1)],[face(0,0,-1,-.5,"inlet")],1,0)
        a=r["components"][0]
        self.assertEqual(a["intrinsic_material_contraction_m3"],.25)
        self.assertEqual(a["volume_transport_m3"],.25)
        self.assertEqual(a["net_observed_metal_volume_reduction_m3"],0)
        self.assertIsNone(a["hydraulic_deficit_m3"])
        self.assertIsNone(a["cavity_volume_m3"])
        self.assertEqual(r["global_volume_ledger_residual_m3"],0)
    def test_outflow_not_intrinsic_contraction(self):
        r=analyze([cell(0,1,.5)],[face(0,0,-1,.5,"outlet")],1,0)
        a=r["components"][0]
        self.assertEqual(a["intrinsic_material_contraction_m3"],0)
        self.assertEqual(a["net_observed_metal_volume_reduction_m3"],.25)
        self.assertIsNone(a["cavity_volume_m3"])
    def test_invalid_face(self):
        with self.assertRaises(ValueError):analyze([cell(0,1,1)],[face(0,0,3)],1,0)
if __name__=="__main__":unittest.main()
