"""Generate a satellite-inspired, game-only atlas from actual V89 world data.

Terrain shape, elevation, biome mixture and lake membership are sampled from
the exact runtime; tonal land-cover patterns are illustrative cartographic art,
not claims of additional terrain geometry, settlements, forests or roads.
"""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom, map_coordinates
from PIL import Image,ImageDraw
w=int(sys.argv[3] if len(sys.argv)>3 else 1152); h=w*9//16
a=np.fromfile(sys.argv[1],dtype=np.float32).reshape(h,w,10)
height=a[:,:,0]; wet=a[:,:,1]>.5; dep=a[:,:,2]; waterLevel=a[:,:,3]
mix=np.maximum(a[:,:,4:],0); mix/=mix.sum(axis=-1,keepdims=True)
y=np.where(wet,waterLevel,height)
# Map art generalises the near-shore height transition; actual lake membership
# is unchanged and the runtime draws exact vector shorelines.
shoreDistance=distance_transform_edt(~wet)*32000/w
shoreWeight=np.clip((1600-shoreDistance)/1300,0,1)*.92
y=y*(1-shoreWeight)+gaussian_filter(y,9.0)*shoreWeight
snowMask=mix[:,:,0]
fine=gaussian_filter(y,1.05); med=gaussian_filter(y,3.8); big=gaussian_filter(y,9.7); huge=gaussian_filter(y,25)
small=fine*(1-snowMask*.42)+med*snowMask*.42
gx=np.gradient(small,axis=1)/(32000/w); gy=np.gradient(small,axis=0)/(18000/h)
mx=np.gradient(med,axis=1)/(32000/w); my=np.gradient(med,axis=0)/(18000/h)
def lamp(dx,dz,vertical,light):
 n=np.stack((-dx*vertical,-dz*vertical,np.ones_like(dx)),axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
 l=np.asarray(light);return np.einsum('ijk,k->ij',n,l/np.linalg.norm(l))
direct=lamp(gx,gy,2.4,(-.63,-.50,.65)); mass=lamp(mx,my,3.5,(-.65,-.43,.67)); fill=lamp(gx,gy,1.5,(.72,-.1,.64))
light=np.clip(.54*direct+.46*mass,-.2,1)
micro=np.tanh((small-med)/17); relief=np.tanh((med-big)/31); broad=np.tanh((big-huge)/50)
slope=np.hypot(gx,gy)
shadow=np.clip(.74+.26*light+.04*fill+.075*relief+.065*broad,.59,1.19)
# Natural satellite-inspired palette, with high-altitude snow/cold rock,
# forest canopy, rural vegetation mosaic, sun-baked dune and canyon geology.
lo=np.array([[80,105,117],[58,79,79],[28,58,43],[67,92,44],[124,90,54],[112,61,44]],np.float32)
hi=np.array([[205,223,227],[111,128,117],[69,103,63],[131,146,69],[205,155,90],[175,103,68]],np.float32)
rng=np.random.default_rng(61)
def field(pixel,sigma=.7):
 gh=max(3,int(np.ceil(h/pixel))+2); gw=max(3,int(np.ceil(w/pixel))+2)
 k=rng.normal(0,1,(gh,gw)).astype(np.float32)
 v=zoom(k,(h/gh,w/gw),order=1)[:h,:w]
 if sigma>0:v=gaussian_filter(v,sigma)
 return np.tanh(v*.80)
patch=field(35)+.52*field(12)+.24*field(5)
canopy=field(4.5,.4)+.48*field(1.7,.45)
broadTex=field(85,1.3)
t=np.clip(.52+.20*relief+.11*broad+.08*micro+.21*patch+.17*broadTex,0,1)
snowT=np.clip((y-725)/500+.38+.15*relief+.19*patch,0.12,1)
# Aerial vegetation patches create nonuniform tones from the same existing
# biome envelope; not parcel geometry, no false trails or infrastructure.
t6=np.repeat(t[:,:,None],6,axis=2);t6[:,:,0]=snowT
t6[:,:,2]=np.clip(.46+.32*patch+.14*broadTex+.09*canopy,0,1)
t6[:,:,3]=np.clip(.52+.30*patch+.18*broadTex+.06*canopy,0,1)
t6[:,:,4]=np.clip(.53+.19*relief+.25*patch+.15*broadTex,0,1)
t6[:,:,5]=np.clip(.50+.24*relief+.22*patch+.10*broadTex,0,1)
base=np.einsum('ijk,ijkc->ijc',mix,lo[None,None,:,:]+(hi-lo)[None,None,:,:]*t6[:,:,:,None])
rock=np.clip((slope-.11)/.24,0,.54)*mix[:,:,0]*(1-np.clip((y-940)/450,0,.5))
base=base*(1-rock[...,None])+np.array([83,102,114])*rock[...,None]
# Mask broken natural texture by biome. Forest canopy variation is stronger
# than grass or dunes; patchy woodland within the meadow is colour only.
veg=mix[:,:,2]+mix[:,:,3]*.50
texture=(.045*canopy+.065*patch+.032*broadTex)*veg+(.036*canopy+.030*patch)*(mix[:,:,0]+mix[:,:,1]+mix[:,:,4]+mix[:,:,5])
base=base*(shadow*(1+texture))[...,None]
base+=np.clip(.62-light,0,1)[...,None]*np.array([-2,0,5])
base+=np.clip(light-.66,0,.34)[...,None]*np.array([12,7,-1])
# Very subtle true 150 m index contours in alpine/canyon land only.
dist=np.abs((small+75)%150-75);line=np.exp(-((dist)/(1.1+2*np.minimum(slope*7,1)))**2)
where=np.clip((slope-.08)*2.5,0,.45)*(mix[:,:,0]+mix[:,:,1]+mix[:,:,5]*.65)
base=base*(1-(line*where*.055)[...,None])
# True lake membership/depth, calm natural blue/turquoise; brighter shallows
# read nicely at scale without neon outlines.
depth=np.clip(dep/14,0,1)
shallow=np.array([57,130,135]);middle=np.array([32,100,124]);deep=np.array([19,58,88])
d=np.clip(depth/.5,0,1)[...,None]; water=shallow*(1-d)+middle*d
d=np.clip((depth-.30)/.70,0,1)[...,None];water=water*(1-d)+deep*d
# Water is inserted below from the original full-resolution shoreline polygons.
# Fine aerial microtexture (13.9 m pixels), localized natural canopy
# texture and lightly delineated agricultural-tonal fields around actual
# settlement centers. These are cartographic surface colours only.
import json,os
from pathlib import Path
F=int(os.environ.get("ATLAS_FACTOR","2")); QUALITY=int(os.environ.get("ATLAS_QUALITY","88"))
assert F in (2,3,4)
base=np.clip(base,0,255).astype('uint8')
im=Image.fromarray(base,"RGB").resize((w*F,h*F),Image.Resampling.BICUBIC)
out=np.asarray(im).astype(np.float32)
hiMix=zoom(mix,(F,F,1),order=1)
H,W=h*F,w*F
locations=json.loads(Path(__file__).with_name('locations.json').read_text())
lakeMasks=[]
mask=np.ones((H,W),np.float32)
for l in locations['lakes']:
 px=[((a+16000)/32000*W,(b+9000)/18000*H) for a,b in l['boundary']]
 x0=max(0,int(np.floor(min(t[0] for t in px)))-2);x1=min(W,int(np.ceil(max(t[0] for t in px)))+3)
 z0=max(0,int(np.floor(min(t[1] for t in px)))-2);z1=min(H,int(np.ceil(max(t[1] for t in px)))+3)
 m=Image.new('L',(x1-x0,z1-z0));ImageDraw.Draw(m).polygon([(x-x0,z-z0) for x,z in px],fill=255)
 lake=np.asarray(m)>0
 ix=np.s_[z0:z1,x0:x1];mask[ix]*=(~lake)
 waterDist=distance_transform_edt(lake,sampling=(18000/H,32000/W))
 def sm(a,b,x): u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
 d=.38*sm(0,4,waterDist)+l['maxDepth']*sm(4,max(42,min(l['rx'],l['rz'])*.75),waterDist)
 t=np.clip(d/14,0,1);f=np.clip(t/.5,0,1)[...,None];co=shallow*(1-f)+middle*f
 f=np.clip((t-.30)/.70,0,1)[...,None];co=co*(1-f)+deep*f
 lakeMasks.append((ix,lake,co.astype(np.float32)))
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
X=X*(32000/W)-16000; Z=Y*(18000/H)-9000
def highNoise(cell):
 gh=max(3,int(np.ceil(H/cell))+1); gw=max(3,int(np.ceil(W/cell))+1)
 a=rng.normal(0,1,(gh,gw)).astype(np.float32)
 return np.tanh(zoom(a,(H/gh,W/gw),order=1)[:H,:W]*.90)
rough=highNoise(1.7);fine=highNoise(3.2*F/2);cluster=highNoise(8.7*F/2);grove=highNoise(22*F/2)
forest=hiMix[:,:,2]; meadow=hiMix[:,:,3]; snow=hiMix[:,:,0];alpine=hiMix[:,:,1];desert=hiMix[:,:,4];canyon=hiMix[:,:,5]
# Canopy clumps and short directional relief: textured, spatially correlated,
# not uniform screen noise. Strongest in existing forest regions.
clump=.50*fine+.31*cluster+.19*grove
canopySlope=np.gradient(gaussian_filter(clump,.55),axis=1)*.65+np.gradient(gaussian_filter(clump,.55),axis=0)*.35
forestTexture=(clump*10+canopySlope*14+rough*3)*forest
out+=forestTexture[...,None]*np.array([.78,1.05,.57])[None,None,:]*mask[...,None]
# Real terrain gradients and concave gullies modulate tiny rock grain.
hiSlope=zoom(slope,F,order=1)
hiHeight=zoom(small,F,order=1)
rockMask=np.clip(hiSlope*5.2,.10,.95)*(snow+alpine+canyon*.68+desert*.30)
strata=np.sin(hiHeight*.145+cluster*1.6+fine*.6)
rockTex=(rough*5.5+fine*4.6+strata*3.4)*rockMask
out+=rockTex[...,None]*np.array([1.0,.90,.70])[None,None,:]*mask[...,None]
drain=zoom(np.clip((big-med)/21,0,.7),F,order=1)
out-=drain[...,None]*np.array([8.8,5.5,2.1])*np.clip(forest+meadow+canyon*.22,0,1)[...,None]*mask[...,None]
# Regions and settlements are derived from runtime; parcel colour regions
# are only map texture, not invented navigable field/road boundaries.
for i,town in enumerate(locations['settlements']):
 if town['biome'] not in ('meadow','forest','desert','canyon'):continue
 cx,cz=town['x'],town['z'];reach=1600+town['radius']*.7
 x0=max(0,int((cx-reach+16000)/32000*W));x1=min(W,int((cx+reach+16000)/32000*W)+1)
 z0=max(0,int((cz-reach+9000)/18000*H));z1=min(H,int((cz+reach+9000)/18000*H)+1)
 ix=np.s_[z0:z1,x0:x1]; dx=X[ix]-cx;dz=Z[ix]-cz
 radius=np.hypot(dx,dz)
 # Real nearby-center and terrain-slope falloff; fields not shown on water,
 # in steep terrain or as white line-work. Irregular patches blend at edges.
 fade=np.clip((reach-radius)/(reach*.55),0,1)**1.2
 flat=np.clip((.145-hiSlope[ix])/.08,0,1)
 area=fade*flat*mask[ix]*np.clip(meadow[ix]+.40*forest[ix]+.28*desert[ix]+.20*canyon[ix],0,1)
 rot=.18+.49*np.sin(i*2.39);ca,sa=np.cos(rot),np.sin(rot)
 U=dx*ca+dz*sa+cluster[ix]*65;V=-dx*sa+dz*ca+grove[ix]*85
 cu=U/(210+35*np.sin(i));cv=V/(270+40*np.cos(i*1.9))
 ui=np.floor(cu).astype('int64');vi=np.floor(cv).astype('int64')
 key=((ui*73856093)^(vi*19349663)^((i+61)*83492791))&0xffffffff
 val=((key^(key>>13))*1274126177)&0xffffffff
 r=(val.astype(np.float32)/4294967295.0)
 parcel=np.tanh((r-.50)*2.1)
 edge=np.minimum(np.minimum(cu%1,1-cu%1),np.minimum(cv%1,1-cv%1))
 seam=np.exp(-(edge/.04)**2)
 chosen=np.clip((r+.20+grove[ix]*.12)*1.6,0,1)
 weight=area*chosen*.96
 out[ix]+=weight[...,None]*(parcel[...,None]*np.array([34,29,6])+np.array([10,8,-2])-seam[...,None]*np.array([7,9,6]))
# Sharply speckled vegetation, eroded rock and sand colour at true raster
# resolution; no grain effect in the lake water.
detail=(rough*5+fine*2.5)*(.22+.35*forest+.18*meadow+.14*rockMask)
out+=detail[...,None]*mask[...,None]
for ix,lake,co in lakeMasks:out[ix]=np.where(lake[...,None],co,out[ix])
im=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
im.save(sys.argv[2],"WEBP",quality=QUALITY,method=6)
im.resize((1280,720),Image.Resampling.LANCZOS).save(sys.argv[2]+'.preview.png')
print("Generated",im.size,sys.argv[2],"water sample count",int(wet.sum()))
