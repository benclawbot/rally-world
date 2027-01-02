#!/usr/bin/env python3
import json,gzip,base64,numpy as np,hashlib
from pathlib import Path
from scipy.ndimage import distance_transform_edt
p=Path('scenery-v143');raw=json.load(open(p/'ftw-v147-raw/oittila-ftw-local-fields.json'));idx=np.load(p/'ftw-v147-raw/oittila-ftw-field-index.npy');mask=np.zeros(idx.shape,dtype=np.uint8)
counts={}
for i,field in enumerate(raw['fields']):
 f=idx==i+1
 # Cell-wise exact source parcel membership; one-cell edge margins give
 # natural non-crop separation without inventing a physical berm.
 inside=f&(distance_transform_edt(f)>1.02)
 if inside.sum()<5:inside=f
 code=1+field['category']*8+field['axisBin'];mask[inside]=code
 counts[str(field['category'])]=counts.get(str(field['category']),0)+int(inside.sum())
out=p/'assets/full-wrc-v147-ftw';out.mkdir(parents=True,exist_ok=True)
source=json.load(open(p/'ftw-v147-raw/oittila-ftw-2021-subset.json'))
data={k:v for k,v in raw.items()if k!='fields'}
data.update(version=1,license='CC-BY-4.0',encoding='uint8-base64-row-major-positive-local-y',mask=base64.b64encode(mask.tobytes()).decode(),actualActiveParcelCount=len(raw['fields']),activeRasterCells=int(np.count_nonzero(mask)),sourceParcelRasterCells=int(np.count_nonzero(idx)),sourceParcelAreaM2=int(np.count_nonzero(idx)*raw['step']**2),categoryCells=counts,axisMeaning='Inferred principal source parcel axis quantized to eight directions; actual crop types from 2021 source, not surveyed planted row direction or growth stage.',note='Actual field boundaries derived from FTW Harmonized Field Boundary Data/Finnish Food Authority 2021 declared crop parcels. Protection zones, environmental woodland and other nonproductive fields excluded. Raster 4m; source membership is ground truth, material is illustrative.')
b=(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode();f=out/'finland-ss02.json.gz';f.write_bytes(gzip.compress(b,compresslevel=9,mtime=0))
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
# Distribute the separable unidentifiable local polygon subset under the same
# CC BY license; the runtime requests only the tiny raster.
polys=out/'finland-ss02-source-parcels.json.gz';polys.write_bytes(gzip.compress((json.dumps(raw,sort_keys=True,separators=(',',':'))+'\n').encode(),compresslevel=9,mtime=0))
manifest={'finland-ss02':{'path':'assets/full-wrc-v147-ftw/'+f.name,'sha256':sha(f),'bytes':f.stat().st_size,'license':'CC-BY-4.0'}}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
proof=dict(sourceFile=source['source'],sourceFileBytes=source['sourceSize'],totalRangeBytes=source['bytesDownloaded'],rangeRequests=source['httpRanges'],sourceRows=source['sourceRows'],actualRowsMatched=len(source['fields']),activeParcelCount=len(raw['fields']),actualSourceRasterCells=int(np.count_nonzero(idx)),materialInteriorCells=int(np.count_nonzero(mask)),sourceAreaM2=data['sourceParcelAreaM2'],categories=counts,maskBytes=mask.nbytes,gzipBytes=f.stat().st_size,gzipSHA256=sha(f),sourceParcelsSHA256=sha(polys),sourceWKBSubsetSHA256=sha(p/'ftw-v147-raw/oittila-ftw-2021-subset.json'))
(p/'ftw-v147-bake-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
