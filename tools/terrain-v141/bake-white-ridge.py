#!/usr/bin/env python3
"""Deterministic actual-heightfield White Ridge pilot.
Geology shape is derived from current world relief, with physical D8 stream
power, sediment deposition, talus transport and limited wind transport.
Copernicus DSM is used only as a statistical slope/relief exemplar, never as
geography or pasted elevation texture.
"""
from pathlib import Path
import sys,json,base64,hashlib,struct
import numpy as np
import scipy.ndimage as ndi
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
meta=json.loads((ROOT/'white-ridge-base.json').read_text())
nx,nz,N,step=[meta[k] for k in ('nx','nz','N','step')]
height,guard,roads,shore,sett,cold=np.fromfile(ROOT/'white-ridge-base.f32',dtype='<f4').reshape(6,nz,nx).astype(np.float64)
def stats(z,mask=None,dx=step,dy=step):
 gz,gx=np.gradient(z,dy,dx); slope=np.hypot(gx,gz);curv=np.abs(z-ndi.gaussian_filter(z,3.0))
 if mask is None:mask=np.ones(z.shape,bool)
 return {'min':float(z[mask].min()),'max':float(z[mask].max()),'p50Slope':float(np.quantile(slope[mask],.5)),'p90Slope':float(np.quantile(slope[mask],.9)),'p95Slope':float(np.quantile(slope[mask],.95)),'p99Slope':float(np.quantile(slope[mask],.99)),'p90LocalProminence':float(np.quantile(curv[mask],.9))}
reference=json.loads((ROOT/'copernicus-stats.json').read_text()) if (ROOT/'copernicus-stats.json').exists() else {}
# Only the aggregate slope/relief statistics below influence altitude gain.
# No real elevation samples, image pattern or geography enter the fictional world.
src=ROOT.parent/'wrc-v139-dem/tiles/Copernicus_DSM_COG_10_N44_00_E006_00_DEM.tif'
if src.exists():
 try:
  im=Image.open(src);iw,ih=im.size;examples=[]
  for cx,cy in [(700,650),(1500,900),(2500,1600),(1900,2400),(3150,2850),(650,2600),(1350,1800),(2800,600),(2400,2900)]:
   if not(90<cx<iw-90 and 90<cy<ih-90):continue
   a=np.asarray(im.crop((cx-80,cy-80,cx+80,cy+80))).astype(float)
   if a.ndim>2:a=a[:,:,0]
   if np.isfinite(a).all() and np.quantile(a,.95)-np.quantile(a,.05)>180 and 500<np.median(a)<2400:
    examples.append(stats(a,dx=22.2,dy=30.9))
  if examples:
   reference={'source':src.name,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'windows':len(examples),'p90SlopeMedian':float(np.median([x['p90Slope'] for x in examples])),'p95SlopeMedian':float(np.median([x['p95Slope'] for x in examples])),'credit':'Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Statistical reference only.'}
 except Exception as e:reference={'note':str(e)}
# Start from current actual terrain; emphasize real coherent positive and
# negative structure at 25–130m and 60–320m scales, rather than inventing
# random bumps. Limit upper gain to measured alpine slope statistics.
mask=guard>.65
base=stats(height,mask)
target=max(base['p90Slope']*1.27,min(.94,float(reference.get('p95SlopeMedian',.95))*1.02))
factor=np.clip(target/max(.15,base['p90Slope']),1.16,1.95)
G1=ndi.gaussian_filter(height,1.30);G4=ndi.gaussian_filter(height,4.2);G8=ndi.gaussian_filter(height,8.0);G20=ndi.gaussian_filter(height,20.0)
fine=G1-G8;macro=G4-G20
# Promote the coherent existing positive ridgelines/negative valleys and
# leave the unmodified base terrain's long-wavelength regional elevation.
prominence=np.clip((.85+.52*factor)*fine+(.58+.42*factor)*macro,-65.,85.)
z=height+prominence
R,C=np.indices(z.shape);flat=np.arange(N).reshape(nz,nx)
DIRS=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
def flow(z):
 best=np.zeros(z.shape);dest=np.full(z.shape,-1,dtype=np.int32);dist=np.full(z.shape,step)
 for dr,dc in DIRS:
  valid=(R+dr>=0)&(R+dr<nz)&(C+dc>=0)&(C+dc<nx)
  neighbor=np.roll(z,(-dr,-dc),axis=(0,1))
  length=step*np.hypot(dr,dc)
  slope=(z-neighbor)/length
  take=valid&(slope>best);best[take]=slope[take];dest[take]=(flat[take]+dr*nx+dc);dist[take]=length
 order=np.argsort(-z.ravel(),kind='stable');recv=dest.ravel()
 acc=np.ones(N,dtype=float)
 for i in order:
  j=recv[i]
  if j>=0:acc[j]+=acc[i]
 return best,dest,dist,acc.reshape(z.shape),order
