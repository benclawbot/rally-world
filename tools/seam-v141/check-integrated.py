#!/usr/bin/env python3
"""Actual selected-stage full-builder geometry parity at the known SS14 fixture."""
from pathlib import Path
import numpy as np,json
B=Path(__file__).resolve().parents[2];old=B/'regional-material-v141/monte-final';new=B/'rally-v141-seam/proof/monte-integrated-final';direct=B/'rally-v141-seam/proof/monte-repaired'
def read(p):
 t=json.load(open(str(p)+'.json'));assert t['stage']=='monte-carlo-ss14' and t['d']==6610.08
 return t
t0,t1=read(old),read(new);assert t0['eye']==t1['eye']
def buffers(t):
 q=[c[2] for c in t['commands'] if c[0]=='bufferData' and isinstance(c[2],dict) and c[2]['n'] in (29090112,3636264)]
 assert len(q)==2;return q
v0,i0=buffers(t0);v1,i1=buffers(t1);assert v0==v1 and i0==i1
shape=(v0['n']//48,12)
A,B1,C=[np.memmap(str(p)+'.bin',mode='r',dtype='<f4',offset=v0['b'],shape=shape) for p in [old,new,direct]]
isShoulder=(A[:,11].round()==2)&(np.arange(len(A))<222108);diff=np.abs(A-B1)
roadEdge=isShoulder&(A[:,6]==0);actual=np.any(diff>0,axis=1)
assert np.array_equal(A[~isShoulder],B1[~isShoulder])
assert np.array_equal(A[:,:2],B1[:,:2]) and np.array_equal(A[:,11],B1[:,11])
assert np.array_equal(A[roadEdge,2],B1[roadEdge,2]) and diff[:,2].max()<=.8501
I0,I1=[np.memmap(str(p)+'.bin',mode='r',dtype='<u4',offset=i0['b'],shape=(i0['n']//4,)) for p in [old,new]]
assert np.array_equal(I0,I1)
assert len(t0['commands'])==len(t1['commands'])
assert (B1[isShoulder,5]>=0).all()
# All actual boundary copies of original shared geometry remain coherent;
# compare corrected heights only at identical original XY,Z,UV.
q=A[isShoulder];r=B1[isShoulder];key=np.ascontiguousarray(q[:,[0,1,2,6,7]])
_,inverse=np.unique(key.view(np.dtype('V20')).ravel(),return_inverse=True)
lo=np.full(inverse.max()+1,np.inf);hi=np.full_like(lo,-np.inf)
np.minimum.at(lo,inverse,r[:,2]);np.maximum.at(hi,inverse,r[:,2])
assert np.max(hi-lo)<1e-6
report={'vertices':len(A),'shoulderVertices':int(isShoulder.sum()),'changed':int(actual.sum()),'roadEdgeAnchors':int(roadEdge.sum()),'allNonShoulderFloatsExact':True,'allXYExact':True,'allMaterialTagsExact':True,'roadEdgeZExact':True,'sharedBoundaryDuplicates':len(inverse)-len(lo),'maxSharedBoundaryHeightGap':float(np.max(hi-lo)),'allIndicesExact':True,'indices':len(I0),'maxDeltaZ':float(diff[:,2].max()),'negativeNormalsBefore':int(np.sum(A[isShoulder,5]<0)),'negativeNormalsAfter':int(np.sum(B1[isShoulder,5]<0)),'fullBuilderVsFastTracePrototypeMaxHeight':float(np.max(np.abs(C[:,2]-B1[:,2]))),'drawStateCommands':len(t1['commands'])}
(new.parent/'full-builder-geometry.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
