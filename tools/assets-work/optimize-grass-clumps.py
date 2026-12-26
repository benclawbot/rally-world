"""Preserve every real upstream source grass blade at mid LOD.
Native mobile blades copied exactly; folded high-res blades sample original
edge rows 0 and middle, plus original tip. No regrouping, no enlarged leaves.
"""
from pathlib import Path
import numpy as np,json,shutil,hashlib,copy
D=Path(__file__).parent;src=D/'refined';out=D/'dense-grass';out.mkdir(exist_ok=True);M=json.loads((src/'manifest.json').read_text());ms=[]
for m in M['models']:
 if m['kind']!='grass':continue
 q=next(p for p in m['lods']['near']['parts'] if p['material']=='foliage');v=np.fromfile(src/q['vertexFile'],'<f4').reshape(-1,11);i=np.fromfile(src/q['indexFile'],'<u4').reshape(-1,3);vs=[];ix=[];start=0;t=0;count=0;folds=0
 while start<len(v):
  assert i[t,0]==start
  if i[t,2]==start+3:
   assert i[t:t+18].max()==start+15
   # source actual rows 0 and 3, preserving bend, plus existing tip
   ii=[start,start+2,start+9,start+11,start+15];start+=16;t+=18;folds+=1
  elif i[t,2]==start+2:
   assert i[t:t+3].max()==start+4
   ii=list(range(start,start+5));start+=5;t+=3
  else:raise AssertionError((start,i[t]))
  b=len(vs);vs.extend(v[ii]);ix.extend([b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4]);count+=1
 assert t==len(i) and count==m['lods']['near']['bladeCount'];nv=np.array(vs,dtype='<f4');ni=np.array(ix,dtype='<u4');assert len(ni)//3<=90
 med=copy.deepcopy(m['lods']['medium']['parts'][0]);nv.tofile(out/med['vertexFile']);ni.tofile(out/med['indexFile']); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); bounds={'min':nv[:,:3].min(axis=0).tolist(),'max':nv[:,:3].max(axis=0).tolist()};norm=np.linalg.norm(nv[:,3:6],axis=1)
 med.update(vertexCount=len(nv),indexCount=len(ni),triangles=len(ni)//3,bounds=bounds,vertexSHA256=sha(out/med['vertexFile']),indexSHA256=sha(out/med['indexFile']),normalError=float(np.max(abs(norm-1))),zeroNormals=int((norm<1e-9).sum()))
 m['lods']['medium'].update(parts=[med],triangles=len(ni)//3,bounds=bounds,bladeCount=count,sourceFoldedBladesSimplified=folds,upstreamLOD='all near blades exact source edge/mid-tip topology; no root or blade population change')
 for key in ['vertexFile','indexFile']:shutil.copy2(src/q[key],out/q[key]);assert sha(src/q[key])==sha(out/q[key])
 for maps in m['textures'].values():
  for f in maps.values():shutil.copy2(src/f,out/f)
 ms.append(m); print(m['id'],m['lods']['near']['triangles'],len(ni)//3,count,'blades',folds,'folded blades simplified')
for f in ['LICENSE-TreeGen.txt','LICENSE-Three.txt']:shutil.copy2(src/f,out/f)
M['models']=ms;(out/'manifest.json').write_text(json.dumps(M,indent=2))
