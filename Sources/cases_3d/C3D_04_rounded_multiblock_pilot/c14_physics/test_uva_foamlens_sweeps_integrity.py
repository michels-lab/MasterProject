"""Software-only tests for the existing-sweep publisher; no OpenFOAM."""
from pathlib import Path
import json
import tempfile
import unittest
import publish_c14_a_foamlens_sweeps as pub


class SweepGuards(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()

    def test_unsafe_components(self):
        for name in ("../escape","/absolute","..",".","a/b","a\\b"):
            with self.subTest(name=name),self.assertRaises(ValueError):
                pub.safe_component(name)
        self.assertEqual(pub.safe_component("line_x20mm"),"line_x20mm")

    def test_per_group_time_coverage(self):
        rows=[{"time_s":str(t),"line":line}
              for line in ("one","two") for t in pub.TIMES]
        self.assertEqual(len(pub.validate_family(rows,("line",),2)),2)
        with self.assertRaises(ValueError):
            pub.validate_family(rows[:-1],("line",),2)

    def test_malformed_csv(self):
        path=self.root/"bad.csv"
        for data in ("a,a\n1,2\n","a,b\n1\n","a,b\n1,2,3\n"):
            path.write_text(data)
            with self.assertRaises(ValueError):
                pub.rows(path)

    def test_linked_parent(self):
        real=self.root/"real"
        real.mkdir()
        (real/"data").write_text("data")
        (self.root/"alias").symlink_to(real,target_is_directory=True)
        with self.assertRaises(ValueError):
            pub.regular(self.root,"alias/data")

    def test_nonfinite_coordinate(self):
        path=self.root/"line.xy"
        rows=[{"x":0.,"T_K":"1500","alphaL":"1"},
              {"x":float("inf"),"T_K":"1490","alphaL":".9"}]
        with self.assertRaises(ValueError):
            pub.xy(path,"x",rows,lambda r:r["x"],("T_K","alphaL"))
        self.assertFalse(path.exists())

    def test_header_and_missing_value(self):
        path=self.root/"line.xy"
        rows=[{"x":0.,"T_K":"1500","alphaL":"1"},
              {"x":.01,"T_K":"1490","alphaL":""}]
        pub.xy(path,"x",rows,lambda r:r["x"],("T_K","alphaL"))
        lines=path.read_text().splitlines()
        self.assertEqual(lines[0],"# x T phaseChangeSource:alpha1")
        self.assertTrue(lines[-1].endswith(" NaN"))

    def test_temporal_duplicate(self):
        rows=[{"time_s":str(t),"T_K_mean":"1500"} for t in pub.TIMES]
        rows[-1]=rows[-2].copy()
        with self.assertRaises(ValueError):
            pub.temporal(self.root/"series.dat",rows,("T_K_mean",),"areaAverage","test")

    def test_empty_existing_manifest_rejected(self):
        dest=self.root/"output"
        dest.mkdir()
        src=self.root/"source"
        case=self.root/"case"
        hashes={k:"test" for k in pub.SOURCE_FILES}
        manifest={"status":"FOAMLENS_SWEEPS_PUBLISHED","source":str(src),
                  "case":str(case),"destination":str(dest),"saved_times":101,
                  "counts":pub.EXPECTED_COUNTS,"source_sha256":hashes,
                  "published_sha256":{}}
        (dest/"manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            pub.verify_existing(dest,src,case,hashes)


if __name__=="__main__":
    unittest.main()
