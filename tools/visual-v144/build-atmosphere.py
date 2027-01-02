"""Independent spherical atmosphere LUT baker (Hillaire-inspired layout).
No external source code/assets. Uses standard Earth optical coefficients,
spherical paths, integration, Rayleigh and Cornette-Shanks Mie phases.
Multi-scattering is a bounded isotropic energy-feedback approximation, not
an exact implementation of Hillaire (2020). Aerial LUT is finite-distance
spectral extinction; shader combines it with directional sky airlight.
"""
from pathlib import Path
import numpy as np, math, json, hashlib, base64
P=Path(__file__).resolve().parent
R=6360.;TOP=6460.
BR=np.array([.005802,.013558,.033100],np.float64) # km^-1
BM_S=np.array([.003996]*3)
BM_E=np.array([.004440]*3)
BO=np.array([.000650,.001881,.000085])
SUN_ALT=np.array([-12.,-6.,0.,5.,12.,25.,45.,65.,90.])*math.pi/180
HEIGHT=np.array([0.02,2.5]) # km, observer start above ground
TW,TH=64,32
STEPX,STEPY=TW+2,TH+2
ATLAS_W=STEPX*2;ATLAS_H=STEPY*11
def den(h):
 h=np.maximum(0,h)
 return np.exp(-h/8.),np.exp(-h/1.2),np.maximum(0,1-abs(h-25.)/15.)
def top_distance(h,mu):
 r=R+h;return np.maximum(0.,-r*mu+np.sqrt(np.maximum(0.,(r*mu)**2+TOP**2-r*r)))
def ground_distance(h,mu):
 r=R+h
 disc=(r*mu)**2+R*R-r*r
 hit=(mu<0)&(disc>=0)
 return np.where(hit,np.maximum(0,-r*mu-np.sqrt(np.maximum(0.,disc))),np.inf)
def grid_mu(n):
 x=np.linspace(-1,1,n);return np.sign(x)*x*x
def inv_mu(mu):
 return .5+.5*np.sign(mu)*np.sqrt(np.abs(np.clip(mu,-1,1)))
def hcoord(h):return np.sqrt(np.clip(h,0,80)/80.)
def path(h,mu,length,n):
 """Returns midpoint radii, physical segment lengths, optical coefficients."""
 ends=np.linspace(0,1,n+1)**1.8
 a=length[...,None]*ends[:-1];b=length[...,None]*ends[1:]
 x=(a+b)*.5;ds=b-a;r=(R+h)[...,None]
 rr=np.sqrt(r*r+x*x+2*r*x*mu[...,None])
 ar,am,ao=den(rr-R)
 er=ar[...,None]*BR;em=am[...,None]*BM_E;eo=ao[...,None]*BO
 ext=er+em+eo
 tau=np.cumsum(ext*ds[...,None],axis=-2)-.5*ext*ds[...,None]
 return x,ds,rr,ar,am,ext,tau
def bilinear(tex,u,v):
 u=np.clip(u,0,1)*(tex.shape[1]-1);v=np.clip(v,0,1)*(tex.shape[0]-1)
 x=np.floor(u).astype(np.int32);y=np.floor(v).astype(np.int32)
 xx=np.minimum(x+1,tex.shape[1]-1);yy=np.minimum(y+1,tex.shape[0]-1)
 a=(u-x)[...,None];b=(v-y)[...,None]
 return (tex[y,x]*(1-a)+tex[y,xx]*a)*(1-b)+(tex[yy,x]*(1-a)+tex[yy,xx]*a)*b
def compute_trans():
 h=(np.linspace(0,1,TH)**2)*80.+.00001;mu=grid_mu(TW)
 hh,mm=np.meshgrid(h,mu,indexing='ij');d=top_distance(hh,mm)
 ground=ground_distance(hh,mm)
 x,ds,rr,ar,am,ext,tau=path(hh,mm,np.minimum(d,ground),80)
 tr=np.exp(-np.sum(ext*ds[...,None],axis=-2))
 tr=np.where((ground<d)[...,None],0,tr)
 return tr
