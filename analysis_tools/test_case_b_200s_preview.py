"""CLI integration checks: no CFD, no production data. Run with Python 3 and Node 22."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).with_name('case_b_200s_preview.mjs')


def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


class PreviewCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.preview = self.root / 'analysis_preview'
        self.preview.mkdir()
        self.out = self.root / 'output.json'
        self.source = SOURCE.read_text()
        paths = json.loads(self.source.split('const paths=', 1)[1].split(';\n', 1)[0])
        pins = json.loads(self.source.split('const pins=', 1)[1].split(';\n', 1)[0])
        self.files = {}
        selections = {'boundary': 'patches(metalTop metal_to_mold)', 'mold': 'patch(metal_to_mold)', 'top': 'patch(metalTop)'}
        operators = {'mean': 'volAverage(phaseChangeSource:alpha1)', 'sensible': 'volIntegrate(rho,h)', 'latent': 'volIntegrate(latentHeatRateVol)'}
        for key, name in paths.items():
            p = self.preview / 'postProcessing/metal' / name
            p.parent.mkdir(parents=True, exist_ok=True)
            self.files[key] = p
            if key in selections:
                header = f'# Selection : {selections[key]}\n# Time sum(energyAdvectiveFlux) sum(heatFlux) sum(energyFlux)\n'
                value = lambda i: f'0 {int(key != "top")} {int(key != "top")}'
            elif key in operators:
                header = f'# Cells : 92200\n# Time {operators[key]}\n'
                value = lambda i: str({'mean': 1, 'sensible': -i / 10, 'latent': 0}[key])
            else:
                header = '# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n'
                value = lambda i: str(1500 if key == 'T' else 1)
            raw = (header + ''.join(f'{i / 10} {value(i)}\n' for i in range(2001))).encode()
            p.write_bytes(raw)
            pins['fixed'][key] = blob(raw)
        pins['fixed']['commit'] = 'SYNTHETIC_TEST_ONLY'
        start = self.source.index('const pins=')
        end = self.source.index(';\n', start)
        self.fixture = self.root / 'synthetic_only.mjs'
        self.fixture.write_text(self.source[:start] + 'const pins=' + json.dumps(pins) + self.source[end:])

    def cli(self, *args, script=None):
        return subprocess.run(['node', str(script or self.fixture), *map(str, args)], capture_output=True, text=True)

    def test_self_test_exact_source(self):
        p = self.cli('--self-test', script=SOURCE)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('PASS 15 checks', p.stdout)

    def test_synthetic_success_and_no_clobber(self):
        p = self.cli('fixed', self.preview, self.out)
        self.assertEqual(p.returncode, 0, p.stderr)
        raw = self.out.read_bytes()
        result = json.loads(raw)
        self.assertEqual(result['source']['commit'], 'SYNTHETIC_TEST_ONLY')
        self.assertEqual(result['windows'][-1]['partial_R_J'], 0)
        self.assertFalse(result['physical_validation'])
        self.assertNotEqual(self.cli('fixed', self.preview, self.out).returncode, 0)
        self.assertEqual(self.out.read_bytes(), raw)

    def test_actual_pin_rejects_synthetic(self):
        p = self.cli('fixed', self.preview, self.out, script=SOURCE)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('Git blob mismatch', p.stderr)
        self.assertFalse(self.out.exists())

    def test_mutated_input_rejected(self):
        with self.files['T'].open('a') as f:
            f.write('# changed\n')
        p = self.cli('fixed', self.preview, self.out)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('Git blob mismatch', p.stderr)
        self.assertFalse(self.out.exists())

    def test_output_inside_preview_rejected(self):
        out = self.preview / 'bad.json'
        p = self.cli('fixed', self.preview, out)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('output cannot be within input preview', p.stderr)
        self.assertFalse(out.exists())

    def test_input_symlink_escape_rejected(self):
        p = self.files['T']
        external = self.root / 'external'
        p.rename(external)
        p.symlink_to(external)
        result = self.cli('fixed', self.preview, self.out)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('input escapes preview', result.stderr)
        self.assertFalse(self.out.exists())

    def test_literal_backslash_filename_on_posix(self):
        if Path('a\\b').name != 'a\\b':
            self.skipTest('POSIX filename test')
        out = self.root / 'a\\b.json'
        p = self.cli('fixed', self.preview, out)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(out.exists())
        self.assertFalse((self.root / 'b.json').exists())

    def test_invalid_mode(self):
        p = self.cli('not-a-mode', self.preview, self.out)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('usage:', p.stderr)
        self.assertFalse(self.out.exists())


if __name__ == '__main__':
    unittest.main()
