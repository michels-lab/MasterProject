#!/usr/bin/env python3
"""Inventario no destructivo de las carpetas inmediatas de OpenFOAM."""
import argparse
import json
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', default='.')
    p.add_argument('--root', action='append', default=[], help='Raíz adicional de simulaciones; repetible')
    a = p.parse_args()
    repo = Path(git(a.repo, 'rev-parse', '--show-toplevel').strip())
    registered = {}
    for block in git(repo, 'worktree', 'list', '--porcelain').strip().split('\n\n'):
        fields = dict(line.split(' ', 1) if ' ' in line else (line, True) for line in block.splitlines())
        registered[fields['worktree']] = fields
    primary = Path(next(iter(registered)))
    roots = [primary.parent, *(Path(x).expanduser().absolute() for x in a.root)]
    entries, errors = [], []
    for root in dict.fromkeys(roots):
        try:
            children = sorted(root.iterdir())
        except OSError as e:
            errors.append({'root': str(root), 'error': str(e)})
            continue
        for child in children:
            if child.is_symlink():
                entries.append({'path': str(child), 'kind': 'symlink', 'action': 'preserve'})
                continue
            if not child.is_dir():
                continue
            try:
                names = {x.name for x in child.iterdir()}
            except OSError as e:
                errors.append({'path': str(child), 'error': str(e)})
                continue
            info = registered.get(str(child))
            indicators = sorted(n for n in names if n in {'0', 'constant', 'system', 'postProcessing', '.git'} or n.startswith(('processor', 'log.')))
            entries.append({'path': str(child), 'kind': 'registered_worktree' if info else 'directory', 'branch': info.get('branch') if info else None, 'indicators': indicators, 'action': 'preserve_pending_review'})
    print(json.dumps({'host': socket.gethostname(), 'utc': datetime.now(timezone.utc).isoformat(), 'roots': [str(x) for x in roots], 'worktrees': list(registered.values()), 'entries': entries, 'errors': errors, 'limitations': 'Immediate folders only; no size, hashes, process checks or dependency verification. Never authorizes moves.'}, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