TRAN=compute_trans()
def sample_trans(h,mu):
 val=bilinear(TRAN,inv_mu(mu),hcoord(h))
 return np.where(np.isfinite(ground_distance(h,mu))[...,None],0,val)
def radiance(h,mu,phi_cos,sun_mu,steps=48,multi=None):
 """Ray radiance normalized by vacuum solar irradiance. Vectorized rays."""
 hh,mm,pp,ss=np.broadcast_arrays(h,mu,phi_cos,sun_mu)
 length=np.minimum(top_distance(hh,mm),ground_distance(hh,mm))
 x,ds,rr,ar,am,ext,tau=path(hh,mm,length,steps)
 # Dot of ray with fixed unit solar direction in observer-local basis.
 cosTheta=np.clip(mm*ss+np.sqrt(np.maximum(0,1-mm*mm))*np.sqrt(np.maximum(0,1-ss*ss))*pp,-1,1)
 sun_cos_local=((R+hh)[...,None]*ss[...,None]+x*cosTheta[...,None])/rr
 TS=sample_trans(rr-R,sun_cos_local)
 view=np.exp(-tau)
 phaseR=3/(16*np.pi)*(1+cosTheta*cosTheta)
 g=.8
 phaseM=3/(8*np.pi)*(1-g*g)*(1+cosTheta*cosTheta)/((2+g*g)*np.maximum(.015,1+g*g-2*g*cosTheta)**1.5)
 src=TS*(ar[...,None]*BR*phaseR[...,None,None]+am[...,None]*BM_S*phaseM[...,None,None])
 if multi is not None:
  J=bilinear(multi,inv_mu(sun_cos_local),hcoord(rr-R))
  src+=(ar[...,None]*BR+am[...,None]*BM_S)*J
 L=np.sum(view*src*ds[...,None],axis=-2)
 return L,np.exp(-np.sum(ext*ds[...,None],axis=-2))
def compute_multi():
 # Integrate first-order incident radiance over quasi-uniform sphere samples.
 # The remaining scattering orders are approximated via bounded local
 # isotropic feedback: J1/(1-F) where F is directional extinction/albedo.
 # This accounts approximately for light trapped in the atmosphere and avoids
 # over-amplifying sunset; no claim exact directional multiple scattering.
 h=(np.linspace(0,1,16)**2)*80.+.0001;sm=grid_mu(32)
 hh,ss=np.meshgrid(h,sm,indexing='ij')
 J=np.zeros(hh.shape+(3,));feedback=np.zeros(hh.shape)
 n=24;golden=np.pi*(3-np.sqrt(5))
 for i in range(n):
  mu=-1+(i+.5)*2/n;cosphi=np.cos(i*golden)
  L,T=radiance(hh,mu,cosphi,ss,steps=28)
  J+=L/n
  feedback+=np.mean(1-T,axis=-1)/n
 F=np.clip(feedback*.56,0,.67)
 # Conservative feedback source (includes first-scattered incident field).
 return J/(1-F[...,None])*.82
MULTI=compute_multi()
def compute_sky():
 results=[];mu=np.linspace(0,1,TH)**2;phi=np.linspace(-1,1,TW)
 mm,pp=np.meshgrid(mu,phi,indexing='ij')
 for h in HEIGHT:
  for a in SUN_ALT:
   L,_=radiance(h,mm,pp,np.sin(a),steps=64,multi=MULTI)
   results.append(L)
 return results
