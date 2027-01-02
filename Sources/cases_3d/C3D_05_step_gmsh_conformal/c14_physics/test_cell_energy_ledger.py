import unittest
from cell_energy_ledger import audit
def fixture():
    return dict(scope='step_integrated_cell_energy_v1',cells=['a','b'],faces=[dict(id='f',owner='a',neighbour='b'),dict(id='w',owner='b',neighbour=None)],steps=[dict(start_s=0,end_s=1,delta_J={'a':-2,'b':1},sources_J={'a':1,'b':0},face_J={'f':3,'w':2})])
class Test(unittest.TestCase):
    def test_balance_and_cancellation(self):
        s=fixture();self.assertEqual(audit(s)['max_abs_cell_J'],0)
        s['steps'][0]['face_J']['f']=4;r=audit(s)
        self.assertEqual(r['max_abs_global_J'],0);self.assertEqual(r['max_abs_cell_J'],1)
    def test_missing(self):
        s=fixture();del s['steps'][0]['face_J']['w']
        with self.assertRaises(ValueError):audit(s)
if __name__=='__main__':unittest.main()
