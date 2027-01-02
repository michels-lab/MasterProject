#!/usr/bin/env python3
"""Run only explicitly requested D1/v1 synthetic verification in researcher WSL.
No git checkout/pull, no production CFD, no writes to the source tree.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

SOURCE='Sources/postprimeravance/caso-d'
NAMING='Sources/postprimeravance/CASE_NAMING.json'
IDENTITY='runs-postprimeravance/D/D1/v1-recalescencia-cinetica'
FILES=('kinetics.H','populationKinetics.H','fluidTransport.H','caseDRecalescence.C','caseDPopulationRecalescence.C',
       'caseDFluidRecalescence.C','Make/files','Make/options','smoke_native.py','smoke_population_native.py',
       'smoke_cht_native.py','smoke_spatial_native.py','spatial_cht_reference.py','transport_reference.py',
       'fluid_native_fixture.py','flux_evidence.py','fluid_cht_fixture.py','fluid_cht_flow_fixture.py','native_energy_audit.py','run_d1_native.py')
def sha256(data):return hashlib.sha256(data).hexdigest()
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE)
def plan(repo,sha,foam_root,run_id):
    if not re.fullmatch(r'[0-9a-f]{40}',sha):raise ValueError('require exact 40-digit commit SHA')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}',run_id) or run_id in ('.','..'):
        raise ValueError('invalid unique identifier')
    if git(repo,'rev-parse',sha+'^{commit}').decode().strip()!=sha:raise ValueError('not an exact commit')
    # Resolve source location from the exact requested commit, never from CWD.
    candidates=('Sources/postprimeravance','postprimeravance')
    available=[x for x in candidates if git(repo,'ls-tree','--full-tree','--name-only',sha,'--',x+'/CASE_NAMING.json').decode().strip()]
    if len(available)!=1:raise ValueError('missing or ambiguous source layout at exact SHA')
    prefix=available[0]
    naming=json.loads(git(repo,'show',sha+':'+prefix+'/CASE_NAMING.json'))['cases']['D']
    if naming.get('legacy_source',prefix+'/caso-d')!=prefix+'/caso-d':raise ValueError('D1 source identity mismatch')
    if naming['case_id']!='D1' or naming['relative_run_root']!=IDENTITY:raise ValueError('D1 identity changed')
    base=foam_root.resolve()/IDENTITY
    # Inspect the actual Git top-level and ALL registered worktrees, not just
    # the caller's --repo path (which could be a nested directory).
    top=Path(os.fsdecode(git(repo,'rev-parse','--show-toplevel')).rstrip('\n')).resolve()
    entries=git(repo,'worktree','list','--porcelain','-z').split(b'\0')
    worktrees={top}|{Path(os.fsdecode(x[len(b'worktree '):])).resolve() for x in entries if x.startswith(b'worktree ')}
    if base.resolve()!=base or any(w==base or w in base.parents or base in w.parents for w in worktrees):
        raise ValueError('unsafe native output root overlaps Git worktree')
    builds=base/'builds'/run_id
    runs=base/'runs'/run_id
    for path in (builds,runs):
        if path.exists() or path.is_symlink() or path.resolve()!=path:
            raise ValueError(f'existing or redirected output destination: {path}')
    contents={f:git(repo,'show',sha+':'+prefix+'/caso-d/'+f) for f in FILES}
    return builds,runs,contents

def input_hashes(case,roots):
    result={}
    for name in roots:
        p=case/name
        if p.is_symlink() or not p.is_dir():raise ValueError('invalid input directory '+name)
        for f in sorted(p.rglob('*')):
            if f.is_symlink():raise ValueError('redirected input '+str(f))
            if f.is_file():result[str(f.relative_to(case))]=sha256(f.read_bytes())
    if not result:raise ValueError('empty input snapshot')
    return result

def command(args,cwd,env,log,expect=None):
    with log.open('x') as f:
        result=subprocess.run(args,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=900)
    s=log.read_text(errors='replace')
    if expect:
        if result.returncode==0 or expect.lower() not in s.lower():
            raise RuntimeError(f'negative gate did not reject expected condition: {log}')
    elif result.returncode:
        raise RuntimeError(f'command failed ({result.returncode}): {log}')
    if not expect and args[0] in ('foamRun','foamMultiRun','blockMesh') and not re.search(r'(?m)^End\s*$',s):
        raise RuntimeError(f'no clean End marker: {log}')
    return result.returncode

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True);p.add_argument('--sha',required=True)
    p.add_argument('--openfoam-root',type=Path,required=True);p.add_argument('--id',required=True)
    p.add_argument('--mode',choices=('plan','build','fluid-smoke','fluid-cht','all-synthetic'),default='plan')
    a=p.parse_args()
    builds,runs,contents=plan(a.repo,a.sha,a.openfoam_root,a.id)
    manifest={'case':'D1','version':'v1-recalescencia-cinetica','source_sha':a.sha,'mode':a.mode,
              'source_sha256':{k:sha256(v) for k,v in contents.items()},
              'scope':'synthetic verification only; no thesis CFD','status':'plan'}
    print(json.dumps({**manifest,'builds':str(builds),'runs':str(runs)},indent=2))
    if a.mode=='plan':return
    if os.environ.get('GITHUB_ACTIONS')=='true' or os.environ.get('CI')=='true':
        raise RuntimeError('native D1 execution is restricted to researcher WSL, never CI')
    if not Path('/proc/sys/kernel/osrelease').is_file() or 'microsoft' not in Path('/proc/sys/kernel/osrelease').read_text().lower():
        raise RuntimeError('native D1 execution requires researcher WSL')
    if Path(__file__).read_bytes()!=contents['run_d1_native.py']:
        raise RuntimeError('launcher bytes differ from requested exact SHA')
    if os.environ.get('WM_PROJECT_VERSION')!='14' or not shutil.which('wmake'):
        raise RuntimeError('source actual OpenFOAM Foundation 14 before execution')
    if a.mode!='build' and (not shutil.which('foamRun') or not shutil.which('blockMesh') or not shutil.which('checkMesh')):
        raise RuntimeError('native executables missing')
    if a.mode in ('fluid-cht','all-synthetic') and not shutil.which('foamMultiRun'):
        raise RuntimeError('foamMultiRun missing')
    # Refuse to start if output storage is insufficient; synthetic fixtures only.
    parent=builds.parent
    while not parent.exists():parent=parent.parent
    if shutil.disk_usage(parent).free<512*1024*1024:
        raise RuntimeError('less than 512 MiB free for isolated synthetic evidence')
    builds.mkdir(parents=True,exist_ok=False)
    receipt=builds/'manifest.json'
    src=builds/'source';src.mkdir()
    lib=builds/'lib';lib.mkdir()
    env=dict(os.environ,FOAM_USER_LIBBIN=str(lib),LD_LIBRARY_PATH=str(lib)+':'+os.environ.get('LD_LIBRARY_PATH',''))
    manifest['status']='started';manifest['openfoam_version']='14'
    manifest['input_snapshots_sha256']={}
    manifest['started_utc']=datetime.now(timezone.utc).isoformat()
    try:
        for name,body in contents.items():
            f=src/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body)
        command(['wmake','libso',str(src)],builds,env,builds/'wmake.log')
        so=lib/'libcaseDRecalescence.so'
        if not so.is_file():raise RuntimeError('native library missing')
        manifest['library_sha256']=sha256(so.read_bytes())
        command(['ldd',str(so)],builds,env,builds/'ldd.log')
        if 'not found' in (builds/'ldd.log').read_text():raise RuntimeError('unresolved native dependency')
        manifest['status']='build_pass'
        if a.mode!='build':
            runs.mkdir(parents=True,exist_ok=False)
            sys.path.insert(0,str(src))
        if a.mode in ('fluid-smoke','all-synthetic'):
            from fluid_native_fixture import prepare,audit,control,END,DT,RHO,N
            from flux_evidence import audit as audit_flux, require_coupled
            from native_energy_audit import audit as audit_energy
            results={}
            for mode in ('mix','reaction','coupled','bad-scheme','missing-phase'):
                case=runs/mode;prepare(case,mode)
                command(['blockMesh','-case',str(case)],case,env,case/'log.blockMesh')
                command(['checkMesh','-case',str(case),'-allTopology','-allGeometry'],case,env,case/'log.checkMesh')
                if 'Mesh OK' not in (case/'log.checkMesh').read_text():raise RuntimeError('mesh gate failed')
                manifest['input_snapshots_sha256'][mode+'/initial']=input_hashes(case,('0','constant','system'))
                expect='D5 requires Euler and Gauss upwind' if mode=='bad-scheme' else 'fGamma' if mode=='missing-phase' else None
                command(['foamRun','-solver','fluid','-case',str(case)],case,env,case/'log.foamRun',expect)
                results[mode]={'expected_rejection':True} if expect else {**audit(case,mode),**audit_flux(case,DT,END,[RHO*.01**3/N]*N)}
                if not expect:results[mode]['endpoint_energy']=audit_energy(case,DT,END,[RHO*.01**3/N]*N,RHO,case/'endpoint_energy.csv')
                if mode=='coupled':require_coupled(results[mode])
            # Restart both stationary and actively advecting reaction cases.
            # Compare all ten persistent moments/fractions, not just T/f.
            from fluid_native_fixture import scalar_values,FIELDS
            import math
            for mode in ('reaction','coupled'):
                label=mode+'-restart';case=runs/label;prepare(case,mode,.1)
                command(['blockMesh','-case',str(case)],case,env,case/'log.blockMesh')
                command(['checkMesh','-case',str(case),'-allTopology','-allGeometry'],case,env,case/'log.checkMesh')
                if 'Mesh OK' not in (case/'log.checkMesh').read_text():raise RuntimeError('restart mesh gate failed')
                manifest['input_snapshots_sha256'][label+'/initial']=input_hashes(case,('0','constant','system'))
                command(['foamRun','-solver','fluid','-case',str(case)],case,env,case/'log.foamRun.first')
                (case/'system/controlDict').write_text(control(END,True))
                manifest['input_snapshots_sha256'][label+'/restart']=input_hashes(case,('0.1','constant','system'))
                command(['foamRun','-solver','fluid','-case',str(case)],case,env,case/'log.foamRun.restart')
                ref=runs/mode
                for d in case.iterdir():
                    if not d.is_dir():continue
                    try:t=float(d.name)
                    except ValueError:continue
                    for field in ('T',*('recalescence:'+f for f in FIELDS)):
                        atol=1e-7 if field=='T' else 1e-12
                        if any(not math.isclose(x,y,rel_tol=1e-9,abs_tol=atol)
                               for x,y in zip(scalar_values(d/field),scalar_values(ref/d.name/field))):
                            raise RuntimeError(f'{label} differs from uninterrupted {field} at {t}')
                results[label]={**audit(case,mode),**audit_flux(case,DT,END,[RHO*.01**3/N]*N)}
                results[label]['endpoint_energy']=audit_energy(case,DT,END,[RHO*.01**3/N]*N,RHO,case/'endpoint_energy.csv')
                if mode=='coupled':require_coupled(results[label])
            manifest['fluid_results']=results
        if a.mode in ('fluid-cht','all-synthetic'):
            from fluid_cht_fixture import prepare as prepare_cht,audit as audit_cht,restart_control
            from smoke_cht_native import END as CHT_END,check_campaign
            cht_results={};cht_rows={}
            for mode in ('kinetic','control','restart','fine'):
                case=runs/('fluid-cht-'+mode);prepare_cht(case,mode,40. if mode=='restart' else CHT_END)
                for region in ('metal','mold'):
                    command(['blockMesh','-region',region,'-case',str(case)],case,env,case/('log.blockMesh.'+region))
                    command(['checkMesh','-region',region,'-case',str(case),'-allTopology','-allGeometry'],case,env,case/('log.checkMesh.'+region))
                    if 'Mesh OK' not in (case/('log.checkMesh.'+region)).read_text():raise RuntimeError('CHT mesh gate failed')
                manifest['input_snapshots_sha256']['fluid-cht-'+mode+'/initial']=input_hashes(case,('0','constant','system'))
                command(['foamMultiRun','-case',str(case)],case,env,case/'log.foamMultiRun')
                if mode=='restart':
                    (case/'system/controlDict').write_text(restart_control(mode))
                    manifest['input_snapshots_sha256']['fluid-cht-'+mode+'/restart']=input_hashes(case,('40','constant','system'))
                    command(['foamMultiRun','-case',str(case)],case,env,case/'log.foamMultiRun.restart')
                cht_rows[mode],cht_results[mode]=audit_cht(case,mode)
            check_campaign(cht_rows)
            manifest['fluid_cht_results']=cht_results
            # Multicell CHT with initial circulating velocity and active phases.
            # Do not substitute the zero-flow benchmark for this gate.
            from fluid_cht_flow_fixture import prepare as prepare_flow_cht, audit as audit_flow_cht, compare_restart as compare_flow_restart, control as flow_cht_control
            from fluid_native_fixture import END as FLOW_END
            flow_results={}
            for mode in ('coupled','coupled-restart'):
                label='fluid-cht-flow-'+mode;case=runs/label
                prepare_flow_cht(case,.1 if mode.endswith('restart') else FLOW_END)
                for region in ('metal','mold'):
                    command(['blockMesh','-region',region,'-case',str(case)],case,env,case/('log.blockMesh.'+region))
                    command(['checkMesh','-region',region,'-case',str(case),'-allTopology','-allGeometry'],case,env,case/('log.checkMesh.'+region))
                    if 'Mesh OK' not in (case/('log.checkMesh.'+region)).read_text():raise RuntimeError('flow CHT mesh gate failed')
                manifest['input_snapshots_sha256'][label+'/initial']=input_hashes(case,('0','constant','system'))
                command(['foamMultiRun','-case',str(case)],case,env,case/'log.foamMultiRun')
                if mode.endswith('restart'):
                    (case/'system/controlDict').write_text(flow_cht_control(FLOW_END,True))
                    manifest['input_snapshots_sha256'][label+'/restart']=input_hashes(case,('0.1','constant','system'))
                    command(['foamMultiRun','-case',str(case)],case,env,case/'log.foamMultiRun.restart')
                    compare_flow_restart(case,runs/'fluid-cht-flow-coupled')
                flow_results[mode]=audit_flow_cht(case)
            manifest['fluid_cht_flow_results']=flow_results
        if a.mode!='build':
            if a.mode=='all-synthetic':
                # Historical synthetic controls preserved; outputs in independent
                # temporary folders inside the official run root.
                env['TMPDIR']=str(runs)
                for f in ('smoke_native.py','smoke_population_native.py','smoke_cht_native.py','smoke_spatial_native.py'):
                    args=[sys.executable,str(src/f)]
                    if f=='smoke_cht_native.py':args+=['--evidence',str(runs/'cht-series')]
                    command(args,runs,env,runs/('log.'+f))
            manifest['status']='synthetic_native_pass'
    except BaseException as e:
        manifest['status']='failed';manifest['failure']=str(e)
        raise
    finally:
        manifest['finished_utc']=datetime.now(timezone.utc).isoformat()
        # Preserve compact provenance for every input and solver log without copying raw results.
        manifest['build_logs_sha256']={p.name:sha256(p.read_bytes()) for p in builds.glob('*.log') if p.is_file()}
        if runs.is_dir():
            manifest['run_logs_sha256']={str(p.relative_to(runs)):sha256(p.read_bytes()) for p in runs.rglob('log.*') if p.is_file()}
            manifest['run_dictionary_sha256']={str(p.relative_to(runs)):sha256(p.read_bytes()) for p in runs.rglob('*') if p.is_file() and ('system' in p.relative_to(runs).parts or 'constant' in p.relative_to(runs).parts)}
        receipt.write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
