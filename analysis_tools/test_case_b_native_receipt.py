import contextlib
from decimal import Decimal
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import case_b_native_receipt as m


class NativeReceipt(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'run'
        self.probes = self.root / 'postProcessing/metal/temperatureProbe/0'
        self.probes.mkdir(parents=True)
        self.header = '# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n'
        for field in m.FIELDS:
            v = '(1 2 3)' if field == 'U' else '1500' if field == 'T' else '6820' if field == 'rho' else '1'
            (self.probes / field).write_text(self.header + ''.join(f'{t} {v}\n' for t in ('0', '.001', '1', '200')))
        report = self.root / m.REPORT
        report.write_text(json.dumps(dict(case='C14-3DB-200s', solver_steps=3, final_time_s=200, mpi_ranks=8, time_mode='adaptive_capped', solver_completed=True)))
        log = self.root / 'log.foamMultiRun'
        log.write_text('nProcs : 8\nTime = 0.001s\nTime = 1s\nTime = 200s\nEnd\n')
        self.pin = (m.sha(report), m.sha(log), 4, 3, 'adaptive_capped')

    def test_positive(self):
        r, rows = m.inspect_run(self.root, self.pin)
        self.assertTrue(r['native_probe_receipt_ready'])
        self.assertEqual(rows['U'][Decimal('.001')], (1, 2, 3))
        self.assertEqual(r['probes']['T']['initial_rows'], 3)
        self.assertFalse(r['physical_validation'])

    def test_changed_log_blocks_export(self):
        (self.root / 'log.foamMultiRun').write_text('changed')
        r, rows = m.inspect_run(self.root, self.pin)
        self.assertEqual(r['solver_log']['status'], 'mismatch')
        self.assertFalse(rows)

    def test_shifted_native_axis(self):
        p = self.probes / 'T'
        p.write_text(p.read_text().replace('.001', '.002'))
        r, rows = m.inspect_run(self.root, self.pin)
        self.assertFalse(rows)
        self.assertTrue(any('T:' in e for e in r['errors']))

    def test_duplicate_time_and_bad_phase(self):
        for field, a, b in [('T', '.001', '0'), (m.FIELDS[-1], '1 1', '1 2')]:
            p = self.probes / field
            p.write_text(p.read_text().replace(a, b))
            with self.assertRaises(ValueError):
                m.parse_probe(p, field, 4)

    def test_log_clock_mismatch_and_fatal(self):
        p = self.root / 'log.foamMultiRun'
        for bad in ('nProcs : 7', 'FOAM FATAL'):
            original = p.read_text()
            p.write_text(original.replace('nProcs : 8', bad))
            with self.assertRaises(ValueError):
                m.parse_log(p, 3, 'adaptive_capped')
            p.write_text(original)
        with self.assertRaises(ValueError):
            m.parse_log(p, 3, 'fixed')

    def test_rounded_probe_preserves_log_time(self):
        p = self.root / 'log.foamMultiRun'
        p.write_text(p.read_text().replace('0.001s', '0.00100001s'))
        pin = (self.pin[0], m.sha(p), *self.pin[2:])
        r, rows = m.inspect_run(self.root, pin)
        self.assertTrue(r['native_probe_receipt_ready'])
        self.assertEqual(rows['log_time'][Decimal('.001')], (Decimal('.00100001'),))

    def test_all_probe_axes_same_but_wrong_log(self):
        for field in m.FIELDS:
            p = self.probes / field
            p.write_text(p.read_text().replace('.001', '.002'))
        r, rows = m.inspect_run(self.root, self.pin)
        self.assertFalse(rows)
        self.assertEqual(r['solver_timeline']['status'], 'verified_pinned_log')
        self.assertFalse(r['probes'])

    def test_nested_symlink(self):
        p = self.probes / 'T'
        external = self.base / 'T'
        p.rename(external)
        p.symlink_to(external)
        r, rows = m.inspect_run(self.root, self.pin)
        self.assertFalse(rows)
        self.assertNotIn('T', r['probes'])

    def test_mold_inventory_does_not_certify_closure(self):
        p = self.root / 'postProcessing/mold/example/0/volFieldValue.dat'
        p.parent.mkdir(parents=True)
        p.write_text('# Time sum(foo)\n0 1\n')
        r, _ = m.inspect_run(self.root, self.pin)
        self.assertEqual(r['inventory']['mold_tables'][0]['sha256'], m.sha(p))
        self.assertFalse(r['physical_validation'])

    def test_cli_output_and_no_overwrite(self):
        out = self.base / 'new'
        with patch.dict(m.PINS, {'fixed': self.pin}):
            self.assertEqual(m.main(['--fixed', str(self.root), '--out', str(out)]), 0)
            receipt = json.loads((out / 'receipt.json').read_text())
            self.assertTrue(receipt['runs']['fixed']['native_probe_receipt_ready'])
            self.assertEqual(len((out / 'fixed_first_second.csv').read_text().splitlines()), 4)
            with self.assertRaises(FileExistsError):
                m.main(['--fixed', str(self.root), '--out', str(out)])
            with self.assertRaises(ValueError):
                m.main(['--fixed', str(self.root), '--out', str(self.root / 'forbidden')])

    def test_real_pins_reject_fixture(self):
        out = self.base / 'blocked'
        self.assertEqual(m.main(['--fixed', str(self.root), '--out', str(out)]), 2)
        self.assertFalse((out / 'fixed_first_second.csv').exists())


if __name__ == '__main__':
    unittest.main()
