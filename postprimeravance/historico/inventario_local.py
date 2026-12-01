#!/usr/bin/env python3
"""Inventory local OpenFOAM folders without moving or modifying them."""
import datetime
import json
import pathlib
import subprocess
import socket

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def main():
    repo = pathlib.Path(git("rev-parse", "--show-toplevel")).resolve()
    root = repo.parent
    raw = git("-C", str(repo), "worktree", "list", "--porcelain")
    worktrees = {pathlib.Path(line[9:]).resolve()
                 for line in raw.splitlines() if line.startswith("worktree ")}
    records = []
    for path in sorted(root.iterdir()):
        if path.is_symlink():
            kind = "symlink_preserve"
        elif path.resolve() in worktrees:
            kind = "registered_worktree_preserve"
        elif path.name in {"postprimeravance", "runs-postprimeravance", "organizacion-historica"}:
            kind = "official_layout"
        elif path.is_dir():
            kind = "directory_pending_review"
        else:
            kind = "file_pending_review"
        records.append({"path": str(path), "classification": kind,
                        "mtime_utc": datetime.datetime.fromtimestamp(
                            path.lstat().st_mtime, datetime.timezone.utc).isoformat()})
    payload = {"host": socket.gethostname(), "repo": str(repo),
               "head": git("-C", str(repo), "rev-parse", "HEAD"),
               "worktrees": sorted(map(str, worktrees)),
               "entries": records, "moves_performed": 0}
    print(json.dumps(payload, indent=2, ensure_ascii=False))
if __name__ == "__main__":
    main()
