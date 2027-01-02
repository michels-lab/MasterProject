#!/usr/bin/env python3
"""Real disposable Git worktree regression, no native solver execution."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from run_d1_native import FILES, SOURCE, NAMING, IDENTITY, plan, input_hashes

class RunnerSafety(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name)
        self.repo=self.base/'repo';self.repo.mkdir()
        def git(*a):return subprocess.check_output(['git','-C',str(self.repo),*a],stderr=subprocess.PIPE).decode().strip()
        self.git=git;git('init','-q');git('config','user.email','fixture@example.invalid');git('config','user.name','fixture')
        for name in FILES:
            p=self.repo/SOURCE/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture '+name)
        (self.repo/NAMING).write_text(json.dumps({'cases':{'D':{'case_id':'D1','relative_run_root':IDENTITY}}}))
        git('add','.');git('commit','-qm','fixture');self.sha=git('rev-parse','HEAD')
        self.out=self.base/'OpenFOAM';self.out.mkdir()
    def tearDown(self):self.tmp.cleanup()
    def test_plan_no_write(self):
        before=self.git('status','--porcelain')
        a,b,c=plan(self.repo,self.sha,self.out,'test')
        self.assertEqual(set(c),set(FILES));self.assertFalse(a.exists());self.assertFalse(b.exists())
        self.assertFalse((self.out/IDENTITY).exists());self.assertEqual(self.git('status','--porcelain'),before)
    def test_historical_and_ambiguous_layout(self):
        self.git('mv','Sources/postprimeravance','postprimeravance')
        self.git('commit','-qm','historical')
        sha=self.git('rev-parse','HEAD')
        self.assertEqual(set(plan(self.repo,sha,self.out,'legacy')[2]),set(FILES))
        target=self.repo/NAMING;target.parent.mkdir(parents=True)
        target.write_text((self.repo/'postprimeravance/CASE_NAMING.json').read_text())
        self.git('add','.');self.git('commit','-qm','ambiguous')
        with self.assertRaisesRegex(ValueError,'ambiguous'):
            plan(self.repo,self.git('rev-parse','HEAD'),self.out,'duplicate')
    def test_nested_repo_cannot_hide_overlap(self):
        with self.assertRaisesRegex(ValueError,'overlaps Git worktree'):
            plan(self.repo/SOURCE,self.sha,self.repo,'test')
    def test_other_registered_worktree(self):
        linked=self.base/'linked'
        self.git('worktree','add','--detach',str(linked),self.sha)
        with self.assertRaisesRegex(ValueError,'overlaps Git worktree'):
            plan(self.repo,self.sha,linked,'test')
    def test_existing_and_redirected_destination(self):
        a,b,c=plan(self.repo,self.sha,self.out,'test')
        b.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError,'existing or redirected'):
            plan(self.repo,self.sha,self.out,'test')
        b.rmdir()
        b.symlink_to(self.base/'outside')
        with self.assertRaisesRegex(ValueError,'existing or redirected'):
            plan(self.repo,self.sha,self.out,'test')
    def test_reject_invalid_id_and_short_sha(self):
        with self.assertRaises(ValueError):plan(self.repo,self.sha,self.out,'../escape')
        with self.assertRaises(ValueError):plan(self.repo,self.sha[:7],self.out,'test')
    def test_initial_restart_snapshots_separate(self):
        case=self.base/'case';case.mkdir()
        for d in ('0','0.1','system','constant'):(case/d).mkdir()
        (case/'0/T').write_text('initial')
        (case/'0.1/T').write_text('restart')
        (case/'system/controlDict').write_text('startTime 0')
        (case/'constant/physicalProperties').write_text('fixture')
        initial=input_hashes(case,('0','system','constant'))
        (case/'system/controlDict').write_text('latestTime')
        restart=input_hashes(case,('0.1','system','constant'))
        self.assertIn('0/T',initial);self.assertIn('0.1/T',restart)
        self.assertNotEqual(initial['system/controlDict'],restart['system/controlDict'])
        (case/'0.1/link').symlink_to(case/'0/T')
        with self.assertRaisesRegex(ValueError,'redirected input'):input_hashes(case,('0.1','system','constant'))
if __name__=='__main__':unittest.main(verbosity=2)
