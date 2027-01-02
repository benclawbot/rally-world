#!/usr/bin/env python3
"""Bounded Oittila visual canopy stand-height pilot. Can compose on baseline
V142 or verified V143 roadside/OSM candidate. Original tree raw positions and
colliders are never modified. Root may stage after first release.
"""
from pathlib import Path
import sys,re,shutil,hashlib
HERE=Path(__file__).resolve().parent
def rep(s,a,b):
 if s.count(a)!=1:raise ValueError('anchor '+a[:110]+' count '+str(s.count(a)))
 return s.replace(a,b,1)
def builder(s):
 anchor=' const earth=new Float32Array(floats);ofs=0;for(const p of parts){earth.set(p,ofs);ofs+=p.length;}'
 s=rep(s,anchor,(HERE/'canopy-targets-v143.js').read_text()+'\n'+anchor)
 s=rep(s,'"grove.raw":grove.buffer,fullWrcStats:{','"grove.raw":grove.buffer,...(canopyTargetsV143?{canopyTargetsV143}:{}),fullWrcStats:{')
 s=rep(s,'refinedDSMCells:fineOuter.size,mappedSettlementsV138,agricultureV138','refinedDSMCells:fineOuter.size,...(canopyStatsV143?{canopyStatsV143}:{}),mappedSettlementsV138,agricultureV138')
 return s
def runtime(s,old,new):
 if 'route,houses,visuals,cover,finer,osm]' in s:
  s=rep(s,'  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm]);','  const canopy=stage.id==="finland-ss02"?sidecarV137(stage,"assets/full-wrc-v143-canopy/manifest.json","Canopy stand-height estimates"):null;\n  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm,canopy]);')
  s=rep(s,'visualTerrainHighRes,osmVineyardV143]=results.map','visualTerrainHighRes,osmVineyardV143,canopyV143]=results.map')
 else:
  s=rep(s,'  const results=await Promise.allSettled([route,houses,visuals,cover,finer]);','  const canopy=stage.id==="finland-ss02"?sidecarV137(stage,"assets/full-wrc-v143-canopy/manifest.json","Canopy stand-height estimates"):null;\n  const results=await Promise.allSettled([route,houses,visuals,cover,finer,canopy]);')
  s=rep(s,'visualTerrainHighRes]=results.map','visualTerrainHighRes,canopyV143]=results.map')
 s=rep(s,'  let assets;\n  if(typeof Worker===\'function\'','  if(canopyV143)payload.canopyV143=canopyV143;\n  let assets;\n  if(typeof Worker===\'function\'')
 s=s.replace(old,new)
 s=rep(s,'function Hs(r,e){',(HERE/'canopy-visual-v143.js').read_text()+'\nfunction Hs(r,e){')
 s=rep(s,'let Dn=new Float32Array(e["grove.raw"]),Je=[],Rt=0;', 'let Dn=canopyVisualGroveV143(e,be,Ke),Je=[],Rt=0;if(Dn.buffer!==e["grove.raw"])RallyStage.setVisualGroveV143(e["course.json"],Dn.buffer);')
 s=rep(s,'function prepareBackdrop(a){','function setVisualGroveV143(c,raw){const a=cineSceneAssets.get(c);if(a){cineSceneAssets.set(c,{...a,"grove.raw":raw});cineCoverCache.delete(c);}}\nfunction prepareBackdrop(a){')
 s=rep(s,'insideLandscape,prepareLandscape,drawLandscape,plantPages,compactTreeMeshes:','insideLandscape,prepareLandscape,drawLandscape,plantPages,setVisualGroveV143,compactTreeMeshes:')
 return s
def main():
 base,out=map(Path,sys.argv[1:3]);d=out/'dist';d.mkdir(parents=True,exist_ok=True);s=(base/'dist/rally.js').read_text();old=re.search(r"new URL\('(full-wrc-stage-worker-v[^']+\.js)',location.href\)",s)[1];new=sys.argv[3] if len(sys.argv)>3 else 'full-wrc-stage-worker-v143.js'
 w=builder((base/'dist'/old).read_text());s=runtime(builder(s),old,new);(d/'rally.js').write_text(s);(d/new).write_text(w)
 for f in (base/'dist').iterdir():
  if f.name in ['rally.js',new,'assets','index.html']:continue
  p=d/f.name
  if not p.exists():p.symlink_to(f.resolve(),target_is_directory=f.is_dir())
 (d/'assets').mkdir(exist_ok=True)
 for f in (base/'dist/assets').iterdir():
  if f.name=='full-wrc-v143-canopy':continue
  p=d/'assets'/f.name
  if not p.exists():p.symlink_to(f.resolve(),target_is_directory=f.is_dir())
 shutil.copytree(HERE/'assets/full-wrc-v143-canopy',d/'assets/full-wrc-v143-canopy',dirs_exist_ok=True)
 html=(base/'dist/index.html').read_text();old='</a> · <a href="assets/stage-tour/LIDAR-SOURCES.txt" target="_blank" rel="noopener">Terrain data</a>'
 html=rep(html,old,old+' · <a href="assets/full-wrc-v143-canopy/ATTRIBUTION.txt" target="_blank" rel="noopener">Oittila canopy heights: Meta / WRI (CC BY 4.0)</a>')
 html=rep(html,'<p id="rally-data-note" hidden></p>','<p id="rally-data-note" hidden></p><small style="font-size:10px;color:#bac5c9"><a href="assets/full-wrc-v143-canopy/ATTRIBUTION.txt" target="_blank" rel="noopener" style="color:inherit">Oittila canopy: Meta / WRI CC BY 4.0</a></small>')
 (d/'index.html').write_text(html);print(hashlib.sha256((d/'rally.js').read_bytes()).hexdigest(),hashlib.sha256((d/new).read_bytes()).hexdigest())
if __name__=='__main__':main()
