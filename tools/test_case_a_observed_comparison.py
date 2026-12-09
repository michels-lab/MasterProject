"""Recorded-state checks plus negative tests; no native CFD."""
import copy
import json
from pathlib import Path
import unittest
from case_a_observed_comparison import compare, read_compare

STATUS=Path(__file__).resolve().parents[1]/"docs/MAESTRIA_STATUS.json"

class CaseAComparisonTests(unittest.TestCase):
    def setUp(self):
        self.status=json.loads(STATUS.read_text())
    def test_documented_source(self):
        r=read_compare(STATUS)
        self.assertEqual([x["time_s"] for x in r["common_rows"]],[.5,.6])
        self.assertEqual([x["adaptive_minus_fixed_K"] for x in r["common_rows"]],[-121.48,257])
        self.assertEqual(r["adaptive_only_s"],[.62,.64,.66])
        self.assertEqual(r["largest_recorded_adaptive_swing"]["delta_T_K"],-1518.311)
        self.assertEqual(r["failed_dt_over_fixed_dt"],20)
        self.assertFalse(r["physical_validation"])
        self.assertEqual(len(r["source_sha256"]),64)
    def test_missing_mesh_identity(self):
        self.status["native_fixed_local_comparison_20261127"]["mesh_files_cmp_pass"]=False
        with self.assertRaises(ValueError): compare(self.status)
    def test_duplicate_time(self):
        f=self.status["native_fixed_local_comparison_20261127"]
        f["adaptive_probe0_observed"][1][0]=f["adaptive_probe0_observed"][0][0]
        with self.assertRaises(ValueError): compare(self.status)
    def test_nonfinite_temperature(self):
        self.status["native_fixed_local_comparison_20261127"]["adaptive_probe0_observed"][0][1]=float("nan")
        with self.assertRaises(ValueError): compare(self.status)
    def test_fixed_dimensions(self):
        self.status["native_fixed_local_comparison_20261127"]["T_K"][0].pop()
        with self.assertRaises(ValueError): compare(self.status)
    def test_failure_inconsistent(self):
        self.status["native_thermal_diagnostic_observed"]["failed_s"]=.6
        with self.assertRaises(ValueError): compare(self.status)
    def test_no_fabricated_match(self):
        f=self.status["native_fixed_local_comparison_20261127"]
        f["adaptive_probe0_observed"][0][0]=.50000001
        self.assertEqual([r["time_s"] for r in compare(self.status)["common_rows"]],[.6])
    def test_failed_fixed_control_not_accepted(self):
        self.status["native_fixed_mpi_control_observed_20261127"]["solver_exit"]=1
        with self.assertRaises(ValueError): compare(self.status)

if __name__=="__main__":
    unittest.main()
