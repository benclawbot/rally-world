"""V141 White Ridge prototype, standalone gzip and immutable main/worker state.
Does NOT modify any input or publish. Highland remains embedded."""
import json,sys,re,hashlib,os,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;manifest=json.loads((P/'manifest.json').read_text()); data=json.loads((P/'heightfield-pilot.json').read_text()); m=data['meta']
def patch(s,main):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n!=1:raise ValueError(f'Expected one {a[:80]!r}, got {n}')
  s=s.replace(a,b,1)
 # Worker accepts exactly one pack already authenticated in main, or null.
 # Lock as soon as any geography is created. Early access hard-falls back,
 # never allows late switching or stale physics/renderer caches.
 # Strict region id, extents, array sizes and exact payload token.
 code=f"""
 // RW_WHITE_RIDGE_ACTUAL_EROSION_V141. State is selected BEFORE first world.
 let rwReliefV141=null,rwReliefLockedV141=false;
 function installReliefV141(pack){{
   if(rwReliefLockedV141)return false;
   if(pack!==null){{
     const r=pack?.regions?.[0];
     if(pack?.sha256!=={json.dumps(manifest['rawSHA256'])}||pack.baseSHA256!=={json.dumps(manifest['baseSHA256'])}||pack.regions.length!==1||r.id!=='white-ridge'||r.ox!=={m['ox']}||r.oz!=={m['oz']}||r.step!=={m['step']}||r.nx!=={m['nx']}||r.nz!=={m['nz']}||r.ex!=={m['ox']+(m['nx']-1)*m['step']}||r.ez!=={m['oz']+(m['nz']-1)*m['step']}||!(r.grid instanceof Int16Array)||r.grid.length!=={m['N']}||!(r.far instanceof Uint32Array)||r.far.length!=={data['farUpdatedNodes']*2})throw Error('White Ridge terrain pack mismatch');
   }}
   rwReliefV141=pack;rwReliefLockedV141=true;return true;
 }}
 function reliefPackV141(){{rwReliefLockedV141=true;return rwReliefV141;}}
 function worldReliefV141Sample(x,z){{
   const r=rwReliefV141?.regions[0];if(!r||x<r.ox||z<r.oz||x>=r.ex||z>=r.ez)return 0;
   const u=(x-r.ox)/r.step,v=(z-r.oz)/r.step,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*r.nx+i,g=r.grid;
   return ((g[k]+(g[k+1]-g[k])*a)*(1-b)+(g[k+r.nx]+(g[k+r.nx+1]-g[k+r.nx])*a)*b)/16;
 }}
 """
 rep('function worldErosionV115Sample(x,z){',code+'function worldErosionV115Sample(x,z){')
 rep('function erosionDeltaV115(x,z){return seed===61?worldErosionV115Sample(x,z)+worldReliefV140Sample(x,z):0;}','function erosionDeltaV115(x,z){return seed===61?worldErosionV115Sample(x,z)+worldReliefV140Sample(x,z)+worldReliefV141Sample(x,z):0;}')
 rep('function create(seed=61){','function create(seed=61){rwReliefLockedV141=true;')
 rep('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};','return {create,drawMap,loadMapTerrain,terrainColor,SURFACES,installReliefV141,reliefPackV141};')
 if main:
  # Existing loader is scoped, no new fetch/asset dependency outside boot.
  loader=(P/'terrain-sidecar.mjs').read_text().replace('export ','')
  loader='const WhiteRidgeLoaderV141=(()=>{\n'+loader+'\nreturn {loadTerrainGzip,applyFarTerrain};})();\n'
  loader+=f"""
 const whiteRidgeManifestV141=Object.freeze({json.dumps(manifest,separators=(',',':'))});
 let whiteRidgeReadyV141=null;
 function whiteRidgePreloadV141(){{
   // One boot decision across asset retries; no switch after terrain creation.
   if(!whiteRidgeReadyV141)whiteRidgeReadyV141=(async()=>{{
    const pack=await WhiteRidgeLoaderV141.loadTerrainGzip(whiteRidgeManifestV141,(path,opts)=>globalThis.BUNDLE&&BUNDLE[path.slice(7)]!=null?ks(path.slice(7)):globalThis.fetch(path,opts),globalThis.crypto?.subtle,()=>{{}},3500);
    try{{if(!globalThis.WorldGeography.installReliefV141(pack))return globalThis.WorldGeography.reliefPackV141();}}
    catch(error){{console.warn('White Ridge terrain fallback:',error.message);globalThis.WorldGeography.installReliefV141(null);return null;}}
    if(pack)rallyBootV85.seen(whiteRidgeManifestV141.path);
    return pack;
   }})();
   return whiteRidgeReadyV141.then(pack=>{{if(pack)rallyBootV85.seen(whiteRidgeManifestV141.path);return pack;}});
 }}
 """
  rep('const RallyWorld=(()=>{',loader+'const RallyWorld=(()=>{')
  rep("if(!residentCourseV95)rallyBootV85.begin();\n let e=0,total=0,t={},world=RallyWorld.enabled(),", "if(!residentCourseV95)rallyBootV85.begin();\n if(RallyWorld.enabled()){await whiteRidgePreloadV141();boot?.check();}\n let e=0,total=0,t={},world=RallyWorld.enabled(),")
  rep('out[k+1]=relief[i+5];}return out;}','out[k+1]=relief[i+5];}return WhiteRidgeLoaderV141.applyFarTerrain(globalThis.WorldGeography.reliefPackV141(),out);}')
  rep("worker.postMessage({type:'init',seed,assets,event,roadWireV98});","worker.postMessage({type:'init',seed,assets,event,roadWireV98,reliefV141:globalThis.WorldGeography.reliefPackV141()});")
  rep("if(msg.fingerprint!==fingerprint||(roadWireV98&&msg.roadWireV98!==roadWireV98))","if(msg.fingerprint!==fingerprint||(roadWireV98&&msg.roadWireV98!==roadWireV98)||msg.reliefSHA141!==(globalThis.WorldGeography.reliefPackV141()?.sha256||null))")
 else:
  rep("if(msg.type==='init'){world=root.WorldGeography.create(msg.seed);","if(msg.type==='init'){if(!root.WorldGeography.installReliefV141(msg.reliefV141??null))throw Error('Terrain worker already initialized');world=root.WorldGeography.create(msg.seed);")
  rep("root.postMessage({type:'ready',fingerprint,roadWireV98:wire});","root.postMessage({type:'ready',fingerprint,roadWireV98:wire,reliefSHA141:root.WorldGeography.reliefPackV141()?.sha256||null});")
 return s
