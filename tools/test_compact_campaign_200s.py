"""Static checks with real committed B14/C14 dictionaries, no CFD."""
import tempfile
from pathlib import Path
import shutil
import unittest
import compact_campaign_200s as c

ROOT=Path(__file__).resolve().parents[1]
class TestCompact(unittest.TestCase):
    def fixture(self,root,family,three=False):
        original=ROOT/"Sources/cases_controlled_buoyancy"/(family+"_topFixedFlux_explicitRef")
        source=ROOT/"Sources/cases_3d/C3D_04_rounded_multiblock_pilot/C14_3D_A_faithful" if three else original
        (root/"system").mkdir()
        for n in ("controlDict","functions","researchDiagnostics","lineProfiles"):
            shutil.copy2(source/"system"/n,root/"system"/n)
        if three:shutil.copy2(source/"system/additional3DProfiles",root/"system/additional3DProfiles")
        p=root/"system/controlDict";p.write_text(c.exact_replace(p.read_text(),r"^(endTime[ \t]+)10([ \t]*;)",r"\g<1>200\2"))
        shutil.copy2(ROOT/"Analysis/analysis_tools/topSurfaceFlowPostProcessing",root/"system/topSurfaceFlowPostProcessing")
    def check(self,family,three):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);self.fixture(root,family,three)
            before=(root/"system/researchDiagnostics").read_text()
            changes=c.config(root,"3DA" if three else "2D")
            self.assertEqual(len(changes),6 if three else 5)
            s=(root/"system/controlDict").read_text()
            self.assertRegex(s,r"writeInterval\s+1000;")
            self.assertRegex(s,r"deltaT\s+0\.001;")
            b=c.blocks((root/"system/researchDiagnostics").read_text())
            self.assertEqual(b[c.MOMENTUM][2],c.blocks(before)[c.MOMENTUM][2])
            for n in c.PRODUCERS:
                self.assertRegex(b[n][2],r"executeInterval\s+100;")
                self.assertRegex(b[n][2],r"writeControl\s+writeTime;")
            for n in c.REDUCTIONS:
                self.assertRegex(b[n][2],r"writeControl\s+timeStep;")
                self.assertRegex(b[n][2],r"writeInterval\s+100;")
            f=(root/"system/functions").read_text()
            self.assertIn("FoamFile",f);self.assertIn('#include "compactNearTop"',f)
            self.assertRegex(c.blocks(f)["temperatureProbe"][2],r"writeInterval\s+1;")
    def test_b14(self):self.check("B14",False)
    def test_c14(self):self.check("C14",False)
    def test_3d_a_archive(self):self.check("C14",True)
    def test_estimate(self):
        x=c.estimate({"field_estimate_bytes":200100,"diagnostic_estimate_bytes":10000,"projected_bytes_with_50pct_margin":315150})
        self.assertEqual(x["field_estimate_bytes"],20100)
        self.assertEqual(x["diagnostic_estimate_bytes"],11000)
    def test_unknown_object_rejected(self):
        with self.assertRaises(ValueError):c.transform("unknown\n{\n type bad;\n}\n",(),())
    def test_input_root_symlink_and_missing_folder(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);outside=root/"outside";outside.mkdir()
            (root/"0").mkdir();(root/"constant").symlink_to(outside,target_is_directory=True)
            (root/"system").mkdir()
            with self.assertRaises(ValueError):c.inputs(root)
            (root/"constant").unlink()
            with self.assertRaises(ValueError):c.inputs(root)
    def test_report_temp_link_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"r.json";outside=root/"outside";outside.write_text("original")
            (root/".r.json.tmp").symlink_to(outside)
            c.json_out(p,{"ok":True})
            self.assertIn("true",p.read_text())
            self.assertEqual(outside.read_text(),"original")
    def test_canonical_retry_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"raw.xy";dst=root/"alias.xy"
            p.write_text("# x T\n0 1500\n1 1400\n")
            c.xy(p,["T"],dst);old=dst.read_bytes()
            self.assertEqual(c.xy(p,["T"],dst),2)
            p.write_text("# x T\n0 1500\n1 1450\n")
            with self.assertRaises(ValueError):c.xy(p,["T"],dst)
            self.assertEqual(dst.read_bytes(),old)
    def test_excluded_cases_not_executed(self):
        self.assertEqual(len(c.RUN_CASES),4)
        self.assertEqual(set(c.CASES)-set(c.RUN_CASES),{"B14-3DA-200s","B14-3DB-200s"})
        for name in set(c.CASES)-set(c.RUN_CASES):
            with self.assertRaisesRegex(ValueError,"not authorized"):c.execute(name)
    def test_nonfinite_time_rejected(self):
        with self.assertRaises(ValueError):c.numeric_time(Path("nan"))
        with self.assertRaises(ValueError):c.numeric_time(Path("inf"))
    def test_topflow_valid_and_order_independent(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"top.xy"
            header="# "+" ".join(c.TOPFLOW_COLUMNS)+"\n"
            a="0 1 2 0 0 0 0\n";b="1 1 2 0 0 0 0\n"
            p.write_text(header+a+b)
            first=c.topflow_snapshot(p)
            p.write_text(header+b+a)
            self.assertEqual(first,c.topflow_snapshot(p))
            self.assertEqual(len(first),2)

    def test_topflow_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"top.xy"
            header="# "+" ".join(c.TOPFLOW_COLUMNS)+"\n"
            row="0 1 2 0 0 0 0\n"
            for value in (header,header+row+row,header+"0 1 2 0 0 0\n",
                          header+"0 1 2 0 nan 0 0\n","# wrong\n"+row):
                p.write_text(value)
                with self.assertRaises(ValueError):c.topflow_snapshot(p)

    def test_volume_header_contract(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"T"
            good='FoamFile { format ascii; class volScalarField; object T; }\ndimensions [0 0 0 1 0 0 0];\ninternalField uniform 1500;\n'
            p.write_text(good)
            self.assertTrue(c.volume_header(p,"T"))
            for value in ("",good.replace("object T","object U"),
                          good.replace("ascii","binary"),good.replace("volScalarField","volVectorField"),
                          good.replace("internalField","missing")):
                p.write_text(value)
                with self.assertRaises(ValueError):c.volume_header(p,"T")

    def test_volume_header_vector(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"U"
            p.write_text('FoamFile { format ascii; class volVectorField; object U; }\ndimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n')
            self.assertTrue(c.volume_header(p,"U"))

    def test_reduction_width(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"r.dat"
            p.write_text("0 1\n0.1 2\n")
            self.assertEqual(c.cadence(p,[0,.1],2),2)
            p.write_text("0 1\n0.1 2 3\n")
            with self.assertRaises(ValueError):c.cadence(p,[0,.1],2)

if __name__=="__main__":unittest.main()
