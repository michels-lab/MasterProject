#!/usr/bin/env python3
"""Separate spatial and temporal refinement in the synthetic flowing CHT bank."""
import argparse
import json
import math
from pathlib import Path
from d1_spatial_events import read,require,csvout
from d1_matched_sensitivity import X,extract,features,compare

SPACE=('space_8','space_16','space_32','space_64')
TIME=('time_coarse','time_mid','space_16','time_fine')
def measure(groups):
    require(set(groups)==set(SPACE+TIME),'refinement campaign mismatch')
    require(all(groups[k]['flags']==(1,1) for k in groups),'active flowing campaign required')
    require(all(groups[k]['dt']==.003125 and groups[k]['n']==n for k,n in zip(SPACE,(8,16,32,64))),'space refinement mismatch')
    require(all(groups[k]['n']==16 and groups[k]['dt']==dt for k,dt in zip(TIME,(.0125,.00625,.003125,.0015625))),'time refinement mismatch')
    rows=[]
    for x in X:
        for axis,labels in [('space',SPACE),('time',TIME)]:
            ref=extract(groups[labels[-1]],x);fr=features(ref)
            for label in labels:
                g=groups[label];cur=extract(g,x);f=features(cur)
                rows.append(dict(axis=axis,variant=label,reference=labels[-1],x_m=x,cells=g['n'],dt_s=g['dt'],
                    **compare(cur,ref),max_rise_K=f['max_rise_K'],rise_error_K=abs(f['max_rise_K']-fr['max_rise_K']),
                    peak_start_s=f['peak_start_s'],peak_end_s=f['peak_end_s'],
                    last_liquid_above_s=f['last_liquid_above_s'],first_below_s=f['first_below_s']))
    return rows
def summarize(rows):
    def worst(axis,variant,key):
        return max(r[key] for r in rows if r['axis']==axis and r['variant']==variant)
    return dict(scope='synthetic prescribed flow CHT, same physical probes; finest discrete comparator, not exact solution',
        spatial_fixed_dt_s=.003125,temporal_fixed_cells=16,positions_m=list(X),
        spatial_max_rmse_K=[worst('space',k,'T_rmse_K') for k in SPACE],
        temporal_max_rmse_K=[worst('time',k,'T_rmse_K') for k in TIME],
        spatial_max_rise_error_K=[worst('space',k,'rise_error_K') for k in SPACE],
        temporal_max_rise_error_K=[worst('time',k,'rise_error_K') for k in TIME],
        spatial_monotonic=all(worst('space',a,'T_rmse_K')>=worst('space',b,'T_rmse_K') for a,b in zip(SPACE,SPACE[1:])),
        temporal_monotonic=all(worst('time',a,'T_rmse_K')>=worst('time',b,'T_rmse_K') for a,b in zip(TIME,TIME[1:])),
        mesh_independence=False,physical_validation=False)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    require(not a.out.exists(),'fresh output required')
    rows=measure(read(a.input));a.out.mkdir()
    csvout(a.out/'separated_refinement.csv',rows)
    s=summarize(rows);(a.out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
