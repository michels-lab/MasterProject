#!/usr/bin/env python3
"""Read-only audit of existing C14-3DB runs. No solver, extraction or network."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import re

PINS = {
    'fixed': ('e87457f4f93c4abeb40b029dd43ce20d1d1180b692ffa6ac0ce6d0990b42f243', '55edfd023e96dd8e07c6017fdf39a31e408945a26993e3389df4afd93b1330f1', 200001, 200000, 'fixed'),
    'cap': ('4f8432ca24c74f6fa607a10265ec078623ee2c81dd161f9676777bdbd2225c01', '9680f5e66d0bb24a29980cd4f741ae5419aae7ecb6a439328e0db2367d6e3cf2', 15014, 15013, 'adaptive_capped'),
    'uncap': ('100beff7dd8621c9d1b594906600a6fecd49dd1478c2a7058979d0aa87fa24ea', '7ab8f54590471463cc5e0d65c7bb8fe2e5c598c330ea573ab9bbfb3273c6d1ad', 15013, 15012, 'adaptive_uncapped'),
}
FIELDS = ('T', 'U', 'p_rgh', 'rho', 'phaseChangeSource:alpha1')
COORD = (Decimal('.0259'), Decimal('-.02'), Decimal('.0259'))
REDUCTIONS = ('metalBoundaryEnergyPower', 'metalMoldEnergyPower', 'metalTopEnergyPower', 'metalSensibleEnthalpy', 'metalLatentHeatPower')
REPORT = 'CAMPAIGN_200S_REPORT.json'
NUM = r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?'


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def safe(root, rel):
    p = Path(rel)
    need(not p.is_absolute() and p.parts and '..' not in p.parts, 'unsafe relative path')
    for part in p.parts:
        root = root / part
        need(not root.is_symlink(), 'nested symlink refused: ' + str(p))
    return root


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def identity(path, expected):
    if not path.is_file():
        return {'status': 'missing'}
    digest = sha(path)
    return {'status': 'match' if digest == expected else 'mismatch', 'sha256': digest}


def parse_log(path, steps, mode):
    times = [Decimal(0)]
    ranks, ended, fatal = set(), False, False
    with path.open('rt', encoding='utf8', errors='replace') as f:
        for line in f:
            if line.strip() == 'End':
                ended = True
            fatal |= 'FOAM FATAL' in line
            m = re.match(r'^\s*nProcs\s*:\s*(\d+)\s*$', line)
            if m:
                ranks.add(int(m[1]))
            m = re.fullmatch(r'\s*Time\s*=\s*(' + NUM + r')\s*s?\s*', line)
            if m:
                t = Decimal(m[1])
                need(not ended and t.is_finite() and times[-1] < t <= 200 and len(times) <= steps, 'invalid native solver timeline')
                if mode == 'fixed':
                    need(abs(t - Decimal(len(times)) * Decimal('.001')) <= Decimal('1e-7'), 'fixed solver grid mismatch')
                times.append(t)
    need(ended and not fatal and ranks == {8} and len(times) == steps + 1 and times[-1] == 200, 'native solver log incomplete or rank mismatch')
    return times


def parse_probe(path, field, expected_count, log_times=None, mode=None):
    h, axis = hashlib.sha256(), hashlib.sha256()
    count, previous, first, rows = 0, None, None, {}
    coord, header = False, False
    with path.open('rb') as f:
        for raw in f:
            h.update(raw)
            line = raw.decode('utf8').strip()
            if not line:
                continue
            if line.startswith('#'):
                m = re.fullmatch(r'# Probe 0 \(([^()]*)\)', line)
                if m:
                    need(not coord and not count and tuple(map(Decimal, m[1].split())) == COORD, 'probe coordinate')
                    coord = True
                elif re.match(r'#\s*Time\b', line):
                    need(not header and not count and line.split() == ['#', 'Time', '0'], 'probe header')
                    header = True
                continue
            need(coord and header, 'missing probe metadata')
            m = re.fullmatch(r'(\S+)\s+\(([^()]*)\)', line) if field == 'U' else re.fullmatch(r'(\S+)\s+(\S+)', line)
            need(m is not None, 'probe row format')
            t = Decimal(m[1])
            need(t.is_finite() and 0 <= t <= 200 and len(t.as_tuple().digits) <= 24 and (previous is None or t > previous), 'invalid or duplicate native time')
            values = tuple(map(float, m[2].split()))
            need(len(values) == (3 if field == 'U' else 1) and all(map(math.isfinite, values)), 'probe width or nonfinite value')
            need(field != FIELDS[-1] or 0 <= values[0] <= 1, 'phase out of range')
            need(field not in ('T', 'rho') or values[0] > 0, 'nonpositive T or rho')
            need(abs(t.as_tuple().exponent) <= 50, 'unsupported time precision')
            logged = t
            if log_times is not None:
                need(count < len(log_times), 'probe longer than solver timeline')
                logged = log_times[count]
                tol = Decimal('1e-7' if mode == 'fixed' else '5.1e-4')
                need(abs(logged - t) <= tol, 'probe versus solver timeline mismatch')
            key = format(t.normalize(), 'f') if t else '0'
            axis.update((key + '\n').encode())
            if logged <= 1:
                rows[t] = values
            if first is None:
                first = t
            previous, count = t, count + 1
    need(first == 0 and previous == 200 and count == expected_count, 'native probe coverage differs from pinned report')
    return {'sha256': h.hexdigest(), 'axis_sha256': axis.hexdigest(), 'rows': count, 'initial_rows': len(rows)}, rows


def inventory(root):
    result = {'mold_tables': [], 'mold_fields': {}, 'metal_energy_tables': {}, 'linked_paths_skipped': []}
    folder = safe(root, 'postProcessing') / 'mold'
    if folder.is_symlink():
        result['linked_paths_skipped'].append('postProcessing/mold')
    elif folder.is_dir():
        for directory, dirs, files in os.walk(folder, followlinks=False):
            dirs.sort()
            for name in sorted(files):
                if name not in ('volFieldValue.dat', 'surfaceFieldValue.dat', 'fieldMinMax.dat'):
                    continue
                p = Path(directory) / name
                rel = p.relative_to(root).as_posix()
                if p.is_symlink():
                    result['linked_paths_skipped'].append(rel)
                    continue
                with p.open('rb') as f:
                    headers = []
                    for _ in range(8):
                        line = f.readline(4096).decode('utf8', errors='replace').strip()
                        if not line.startswith('#'):
                            break
                        headers.append(line)
                result['mold_tables'].append({'path': rel, 'bytes': p.stat().st_size, 'headers': headers, 'sha256': sha(p)})
    for t in ('0', '1', '200'):
        try:
            result['mold_fields'][t] = safe(root, t + '/mold/T').is_file()
        except ValueError:
            result['mold_fields'][t] = None
    for name in REDUCTIONS:
        base = safe(root, 'postProcessing/metal/' + name)
        tables = []
        if base.is_dir():
            for p in sorted(base.glob('*/*.dat')):
                rel = p.relative_to(root).as_posix()
                try:
                    p = safe(root, rel)
                except ValueError:
                    result['linked_paths_skipped'].append(rel)
                    continue
                if p.is_file():
                    tables.append({'path': rel, 'bytes': p.stat().st_size, 'sha256': sha(p)})
        result['metal_energy_tables'][name] = tables
    return result


def inspect_run(root, pin):
    root = root.resolve(strict=True)
    need(root.is_dir(), 'run root not a directory')
    report_hash, log_hash, count, steps, mode = pin
    result = {'report': identity(safe(root, REPORT), report_hash), 'solver_log': identity(safe(root, 'log.foamMultiRun'), log_hash), 'probes': {}, 'errors': [], 'inventory': {}, 'physical_validation': False}
    rows = {}
    if result['report']['status'] == 'match':
        p = json.loads(safe(root, REPORT).read_text())
        need(p.get('case') == 'C14-3DB-200s' and p.get('solver_steps') == steps and p.get('final_time_s') == 200 and p.get('mpi_ranks') == 8 and p.get('time_mode') == mode and p.get('solver_completed') is True, 'report identity')
    else:
        result['errors'].append('report not pinned')
    if result['solver_log']['status'] != 'match':
        result['errors'].append('solver log not pinned')
    log_times = None
    if result['solver_log']['status'] == 'match':
        try:
            log_times = parse_log(safe(root, 'log.foamMultiRun'), steps, mode)
            result['solver_timeline'] = {'rows': len(log_times), 'first_second_rows': sum(t <= 1 for t in log_times), 'status': 'verified_pinned_log'}
        except (OSError, ValueError, InvalidOperation) as exc:
            result['errors'].append('solver timeline: ' + type(exc).__name__)
    for field in FIELDS:
        try:
            result['probes'][field], rows[field] = parse_probe(safe(root, 'postProcessing/metal/temperatureProbe/0/' + field), field, count, log_times, mode)
        except (OSError, ValueError, InvalidOperation) as exc:
            result['errors'].append(field + ': ' + type(exc).__name__)
    result['inventory'] = inventory(root)
    axes = {v['axis_sha256'] for v in result['probes'].values()}
    if len(rows) != len(FIELDS) or len(axes) != 1 or any(set(v) != set(rows[FIELDS[0]]) for v in rows.values()):
        result['errors'].append('native probe time grids incomplete or different')
    result['native_probe_receipt_ready'] = not result['errors']
    result['scope'] = 'Report/log hashes pinned; probe hashes recorded, not independently archive-attested; inventory is not mold energy closure.'
    if result['native_probe_receipt_ready']:
        rows['log_time'] = dict(zip(sorted(rows['T']), ((t,) for t in log_times if t <= 1), strict=True))
    return result, rows if result['native_probe_receipt_ready'] else {}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for mode in PINS:
        p.add_argument('--' + mode, type=Path)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args(argv)
    roots = {m: getattr(args, m).resolve(strict=True) for m in PINS if getattr(args, m) is not None}
    need(roots and len(set(roots.values())) == len(roots), 'explicit distinct run roots required')
    out = args.out.parent.resolve(strict=True) / args.out.name
    need(all(not out.is_relative_to(r) and not r.is_relative_to(out) for r in roots.values()), 'output overlaps source')
    out.mkdir(exist_ok=False)
    summary = {'runs': {}, 'physical_validation': False, 'no_cfd': True}
    for mode, root in roots.items():
        try:
            rec, rows = inspect_run(root, PINS[mode])
            if rows:
                path = out / (mode + '_first_second.csv')
                with path.open('x', newline='') as f:
                    w = csv.writer(f)
                    w.writerow(['log_time_s', 'probe_time_s', 'T_K', 'Ux_m_s', 'Uy_m_s', 'Uz_m_s', 'p_rgh_Pa', 'rho_kg_m3', 'alpha1'])
                    for t in sorted(rows['T']):
                        w.writerow([str(rows['log_time'][t][0]), str(t), *(x for field in FIELDS for x in rows[field][t])])
                rec['first_second_csv_sha256'] = sha(path)
            summary['runs'][mode] = rec
        except (OSError, ValueError, InvalidOperation, json.JSONDecodeError) as exc:
            summary['runs'][mode] = {'native_probe_receipt_ready': False, 'error_type': type(exc).__name__}
    with (out / 'receipt.json').open('x') as f:
        json.dump(summary, f, indent=2, allow_nan=False)
        f.write('\n')
    return 0 if all(r['native_probe_receipt_ready'] for r in summary['runs'].values()) else 2


if __name__ == '__main__':
    raise SystemExit(main())
