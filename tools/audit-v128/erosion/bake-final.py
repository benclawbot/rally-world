import numpy as np, scipy.ndimage as ndi, json, pathlib,re,base64,hashlib,sys
p=pathlib.Path('.')
src=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '../rally-v128-work/before.js').read_text()
shape=(287,505)
B,G,arid,cold,green=np.fromfile('basemap.f32','<f4').reshape(5,*shape)
delta,water,wind,thermal=np.fromfile('transport.f32','<f4').reshape(4,*shape)
# Blend a limited portion of the actual broad incision into adjacent drainage
# banks, while retaining steep edges. No synthetic displacement pattern.
delta=np.clip(1.6*(.93*delta+.07*ndi.gaussian_filter(delta,.65))*np.where(G>0,1,0),-48,48)
# Clamp residual slope at guard boundaries and avoid anomalous spikes.
for _ in range(3):
 for axis,sgn in ((0,-1),(0,1),(1,-1),(1,1)):
  neighbor=np.roll(delta,sgn,axis=axis)
  delta=np.clip(delta,neighbor-64*.50,neighbor+64*.50)
  delta[G==0]=0
# Preserve existing exact packed values by adding separately quantized residual.
b=base64.b64decode(re.search(r"const worldErosionV115Encoded='([^']+)';",src)[1])
original=np.zeros(np.prod(shape),dtype='<i2')
i=j=0
while i<len(b):
 cmd=b[i];i+=1;n=(cmd&127)+1
 if cmd&128:j+=n
 else:
  original[j:j+n]=np.frombuffer(b[i:i+2*n],dtype='<i2');i+=2*n;j+=n
assert j==original.size
original=original.reshape(shape)
quant=np.rint(delta*16).astype('<i2');combined=(original+quant).astype('<i2')
assert np.all(combined[G==0]==original[G==0]);out=bytearray()
flat=combined.ravel();i=0
while i<len(flat):
 if flat[i]==0:
  j=i+1
  while j<len(flat) and flat[j]==0 and j-i<128:j+=1
  out.append(0x80|(j-i-1));i=j
 else:
  j=i+1
  while j<len(flat) and flat[j]!=0 and j-i<128:j+=1
  out.append(j-i-1);out.extend(flat[i:j].tobytes());i=j
p.joinpath('combined.b64').write_text(base64.b64encode(out).decode())
actual=B+quant/16.
# Actual authoritative 64 m heightfield and landcover, not low-pass 128 m.
sky=np.zeros((*shape,3),np.uint8);elev=np.clip(np.rint((actual+256)*4),0,65535).astype('<u2')
sky[:,:,0]=elev&255;sky[:,:,1]=elev>>8
kind=np.clip(.5+.48*arid-.48*cold*np.clip((actual-570)/430,0,1),0,1)
sky[:,:,2]=np.rint(kind*255).astype(np.uint8)
# Compact predictor coding: per row signed residual on quantized height and cover,
# per-channel previous value for cover; fixed delta-of-delta zigzag varints.
outsky=bytearray()
for j,row in enumerate(sky):
 last=lastD=lastK=0
 for i,(a,b,c) in enumerate(row):
  h=int(a)+256*int(b);d=h-last
  for v in (d-lastD,int(c)-lastK):
   v=(v<<1)^(v>>31)
   while v>=128:outsky.append((v&127)|128);v>>=7
   outsky.append(v)
  last=h;lastD=d;lastK=int(c)
p.joinpath('sky.b64').write_text(base64.b64encode(outsky).decode())
report={'source':json.load(open('basemap.json')),'protectedNodes':int((G==0).sum()),'changedNodes':int((quant!=0).sum()),'maxAbsDelta':float(np.max(np.abs(quant/16.))),'rmsDelta':float(np.sqrt(np.mean((quant/16.)**2))), 'maximumAdjacentIncrementalGrade':float(max(np.max(np.abs(np.diff(quant/16.,axis=axis))) for axis in (0,1))/64), 'skyGrid':[505,287], 'skyEncodedBytes':len(outsky),'skyRawBytes':sky.nbytes,'combinedPackedBytes':len(out),'transportLog':pathlib.Path('transport.log').read_text().strip(),'processRMS':[float(np.sqrt(np.mean(x*x))) for x in [water,wind,thermal]],'dataHash':hashlib.sha256(combined.tobytes()).hexdigest()}
p.joinpath('report.json').write_text(json.dumps(report,indent=2));print(report)
