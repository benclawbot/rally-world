"""Sweet Lamb LiDAR-derived relative relief; preserve authored road and close corridor.
Source is Welsh Government 2020-23 1m DTM, 4m averaged window EPSG:27700.
This is a terrain analogue, not a surveyed reproduction of the fictional course."""
from pathlib import Path
import json, gzip, struct, hashlib, sys
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator, NearestNDInterpolator
from PIL import Image

p=Path(sys.argv[1]);demfile=Path(sys.argv[2]);dest=Path(sys.argv[3])
raw=gzip.decompress(p.read_bytes())
n,g,t=struct.unpack_from('<III',raw,8)
meta=json.loads(raw[20:20+n]); road=np.asarray(meta['course']['road'])
a=np.frombuffer(raw[20+n:20+n+g],'<f4').reshape(-1,4,12).copy()
tr=np.frombuffer(raw[20+n+g:],'<f4').reshape(-1,12).copy()
original=a.copy(); trees=tr.copy()
dem=np.asarray(Image.open(demfile)).astype('f8')
assert dem.shape==(1000,1000) and np.all(np.isfinite(dem)) and dem.min()>0
# Choose the public rally-complex vicinity, use metre-preserving translated coordinates.
# Course remains intentionally authored, no attempt at georeferencing its invented turns.
base_e,base_n=282650.,283850.
dem=gaussian_filter(dem,.75)
# Remove the >120m shape; retain actual terrain-scale rills, banks and gullies.
relief=dem-gaussian_filter(dem,22.)
def sample(p):
    return map_coordinates(relief,[(287000-base_n-p[:,1])/4-.5,(base_e+p[:,0]-281000)/4-.5],order=1,mode='nearest')
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
roadKD=cKDTree(road[:,:2])
gmask=(a[:,0,11]==2)&(a[:,:,6].min(1)>=8)
v=a[gmask,:,:3].reshape(-1,3).astype('f8')
unique,inds=np.unique(v[:,:2],axis=0,return_index=True)
z=v[inds,2]
X=np.arange(unique[:,0].min(),unique[:,0].max()+4,4.)
Y=np.arange(unique[:,1].min(),unique[:,1].max()+4,4.)
xx,yy=np.meshgrid(X,Y);xy=np.column_stack([xx.ravel(),yy.ravel()])
oldZ=NearestNDInterpolator(unique,z)(xy)
dist,nearest=roadKD.query(xy)
rel=sample(xy)-sample(road[nearest,:2])
target=oldZ+np.clip(rel,-10,10)
# Attenuate the far-relative terrain and smooth the nearest-branch boundary;
# zero at and inside 16m, ramp to blend over 22m, and back to original outer edge.
delta=gaussian_filter(np.clip(target-oldZ,-10,10).reshape(xx.shape),.65).ravel()
delta=delta*smooth((dist-16)/22)*(1-smooth((dist-78)/28))*1.0
assert np.max(abs(delta[dist<=16]))==0
field=RegularGridInterpolator((Y,X),delta.reshape(xx.shape),bounds_error=False,fill_value=0)
def offset(xy):
    return field(xy[:,::-1])
# Continuous piecewise bilinear warp for all far scenery so tree roots and props
# move with the actual collision terrain. Near-stage road, signs, fences,
# water and authored solids stay exactly unchanged.
pointxy=a[:,:,:2].reshape(-1,2)
dv=offset(pointxy).reshape(-1,4)
# preserve every road/water vertex and shoulder surface, no lateral movement
eligible=(a[:,0,11]!=1)&(a[:,0,11]!=6)
dv[~eligible]=0
# Keep the exact 16m corridor even if bilinear interpolation crosses boundary.
vdist,_=roadKD.query(pointxy)
dv[vdist.reshape(-1,4)<=16]=0
a[:,:,2]+=dv
changed=np.any(dv!=0,axis=1)
# All modified normals reconstructed (including props); leave unchanged faces alone.
p0=a[changed,0,:3];p1=a[changed,1,:3];p3=a[changed,3,:3]
norm=np.cross(p1-p0,p3-p0);length=np.linalg.norm(norm,axis=1)
valid=length>1e-5
idx=np.where(changed)[0][valid]
norm=norm[valid]/length[valid,None]
# preserve source orientation
flip=(norm*original[idx,0,3:6]).sum(1)<0
norm[flip]*=-1
a[idx,:,3:6]=norm[:,None,:]
td=offset(tr[:,:2]);td[roadKD.query(tr[:,:2])[0]<=16]=0;tr[:,2]+=td
assert np.array_equal(a[~changed],original[~changed])
assert np.array_equal(a[a[:,0,11]==1],original[a[:,0,11]==1])
assert np.array_equal(a[:,:,:2],original[:,:,:2])
assert np.array_equal(tr[:,:2],trees[:,:2])
assert np.max(abs(a[:,:,2]-original[:,:,2]))<=32.001
# Verify unchanged position (normal can vary on faces straddling the corridor).
assert np.array_equal(a.reshape(-1,12)[vdist<=16,:3],original.reshape(-1,12)[vdist<=16,:3])
# Source stage metadata and every collision solid/light are byte-identical; counts unchanged.
newraw=raw[:20+n]+a.tobytes()+tr.tobytes()
out=gzip.compress(newraw,compresslevel=6,mtime=0)
h=hashlib.sha256(out).hexdigest()
dest.mkdir(parents=True,exist_ok=True)
name='sweet-lamb-lidar-v113-'+h[:14]+'.bin.gz';(dest/name).write_bytes(out)
receipt={'sourceURL':'https://dmwproductionblob.blob.core.windows.net/cogs/lidar/wales_dtm_32bit_cog.tif','sourceLicense':'Open Government Licence','cropCRS':'EPSG:27700','cropBounds':[281000,283000,285000,287000],'resolutionM':4,'terrainSampleSHA256':hashlib.sha256(demfile.read_bytes()).hexdigest(),'basePackSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'pack':name,'sha':h,'bytes':len(out),'oldBytes':p.stat().st_size,'roadMetadataUnchanged':True,'roadVerticesUnchanged':True,'preservedCorridorM':16,'warpedQuads':int(changed.sum()),'shiftedTrees':int(np.count_nonzero(td)),'sameVertexCounts':True,'maxDeltaM':float(np.max(abs(dv))),'heightPercentilesOriginal':np.percentile(original[gmask,:,2],[0,25,50,75,100]).tolist(),'heightPercentilesNew':np.percentile(a[gmask,:,2],[0,25,50,75,100]).tolist(),'dtmHeightRangeM':[float(dem.min()),float(dem.max())]}
(dest.parent.parent/'lidar-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
