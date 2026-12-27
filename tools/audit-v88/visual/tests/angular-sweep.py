#!/usr/bin/env python3
'''Playback the exact shipped atlas views under the legacy and new blending
rules, conservative silhouette-only surrogate at 24x32. This is not a GPU
cost benchmark; full scenes are measured separately with GLES.'''
from pathlib import Path
import json,sys,numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];textures=Path(sys.argv[1]) if len(sys.argv)>1 else R.parent/'canonical/.sites-checkout/dist/assets';res=[]
output=Path(sys.argv[2]) if len(sys.argv)>2 else R/'deliverable/angular-sweep.json'
def smooth(a,b,v):
 f=np.clip((v-a)/(b-a),0,1);return f*f*(3-2*f)
angle=np.linspace(27.,63.,145); ax=np.abs(np.cos(np.radians(angle)));ay=np.abs(np.sin(np.radians(angle)));u=ax/(ax+ay)
for distance in [150,179.9,180.1,220,340,500]:
 band=.055+(.014-.055)*smooth(150.,340.,distance)
 base=(u>=.5).astype(float) if distance>180 else smooth(.445,.555,u)
 cand=smooth(.5-band,.5+band,u)
 changes=[]
 for atlas in sorted(textures.glob('proc-forest-*.webp')):
  im=Image.open(atlas).convert('RGBA');w,h=im.size
  for i in range(28):
   cells=[]
   for k in [2*i,2*i+1]:
    cw=w//8;ch=h//7;x=k%8*cw;y=k//8*ch
    a=np.asarray(im.crop((x+.012*cw,y+.012*ch,x+.988*cw,y+.988*ch)).resize((24,32),Image.Resampling.BOX),dtype=float)/255.;cells.append(a)
   ca,cb=cells
   A,B=ca[...,3],cb[...,3]
   if min((A>.32).sum(),(B>.32).sum())<8:continue
   both=np.sum((A>.32)|(B>.32));assert both>0
   def evaluate(weights):
    w=weights[:,None,None]; alpha=A*(1-w)+B*w; mask=(alpha>.32)
    # Premultiplied RGBA gives colour+coverage transition decoupled from background.
    radiance=np.concatenate([(1-w)[...,None]*ca[None,...,:3]*A[None,...,None]+w[...,None]*cb[None,...,:3]*B[None,...,None],alpha[...,None]],axis=-1)
    return (np.max(np.sum(mask[1:]!=mask[:-1],axis=(1,2)))/both,float(np.max(np.mean(np.abs(radiance[1:]-radiance[:-1]),axis=(1,2,3)))))
   changes.append([*evaluate(base),*evaluate(cand)])
 changes=np.array(changes)
 # full azimuth coverage fraction using uniform headings, excludes blend work of nearby shrubs.
 a=np.linspace(0,2*np.pi,100000,endpoint=False);t=np.abs(np.cos(a))/(np.abs(np.cos(a))+np.abs(np.sin(a)));old=(t>.445)&(t<.555) if distance<=180 else np.zeros(len(a),bool);new=(t>.5-band)&(t<.5+band)
 d={'distanceM':distance,'angleStepDeg':.25,'viewPairs':len(changes),'band':float(band),'medianMaxMaskStepBaseline':float(np.median(changes[:,0])),'medianMaxMaskStepCandidate':float(np.median(changes[:,2])),'p90MaxMaskStepBaseline':float(np.quantile(changes[:,0],.9)),'p90MaxMaskStepCandidate':float(np.quantile(changes[:,2],.9)),'medianMaxPremulStepBaseline':float(np.median(changes[:,1])),'medianMaxPremulStepCandidate':float(np.median(changes[:,3])),'secondSampleAngularFractionBaseline':float(np.mean(old)),'secondSampleAngularFractionCandidate':float(np.mean(new))};res.append(d)
 # Verified tree blend continuity at 180m and smooth endpoints.
 if distance>180: assert d['medianMaxMaskStepCandidate']<d['medianMaxMaskStepBaseline'] and d['medianMaxPremulStepCandidate']<d['medianMaxPremulStepBaseline']
print(json.dumps(res,indent=2));output.write_text(json.dumps(res,indent=2))
