#!/usr/bin/env python3
"""Pinned historical B1 line histories, 101 saved times, no CFD or interpolation."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile
import unittest

REV = "8f8135876275434363f8cd37a32f73190417f578"
PREFIX = "analysis_results/C3D05_B_C14/corrected-20261124-162048"
REPORT = "C3D05_B_C14_CORRECTED_SAMPLING_REPORT.json"
REPORT_BLOB = "483ffaa77a24e3fbbda6f6e3b28d564dfed08e0b"
LINES = [
    ("vertical_center", "verticalProfilesB3D", "line_x20mm", "y", 80, -.03975, .0259),
    ("horizontal_10", "horizontalProfilesB3D", "line_y10mm", "x", 68, .00915, -.03),
    ("horizontal_20", "horizontalProfilesB3D", "line_y20mm", "x", 70, .00865, -.02),
    ("horizontal_30", "horizontalProfilesB3D", "line_y30mm", "x", 72, .00815, -.01),
]
THRESHOLDS = (.99, .9, .8, .5)
DT = .1

def need(ok, why):
    if not ok:
        raise ValueError(why)

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()

def inventory(root):
    need(git(root, "rev-parse", "HEAD").decode().strip() == REV, "wrong historical commit")
    need(Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve() == root, "not checkout root")
    out = {}
    for entry in git(root, "ls-tree", "-rz", REV, "--", PREFIX).split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, sha = meta.decode().split()
        if kind == "blob" and mode == "100644":
            out[path.decode()] = sha
    need(out.get(PREFIX + "/" + REPORT) == REPORT_BLOB, "report inventory mismatch")
    return out

def checked(root, rel, pins):
    path = root
    for part in Path(rel).parts:
        path = path / part
        need(not path.is_symlink(), "linked input refused")
    need(path.resolve().is_relative_to(root), "path escapes checkout")
    raw = path.read_bytes()
    need(blob(raw) == pins.get(rel), "Git blob mismatch: " + rel)
    return raw

def profile(raw, axis, n, start):
    lines = raw.decode().splitlines()
    need(lines and lines[0].startswith("#"), "missing header")
    h = lines[0][1:].split()
    need(h[0] == axis and len(h) == len(set(h)), "axis or duplicate header")
    keys = ("T", "phaseChangeSource:alpha1", "U_x", "U_y", "U_z", "magGradT")
    need(all(k in h for k in keys), "missing fields")
    idx = [h.index(k) for k in keys]
    result = []
    for line in lines[1:]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        v = [float(x) for x in line.split()]
        need(len(v) == len(h) and all(math.isfinite(x) for x in v), "row grammar")
        T, alpha, ux, uy, uz, grad = (v[i] for i in idx)
        need(T > 0 and 0 <= alpha <= 1 and grad >= 0, "physical range")
        need(abs(v[0] - (start + len(result) * .0005)) <= 1e-7, "grid drift")
        result.append((v[0], T, alpha, ux, uy, uz, grad))
    need(len(result) == n, "point coverage")
    return result

def derivative(values, i, half, dt=DT):
    if i < half or i+half >= len(values):
        return None, None
    step = half*dt
    return ((values[i+half]-values[i-half])/(2*step),
            ((values[i+half]-values[i])+(values[i-half]-values[i]))/(step*step))

def first_sustained(mask):
    first = next((i for i, x in enumerate(mask) if x), None)
    last_false = max((i for i, x in enumerate(mask) if not x), default=-1)
    return first, (last_false+1 if last_false < len(mask)-1 else None)

def xyz(axis, coordinate, fixed):
    return (.0259, coordinate, .0259) if axis == "y" else (coordinate, fixed, .0259)

def summarize_line(name, axis, fixed, times, series):
    n = len(series[0])
    histories, events, metrics, brackets = [], [], [], []
    for j in range(n):
        x,y,z = xyz(axis,series[0][j][0],fixed)
        T = [a[j][1] for a in series]
        alpha = [a[j][2] for a in series]
        for i,t in enumerate(times):
            u,v,w,g = series[i][j][3:]
            d1,d2 = derivative(T,i,1)
            d15,d25 = derivative(T,i,5)
            histories.append((name,j,x,y,z,t,T[i],alpha[i],u,v,w,g,d1,d2,d15,d25))
        for threshold in THRESHOLDS:
            a,b = first_sustained([v <= threshold for v in alpha])
            events.append((name,j,x,y,z,threshold,None if a is None else times[a],
                           None if b is None else times[b],None if a is None else T[a]))
    for i,t in enumerate(times):
        rows=series[i]
        for threshold in THRESHOLDS:
            mask=[v[2] <= threshold for v in rows]
            b=[(rows[j-1][0],rows[j][0],rows[j-1][2],rows[j][2])
               for j in range(1,n) if mask[j]!=mask[j-1]]
            brackets.extend((name,t,threshold,*v) for v in b)
            metrics.append((name,t,threshold,n,sum(mask),min(v[1] for v in rows),
                            max(v[1] for v in rows),sum(v[2] for v in rows)/n,len(b)))
    return histories, events, metrics, brackets

def write_csv(path, header, rows):
    with path.open("x", newline="") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def run(root,out):
    root=root.resolve(strict=True)
    out=out.absolute()
    need(not out.exists() and not out.resolve().is_relative_to(root), "output must be new outside checkout")
    pins=inventory(root)
    report=json.loads(checked(root,PREFIX+"/"+REPORT,pins))
    need(report["status"]=="CORRECTED_SAVED_TIME_SAMPLING_VALID" and report["checked_original_evidence_unchanged"]
         and report["archived_dt_s"]==DT and report["native_source_fields_only"],"report gate")
    times=[i/10 for i in range(101)]
    groups=[[],[],[],[]]
    sources={}
    for name,family,line,axis,n,start,fixed in LINES:
        spec=report["profiles"][family][line]
        cov=report["coverage"]["basic"]["profiles"][family+"/"+line]
        need(spec["axis"]==axis and cov["time_files"]==101 and cov["min_points"]==cov["max_points"]==n,"coverage report")
        series=[]
        for t in times:
            rel=f"{PREFIX}/postProcessing/metal/C14Canonical{family}/{t:g}/{line}.xy"
            rows=profile(checked(root,rel,pins),axis,n,start)
            series.append(rows)
            sources[rel]=pins[rel]
        for dst,src in zip(groups,summarize_line(name,axis,fixed,times,series)):
            dst.extend(src)
    hist,events,metrics,brackets=groups
    need(len(hist)==29290 and len(sources)==404,"unexpected total coverage")
    # Publish to a fresh sibling directory; source checkout remains read-only.
    out.mkdir()
    write_csv(out/"station_histories.csv",("line","station_index","x_m","y_m","z_m","time_s","T_K","alpha_liquid","Ux_m_s","Uy_m_s","Uz_m_s","magGradT_K_m","dTdt_0p2s_K_s","d2Tdt2_0p2s_K_s2","dTdt_1s_K_s","d2Tdt2_1s_K_s2"),hist)
    write_csv(out/"threshold_events.csv",("line","station_index","x_m","y_m","z_m","alpha_threshold","first_observed_s","first_sustained_to_10s_s","T_at_first_K"),events)
    write_csv(out/"line_metrics.csv",("line","time_s","alpha_threshold","n_samples","n_at_or_below","T_min_K","T_max_K","mean_line_alpha","transition_count"),metrics)
    write_csv(out/"phase_brackets.csv",("line","time_s","alpha_threshold","axis_from_m","axis_to_m","alpha_from","alpha_to"),brackets)
    summary={"scope":"historical corrected 10 s saved states, not 200 s, no extrapolation, no CFD, no physical acceptance",
             "source_commit":REV,"report_blob":REPORT_BLOB,"files":len(sources),"sample_rows":len(hist),"stations":sum(x[4] for x in LINES),"threshold_events":len(events),"line_metrics":len(metrics),"brackets":len(brackets),"source_blobs":sources,
             "threshold_0p9":[{"line":name,"first_observed_s":min((v[6] for v in events if v[0]==name and v[5]==.9 and v[6] is not None),default=None),"stations_reached":sum(v[0]==name and v[5]==.9 and v[6] is not None for v in events)} for name,*_ in LINES],
             "sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.csv"))}}
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k!="source_blobs"},allow_nan=False))

class Tests(unittest.TestCase):
    def test_quadratic(self):
        v=[1500-2*i*DT+.01*(i*DT)**2 for i in range(101)]
        for h in (1,5):
            self.assertEqual(derivative(v,0,h),(None,None))
            a,b=derivative(v,10,h)
            self.assertAlmostEqual(a,-1.98,places=8)
            self.assertAlmostEqual(b,.02,places=8)
    def test_crossings(self):
        self.assertEqual(first_sustained([False,True,False,True,True]),(1,3))
        self.assertEqual(first_sustained([False,False]),(None,None))
        self.assertEqual(first_sustained([True,False]),(0,None))
    def test_grid(self):
        raw=b"# y T phaseChangeSource:alpha1 U_x U_y U_z magGradT\n-.03975 1500 1 0 0 0 0\n-.03925 1490 .9 0 0 0 1\n"
        self.assertEqual(len(profile(raw,"y",2,-.03975)),2)
        for bad in (raw.replace(b"-.03925",b"-.03975"),raw.replace(b"1490 .9",b"1490 1.1"),raw.replace(b"1490",b"nan"),raw.replace(b"# y",b"# x")):
            with self.assertRaises(ValueError):
                profile(bad,"y",2,-.03975)
    def test_blob_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"a"; p.write_bytes(b"x")
            self.assertEqual(checked(root,"a",{"a":blob(b"x")}),b"x")
            with self.assertRaises(ValueError):
                checked(root,"a",{"a":blob(b"y")})
            (root/"b").symlink_to(p)
            with self.assertRaises(ValueError):
                checked(root,"b",{"b":blob(b"x")})

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--self-test"]:
        unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument("historical_checkout",type=Path)
        p.add_argument("new_output",type=Path)
        a=p.parse_args()
        run(a.historical_checkout,a.new_output)
