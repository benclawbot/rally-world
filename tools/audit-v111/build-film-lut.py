import base64, numpy as np 
from pathlib import Path
# Bundled Three.js AgX analytical fit (MIT); use the same column-major constants.
N=32
rgb=np.array([[x,y,z] for z in range(N) for y in range(N) for x in range(N)],dtype=np.float64)/(N-1)
c=(np.expm1(rgb*np.log1p(4*64))/64)**2
M=lambda cols: np.array(cols).T
toRec=M([[.6274,.0691,.0164],[.3293,.9195,.088],[.0433,.0113,.8956]])
toSrgb=M([[1.6605,-.1246,-.0182],[-.5876,1.1329,-.1006],[-.0728,-.0083,1.1187]])
inset=M([[.856627153315983,.137318972929847,.11189821299995],[.0951212405381588,.761241990602591,.0767994186031903],[.0482516061458583,.101439036467562,.811302368396859]])
outset=M([[1.1271005818144368,-.1413297634984383,-.14132976349843826],[-.11060664309660323,1.157823702216272,-.11060664309660294],[-.016493938717834573,-.016493938717834257,1.2519364065950405]])
v=np.clip((np.log2(np.maximum(c@toRec.T@inset.T,1e-10))+12.47393)/16.5,0,1)
v2=v*v;v4=v2*v2
v=15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232
rgb=np.clip(np.maximum(v@outset.T,0)**2.2@toSrgb.T,0,1)**(1/2.2)
# AgX fit alone makes near-black scene values too dark in actual snowy-night
# gameplay. Blend in the calibrated V110 neutral toe at very low luminance.
# Preserve night legibility without raising true black or changing highlights.
peak=c.max(1);shoulder=np.where(peak>.68,.68+.32*(1-np.exp(-np.maximum(peak-.68,0)/.32)),peak)
old=np.clip(c*(shoulder/np.maximum(peak,1e-9))[:,None],0,1)**(1/2.2)
Y=c@np.array([.2126,.7152,.0722])
w=np.clip((Y-.0035)/.035,0,1);w=w*w*(3-2*w)
# Source-saturated midtone liveries keep a small amount of the approved pre-v111 colour.
chroma=(peak-c.min(1))/np.maximum(peak,.0001)
w*=1-.15*np.clip((chroma-.6)/.4,0,1)*(1-np.clip(Y/.35,0,1))
rgb=old*(1-w[:,None])+rgb*w[:,None]
# Daylight sky hue/chroma retention: AgX highlights compress radiance but
# a cyan-blue scene colour should not become a gray/pastel sky. Keep the
# luminance from AgX while restoring a bounded amount of approved chroma.
# This is colour-space only, so it preserves blue body paint too; near-black
# colours and warm source illuminants are unchanged.
blue=np.clip((c[:,2]-c[:,0])/np.maximum(peak,.0001)/.30,0,1)
cyan=np.clip((c[:,1]-c[:,0])/np.maximum(peak,.0001)/.12,0,1)
light=np.clip((Y-.05)/.18,0,1);light=light*light*(3-2*light)
wsky=.66*blue*cyan*light
lnew=rgb@np.array([.2126,.7152,.0722]);lold=old@np.array([.2126,.7152,.0722])
diff=(rgb-lnew[:,None])*(1-wsky[:,None])+(old-lold[:,None])*wsky[:,None]
hi=diff.max(1);lo=-diff.min(1)
bound=np.minimum(1,np.minimum((1-lnew)/np.maximum(hi,1e-8),lnew/np.maximum(lo,1e-8)))
rgb=np.clip(lnew[:,None]+diff*bound[:,None],0,1)
# Apply the original V105 display-referred creative LUT exactly analytically (single LUT).
y=rgb@np.array([.2126,.7152,.0722])
t=np.clip(y/.12,0,1);toe=t*t*(3-2*t)
q=np.clip((y-.68)/.32,0,1);roll=q*q*(3-2*q)
upper=rgb.max(1)-y;lower=y-rgb.min(1);band=np.clip(((upper+lower)-.32)/.58,0,1)
protect=1-.94*band*band*(3-2*band)
l=np.clip(y+protect*(1.06*y*(1-y)*(y-.51)*toe-.032*roll),0,1)
vivid=1.045+.04*toe*(1-roll)
sat=np.minimum(vivid,np.minimum((1-l)/np.maximum(upper,1e-7),l/np.maximum(lower,1e-7)))
out=np.clip(l[:,None]+(rgb-y[:,None])*sat[:,None],0,1)
values=np.empty((N**3,4),np.uint8);values[:,:3]=np.round(255*out).astype(np.uint8);values[:,3]=255
Path(__file__).with_name('agx-look-lut.b64').write_text(base64.b64encode(values.tobytes()).decode('ascii'))
print(N,values.nbytes)
