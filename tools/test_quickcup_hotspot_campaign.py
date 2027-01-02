import unittest
from quickcup_hotspot_campaign import xy, diff, slope_window, clock, read_series, checked_alpha, roundoff_stats, sampled_probe_study, derived_candidate_rows

class CampaignTests(unittest.TestCase):
    def test_diagonal_mapping_and_phase(self):
        d=dict(axis="x",start=[0,2,3],end=[1,2,2],points=3)
        raw="# x U_x U_y U_z T phaseChang...\n0 0 0 0 10 1\n.5 0 0 0 20 .5\n1 0 0 0 30 0\n"
        self.assertEqual(xy(raw,d)[1],((.5,2,2.5),20,.5))
        with self.assertRaises(ValueError):xy(raw.replace(".5 0 0 0 20",".4 0 0 0 20"),d)
    def test_clipped_horizontal_support_not_fabricated(self):
        d=dict(axis="x",start=[0,2,3],end=[1,2,3],points=5)
        raw="# x T phaseChang...\n.25 10 1\n.5 20 .5\n.75 30 0\n"
        self.assertEqual(len(xy(raw,d)),3)
        with self.assertRaises(ValueError):xy(raw.replace(".5 20 .5\n",""),d)
    def test_unused_columns_not_required_but_phase_and_temperature_strict(self):
        d=dict(axis="x",start=[0,0,0],end=[1,0,0],points=2)
        raw="# x T phaseChang... diagnostic\n0 1000 1 nan\n1 900 .5 inf\n"
        self.assertEqual(xy(raw,d)[1],((1,0,0),900,.5))
        with self.assertRaisesRegex(ValueError,"invalid phase"):xy(raw.replace("900 .5","900 1.1"),d)
        with self.assertRaisesRegex(ValueError,"invalid temperature"):xy(raw.replace("900 .5","nan .5"),d)
    def test_roundoff_is_bounded_and_counted(self):
        stats=roundoff_stats()
        self.assertEqual(checked_alpha(-3.36049e-16,stats),0)
        self.assertEqual(checked_alpha(1+2e-13,stats),1)
        self.assertEqual(stats["count"],2)
        self.assertGreater(stats["max_abs_correction"],0)
        with self.assertRaises(ValueError):checked_alpha(-1e-8,stats)
        with self.assertRaises(ValueError):checked_alpha(float("nan"),stats)
    def test_sampled_3d_support_and_missing_candidate(self):
        from decimal import Decimal
        times=[Decimal(0),Decimal(1),Decimal(2)]
        lines={("g","a"):{}}
        results={(times[0],"g","a"):[((0,0,0),100,1),((1,0,0),98,1)],
                 (times[1],"g","a"):[((1,0,0),99,.5)],
                 (times[2],"g","a"):[((1,0,0),95,0)]}
        curves=[dict(Tmax_sampled_K=T,alphaL_sampled_max=a) for T,a in [(100,1),(99,.5),(95,0)]]
        r=sampled_probe_study(results,lines,times,curves,{"first_saved_zero_after_last_positive_s":2})
        w=r["windows"]["full"]
        self.assertEqual(w["eligible_count"],1)
        self.assertEqual(w["rank_last_liquid"],["g/a/1"])
        self.assertFalse(w["candidates"][0]["eligible"])
    def test_derivatives_do_not_bridge_missing_probe(self):
        rows=derived_candidate_rows([0.,1.,2.,3.,4.,5.,6.],"p",[(10,1),(11,.9),(12,.8),None,(20,.5),(21,.4),(22,.3)])
        self.assertEqual(rows[1]["dTdt_K_s"],1)
        self.assertIsNone(rows[2]["dTdt_K_s"])
        self.assertIsNone(rows[3]["T_K"])
        self.assertIsNone(rows[4]["dTdt_K_s"])
        self.assertEqual(rows[5]["dTdt_K_s"],1)
    def test_physical_clock_quadratic(self):
        t=[0,.1,.4,.7,1.2];v=[x*x+2*x+3 for x in t]
        a,b=diff(t,v)
        for i in range(1,4):
            self.assertAlmostEqual(a[i],2*t[i]+2)
            self.assertAlmostEqual(b[i],2)
        self.assertIsNone(a[0])
        w=slope_window(t,[3*x+7 for x in t],.4)
        self.assertAlmostEqual(w[2],3)
    def test_clock_and_series_fail_closed(self):
        self.assertEqual(len(clock("0","200",".1")),2001)
        with self.assertRaises(ValueError):read_series("0 1\n0 2")
        with self.assertRaises(ValueError):read_series("0 1\n1 nan")
if __name__=="__main__": unittest.main()
