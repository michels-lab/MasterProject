import unittest
from thermal_probe_engine import Candidate,Study
from thermal_probe_compare import compare

def report(candidates,errors,end=2,missing=()):
    study=Study([Candidate(n,xyz) for n,xyz in candidates],{"full":[0,end]})
    for t in range(end+1):
        vals=[None if n in missing and t==1 else (1500-t-e,0 if t==end else .5)
              for (n,_),e in zip(candidates,errors)]
        study.observe(t,1500-t,0 if t==end else .5,vals)
    r=study.finish();return r

class ComparisonTests(unittest.TestCase):
    def test_independent_metrics_and_coordinate_matching(self):
        a=report([("p",(0,0,0)),("q",(1,0,0))],[1,2])
        b=report([("new",(0,0,0)),("q",(1,0,0))],[3,4])
        r=compare({"A":a,"B":b},"full","fixture")
        self.assertEqual(r["matched_count"],2)
        self.assertEqual(r["matched"][0]["per_run"]["B"]["candidate"],"new")
        self.assertEqual(r["matched"][0]["rms_range_K"],2)
        self.assertFalse(r["installed_position_selected"])
    def test_missing_ambiguous_and_incomplete_not_ranked(self):
        a=report([("p",(0,0,0)),("q",(1,0,0)),("z",(2,0,0))],[1,1,1])
        b=report([("u",(0,0,0)),("v",(0,0,0)),("q",(1,0,0))],[1,1,1],missing=("q",))
        r=compare({"A":a,"B":b},"full","fixture")
        self.assertEqual(r["matched_count"],0)
        self.assertEqual(r["excluded"],{"missing_or_ambiguous":2,"incomplete_coverage":1})
    def test_different_window_rejected(self):
        a=report([("p",(0,0,0))],[1],end=2)
        b=report([("p",(0,0,0))],[1],end=3)
        with self.assertRaisesRegex(ValueError,"different physical window"):
            compare({"A":a,"B":b},"full","fixture")
    def test_non_bijective_rejected(self):
        a=report([("a",(0,0,0)),("b",(0,0,0))],[1,1])
        b=report([("c",(0,0,0))],[1])
        r=compare({"A":a,"B":b},"full","fixture")
        self.assertEqual(r["excluded"],{"non_bijective":2})
if __name__=="__main__":unittest.main()
