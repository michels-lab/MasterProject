import math,unittest,tempfile
from pathlib import Path
from thermal_curve_sensor import sensor,compare,match,read,deriv,export
def curve(t,T,x=(0.,0.,0.)):return dict(t=t,T=T,xyz=x)
class Curves(unittest.TestCase):
    def test_ramp_exact_irregular_clock(self):
        t=[0,.1,.7,2.,3.];T=[1000+2*x for x in t];tau=.5
        s=sensor(t,T,tau)
        for x,y in zip(t,s):self.assertAlmostEqual(y,1000+2*(x-tau*(1-math.exp(-x/tau))),places=10)
        self.assertEqual(sensor(t,T,0),T)
        self.assertEqual(deriv(t,T)[1][:2],[None,None])
    def test_compare_unequal_clock(self):
        a=curve([0,1],[1000,1001]);b=curve([0,.25,1],[1000,1000,1000])
        self.assertAlmostEqual(compare(a,b)['T_rmse_K'],1/math.sqrt(3))
        self.assertEqual(compare(a,curve([0,.2,1],[1000,1000.2,1001]))['T_rmse_K'],0)
        with self.assertRaises(ValueError):compare(a,curve([0,.5],[1000,1000.5]))
    def test_ambiguous_and_gap(self):
        a={'a':curve([0,1],[1000,1001])}
        with self.assertRaises(ValueError):match(a,dict(a=a['a'],b=a['a']),1e-9)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'curves.csv';p.write_text('candidate,x_m,y_m,z_m,time_s,T_K\na,0,0,0,0,1000\na,0,0,0,2,1002\n')
            with self.assertRaisesRegex(ValueError,'gap'):read(p,1)
            c=read(p,2);out=Path(d)/'out';out.mkdir()
            self.assertEqual(export(out,c,[0,.5]),4)
            self.assertTrue((out/'postProcessing/metal/virtualSensorTau_0.5/2/probe_points.xy').is_file())
if __name__=='__main__':unittest.main(verbosity=2)