# A routed storm sequence. Sediment is eroded according to contributing
# watershed area and slope; capacity drops on gentler ground, creating
# valley alluvium. Bound per-step bed changes to avoid unstable sinks.
hydraulic_removed=0.;hydraulic_deposited=0.;hydraulic_export=0.
thermal_moved=0.;wind_moved=0.
for iteration in range(10):
 slope,dest,dist,area,order=flow(z)
 power=np.log1p(area/5.)*np.sqrt(np.maximum(0.,slope))
 incise=np.clip(.94*power-.13,0,2.45)*(slope>0)
 # Small contributing areas have almost no channel erosion.
 incise*=np.clip((area-2.)/7.,0.,1.)
 I=incise.ravel();A=area.ravel();S=slope.ravel();D=dest.ravel()
 loads=np.zeros(N);deposit=np.zeros(N);exported=0.
 capacity=.34*np.sqrt(A)*np.maximum(.015,S)
 for idx in order:
  available=loads[idx]+I[idx]
  d=min(1.6,max(0.,available-capacity[idx]))
  deposit[idx]=d;carry=available-d
  j=D[idx]
  if j>=0:loads[j]+=carry
  else:exported+=carry
 z+=deposit.reshape(z.shape)-incise
 hydraulic_removed+=float(I.sum());hydraulic_deposited+=float(deposit.sum());hydraulic_export+=exported
 # Thermal talus. Bedrock ridges remain relatively angular; overly steep
 # slopes redistribute a bounded amount downhill rather than spike.
 slope,dest,dist,area,order=flow(z)
 talus=.80+.15*cold
 move=np.minimum(2.0,np.maximum(0.,slope-talus)*dist*.17)
 D=dest.ravel();M=move.ravel();valid=D>=0
 dz=np.zeros(N);dz[valid]-=M[valid];np.add.at(dz,D[valid],M[valid])
 z+=dz.reshape(z.shape);thermal_moved+=float(M[valid].sum())
 # Wind deflation of convex exposed crests and lee redistribution.
 # Tiny contribution relative to water/thermal; deterministic NW→SE wind.
 if iteration in (2,5,8):
  gz,gx=np.gradient(z,step);exposure=np.maximum(0.,(gx+gz)*.707)
  crest=np.maximum(0.,z-ndi.gaussian_filter(z,4))
  wind=np.minimum(.65,.24*exposure+.013*crest)*(cold*.65+.35)
  wind[-1,:]=0;wind[:,-1]=0
  z-=wind;z+=np.roll(wind,(1,1),axis=(0,1));wind_moved+=float(wind.sum())
# All roads, shore, settlements and boundary retain their exact original
# physical height. The smooth guard footprint provides interpolation safety.
raw=z-height
delta=np.clip(raw,-70.,80.)*guard
# Calibrate the FINAL actual slope distribution, not just input amplitude.
# Strong escarpments remain possible, but avoid a fictional world whose
# 90th percentile slopes exceed the measured alpine exemplar by 70%.
lo,hi=0.,1.
for _ in range(16):
 mid=(lo+hi)*.5
 gy,gx=np.gradient(height+delta*mid,step)
 p90=float(np.quantile(np.hypot(gx,gy)[mask],.9))
 if p90>target:hi=mid
 else:lo=mid
