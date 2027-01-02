#!/usr/bin/env python3
"""Read-only Git tree conservation and Markdown link regression for layout migration.

Does not run OpenFOAM or change the checkout. Historical missing links are
reported separately, never counted as newly broken links. This is not
scientific validation or a substitute for reviewing changed blobs.
"""
import argparse
from collections import Counter
import json
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit

BASE = "99412528b67538d53815f443cc180cdbe49dfed9"
PREFIX = {
    "analysis_results": "Analysis", "analysis_tools": "Analysis",
    "backups": "Archive", "cleanproy": "Archive",
    **dict.fromkeys(("cases_3d", "cases_buoyancy", "cases_controlled_buoyancy",
                    "doctor_original", "freesurface", "postprimeravance",
                    "thermodynamics"), "Sources"),
}
PROTECTED = (
    "RUN_CASE_REGISTRY.csv",
    "analysis_results/evidence_catalog_20261127/case_evidence_catalog.csv",
    "cases_3d/C3D_01_metal_mold/constant/geometry/README.md",
    "cases_3d/C3D_01_metal_mold/constant/triSurface/README.md",
    "cases_3d/C3D_02_metal_sand_clean/constant/geometry/STL_V2_APPROVED_SOURCES.md",
)
LINK = re.compile(r"\]\(([^)\n]+)\)")
def moved(path):
    first = path.split("/", 1)[0]
    return PREFIX[first] + "/" + path if first in PREFIX else path

def tree(ref):
    result = {}
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", ref])
    for row in raw.split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, sha = meta.decode().split()
        result[path.decode("utf-8", "surrogateescape")] = (mode, kind, sha)
    return result

def with_dirs(files):
    out = set(files)
    for path in files:
        parent = posixpath.dirname(path)
        while parent and parent not in out:
            out.add(parent)
            parent = posixpath.dirname(parent)
    return out

def missing_links(path, text, entries):
    result = Counter()
    fenced = False
    for line in text.splitlines():
        if re.match(r"^\s*(?:\x60{3,}|~{3,})", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for m in LINK.finditer(line):
            raw = m.group(1).strip()
            if raw.startswith("<") and ">" in raw:
                raw = raw[1:raw.index(">")]
            else:
                raw = raw.split()[0] if raw else ""
            try:
                u = urlsplit(raw)
            except ValueError:
                continue
            if not u.path or u.scheme or u.netloc or u.path.startswith("/"):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(u.path)))
            if target not in entries:
                result[target] += 1
    return result

def normalized_protected(text):
    # Only the reviewed directory prefixes and one extra relative parent for
    # documentation links from relocated geometry folders may differ.
    text = re.sub(r"(?:Sources/|Analysis/)(?=(?:cases_3d|analysis_results|analysis_tools|cases_controlled_buoyancy|cases_buoyancy|postprimeravance|freesurface)/)", "", text)
    return text.replace("](../../../../../docs/", "](../../../../docs/")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--head", default="HEAD")
    args = parser.parse_args()
    before, after = tree(args.base), tree(args.head)
    mapped = {moved(p): p for p in before}
    if len(mapped) != len(before):
        raise SystemExit("Migration path collision")
    missing = sorted(set(mapped) - set(after))
    added = sorted(set(after) - set(mapped))
    modes = sorted(p for p in mapped.keys() & after.keys()
                   if before[mapped[p]][:2] != after[p][:2])
    modified = sorted(p for p in mapped.keys() & after.keys()
                      if before[mapped[p]][2] != after[p][2])
    old_entries, new_entries = with_dirs(before), with_dirs(after)
    regressions, historical = [], []
    proc = subprocess.Popen(["git", "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def read(sha):
        proc.stdin.write((sha + "\n").encode())
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        if len(header) != 3 or header[1] != b"blob":
            raise ValueError("Missing Git blob: " + sha)
        size = int(header[2])
        data = proc.stdout.read(size)
        if proc.stdout.read(1) != b"\n":
            raise ValueError("Git blob framing failure")
        return data.decode("utf-8", "replace")
    try:
        protected = []
        for p in PROTECTED:
            q = moved(p)
            if q not in after or normalized_protected(read(before[p][2])) != normalized_protected(read(after[q][2])):
                protected.append(q)
        for q, row in after.items():
            if not q.lower().endswith(".md") or row[1] != "blob":
                continue
            old = mapped.get(q)
            baseline = Counter()
            if old:
                for target, count in missing_links(old, read(before[old][2]), old_entries).items():
                    baseline[moved(target)] += count
            new = missing_links(q, read(row[2]), new_entries)
            for target, count in (new - baseline).items():
                regressions.append([q, target, count])
            for target, count in (new & baseline).items():
                historical.append([q, target, count])
    finally:
        proc.stdin.close()
        proc.stdout.close()
        if proc.wait():
            raise RuntimeError("git cat-file failed")
    naming_path = "Sources/postprimeravance/CASE_NAMING.json"
    naming = json.loads(subprocess.check_output(["git", "show", args.head + ":" + naming_path]))
    expected = dict(zip("ABCD", ("caso-a-blockmesh", "caso-b-gmsh", "caso-c-contraccion", "caso-d-recalentamiento")))
    branch_errors = [k for k,v in expected.items()
                     if naming["cases"][k]["branch"] != "postprimeravance/" + v]
    report = dict(original_files=len(before), candidate_files=len(after), missing=missing,
                  added=added, mode_changes=modes, modified_count=len(modified),
                  modified_paths=modified, protected_content_changes=protected,
                  link_regressions=regressions, historical_missing_links=historical,
                  branch_errors=branch_errors, scientific_validation="NOT_PERFORMED")
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return int(bool(missing or modes or protected or regressions or branch_errors))

if __name__ == "__main__":
    raise SystemExit(main())
