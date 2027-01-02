"""Closed fixed-volume thermodynamic-pressure compatibility reference.
Synthetic constant-bulk-modulus exponential EOS; NOT a pressure solver or
validated iron EOS. No shrinkage/free surface and no negative pressure forced.
"""
import math
from reference import require
def pressure_for_mass(table,T,volume,mass,p_ref,bulk,p_min,p_max):
    require(len(T)==len(volume)>0 and all(math.isfinite(x) for x in (*T,*volume,mass,p_ref,bulk,p_min,p_max)),'invalid input')
    require(min(volume)>0 and mass>0 and bulk>0 and 0<p_min<=p_ref<=p_max,'invalid EOS pressure range')
    m_ref=math.fsum(v*table.value_slope(t)[0] for v,t in zip(volume,T))
    required=p_ref+bulk*math.log(mass/m_ref)
    require(math.isfinite(required),'invalid inferred pressure')
    feasible=p_min<=required<=p_max
    reconstructed=m_ref*math.exp((required-p_ref)/bulk) if feasible else None
    return dict(reference_pressure_mass_kg=m_ref,target_mass_kg=mass,required_uniform_pressure_Pa=required,
                feasible_within_declared_range=feasible,reconstructed_mass_kg=reconstructed,
                mass_residual_kg=reconstructed-mass if feasible else None,
                scope='synthetic EOS uniform thermodynamic-pressure compatibility only',physical_validation=False)
