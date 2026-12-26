#!/usr/bin/env python3
"""Install isolated shared V81 volume renderer after tornado + haboob modules.
Prototype URL ?mode=world&extremeV81=1. Default original storm path unchanged.
"""
from pathlib import Path
import sys,hashlib
if len(sys.argv)!=3:raise SystemExit(__doc__)
src,out=map(Path,sys.argv[1:])
if src.resolve()==out.resolve():raise SystemExit('isolated output only')
s=src.read_text()
base=Path(__file__).resolve().parent
def rep(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError(f'anchor count {s.count(a)}: {a[:100]}')
 s=s.replace(a,b,1)
for name in ('globalThis.RallyExtremeTornadoV81=','globalThis.RallyExtremeHaboobV81='):
 if name not in s:raise RuntimeError('Install both storm field modules first')
rep('function Hs(r,e){',(base/'extreme-volume.js').read_text()+'\nfunction Hs(r,e){')
rep('...(worldMode?["npcAtlas"]:[])],h=(x,L,E)=>{','...(worldMode?["npcAtlas"]:[])],extremeVolume=worldMode&&new URLSearchParams(typeof location!=="undefined"?location.search:"").get("extremeV81")==="1"?RallyExtremeSharedV81.create(t,e["course.json"].world,l||lowOptics,hdr,c.indexOf("sceneDepth"),c.indexOf("probeScratch")):null,h=(x,L,E)=>{')
rep('E=RallyWorldExtreme.shade(x,RallyWorldWeather.shade(x,globalThis.WorldLake.shade(x,globalThis.WorldRender.shade(x,E))),false,l);','E=RallyWorldWeather.shade(x,globalThis.WorldLake.shade(x,globalThis.WorldRender.shade(x,E)));if(!extremeVolume)E=RallyWorldExtreme.shade(x,E,false,l);')
rep('if(rwTornado.w>.001||rwHaboob.w>.001)c=extremeAtmosphere(c,eye.xyz,normalize(ray),d);','${extremeVolume?"":"if(rwTornado.w>.001||rwHaboob.w>.001)c=extremeAtmosphere(c,eye.xyz,normalize(ray),d);"}')
rep('return{resize:Z,use:de,filter:ht,bindOpticsDepth(){','return{resize:Z,use:de,filter:ht,resolveScene:resolve,get sceneFramebuffer(){return P},get sceneColor(){return R},get sceneDepth(){return depthMap},get sceneWidth(){return N},get sceneHeight(){return z},bindOpticsDepth(){')
rep('exterior.paint(x,solar.matrix,cut||!je?.chase);damageFX.draw(x,cut);','exterior.paint(x,solar.matrix,cut||!je?.chase);if(extremeVolume)extremeVolume.draw(x,Nn,UnC.sceneColor,cut);damageFX.draw(x,cut);')
rep('It.use();kn(x,x.world,0);damageFX.draw(x,cut);','It.use();kn(x,x.world,0);if(extremeVolume)extremeVolume.draw(x,It,UnC.sceneColor,cut);damageFX.draw(x,cut);')
rep('damageFX:damageFX.stats,airWeather:airWeather.stats,...(worldRender?', 'damageFX:damageFX.stats,airWeather:airWeather.stats,...(extremeVolume?{extremeVolume:extremeVolume.stats}:{}),...(worldRender?')
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s);print(hashlib.sha256(out.read_bytes()).hexdigest(),out)
