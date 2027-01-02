import tempfile
import unittest
from pathlib import Path
from quickcup_hotspot import profile, interp, ranking, native_field, volume, schedule

def field(path,kind,dim,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("FoamFile { format ascii; class vol"+kind.title()+"Field; }\ndimensions ["+dim+"];\ninternalField "+body+";\nboundaryField {}\n")

class HotspotTests(unittest.TestCase):
    def test_interpolation_and_no_extrapolation(self):
        self.assertEqual(interp([(0,10),(1,20)],.25),12.5)
        with self.assertRaises(ValueError): interp([(0,10),(1,20)],2)
    def test_time_weighted_ranking(self):
        a=ranking([0,1,3],{"a":[0,0,3],"b":[1,1,1]})
        self.assertEqual(a[0]["candidate"],"b")
        self.assertAlmostEqual(a[1]["rms_K"],3**.5)
    def test_native_uniform_and_wrong_count(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"T"
            field(p,"scalar","0 0 0 1 0 0 0","uniform 1500")
            self.assertEqual(native_field(p,"scalar",3,(0,0,0,1,0,0,0)),[1500]*3)
            field(p,"scalar","0 0 0 1 0 0 0","nonuniform List<scalar> 2 (1 2)")
            with self.assertRaises(ValueError): native_field(p,"scalar",3,(0,0,0,1,0,0,0))
    def test_volume_migration_and_censoring(self):
        with tempfile.TemporaryDirectory() as d:
            case=Path(d);mesh=case/"constant/metal/polyMesh";mesh.mkdir(parents=True)
            for name in ("points","faces","owner","neighbour","boundary"): (mesh/name).write_text("fixture")
            field(case/"0/metal/C","vector","0 1 0 0 0 0 0","nonuniform List<vector> 2 ((0 0 0) (0 .01 0))")
            field(case/"0/metal/V","scalar","0 3 0 0 0 0 0","nonuniform List<scalar> 2 (1 2)")
            for t,T,A in [(0,"1500 1500","1 1"),(1,"1400 1480","0 .4"),(2,"1390 1420","0 0")]:
                field(case/f"{t}/metal/T","scalar","0 0 0 1 0 0 0","nonuniform List<scalar> 2 ("+T+")")
                field(case/f"{t}/metal/phaseChangeSource:alpha1","scalar","0 0 0 0 0 0 0","nonuniform List<scalar> 2 ("+A+")")
            rows,r=volume(case,schedule(case,"0","2","1"),[0,10],0,.5,2,"0",.01,0,0)
            self.assertEqual(rows[0]["max_cell_count"],2)
            self.assertAlmostEqual(rows[0]["hot_band_centroid_y_m"],.02/3)
            self.assertEqual(rows[1]["max_y_m"],.01)
            self.assertEqual(r["final_liquid_region"]["cell_ids"],[1])
            self.assertEqual(r["final_liquid_region"]["first_saved_time_after_last_above_s"],2)
            _,r=volume(case,schedule(case,"0","1","1"),[0,10],0,.5,2,"0",.01,0,0)
            self.assertEqual(r["final_liquid_region"]["status"],"RIGHT_CENSORED_LIQUID_REMAINS")
    def test_bad_profile_header_and_grid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"profile";p.write_text("# x T\n0 1\n1 2\n")
            with self.assertRaises(ValueError): profile(p)
            with self.assertRaises(ValueError): schedule(Path(d),"0","1",".3")

if __name__=="__main__": unittest.main()
