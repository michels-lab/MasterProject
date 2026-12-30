from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from fs_c08_interface_budget import audit,boundary_inventory,pair_interfaces

def boundary(patches):
    return "FoamFile { version 2.0; format ascii; class polyBoundaryMesh; }\n"+str(len(patches))+"\n(\n"+"\n".join(
        name+" { "+ " ".join(k+" "+v+";" for k,v in attrs.items())+" nFaces 5; startFace 10; }"
        for name,attrs in patches.items())+"\n)\n"

class InterfaceBudget(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.case=Path(self.temp.name)
        self.f={"f_to_m":{"type":"mappedWall","neighbourRegion":"mold","neighbourPatch":"m_to_f"},"wall":{"type":"wall"}}
        self.m={"m_to_f":{"type":"mappedWall","sampleRegion":"fluid","samplePatch":"f_to_m"},"outside":{"type":"wall"}}
    def tearDown(self):
        self.temp.cleanup()
    def files(self):
        for region,patches in (("fluid",self.f),("mold",self.m)):
            p=self.case/"constant"/region/"polyMesh/boundary"
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(boundary(patches))
    def report(self,heat=-8,fluid_heat=10):
        self.files()
        log=f"FS_C08_REAL_CFD_PATCH_BUDGET time_s=1e-6 patch=f_to_m signedCHTHeatOut_W={fluid_heat}\nFS_C08_REAL_CFD_PATCH_BUDGET time_s=1e-6 patch=wall signedCHTHeatOut_W=0"
        rows=[{"time_s":1e-6,"dt_s":1e-6,"mold_patch_heat_out_W":{"m_to_f":heat,"outside":0}}]
        return audit(log,self.case,rows)
    def test_signed_and_absolute_flux_diagnostic(self):
        r=self.report()
        self.assertAlmostEqual(r["sum_signed_interface_difference_J"],2e-6)
        self.assertAlmostEqual(r["sum_absolute_interface_difference_J"],2e-6)
        self.assertFalse(r["global_CHT_energy_verified"])
        self.assertFalse(r["interface_pairing_verified"])
        self.assertTrue(r["reciprocal_patch_metadata_verified"])
    def test_equal_opposite_is_not_validation(self):
        r=self.report(-10)
        self.assertEqual(r["sum_signed_interface_difference_J"],0)
        self.assertFalse(r["interface_pairing_verified"])
    def test_same_sign_is_not_cancelled(self):
        self.assertAlmostEqual(self.report(10)["sum_signed_interface_difference_J"],20e-6)
    def test_nonreciprocal(self):
        self.m["m_to_f"]["samplePatch"]="wrong"
        with self.assertRaisesRegex(ValueError,"nonreciprocal"): self.report()
    def test_no_inferred_names(self):
        del self.m["m_to_f"]["samplePatch"]
        with self.assertRaisesRegex(ValueError,"partial"): self.report()
    def test_incomplete_patch_coverage(self):
        self.f["unexpected"]={"type":"wall"}
        with self.assertRaisesRegex(ValueError,"incomplete"): self.report()
    def test_bad_nonfinite(self):
        with self.assertRaisesRegex(ValueError,"invalid"): self.report(fluid_heat=float("nan"))
