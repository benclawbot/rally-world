"""V142 immutable two-region pack with exact V141 White Ridge fallback.
Writes only an isolated output tree. Does not publish."""
import json,sys,re,hashlib,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
manifest=json.loads((P/'manifest.json').read_text())
proof=json.loads((P/'pack-proof.json').read_text())
white_manifest=json.loads((P/'prior-white-ridge-manifest.json').read_text())
regs=[proof['whiteRidgeRegionMetadata'],proof['redstoneRegionMetadata']]
def shape(r):
 return {'id':r['id'],'ox':r['ox'],'oz':r['oz'],'step':r['step'],'nx':r['nx'],'nz':r['nz'],'ex':r['ox']+(r['nx']-1)*r['step'],'ez':r['oz']+(r['nz']-1)*r['step'],'N':r['nx']*r['nz'],'farN':r['farCount']*2}
def patch(s,main):
 def rep(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError('Ambiguous anchor '+a[:80])
  s=s.replace(a,b,1)
 start=s.index('function installReliefV141(pack){');end=s.index('function reliefPackV141()',start)
 prev=s[start:end];assert 'White Ridge terrain pack mismatch' in prev and 'rwReliefLockedV141' in prev
 code='''// RW_REDSTONE_ACTUAL_EROSION_V142. Combined pack or exact old White Ridge,
 // selected as one immutable state before any WorldGeography.create.
 const reliefRegionsV142=Object.freeze(REGIONS);
 function checkReliefRegionV142(r,d){
   return !!r&&r.id===d.id&&r.ox===d.ox&&r.oz===d.oz&&r.step===d.step&&r.nx===d.nx&&r.nz===d.nz&&r.ex===d.ex&&r.ez===d.ez&&r.grid instanceof Int16Array&&r.grid.length===d.N&&r.far instanceof Uint32Array&&r.far.length===d.farN;
 }
 function installReliefV141(pack){
   if(rwReliefLockedV141)return false;
   if(pack!==null){
     const combined=pack?.sha256===NEW_SHA&&pack.baseSHA256===NEW_BASE;
     const old=pack?.sha256===OLD_SHA&&pack.baseSHA256===OLD_BASE;
     if(!combined&&!old||!Array.isArray(pack.regions)||pack.regions.length!==(combined?2:1)||!checkReliefRegionV142(pack.regions[0],reliefRegionsV142[0])||(combined&&!checkReliefRegionV142(pack.regions[1],reliefRegionsV142[1])))throw Error('Regional terrain pack mismatch');
   }
   rwReliefV141=pack;rwReliefLockedV141=true;return true;
 }
 '''
 for key,val in [('REGIONS',list(map(shape,regs))),('NEW_SHA',manifest['rawSHA256']),('NEW_BASE',manifest['baseSHA256']),('OLD_SHA',white_manifest['rawSHA256']),('OLD_BASE',white_manifest['baseSHA256'])]:code=code.replace(key,json.dumps(val,separators=(',',':')))
 rep(prev,code)
 rep("const r=rwReliefV141?.regions[0];if(!r||x<r.ox||z<r.oz||x>=r.ex||z>=r.ez)return 0;",
     "const rs=rwReliefV141?.regions;let r=null;if(rs){for(let i=0;i<rs.length;i++){const q=rs[i];if(x>=q.ox&&z>=q.oz&&x<q.ex&&z<q.ez){r=q;break;}}}if(!r)return 0;")
 if main:
  start=s.index('let whiteRidgeReadyV141=null;');end=s.index('const RallyWorld=(()=>{',start)
  prev=s[start:end];assert 'function whiteRidgePreloadV141()' in prev
  code='''const regionManifestV142=Object.freeze(MANIFEST);
 let whiteRidgeReadyV141=null,selectedRegionPathV142=null;
 function whiteRidgePreloadV141(){
   // Normally request one pack. Missing/corrupt combined data can retain the
   // exact prior White Ridge relief; neither available -> V140 embedded baseline.
   if(!whiteRidgeReadyV141)whiteRidgeReadyV141=(async()=>{
     const getter=(path,opts)=>globalThis.BUNDLE&&BUNDLE[path.slice(7)]!=null?ks(path.slice(7)):globalThis.fetch(path,opts);
     const now=()=>globalThis.performance?.now?.()??Date.now(),deadline=now()+6000;
     let pack=await WhiteRidgeLoaderV141.loadTerrainGzip(regionManifestV142,getter,globalThis.crypto?.subtle,()=>{},Math.max(1,Math.min(3500,deadline-now()))),choice=pack?regionManifestV142:null;
     if(!pack&&now()<deadline){pack=await WhiteRidgeLoaderV141.loadTerrainGzip(whiteRidgeManifestV141,getter,globalThis.crypto?.subtle,()=>{},Math.max(1,Math.min(2500,deadline-now())));if(pack)choice=whiteRidgeManifestV141;}
     try{
       if(!globalThis.WorldGeography.installReliefV141(pack))return globalThis.WorldGeography.reliefPackV141();
     }catch(error){console.warn('Regional terrain fallback:',error.message);globalThis.WorldGeography.installReliefV141(null);return null;}
     if(pack&&choice)selectedRegionPathV142=choice.path;
     return pack;
   })();
   return whiteRidgeReadyV141.then(pack=>{if(pack&&selectedRegionPathV142)rallyBootV85.seen(selectedRegionPathV142);return pack;});
 }
 '''.replace('MANIFEST',json.dumps(manifest,separators=(',',':')))
  rep(prev,code)
 return s
def main():
 source,dst=map(Path,sys.argv[1:]);s=source.read_text()
 assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['baseSHA256'],'expected exact V141 source; compose after applying to baseline'
 old=next(iter(set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',s))));w=(source.parent/old).read_text()
 fp=re.search(r"const fingerprint='([0-9a-f]{64})'",w).group(1);assert s.count(fp)==1 and w.count(fp)==1
 nfp=hashlib.sha256((fp+':'+manifest['rawSHA256']).encode()).hexdigest()
 nw=patch(w,False).replace(fp,nfp);name='world-geometry-worker-'+hashlib.sha256(nw.encode()).hexdigest()[:16]+'.js'
 ns=patch(s,True).replace(fp,nfp).replace(old,name)
 d=dst/'dist';d.mkdir(parents=True,exist_ok=True);(d/'rally.js').write_text(ns);(d/name).write_text(nw)
 for f in source.parent.iterdir():
  if f.name in ('rally.js','assets') or f.name==old:continue
  if not (d/f.name).exists():(d/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 (d/'assets/world').mkdir(parents=True,exist_ok=True)
 for f in (source.parent/'assets').iterdir():
  if f.name!='world' and not (d/'assets'/f.name).exists():(d/'assets'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 for f in (source.parent/'assets/world').iterdir():
  if not (d/'assets/world'/f.name).exists():(d/'assets/world'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
 shutil.copy2(P/'heightfield-white-ridge-redstone-v142.bin.gz',d/manifest['path'])
 print(name,manifest)
if __name__=='__main__':main()
