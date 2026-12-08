#!/usr/bin/env python3
"""Read-only audit of links in the eight protected lab folders."""
import collections
import datetime
import json
import os
from pathlib import Path
import socket

FOLDERS = (
    "PRIMER_AVANCE_TESIS",
    "CAMPAIGN_200S_COMPACT_01",
    "CAMPAIGN_200S_FIXED_MPI8_FRESH",
    "CAMPAIGN_200S_FIXED_MPI_08",
    "CAMPAIGN_EXTENSION_300S_20261127_195400",
    "CAMPAIGN_200S_FIXED_MPI_08_STARTUP_FAILURE_avqx6sku",
    "BACKUP_CAMPAIGN_20261124_202411",
    "LAB_FIXED_RECOVERY_mxxgn4nb",
)

def inside(path, root):
    return path == root or root in path.parents

def classify(link, root):
    raw = os.readlink(link)
    target = Path(raw)
    absolute = target.is_absolute()
    lexical = Path(os.path.normpath(str(target if absolute else link.parent / target)))
    try:
        resolved = link.resolve(strict=True)
        st = resolved.stat()
        kind = ("absolute" if absolute else "relative") + ("_internal" if inside(resolved, root) and inside(lexical, root) else "_external")
        return dict(path=str(link.relative_to(root)), target=raw, resolved=str(resolved), kind=kind, device=st.st_dev, inode=st.st_ino)
    except (OSError, RuntimeError) as exc:
        return dict(path=str(link.relative_to(root)), target=raw, kind="unresolved", error=str(exc))

def audit(root, emit):
    counts = collections.Counter()
    errors = []
    def onerror(exc):
        errors.append(str(exc))
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=onerror):
        for name in dirs + files:
            p = Path(directory) / name
            try:
                if p.is_symlink():
                    row = classify(p, root)
                    counts[row["kind"]] += 1
                    emit(dict(folder=root.name, **row))
            except (OSError, RuntimeError) as exc:
                errors.append(str(exc))
        dirs[:] = [name for name in dirs if not (Path(directory)/name).is_symlink()]
    for error in errors:
        emit(dict(folder=root.name, kind="scan_error", error=error))
    return dict(folder=root.name, counts=dict(counts), errors=len(errors))

def main():
    if socket.gethostname() != "DESKTOP-I00527M" or Path.home().name != "michel_duarte":
        raise SystemExit("Wrong lab host/user")
    base = Path.home() / "OpenFOAM"
    hist = base / "organizacion-historica"
    if base.is_symlink() or hist.is_symlink() or not hist.is_dir():
        raise SystemExit("Unexpected archive root")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    report = hist / ("auditoria-enlaces-"+stamp+".jsonl")
    with report.open("x", encoding="utf-8") as out:
        def emit(row):
            out.write(json.dumps(row, ensure_ascii=False)+"\n")
        for name in FOLDERS:
            root = base / name
            if root.is_symlink() or not root.is_dir():
                summary = dict(folder=name, status="protected_missing_or_link")
            else:
                summary = audit(root, emit)
            emit(dict(type="summary", **summary))
            print(json.dumps(summary, ensure_ascii=False))
    print("REPORT:", report)
    print("FINALIZADO: only link metadata read; no campaign moved or deleted.")

if __name__ == "__main__":
    main()
