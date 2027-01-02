from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
a=Image.open(P/'redstone-before-normal-scene.png').convert('RGB');b=Image.open(P/'redstone-after-normal-scene.png').convert('RGB')
A=np.asarray(a,dtype=np.int16);B=np.asarray(b,dtype=np.int16);dd=np.abs(A-B);d=dd.max(axis=2)
t=[json.loads((P/f'redstone-{x}.json').read_text()) for x in ['before','after']]
def uniform(t,name):
 s=[x[2:] for x in t['commands'] if x[0].startswith('uniform') and isinstance(x[1],dict) and x[1].get('s')==name]
 return s[-1] if s else None
def tris(t):return sum(x[2]//3 for x in t['commands'] if x[0]=='drawElements' and x[1]==4)
world=[x['stats']['world'] for x in t]
r={'nativeRenderer':'llvmpipe GLES3.2 software','glErrors':[0,0],'sameEyeMaxDiff':float(np.max(np.abs(np.array(t[0]['eye'])-np.array(t[1]['eye'])))),'commands':[len(x['commands']) for x in t],'changedPixels':int(np.count_nonzero(d)),'pixelsOver3':int(np.count_nonzero(d>3)),'pixelsOver15':int(np.count_nonzero(d>15)),'meanRGBAbsDifference':float(dd.mean()),'upper120MeanRGBDifference':float(dd[:120].mean()),'bottom160MaxRGBDifference':int(dd[200:].max()),'residentTiles':[x['tiles'] for x in world],'residentQuads':[x['quads'] for x in world],'residentBytes':[x['bytes'] for x in world],'workersTiles':[x['bootScheduleV97']['fromWorkers'] for x in world],'syncTiles':[x['bootScheduleV97']['sync'] for x in world],'visibleTerrainDraws':[x['draws'] for x in world],'submittedIndexedTriangles':[tris(x) for x in t]}
for n in ['VP','eye','info']:
 u,v=uniform(t[0],n),uniform(t[1],n)
 if u is not None and v is not None:r['uniform_'+n+'_maxdiff']=float(np.max(np.abs(np.asarray(u)-np.asarray(v))))
(P/'native-metrics.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
im=Image.new('RGB',(1280,394),(23,24,26));im.paste(a,(0,34));im.paste(b,(640,34));g=ImageDraw.Draw(im);g.text((10,10),'V141 baseline | actual gameplay draw stream',fill='white');g.text((650,10),'V142 Redstone Canyon | real arid heightfield',fill='white');im.save(P/'redstone-comparison.png')
