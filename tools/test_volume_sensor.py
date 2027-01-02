import unittest
from volume_thermal_tracking import analyze
from thermocouple_axial import step
class Test(unittest.TestCase):
    def test_volume(self):
        data={'cells':[dict(id='a',V_m3=1,xyz_m=[0,0,0]),dict(id='b',V_m3=3,xyz_m=[1,0,0])],
              'states':[dict(time_s=0,T_K={'a':1000,'b':1000},alphaL={'a':.5,'b':.5}),dict(time_s=1,T_K={'a':900,'b':950},alphaL={'a':0,'b':.2}),dict(time_s=2,T_K={'a':800,'b':850},alphaL={'a':0,'b':0})]}
        r=analyze(data);self.assertEqual(r['states'][0]['hot_centroid_m'],[.75,0,0]);self.assertEqual(r['last_liquid_cells'],['b']);self.assertEqual(r['status'],'OBSERVED_LAST_SUPPORT')
        self.assertAlmostEqual(r['states'][1]['liquid_weighted_volume_m3'],.6)
        self.assertEqual(analyze(dict(cells=data['cells'],states=data['states'][:2]))['status'],'RIGHT_CENSORED')
    def test_sensor(self):
        r=step(1000,300,1000,300,.1,1,2,10,3,2)
        self.assertLess(r['junction_K'],1000);self.assertGreater(r['stem_K'],300);self.assertAlmostEqual(r['residual_J'],0,places=10)
        r=step(1000,300,1000,300,.1,1,2,10,0,2);self.assertAlmostEqual(r['junction_K'],1000)
if __name__=='__main__':unittest.main()
