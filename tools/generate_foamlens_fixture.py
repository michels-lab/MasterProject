from pathlib import Path
import sys
from thermal_curve_sensor import export
p=Path(sys.argv[1]);p.mkdir()
export(p,{'probe':dict(xyz=(.01,.02,.03),t=[0.,.1,.2],T=[1500.,1499.,1498.])},[0.,.5])
