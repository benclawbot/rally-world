#!/usr/bin/env python3
'''Deterministic numeric probe of the Open World shader equations along actual
beam coordinates, endpoint/identity checks against guarded source anchors.
Native screenshots are a second independent check; not a new physics solver.'''
from pathlib import Path
import math,json,sys,numpy as np
R=Path(__file__).resolve().parents[1];old=(Path(sys.argv[1]) if len(sys.argv)>1 else R/'work/v86-baseline.js').read_text();candidate=(Path(sys.argv[2]) if len(sys.argv)>2 else R/'work/rally.js').read_text();output=Path(sys.argv[3]) if len(sys.argv)>3 else R/'deliverable/beam-sweep.json';assert 'if(z<0.||z>164.)return vec3(0)' in old;assert 'float nearEnvelope=smoothstep(-.42,.90,along)' in candidate
def sm(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def beam(x,y,along,after):
 if along<=(-.42 if after else -1e-14) or along>=164:return 0
 z=max(0,along);w=1.9+z*.17
 fan=math.exp(-(x/w)**2*2.1)*math.exp(-((y+.021*z)/(1.+z*.024))**2*2.5)
 spot=math.exp(-((abs(x)-.67)/(1.35+.055*z))**2*2.2)*math.exp(-((y+.022*z)/(1.+.019*z))**2*2.1)
 return (sm(-.42,.90,along) if after else 1)*2.57*(fan*.65+spot)/(1.+z*z*.00072)*(1.-sm(90.,164.,z))
rows=[]
for x in [.67,1.25,2.,2.8]:
 for y in [-.5,0,.5]:
  before=[beam(x,y,z,False) for z in [-.001,0,.001]];after=[beam(x,y,z,True) for z in [-.001,0,.001]]
  # Numerical reference across close stations preserves forward distribution.
  assert all(beam(x,y,z,False)==beam(x,y,z,True) for z in [.9,1,5,15,50,100,163,164])
  assert max(abs(after[j+1]-after[j]) for j in [0,1])<.01
  assert beam(x,y,-.421,True)==0
  rows.append({'lateralM':x,'verticalM':y,'probeM':[-.001,0,.001],'old':before,'new':after,'oldMaxStep':max(abs(before[j+1]-before[j]) for j in [0,1]),'newMaxStep':max(abs(after[j+1]-after[j]) for j in [0,1])})
output.write_text(json.dumps(rows,indent=2)); print('passes',len(rows),'near sweeps and identity beyond .9m')
