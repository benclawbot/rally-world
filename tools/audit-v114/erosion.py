"""Deterministic offline MFD hydraulic + aeolian erosion on actual WRC grid.
This is an artist-scale simulated relative relief bake, not geospatial survey.
"""
from pathlib import Path
import numpy as np, json, struct, base64, math
from scipy.ndimage import distance_transform_edt, gaussian_filter
ROOT=Path(__file__).parent
# rainfall/erosivity, wind deflation, talus, displacement bound, wind x/y
CLIMATE={
 'fir':(1.0,.12,.14,2.75,(1,.3)),
 'fin':(.84,.20,.12,2.35,(.6,1)),
 'por':(.67,.60,.20,3.65,(1,.45)),
 'sar':(.57,.83,.24,3.80,(.7,-1)),
 'alp':(.91,.36,.31,3.90,(-.8,.6)),
 'swe':(.41,.68,.13,2.10,(.3,1)),
 'ger':(.86,.19,.15,2.65,(-.7,-1)),
 'wal':(1.18,.21,.19,3.85,(-1,.5)),
}
import subprocess
def smoothstep(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def pack_bytes(a):
 # Zero/repeat runs and bounded literals, same byte-RLE convention as V111.
 a=memoryview(a);out=bytearray();i=0
 while i<len(a):
  n=1
  while i+n<len(a) and a[i+n]==a[i] and n<130:n+=1
  if n>=3:out.extend([128+n-3,a[i]]);i+=n;continue
  start=i;i+=n
  while i<len(a) and i-start<128:
   k=1
   while i+k<len(a) and a[i+k]==a[i] and k<3:k+=1
   if k>=3:break
   i+=min(k,128-(i-start))
  out.append(i-start-1);out.extend(a[start:i])
 return bytes(out)

def solve(meta):
 k=meta['typ'];rain,wind,talus,bound,wd=CLIMATE[k];passes,power={'fir':(36,1.10),'fin':(39,1.22),'por':(48,1.58),'sar':(48,1.70),'alp':(48,1.60),'swe':(37,1.15),'ger':(43,1.45),'wal':(54,1.72)}[k];nx,nz=meta['NX'],meta['NZ'];step=meta['step'];f=np.fromfile(ROOT/'bake-input'/f'{k}.raw',dtype='<f4').reshape(3,nz,nx);B=f[0].astype('float64');D=f[1];P=f[2];valid=np.isfinite(B)
 # No field beyond valid terrain; boundary ring and 24m road-near guard
 # transition gently to full erosion at 45m. Preserve 10m from outer rim.
 border=distance_transform_edt(valid)*step
 gate=(smoothstep(26.,45.,D)*smoothstep(4.,14.,border)*smoothstep(8.,15.,P))*valid
 prefix=ROOT/'bake-input'/k
 np.stack([B,D,P,gate]).astype('<f4').tofile(str(prefix)+'.input')
 result=subprocess.check_output([str(ROOT/'erosion'),str(prefix),str(nx),str(nz),str(step),str(rain),str(wind),str(talus),str(bound),str(int(np.sign(wd[0]))),str(int(np.sign(wd[1]))),str(passes),str(power)],text=True)
 er,dep,transfer,W,thermalMass=map(float,result.split());delta=np.fromfile(str(prefix)+'.output',dtype='<f4').reshape(nz,nx).astype(float)
 (Path(str(prefix)+'.input')).unlink();(Path(str(prefix)+'.output')).unlink()
 # Suppress isolated subcell pits while retain actual continuous downhill
 # channels. Blend to smoothed delta, not smoothed terrain/DEM.
 blur=gaussian_filter(delta,.55)/np.maximum(.001,gaussian_filter(valid.astype(float),.55));delta=(delta*.77+blur*.23)*gate
 delta=np.clip(delta,-bound,bound);delta=np.where(valid,delta,0.)
 # Constrain residual grade at 4m spacing, not base survey/terrain slope.
 for _ in range(3):
  for axis,sgn in ((0,-1),(0,1),(1,-1),(1,1)):
   nei=np.roll(delta,sgn,axis=axis);nv=np.roll(valid,sgn,axis=axis);delta=np.where(valid&nv,np.clip(delta,nei-step*.58,nei+step*.58),delta);delta[gate<=0]=0
 quant=np.clip(np.rint(delta/.04),-127,127).astype(np.int8);quant[gate<=0]=0;
 # Displacements packed int8 (4cm), 0 is exactly original. Decoder only
 # touches existing grid vertices; no texture asset or sampler allocation.
 payload=pack_bytes(quant.tobytes());out={**meta,'unit':.04,'data':base64.b64encode(payload).decode(),'packedBytes':len(payload),'changed':int(np.count_nonzero(quant)),'minDelta':float(quant.min()*.04),'maxDelta':float(quant.max()*.04),'rmsDelta':float(np.sqrt(np.mean((quant[gate>0]*.04)**2))), 'hydraulicErodedM3':float(er),'hydraulicDepositedM3':float(dep),'windMovedM3':float(W),'thermalMovedM3':float(thermalMass),'passes':[passes,max(24,passes*2//3)],'streamPower':power}
 return out

if __name__=='__main__':
 result={}
 for m in json.loads((ROOT/'bake-input'/'manifest.json').read_text()):
  out=solve(m);result[m['typ']]=out;print({k:v for k,v in out.items() if k!='data'},flush=True)
 (ROOT/'erosion-baked.json').write_text(json.dumps(result,separators=(',',':')))
 (ROOT/'erosion-report.json').write_text(json.dumps({k:{n:v for n,v in p.items() if n!='data'} for k,p in result.items()},indent=2))
