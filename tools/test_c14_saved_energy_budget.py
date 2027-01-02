import tempfile
import unittest
from pathlib import Path
from c14_saved_energy_budget import FIELDS,audit,integrate

class EnergyTests(unittest.TestCase):
    def fixture(self,root):
        data={"H":[100,95,90],"L":[0,0,0],"Q":[0,5,5],"M":[0,4,4],"S":[0,1,1],"a":[1,.5,0]}
        for k,(g,n,cols) in FIELDS.items():
            p=root/g/"0"/n;p.parent.mkdir(parents=True)
            lines=["# Time "+" ".join(cols)]
            for i,v in enumerate(data[k]):
                lines.append(str(i)+" "+("0 "+str(v)+" " if len(cols)==3 else "")+str(v))
            p.write_text("\n".join(lines)+"\n")
    def test_initial_sample_defect_not_hidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.fixture(root);rows,r=audit(root)
            self.assertEqual(rows[1]["residual_J"],-2.5)
            self.assertEqual(rows[2]["residual_J"],-2.5)
            self.assertEqual(r["residual_drift_after_first_interval_J"],0)
            self.assertEqual(r["max_instantaneous_boundary_partition_error_W"],0)
            self.assertEqual(r["first_saved_zero_after_last_positive_s"],2)
            self.assertFalse(r["discrete_energy_conservation_verified"])
    def test_geometry_normalization_and_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.fixture(root)
            for key in ("H","L","a"):
                g,n,_=FIELDS[key];p=root/g/"0"/n;p.write_text("# Volume : 2\n"+p.read_text())
            _,r=audit(root)
            self.assertEqual(r["metal_native_volume_m3"],2)
            self.assertEqual(r["final_per_native_metal_volume_J_m3"]["Q_out_J"],3.75)
            p=root/"metalLatentHeatPower/0/volFieldValue.dat";p.write_text(p.read_text().replace("Volume : 2","Volume : 3"))
            with self.assertRaisesRegex(ValueError,"volume metadata disagree"):audit(root)
    def test_nonmatching_clock_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.fixture(root);p=root/"metalLatentHeatPower/0/volFieldValue.dat"
            p.write_text(p.read_text().replace("1 0","1.1 0"))
            with self.assertRaisesRegex(ValueError,"clocks differ"):audit(root)
    def test_nonuniform_integration(self):
        self.assertEqual(integrate([0,.5,2],[0,2,2]),[0,.5,3.5])
if __name__=="__main__":unittest.main()
