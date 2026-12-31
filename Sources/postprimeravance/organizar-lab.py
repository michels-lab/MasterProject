#!/usr/bin/env python3
"""Archive explicitly inventoried lab folders; never delete data."""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import socket
import subprocess

GROUPS = {
    '01-primer-avance': ['PRIMER_AVANCE_TESIS'],
    '02-campanas-200s': ['CAMPAIGN_200S_01', 'CAMPAIGN_200S_COMPACT_01', 'CAMPAIGN_200S_FIXED_MPI8_FRESH', 'CAMPAIGN_200S_FIXED_MPI_08'],
    '03-campanas-300s': ['CAMPAIGN_EXTENSION_300S_20261127_194900', 'CAMPAIGN_EXTENSION_300S_20261127_195400', 'CAMPAIGN_ADAPTIVE_EXTENSION_300S_20261127_200951', 'CAMPAIGN_ADAPTIVE_EXTENSION_300S_20261127_200957'],
    '04-pruebas-rendimiento': ['MPI_3DB_15S_LAB_m0rv1cq7', 'MPI_3DB_15S_LAB_u34_2pr7', 'MPI_SCALING_15S_LAB_7kqku51y'],
    '05-exportaciones-y-analisis': ['COMPARACION_SONDAS_X_200S_eo23n8nh', 'EXPORT_2D_300S_c7btgnih', 'PERFILES_ESPACIALES_2D_3DB_ypear4ui'],
    '06-auditorias-y-fallos': ['CAMPAIGN_200S_FIXED_MPI_08_STARTUP_FAILURE_avqx6sku'],
    '07-respaldos-y-recuperacion': ['BACKUP_CAMPAIGN_20261124_202411', 'LAB_FIXED_RECOVERY_mxxgn4nb', 'LAB_FIXED_PUBLICATION_V2'],
}
PROTECTED = ['CAMPAIGN_200S_FIXED_MPI_08_AUDIT', 'GIT_EXPORT_300S_m1BWS0', 'campaign-result-3rj2hq8k', 'GIT_PUBLISH_2D_ky5dam3_', 'MasterProject', 'postprimeravance', 'runs-postprimeravance']

def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()

def inside(p, root):
    return p == root or root in p.parents

def check_tree(src, registered, links=None):
    # links=None preserves the original no-symlink policy.
    # Otherwise record the original text and identity of each allowed target.
    if any(inside(p, src) for p in registered):
        return 'registered worktree'
    if os.path.ismount(src):
        return 'source is a mount point'
    dev = src.stat().st_dev
    def error(exc):
        raise exc
    for root, dirs, files in os.walk(src, followlinks=False, onerror=error):
        for name in dirs + files:
            p = Path(root) / name
            if name == '.git':
                return 'nested Git metadata'
            if p.is_symlink():
                rel = p.relative_to(src)
                if links is None:
                    return 'contains symbolic link: ' + str(rel)
                raw = os.readlink(p)
                target = Path(raw)
                lexical = Path(os.path.normpath(str(target if target.is_absolute() else p.parent / target)))
                resolved = p.resolve(strict=True)
                # Only the two audited classes; do not rewrite any link.
                if target.is_absolute():
                    if inside(lexical, src) or inside(resolved, src):
                        return 'absolute internal link: ' + str(rel)
                elif not (inside(lexical, src) and inside(resolved, src)):
                    return 'relative external link: ' + str(rel)
                st = p.stat()
                links[rel] = (raw, st.st_dev, st.st_ino)
                continue
            if p.stat().st_dev != dev or (p.is_dir() and os.path.ismount(p)):
                return 'nested mount/device'
    return None

def process_paths(src):
    # Other users and Windows handles are not fully observable.
    for proc in Path('/proc').iterdir():
        if not proc.name.isdigit() or int(proc.name) == os.getpid():
            continue
        try:
            paths = [proc/'cwd', proc/'root'] + list((proc/'fd').iterdir())
        except OSError:
            continue
        for p in paths:
            try:
                target = Path(os.readlink(p))
                if target.is_absolute() and inside(target, src):
                    return proc.name
            except OSError:
                continue
    return None

def verify_links(root, links):
    for rel, expected in links.items():
        p = root / rel
        if not p.is_symlink():
            raise RuntimeError('link missing after relocation: ' + str(p))
        st = p.stat()
        if (os.readlink(p), st.st_dev, st.st_ino) != expected:
            raise RuntimeError('link identity changed: ' + str(p))