finalStrength=lo
delta*=finalStrength
# Conservative cap near entirely frozen / zero mask samples.
quant=np.rint(delta*16).astype('<i2');quant[guard==0]=0
actual=height+quant.astype(float)/16
assert np.all(quant[guard==0]==0)
assert np.all(quant[roads<=128]==0)
assert np.all(quant[shore<=150]==0)
assert np.all(quant[sett<=140]==0)
# Far lattice updates exact sampled 64m points, not additions to already
# quantized originals. No double addition or approximate old-height rounding.
far=bytearray();far_count=0
for j in range(0,nz,4):
 for i in range(0,nx,4):
  if quant[j,i]==0:continue
  x=meta['ox']+i*step;y=meta['oz']+j*step
  ix=(x+16128)//64;iz=(y+9152)//64
  if not(0<=ix<505 and 0<=iz<287):continue
  assert x==-16128+ix*64 and y==-9152+iz*64
  q=int(np.rint((actual[j,i]+256)*4));assert 0<=q<=65535
  far+=struct.pack('<IH',iz*505+ix,q);far_count+=1
# RLE zero runs for efficient lazy decode, matching old world erosion convention.
arr=quant.ravel();packed=bytearray();i=0
while i<len(arr):
 if arr[i]==0:
  j=i+1
  while j<len(arr) and arr[j]==0 and j-i<128:j+=1
  packed.append(128+j-i-1)
 else:
  j=i+1
  while j<len(arr) and arr[j]!=0 and j-i<128:j+=1
  packed.append(j-i-1);packed+=arr[i:j].tobytes()
 i=j
result={'meta':meta,'reference':reference,'baseStats':base,'afterStats':stats(actual,mask),'allBefore':stats(height),'allAfter':stats(actual),'calibratedGain':float(factor),'finalStrength':float(finalStrength),'targetP90Slope':float(target),'rmsDelta':float(np.sqrt(np.mean((actual-height)**2))),'maxDelta':float(np.max(actual-height)),'minDelta':float(np.min(actual-height)),'changedNodes':int(np.count_nonzero(quant)),'guardedZeroNodes':int(np.sum(guard==0)),'waterRemovedCellMetres':hydraulic_removed,'waterDepositedCellMetres':hydraulic_deposited,'waterExportedCellMetres':hydraulic_export,'thermalMovedCellMetres':thermal_moved,'windMovedCellMetres':wind_moved,'farUpdatedNodes':far_count,'quantizationMetres':.0625,'bytes':len(packed),'sha256':hashlib.sha256(quant.tobytes()).hexdigest(),'deltaB64':base64.b64encode(packed).decode(),'farB64':base64.b64encode(far).decode()}
assert abs(hydraulic_removed-hydraulic_deposited-hydraulic_export)<1e-6*max(1.,hydraulic_removed)
(ROOT/'heightfield-pilot.json').write_text(json.dumps(result,separators=(',',':')))
np.savez_compressed(ROOT/'heightfield-pilot.npz',height=height,after=actual,delta=actual-height,guard=guard)
summary={k:v for k,v in result.items() if k not in ['deltaB64','farB64']};print(json.dumps(summary,indent=2));(ROOT/'bake-report.json').write_text(json.dumps(summary,indent=2))
# Data visual QA only, not a gameplay image. Same scale and sun direction.
def shade(a):
 gy,gx=np.gradient(a,step);n=1/np.sqrt(gx*gx+gy*gy+1);f=np.clip((-gx*.50-gy*.45+.74)*n,0,1)
 low=np.clip((a-550)/550,0,1);col=np.stack([.28+.35*low,.43+.15*low,.22+.29*low],axis=-1)
 return Image.fromarray(np.uint8(np.clip(col*(.36+.72*f[...,None]),0,1)*255))
A=shade(height).resize((594,474),Image.Resampling.BILINEAR);B=shade(actual).resize((594,474),Image.Resampling.BILINEAR)
im=Image.new('RGB',(1188,500),(26,27,28));im.paste(A,(0,26));im.paste(B,(594,26));d=ImageDraw.Draw(im);d.text((10,8),'Original exact terrain / data hillshade',fill='white');d.text((605,8),'Pilot actual eroded terrain / data hillshade',fill='white');im.save(ROOT/'data-hillshade-preview.png')
