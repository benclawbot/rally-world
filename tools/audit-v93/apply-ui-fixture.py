#!/usr/bin/env python3
'''Guarded authored tornado preview fixture update for V93. One existing UI assertion, strengthened.'''
from pathlib import Path
import sys
if len(sys.argv)!=3:raise SystemExit('usage: apply-ui-fixture.py INPUT_CJS OUTPUT_CJS')
a,b=map(lambda x:Path(x).resolve(),sys.argv[1:]);assert a!=b
s=a.read_text();old="check(Math.abs(c.spawn.x-565.8343)<.03&&Math.abs(c.weatherElapsed-750)<2,'Fresh preview starts at its designed place/time');"
new="const previewRoad=c.world?.nearestRoad(c.spawn.x,c.spawn.z,100);check(Math.abs(c.spawn.x-2466.2527246648415)<.03&&Math.abs(c.spawn.z+906.2411488240994)<.03&&Math.abs(c.spawn.heading+1.1427429910061864)<.0001&&Math.abs(c.weatherElapsed-750)<2&&c.weather?.phase==='Sunset'&&Math.abs(c.weather.hour-17.45)<.02&&previewRoad?.edge?.id===188&&previewRoad.distance<.03&&Math.abs(previewRoad.width-13.2)<.01,'Fresh tornado preview starts at its exact authored pose/time on the real road');"
assert s.count(old)==1,'legacy authored preview assertion anchor missing/ambiguous';b.parent.mkdir(parents=True,exist_ok=True);b.write_text(s.replace(old,new,1));
