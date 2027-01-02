import tempfile,unittest
from pathlib import Path
from critical_mesh_patch import extract
class Test(unittest.TestCase):
    def test_two_tetrahedra(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def put(n,k,s):(p/k).write_text('FoamFile { format ascii; }\n'+str(n)+'\n(\n'+s+'\n)\n')
            put(5,'points','(0 0 0) (1 0 0) (0 1 0) (0 0 1) (0 0 -1)')
            put(7,'faces','3(0 1 2) 3(0 1 3) 3(0 2 3) 3(1 2 3) 3(0 1 4) 3(0 2 4) 3(1 2 4)')
            put(7,'owner','0 0 0 0 1 1 1');put(1,'neighbour','1')
            s=extract(p,0,1);self.assertEqual([r['cell'] for r in s['cells']],[0,1])
            self.assertEqual(s['faces'][0]['neighbour'],1);self.assertEqual(s['cells'][0]['vertex_mean_m'],[.25,.25,.25])
            self.assertFalse(s['assembled_coefficients_available'])
            self.assertEqual(len(extract(p,0,0)['cells']),1)
if __name__=='__main__':unittest.main()
