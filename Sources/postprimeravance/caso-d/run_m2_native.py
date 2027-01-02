"""Independent generated native M2 fixtures; all modes report separately."""
import argparse,json,os
from pathlib import Path
from smoke_native import native
import fluid_native_fixture as fluid
import fluid_cht_flow_fixture as cht
def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['mix','reaction','coupled','cht'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    assert os.environ.get('WM_PROJECT_VERSION')=='14'
    a.out.mkdir();case=a.out/'case'
    if a.mode=='cht':
        cht.prepare(case)
        for region in ('metal','mold'):native(case,['blockMesh','-region',region])
        native(case,['foamMultiRun']);s=cht.audit(case)
    else:
        fluid.prepare(case,a.mode)
        native(case,['blockMesh']);native(case,['foamRun','-solver','fluid']);s=fluid.audit(case,a.mode)
    (a.out/'summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
if __name__=='__main__':main()
