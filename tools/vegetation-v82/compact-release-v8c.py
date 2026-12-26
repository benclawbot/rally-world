#!/usr/bin/env python3
"""Freeze default-on release with compact asset package and explicit recovery.
Public source untouched; generated files only in isolated integration directory."""
from pathlib import Path
from PIL import Image
import base64,hashlib,gzip,json,re,io,sys
P=Path(__file__).resolve().parent;O=P/'assets';s=Path(sys.argv[1]).read_text();source=Path(sys.argv[1])
def rw(a,b,n=1):
 global s
 assert s.count(a)==n,(s.count(a),a[:150])
 s=s.replace(a,b)
m=re.search(r'const PROC_META=(\{.*?\});const PROC_PAYLOAD="([^"]+)";',s);assert m
pack=json.loads(m.group(1));raw=base64.b64decode(m.group(2));assert hashlib.sha256(raw).hexdigest()==pack['packedSHA256']
gz=gzip.compress(raw,compresslevel=9,mtime=0);mesh='proc-mesh-v83-'+hashlib.sha256(gz).hexdigest()[:16]+'.raw'
(O/(mesh+'.gz')).write_bytes(gz)
asset_old=json.load(open(P/'impostors-pack-v8.json'));detail=json.load(open(P/'detail-pack-v8-final.json'))['atlas']
report=[]
def encode(old,prefix,size=None,q=88):
 im=Image.open(O/old).convert('RGBA')
 if size and im.size!=size:im=im.resize(size,Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,format='WEBP',quality=q,alpha_quality=100,exact=True,method=6);z=b.getvalue();name=prefix+'-'+hashlib.sha256(z).hexdigest()[:16]+'.webp';(O/name).write_bytes(z)
 report.append({'old':old,'file':name,'size':len(z),'dimensions':list(im.size),'sha256':hashlib.sha256(z).hexdigest()});return name
flora=encode(pack['atlas'],'proc-flora-v84',(2048,2048),90)
warm=encode(asset_old['forestWarm'],'proc-forest-warm-v84',(1920,2352),86)
cold=encode(asset_old['forestCold'],'proc-forest-cold-v84',(1920,2352),86)
dry=encode(asset_old['forestDry'],'proc-forest-dry-v84',(1920,2352),86)
tufts=encode(asset_old['tufts'],'proc-verge-v84',(768,768),89)
# Keep detail map lossless. Numeric light/normal channels must not be
# transformed by lossy colour coding or color-space conversion.
detailRaw=(O/detail).read_bytes();detailName='proc-detail-v84-'+hashlib.sha256(detailRaw).hexdigest()[:16]+'.webp';(O/detailName).write_bytes(detailRaw);report.append({'old':detail,'file':detailName,'size':len(detailRaw),'dimensions':[1024,1024],'sha256':hashlib.sha256(detailRaw).hexdigest()})
# Replace embedded mesh payload by verified compressed sidecar.
pack['atlas']=flora;pack['atlasSHA256']=hashlib.sha256((O/flora).read_bytes()).hexdigest();pack['mesh']=mesh;pack['compressedSHA256']=hashlib.sha256(gz).hexdigest()
rw(m.group(0),'const PROC_META='+json.dumps(pack,separators=(',',':'))+';const PROC_MESH='+json.dumps(mesh)+';')
# Asset names in actual loader and opt-in/default maps.
for row in report:
 old=row['old'];new=row['file']
 if old==new:continue
 assert old in s,old
 s=s.replace(old,new)