def main():
 source,dst=map(Path,sys.argv[1:]);s=source.read_text();old=next(iter(set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',s))));w=(source.parent/old).read_text()
 fp=re.search(r"const fingerprint='([0-9a-f]{64})'",w).group(1)
 assert s.count(fp)==1 and w.count(fp)==1
 nfp=hashlib.sha256((fp+':'+manifest['rawSHA256']).encode()).hexdigest()
 nw=patch(w,False).replace(fp,nfp);name='world-geometry-worker-'+hashlib.sha256(nw.encode()).hexdigest()[:16]+'.js'
 ns=patch(s,True).replace(fp,nfp).replace(old,name)
 d=dst/'dist';d.mkdir(parents=True,exist_ok=True)
 (d/'rally.js').write_text(ns);(d/name).write_text(nw)
 # Link/copy all existing assets, and add new sidecar only in isolated tree.
 for f in source.parent.iterdir():
  if f.name in ('rally.js','assets') or f.name==old:continue
  if not (d/f.name).exists():(d/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 (d/'assets/world').mkdir(parents=True,exist_ok=True)
 for f in (source.parent/'assets').iterdir():
  if f.name!='world' and not (d/'assets'/f.name).exists():(d/'assets'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 for f in (source.parent/'assets/world').iterdir():
  if not (d/'assets/world'/f.name).exists():(d/'assets/world'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 shutil.copy2(P/'heightfield-white-ridge-v141.bin.gz',d/manifest['path'])
 print(name,manifest)
if __name__=='__main__':main()