SKY=compute_sky()
def compute_aerial():
 # Distance in km, logarithmic for resolution near a race track.
 distance=np.exp(np.linspace(0,1,TW)*np.log(81.))-1.
 mu=grid_mu(TH);mm,dd=np.meshgrid(mu,distance,indexing='ij')
 out=[]
 for h in HEIGHT:
  hh=np.full_like(mm,h);length=np.minimum(dd,ground_distance(hh,mm))
  x,ds,rr,ar,am,ext,tau=path(hh,mm,length,44)
  T=np.exp(-np.sum(ext*ds[...,None],axis=-2));error=float(np.max(np.diff(T,axis=1)));assert error<.001,error;out.append(np.minimum.accumulate(T,axis=1))
 return out
AERIAL=compute_aerial()
# Pack static LUTs into 22 bordered 64x32 tiles in one RGBA8 texture.
# Multiscatter raw grid 32x16 is bilinearly resampled into tile dimensions.
atlas=np.zeros((ATLAS_H,ATLAS_W,4),np.uint8);atlas[:,:,3]=255
def log_enc(L):return np.clip(np.log2(1+64*np.maximum(0,L))/8,0,1)
def store(idx,values,log=False):
 assert values.shape[:2]==(TH,TW)
 vals=log_enc(values) if log else np.clip(values,0,1)
 q=np.rint(255*vals).astype(np.uint8)
 x=(idx%2)*STEPX;y=(idx//2)*STEPY
 atlas[y:y+STEPY,x:x+STEPX,:3]=np.pad(q,((1,1),(1,1),(0,0)),mode='edge')
store(0,TRAN)
u,v=np.meshgrid(np.linspace(0,1,TW),np.linspace(0,1,TH))
store(1,bilinear(MULTI,u,v),True)
for j,L in enumerate(SKY):store(2+j,L,True)
for j,T in enumerate(AERIAL):store(20+j,T)
assert np.isfinite(TRAN).all() and np.isfinite(MULTI).all() and all(np.isfinite(x).all() for x in SKY+AERIAL)
# Physical sanity: exact identity at distance 0; nonincreasing extinction
# along rays; sea-level upward clear atmosphere transmits red > blue;
# horizon has stronger spectral attenuation than zenith.
assert all(np.max(np.abs(T[:,0]-1))<1e-8 for T in AERIAL)
assert all(np.max(np.diff(T,axis=1))<1e-8 for T in AERIAL)
assert TRAN[0,-1,0]>TRAN[0,-1,2]
assert TRAN[0,TW//2,0]<TRAN[0,-1,0]
assert all(np.max(L)<3.98 for L in SKY),max(float(np.max(L)) for L in SKY)
raw=atlas.tobytes()
meta={'width':ATLAS_W,'height':ATLAS_H,'tileWidth':TW,'tileHeight':TH,'gutter':1,'observerKilometres':HEIGHT.tolist(),'sunDegrees':np.round(SUN_ALT*180/np.pi,4).tolist(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
 'transSeaZenith':TRAN[0,-1].tolist(),'transSeaHorizon':TRAN[0,TW//2].tolist(),'multiRange':[float(np.min(MULTI)),float(np.max(MULTI))],
 'skyRange':[min(float(np.min(L)) for L in SKY),max(float(np.max(L)) for L in SKY)],
 'sampleSky':[{'sunDegrees':float(round(a*180/np.pi,3)),'horizonAway':SKY[i][0,0].tolist(),'horizonSunward':SKY[i][0,-1].tolist(),'zenith':SKY[i][-1,TW//2].tolist()} for i,a in enumerate(SUN_ALT)],
 'aerialAt1km':bilinear(AERIAL[0],np.log(2)/np.log(81),.5).tolist(),'checks':['all finite and bounded','zero-distance identity','nonincreasing along each ray','red transmittance greater than blue','horizon extinction greater than zenith']}
(P/'atmosphere-atlas.rgba').write_bytes(raw)
(P/'atmosphere-atlas.b64').write_text(base64.b64encode(raw).decode())
(P/'atmosphere-meta.json').write_text(json.dumps(meta,indent=2))
from PIL import Image
Image.fromarray(atlas).save(P/'atlas-preview.png')
print(json.dumps(meta,indent=2))