def relocate(src, dest, links=None):
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    if src.stat().st_dev != dest.parent.stat().st_dev:
        raise RuntimeError('cross-device relocation refused')
    src.rename(dest)
    alias_created = False
    try:
        src.symlink_to(dest, target_is_directory=True)
        alias_created = True
        if links is not None:
            after = {}
            reason = check_tree(dest, [], after)
            if reason or after != links:
                raise RuntimeError('post-move link manifest mismatch: ' + str(reason))
            verify_links(src, links)
    except BaseException:
        try:
            if alias_created:
                if not src.is_symlink() or os.readlink(src) != str(dest):
                    raise RuntimeError('unexpected change to compatibility link')
                src.unlink()
            if src.exists() or src.is_symlink():
                raise RuntimeError('original path occupied during rollback')
            dest.rename(src)
        except BaseException as rollback_error:
            raise SystemExit('STOP: rollback failed; preserve both paths: ' + str(rollback_error)) from rollback_error
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='perform moves; default is plan')
    parser.add_argument('--verified-links', action='store_true', help='allow audited relative-internal and absolute-external links with post-move identity verification and rollback')
    args = parser.parse_args()
    if socket.gethostname() != 'DESKTOP-I00527M' or Path.home().name != 'michel_duarte':
        raise SystemExit('Wrong lab host/user')
    base = Path.home() / 'OpenFOAM'
    repo = base / 'MasterProject'
    hist = base / 'organizacion-historica'
    if any(p.is_symlink() for p in (base, repo, hist)) or not (repo/'.git').is_dir():
        raise SystemExit('Unexpected canonical paths')
    if git(repo, 'rev-parse', '--show-toplevel') != str(repo):
        raise SystemExit('Wrong repository')
    if git(repo, 'remote', 'get-url', 'origin').lower().rstrip('/') not in ('https://github.com/michels-lab/masterproject.git', 'https://github.com/michels-lab/masterproject', 'git@github.com:michels-lab/masterproject.git'):
        raise SystemExit('Wrong origin')
    registered = [Path(line[9:]).resolve() for line in git(repo, 'worktree', 'list', '--porcelain').splitlines() if line.startswith('worktree ')]
    for name in ('caso-a-blockmesh','caso-b-gmsh','caso-c-contraccion','caso-d-recalentamiento'):
        p = base/'Sources/postprimeravance'/name
        if p not in registered or git(p, 'branch', '--show-current') != 'Sources/postprimeravance/'+name:
            raise SystemExit('Missing official worktree: '+name)
    if args.apply:
        procs = subprocess.check_output(['ps','-eo','comm='], text=True)
        if re.search(r'^(foam\w*|mpirun|mpiexec|reconstructPar|decomposePar|paraview|pvserver|gmsh)$', procs, re.M | re.I):
            raise SystemExit('CFD/visualization process detected; close it first')
        hist.mkdir(exist_ok=True)
        report = hist / ('archivo-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.jsonl')
        out = report.open('x', encoding='utf-8')
    else:
        out = None
    def emit(src, dest, action, reason=''):
        row = dict(source=str(src), destination=str(dest), action=action, reason=reason)
        line = json.dumps(row, ensure_ascii=False)
        print(line, flush=True)
        if out:
            out.write(line+'\n'); out.flush(); os.fsync(out.fileno())
    try:
        for group, names in GROUPS.items():
            parent = hist/group
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise SystemExit('Unsafe archive category: '+str(parent))
            for name in names:
                src, dest = base/name, parent/name
                if src.is_symlink():
                    emit(src,dest,'already_archived' if src.resolve()==dest and dest.is_dir() else 'protected','existing link'); continue
                if not src.is_dir():
                    emit(src,dest,'skipped','missing or not a directory'); continue
                if dest.exists() or dest.is_symlink():
                    emit(src,dest,'protected','destination occupied'); continue
                try:
                    links = {} if args.verified_links else None
                    reason = check_tree(src, registered, links)
                    if reason:
                        emit(src,dest,'protected',reason); continue
                    pid = process_paths(src)
                    if pid:
                        emit(src,dest,'protected','accessible process PID '+pid); continue
                    if not args.apply:
                        emit(src,dest,'planned', 'links='+str(len(links)) if links is not None else ''); continue
                    parent.mkdir(exist_ok=True)
                    emit(src,dest,'moving')
                    relocate(src,dest,links)
                    emit(src,dest,'archived','old path preserved as symlink' + ('; verified links='+str(len(links)) if links is not None else ''))
                except (OSError, RuntimeError) as exc:
                    emit(src,dest,'protected',str(exc))
        for name in PROTECTED:
            emit(base/name,'','protected','explicit exclusion; manual review')
    finally:
        if out:
            out.close()
            print('REPORT:',report)
    print('FINALIZADO: no data deletion; inspect protected entries.')

if __name__ == '__main__':
    main()
