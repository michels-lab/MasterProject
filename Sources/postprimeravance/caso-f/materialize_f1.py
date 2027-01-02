"""Stage accepted Gmsh mesh in a fresh F1 directory, apply only two EOS
files, parse natively, never execute. Source must be the approved mesh."""
import argparse,sys,json,subprocess,hashlib
from pathlib import Path
from reference import load,require
from prepare_gmsh_overlay import overlay,MAT,FV
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True);x=a.parse_args()
    root=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(root/'Sources/cases_3d/C3D_05_step_gmsh_conformal/c14_physics'))
    from stage_c14_3d_case_b import stage
    _,table=load(root);report=stage(x.source,x.out)
    out=x.out.resolve();before={k:digest(out/k) for k in (MAT,FV)}
    files=overlay(*[(out/k).read_text() for k in (MAT,FV)],table.rows)
    for k,v in files.items():
        (out/k).write_text(v)
        subprocess.run(['foamDictionary',str(out/k)],check=True,capture_output=True,text=True)
    result=dict(scope='F1 isolated materialization, no solver; incompatible closed cooling not authorized',baseline=report,before=before,after={k:digest(out/k) for k in files},native_solver_run=False)
    (out/'F1_STAGE_NO_RUN.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
