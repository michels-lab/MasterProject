import unittest
from fs_c08_native_interface_budget import audit_interfaces
def fixture(t=1):
    lines=[]
    for region,patch,peer in [("fluid","castWall",("mold","sandWall")),("mold","sandWall",("fluid","castWall")),("fluid","top",None),("mold","outside",None)]:
        line=f"FS_C08_CHT_PATCH_MAP time_s={t} region={region} patch={patch} mapped={int(peer is not None)}"
        if peer:line+=f" neighbourRegion={peer[0]} neighbourPatch={peer[1]}"
        lines.append(line)
    for patch,q in [("castWall",10),("top",2)]:
        lines.append(f"FS_C08_REAL_CFD_PATCH_BUDGET time_s={t} patch={patch} signedCHTHeatOut_W={q} energySolverAdvectedOut_W=0")
    for patch,q in [("sandWall",-9),("outside",3)]:
        lines.append(f"FS_C08_MOLD_PATCH_BUDGET time_s={t} region=mold patch={patch} signedNativeHeatOut_W={q}")
    return "\n".join(lines)
class InterfaceTests(unittest.TestCase):
    def test_reciprocal_not_name_heuristic(self):
        r=audit_interfaces(fixture()+"\n"+fixture(2),[1,2])
        self.assertTrue(r["interface_pairing_verified"])
        self.assertEqual(r["integrated_interface_signed_gap_J"],2)
        self.assertEqual(r["integrated_interface_L1_gap_J"],2)
        self.assertEqual(r["integrated_unmapped_heat_out_J"],10)
        self.assertFalse(r["global_CHT_energy_verified"])
    def test_old_logs_not_blocked(self):
        r=audit_interfaces("\n".join(l for l in fixture().splitlines() if "PATCH_MAP" not in l),[1])
        self.assertEqual(r["status"],"UNAVAILABLE_LEGACY_NO_NATIVE_MAPS")
    def test_missing_or_nonreciprocal_not_claimed(self):
        for bad in (fixture().replace("neighbourPatch=castWall","neighbourPatch=top"),
                    "\n".join(fixture().splitlines()[:-1]),fixture()+"\n"+fixture().splitlines()[0]):
            r=audit_interfaces(bad,[1])
            self.assertFalse(r["interface_pairing_verified"])
            self.assertIsNone(r["integrated_interface_signed_gap_J"])
    def test_partial_times_not_summed_as_complete(self):
        r=audit_interfaces(fixture(),[1,2])
        self.assertEqual(r["covered_steps"],1)
        self.assertIsNone(r["integrated_unmapped_heat_out_J"])
if __name__=="__main__":unittest.main()
