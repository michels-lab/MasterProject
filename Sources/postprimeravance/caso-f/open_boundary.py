"""Open boundary compatibility reference with prescribed T, fixed cells.
Mass flux is reconstructed from continuity, not imposed independently.
No momentum prediction or shrinkage."""
from reference import require
import math
def reconstruct(m0,m1,dt,left_in):
    require(len(m0)==len(m1)>0 and math.isfinite(dt) and dt>0 and math.isfinite(left_in),'clock or shape')
    require(all(math.isfinite(x) and x>0 for x in (*m0,*m1)),'mass')
    faces=[left_in]
    for a,b in zip(m0,m1):faces.append(faces[-1]-(b-a)/dt)
    residual=[b-a-dt*(faces[i]-faces[i+1]) for i,(a,b) in enumerate(zip(m0,m1))]
    return faces,residual
def advective_energy(faces,h,inlet_h,outlet_h):
    require(len(faces)==len(h)+1 and len(h)>0 and all(math.isfinite(x) for x in (*faces,*h,inlet_h,outlet_h)),'energy input')
    ext=[inlet_h,*h,outlet_h]
    flux=[q*(ext[i] if q>=0 else ext[i+1]) for i,q in enumerate(faces)]
    return flux,[a-b for a,b in zip(flux,flux[1:])]
