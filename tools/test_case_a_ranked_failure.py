"""Synthetic regression tests; no solver, no network, no physical acceptance."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from case_a_failure_evidence import inspect_log, parse_lines
from run_case_a_200s_granada import failure

class CaseAFailureTests(unittest.TestCase):
    def parse(self, text):
        return parse_lines(text.splitlines())
    def test_rank_interleaving_preserves_negative_temperature_context(self):
        # Recovered Antigravity regression e0d1409a; preserve original assertions.
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            (case / "log.foamMultiRun").write_text(
                "[0] Time = 0.68s\n[0] deltaT = 0.02\n"
                "[1] Time = 0.70s\n[1] deltaT = 0.01\n"
                "[0] Negative initial temperature T0: -1.5\n")
            event, = failure(case)["negative_thermo_initial_temperature"]
            self.assertEqual(event["time_s"], 0.68)
            self.assertEqual(event["deltaT_s"], 0.02)
            self.assertEqual(event["T0_K"], -1.5)
            self.assertEqual(event["rank"], 0)
    def test_openmpi_tag_and_fatal(self):
        r = self.parse("[1,2]<stdout>:Time = 0.68s\n[1,2]<stdout>:deltaT = .02\n"
                       "[1,0]<stdout>:Time = 0.70s\n[1,2]<stderr>:FOAM FATAL ERROR")
        e, = r["fatal_markers"]
        self.assertEqual((e["rank"], e["time_s"], e["deltaT_s"]), (2,.68,.02))
        self.assertEqual(e["context_line_numbers"]["time_s"],1)
        self.assertIsNone(r["last_reported_time_s"])
    def test_no_cross_rank_fallback(self):
        r = self.parse("Time = 0.66s\n[0] Time = 0.68s\n[2] Negative initial temperature T0: -139.172")
        e, = r["negative_thermo_initial_temperature"]
        self.assertIsNone(e["time_s"])
        self.assertIsNone(e["deltaT_s"])
        self.assertEqual(e["rank"],2)
    def test_untagged_continuation_is_not_assigned(self):
        r = self.parse("[rank 2] Time = 0.68s\nNegative initial temperature T0: -134.195")
        e, = r["negative_thermo_initial_temperature"]
        self.assertIsNone(e["rank"])
        self.assertIsNone(e["time_s"])
        self.assertEqual(e["context_scope"],"unranked_stream_not_rank_attributed")
    def test_serial_legacy_fields(self):
        r = self.parse("Courant Number mean: 0.1 max: 0.188631\ndeltaT = 0.02\nTime = 0.68s\nFOAM FATAL ERROR\nNegative initial temperature T0: -134.195")
        e, = r["negative_thermo_initial_temperature"]
        self.assertEqual((e["time_s"],e["deltaT_s"],e["max_Courant"]),(.68,.02,.188631))
        self.assertEqual(r["reported_steps"],1)
    def test_rank_courant_is_independent(self):
        r = self.parse("[0] Courant Number mean: 0.01 max: 0.2\n[1] Courant Number mean: 0.01 max: 0.9\n[0] FOAM FATAL ERROR")
        self.assertEqual(r["fatal_markers"][0]["max_Courant"],.2)
    def test_invalid_markers_do_not_leave_stale_dt(self):
        r = self.parse("deltaT = .02\ndeltaT = 1e309\nFOAM FATAL ERROR\nNegative initial temperature T0: -1e309")
        self.assertIsNone(r["fatal_markers"][0]["deltaT_s"])
        self.assertEqual(len(r["invalid_numeric_markers"]),2)
        self.assertEqual(r["negative_thermo_initial_temperature"],[])
    def test_rank_context_counts_not_mpi_steps(self):
        r = self.parse("[0] Time = .1\n[1] Time = .1\n[0] Time = .2")
        self.assertIsNone(r["reported_steps"])
        self.assertEqual([x["time_marker_count"] for x in r["rank_contexts"]],[2,1])
    def test_sha_exact_bytes_and_no_write(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)/"log.foamMultiRun"
            data = b"Time = 0.68s\nFOAM FATAL ERROR\n\xff\n"
            p.write_bytes(data)
            r = inspect_log(p)
            self.assertEqual(r["log_sha256"],hashlib.sha256(data).hexdigest())
            self.assertEqual(p.read_bytes(),data)
            self.assertEqual(list(p.parent.iterdir()),[p])
    def test_missing_log(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(failure(Path(directory))["log_exists"])

if __name__ == "__main__":
    unittest.main()
