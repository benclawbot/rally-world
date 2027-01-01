import numpy as np, scipy.ndimage as ndi, pathlib, json, hashlib
N=505*287; shape=(287,505)
height,guard,arid,cold,green=np.fromfile('basemap.f32',dtype='<f4').reshape(5,*shape)
base=np.fromfile(pathlib.Path(__file__).resolve().parents[2]/'audit-v116/world.q8',dtype='i1').reshape(shape).astype(float)/16
rng=np.random.default_rng(121)
# Coherent anisotropic structural fabric, on terrain's actual grid. Narrow
# winding drainage chains and broad watershed shoulders rather than radial bumps.
Z,X=np.indices(shape,dtype=float)
def f(scale,rx=1,rz=1,angle=.0):
    s,c=np.sin(angle),np.cos(angle)
    u=(X*c+Z*s)/scale/rx;v=(Z*c-X*s)/scale/rz
    u-=u.min();v-=v.min()
    a=rng.uniform(-1,1,(int(v.max())+5,int(u.max())+5))
    return ndi.map_coordinates(a,[v+1,u+1],order=3,mode='reflect')
# Existing macro slope / convexity is accentuated rather than replacing the
# geographic elevation datum. Channels are climate-weighted, not periodic sine hills.
macro=ndi.gaussian_filter(height,5.8)
shoulders=ndi.gaussian_filter(height,1.6)-macro
warp=f(20,1,1,.6)
channel0=f(11,1.85,.85,.68)+.26*warp
channel1=f(5.2,1.65,.84,.67)+.19*channel0
def channel(v,width):
    return np.exp(-(v/width)**2)
ridge = 0.63*f(9.5,1.65,.95,.68)+.37*f(5.8,1.3,.83,.68)
# Meadow valleys benefit most: broad root relief with 60–180m drainage
# flanks. Existing alpine/canyon forms gain relatively less.
gain=(green*1.0+cold*.55+arid*.33)
prom=np.clip(shoulders*1.02,-32,32)
channelcut=22*channel(channel0,.20)+9.5*channel(channel1,.18)
new=(prom+20*ridge-channelcut+10)*gain
new*=guard**1.30
new=np.clip(new,-37,37)
combined=np.rint((base+new)*16).astype('<i2')
combined[guard==0]=np.rint(base[guard==0]*16).astype('<i2')
delta=combined/16-base
assert np.all(delta[guard==0]==0)
combined.tofile('world-v121.i16')
actual=height+delta
# exact 128m skyline lattice matching runtime coordinates. Input origin
# {-16128,-9152} -> {-16000,-9000}; z = fractional interpolation 152/64.
xs=(np.arange(251)*128+128)/64;zs=(np.arange(142)*128+152)/64
coords=np.meshgrid(zs,xs,indexing='ij')
HH=ndi.map_coordinates(actual,coords,order=1,mode='nearest')
G=ndi.map_coordinates(green,coords,order=1,mode='nearest')
A=ndi.map_coordinates(arid,coords,order=1,mode='nearest')
C=ndi.map_coordinates(cold,coords,order=1,mode='nearest')
# Keep northern alpine rock rather than painting all cold climate white.
latent=np.clip((HH-570)/430,0,1)
coldSnow=C*latent
# 0..1 encoded continuum = green--arid (0.55+) or snow (0..0.4).
kind=np.clip(.5+ .48*A-.48*coldSnow,0,1)
sky=np.zeros((142,251,3),np.uint8)
elev=np.clip(np.rint((HH+256)*4),0,65535).astype(np.uint16)
sky[:,:,0]=elev&255; sky[:,:,1]=elev>>8; sky[:,:,2]=np.rint(kind*255).astype(np.uint8)
sky.tofile('sky-v121.rgb')
report={'guardedZero':int((guard==0).sum()),'changed':int((delta!=0).sum()),'maxAbsDelta':float(np.max(np.abs(delta))),'rms':float(np.sqrt(np.mean(delta**2))),'mean':float(delta.mean()),'greenMax':float(np.max(np.abs(delta[green>.9]))),'greenRMS':float(np.sqrt(np.mean(delta[green>.9]**2))),'skyBytes':int(sky.nbytes),'deltaSHA':hashlib.sha256(combined.tobytes()).hexdigest()}
print(report);pathlib.Path('bake-report.json').write_text(json.dumps(report,indent=2))
