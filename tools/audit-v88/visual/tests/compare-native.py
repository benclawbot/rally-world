#!/usr/bin/env python3
'''Compare matched V86/V88 native fixtures; report partial data if other
fixtures are still running. No claim of physical benchmark. No image grading.'''
from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];old=R.parent/'visual/frames';new=R/'frames';O=R/'deliverable';rows=[]
ref={'ow-night':'lakeside-night','ow-heavy':'ab-heavy','ow-preview':'ab-heavy-preview','ow-snow-day':'snow-weather','ow-dry':'lakeside-day','ow-wet':'lakeside-rain','wrc-dry':'finland','wrc-wet':'uk','wrc-snow':'sweden','wrc-night':'monte-night'}
def get(path):return json.loads(Path(path).read_text())
def im(p):return np.array(Image.open(p).convert('RGB')).astype('int16')
for p in sorted(new.glob('*-candidate*-native.json')):
 n=p.name.removesuffix('-native.json');scene=n.split('-candidate')[0];match=n.endswith('-match');base=new/(scene+'-baseline'+n.split('-candidate',1)[1]);cand=new/n
 if match:
  if scene not in ref:continue
  base=old/ref[scene]
 if not Path(str(base)+'-native.json').exists():continue
 a,b=[get(str(q)+'-native.json') for q in (base,cand)];f,g=[get(str(q)+'-fixture.json') for q in (base,cand)];
 if f['seat']!=g['seat'] or float(np.max(np.abs(np.array(f['states'][0]['world'])-np.array(g['states'][0]['world']))))>1e-4:
  print('SKIP unmatched camera or pose:',n);continue
 sa,sb=[get(str(q)+'-shader-evidence.json') if Path(str(q)+'-shader-evidence.json').exists() else None for q in (base,cand)];x,y=[im(str(q)+'-tree-0000.png') for q in (base,cand)];d=np.abs(x-y);r={'scene':scene,'comparison':'matched prior 4 warm/2 frames, not interleaved' if match else f'fresh paired {f["warm"]} warm/{a["all"]["count"]} frames','hashes':[f['sha'],g['sha']],'poseMatrixMaxError':float(np.max(np.abs(np.array(f['states'][0]['world'])-np.array(g['states'][0]['world'])))), 'frame':{'size':[x.shape[1],x.shape[0]],'meanAbs8bit':float(d.mean()),'maxAbs8bit':int(d.max()),'changedPixels':int(np.any(d!=0,axis=2).sum()),'over5Pixels':int(np.any(d>5,axis=2).sum())},'geometry':{'baselineDraws':a['all']['drawsP50'],'candidateDraws':b['all']['drawsP50'],'baselineTris':a['all']['trianglesP50'],'candidateTris':b['all']['trianglesP50']},'softwareMs':{'samples':[a['all']['count'],b['all']['count']],'baselineP50':a['all']['p50Ms'],'candidateP50':b['all']['p50Ms'],'baselineP95':a['all']['p95Ms'],'candidateP95':b['all']['p95Ms'],'relativeP50':b['all']['p50Ms']/a['all']['p50Ms'],'notPcBenchmark':True},'shaderEvidence':{'baseline':sa,'candidate':sb},'glErrors':[a['glErrors'],b['glErrors']]}
 if scene=='ow-night':
  # The observed sharp edge passed under the bumper at horizontal row368.
  def luma(k):return np.dot(k[...,:3],[.2126,.7152,.0722]);
  A,B=luma(x),luma(y);r['beamEdge']={}
  for side,(u,v) in {'left':(340,390),'right':(660,705)}.items():
   vs=[]
   for k in [A,B]:
    a=k[345:395,u:v].mean(axis=1);vs.append({'rows368_369':list(k[368:370,u:v].mean(axis=1)),'largestStepWithin345_395':float(np.max(np.abs(np.diff(a)))),'largestStepAfterSkyFade':float(np.max(np.abs(np.diff(a[9:-9]))))})
   r['beamEdge'][side]={'baseline':vs[0],'candidate':vs[1]}
 rows.append(r)
(O/'native-comparison.json').write_text(json.dumps(rows,indent=2));print('Comparisons',len(rows))
for r in rows: print(r['scene'],r['comparison'],r['frame']['meanAbs8bit'],r['frame']['over5Pixels'],r['softwareMs']['relativeP50'],r['glErrors'])
if rows:
 night=next((x for x in rows if x['scene']=='ow-night'),None)
 if night: print(json.dumps(night['beamEdge'],indent=2))