# Default on, explicit recovery off. Same predicate in asset map and runtime.
gate='new URLSearchParams(location.search).get("procTrees")==="1"'
assert s.count(gate)==3,s.count(gate)
s=s.replace(gate,'new URLSearchParams(location.search).get("procTrees")!=="0"')
rw("new URLSearchParams(location.search).get('procTrees')==='1'","new URLSearchParams(location.search).get('procTrees')!=='0'")
# Ri starts before PROC_META is initialized; embed the exact raw filename literal.
rw('...Object.values(An)];var Rs=', '...Object.values(An),...(typeof location!=="undefined"&&new URLSearchParams(location.search).get("procTrees")!=="0"?['+json.dumps(mesh)+']:[])];var Rs=')
rw('let data=null,worldHigh=new Map()','let procRaw=null,data=null,worldHigh=new Map()')
rw('const z=decodeRallyBytes(PROC_PAYLOAD),v=new DataView(z.buffer,z.byteOffset,z.byteLength);','if(!procRaw)throw Error("Proc foliage mesh is unavailable");const z=new Uint8Array(procRaw),v=new DataView(z.buffer,z.byteOffset,z.byteLength);')
rw('function build(old,typ,world){\n if(!enabled)return old;','function build(old,typ,world,raw){\n if(!enabled)return old;if(raw!==procRaw){procRaw=raw;data=null;}')
rw('e["course.json"]?.stage?.typ,worldMode),e["course.json"]?.stage?.typ,worldMode),be=compactPlants.meta','e["course.json"]?.stage?.typ,worldMode),e["course.json"]?.stage?.typ,worldMode,e[PROC_MESH]),be=compactPlants.meta')
# Verify sidecar contents before renderer can allocate buffers; cryptographic
# hash on HTTPS, length validation in decoder even without subtle.
anchor='async function Vs(r){'
rw(anchor,'''async function rallyProcAsset(n){
 let a=await kl(n);
 if(n===PROC_MESH){
  if(a.byteLength!==PROC_META.vertices*24)throw Error("Proc foliage mesh byte length mismatch");
  if(globalThis.crypto?.subtle){const d=new Uint8Array(await crypto.subtle.digest("SHA-256",a)),h=Array.from(d,x=>x.toString(16).padStart(2,"0")).join("");if(h!==PROC_META.packedSHA256)throw Error("Proc foliage mesh integrity check failed");}
 }
 return a;
}
'''+anchor)
rw('t[n]=await kl(n);r(', 't[n]=await rallyProcAsset(n);r(',n=2)
# Only an initial startup failure can trigger one retry. Preserve every other
# query and hash (stage, world spawn, storm preview, car); no mid-run reload.
rw('Gl().catch(r=>{menuMusic.sync(false);console.error(r),V("message").textContent=r.message,se("boot",!0)});})();','''Gl().catch(r=>{menuMusic.sync(false);console.error(r);
 if(RallyProcTrees.enabled&&typeof location!=="undefined"){
  try{const u=new URL(location.href);if(u.searchParams.get("procTrees")!=="0"){u.searchParams.set("procTrees","0");V("message").textContent="Vegetation fallback · retrying with previous scenery";se("boot",!0);location.replace(u.href);return;}}catch(fallbackError){console.warn("Vegetation fallback unavailable:",fallbackError.message);}
 }
 V("message").textContent=r.message;se("boot",!0)});})();''')
rw('float patch=smoothstep(.31,.72,grain);','float snowPatch=smoothstep(.31,.72,grain);')
rw('top*patch*.58','top*snowPatch*.58')
out=Path(sys.argv[2]);out.write_text(s)
report.append({'file':mesh+'.gz','size':len(gz),'rawBytes':len(raw),'sha256':hashlib.sha256(gz).hexdigest()})
result={'sourceSHA':hashlib.sha256(s.encode()).hexdigest(),'sourceBytes':out.stat().st_size,'originalV81SourceBytes':Path(P.parent.parent/'.sites-checkout/.sites-checkout/dist/rally.js').stat().st_size,'assets':report,'additionalAssetBytes':sum(x['size'] for x in report),'assetsPlusNewScriptBytes':sum(x['size'] for x in report)+out.stat().st_size,'packedRawSHA256':pack['packedSHA256'],'optOut':'?procTrees=0','upstream':pack['upstream']}
(P/'release-vegetation-manifest.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
