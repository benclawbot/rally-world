#!/usr/bin/env python3
"""Apply independent V143 roadside kit and optional Dhrontal vineyard layer.
Pass exact baseline or composed V142-derived source. Does not publish or touch input.
Both runtime and stage worker receive same builder replacements. OSM assets remain
separate ODbL. Can select roadside, osm, or both to avoid shipping weaker pilots.
"""
from pathlib import Path
import argparse,hashlib,json,re,shutil
HERE=Path(__file__).resolve().parent

OSM_HELPER=""" // RW_OSM_VINEYARD_V143: separable ODbL derived layer; only the mapped
 // pilot stage and valid authenticated source participate. Polygon edges,
 // not arbitrary world grid, constrain planting; direction is inferred.
 const osmLayerV143=data.osmVineyardV143;
 const osmPolygonsV143=(stage.id==='germany-ss17'&&osmLayerV143?.stage===stage.id&&osmLayerV143.version===1&&
  Array.isArray(osmLayerV143.origin)&&osmLayerV143.origin[0]===data.origin?.[0]&&osmLayerV143.origin[1]===data.origin?.[1]&&
  Array.isArray(osmLayerV143.vineyards)&&osmLayerV143.vineyards.length>0&&osmLayerV143.vineyards.length<=160&&
  osmLayerV143.vineyards.every(p=>Number.isSafeInteger(p.way)&&Number.isFinite(p.axis)&&p.axis>=0&&p.axis<=Math.PI&&Number.isFinite(p.area)&&p.area>50&&p.area<2000000&&
   Array.isArray(p.bbox)&&p.bbox.length===4&&p.bbox.every(v=>Number.isFinite(v)&&Math.abs(v)<100000)&&
   Array.isArray(p.ring)&&p.ring.length>=3&&p.ring.length<=1024&&p.ring.every(v=>Array.isArray(v)&&v.length===2&&v.every(x=>Number.isFinite(x)&&Math.abs(x)<100000))))
  ?osmLayerV143.vineyards:null;
 function mappedVineyardV143(x,y){
  if(!osmPolygonsV143)return null;
  for(const p of osmPolygonsV143){
   if(x<p.bbox[0]||x>p.bbox[2]||y<p.bbox[1]||y>p.bbox[3])continue;
   let inside=false;
   for(let i=0,j=p.ring.length-1;i<p.ring.length;j=i++){
    const a=p.ring[i],b=p.ring[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inside=!inside;
   }
   if(inside)return p;
  }return null;
 }
"""
def replace(s,a,b):
 n=s.count(a)
 if n!=1:raise ValueError(f'Expected one anchor {a[:120]!r}; got {n}')
 return s.replace(a,b,1)
def patch_builder(s,useRoad,useOsm):
 if useOsm:
  s=replace(s," let agricultureV138={vinePlots:0,vines:0,olivePlots:0,olives:0,postCount:0,minClearance:999,maxSeatError:0,plotStations:[]};",OSM_HELPER+" let agricultureV138={vinePlots:0,vines:0,olivePlots:0,olives:0,postCount:0,minClearance:999,maxSeatError:0,plotStations:[],...(osmPolygonsV143?{mappedVineyardV143:true,mappedVineyardIds:[],mappedPlantCount:0}: {})};")
  s=replace(s,"  function candidate(x,y,r,angle){\n   const tile=","  function candidate(x,y,r,angle,polygon=null){\n   if(polygon&&[ [x,y],[x-r,y],[x+r,y],[x,y-r],[x,y+r] ].some(p=>mappedVineyardV143(...p)?.way!==polygon.way))return null;\n   const tile=")
  s=replace(s,"if(!lc||lc.crop<.82||lc.tree>.12||lc.water>.04||!q","if(!lc||(!polygon&&(lc.crop<.82||lc.tree>.12))||lc.water>.04||!q")
  s=replace(s,"if(!lc||lc.crop<.84||lc.tree>.12||lc.water>.04)continue;","if(!lc||(!osmPolygonsV143&&(lc.crop<.84||lc.tree>.12))||lc.water>.04)continue;")
  s=replace(s,"   const axis=(((a*17+b*31)%4+4)%4)*Math.PI*.25;\n   plots.push({tile,x,y,axis,st:q.index-50,rand:hillHash(a+813,b-197)});","   const polygon=osmPolygonsV143?mappedVineyardV143(x,y):null;\n   if(osmPolygonsV143&&!polygon)continue;\n   const axis=polygon?polygon.axis:(((a*17+b*31)%4+4)%4)*Math.PI*.25;\n   plots.push({tile,x,y,axis,polygon,st:q.index-50,rand:hillHash(a+813,b-197)});")
  s=replace(s,"  plots.sort((a,b)=>a.st-b.st||a.rand-b.rand);", """  if(osmPolygonsV143){
   // Narrow real hillside parcels are frequently smaller than a 64 m
   // WorldCover tile. Sample deterministic interior plot candidates in
   // the actual polygons; the exact source polygon still protects all
   // individual stems. Actual OSM land-use wins over coarser raster
   // crop classification, but water/terrain/tree occupancy stay guarded.
   for(const polygon of osmPolygonsV143){
    const bb=polygon.bbox,step=Math.max(12,Math.sqrt(Math.max(1,polygon.area)/160));let local=[];
    for(let y=bb[1]+step*.5;y<bb[3];y+=step)for(let x=bb[0]+step*.5;x<bb[2];x+=step){
     if(mappedVineyardV143(x,y)?.way!==polygon.way)continue;
     const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64))),lc=landAt(x,y),q=near(x,y,agriReach);
     if(!tile||tile.n<2||!lc||lc.water>.04||!q||q.d<q.row[5]+17||q.d>agriMax)continue;
     const ch=terrain.height(x,y,q),slope=Math.hypot(terrain.height(x+4,y,q)-ch,terrain.height(x,y+4,q)-ch)/4;
     if(!Number.isFinite(slope)||slope>.77)continue;
     local.push({tile,x,y,axis:polygon.axis,polygon,st:q.index-50,rand:hillHash(Math.round(x),Math.round(y)),near:q.d});
    }
    local.sort((a,b)=>a.near-b.near||a.rand-b.rand);plots.push(...local.slice(0,24));
   }
  }
  plots.sort((a,b)=>a.st-b.st||((a.near??999)-(b.near??999))||a.rand-b.rand);""")
  s=replace(s,"const rowCount=wineStage?7:4,alongCount=wineStage?10:4,spacing=wineStage?3.2:7.0,alongPitch=wineStage?2.25:7.0;","const rowCount=f.polygon?7:wineStage?7:4,alongCount=f.polygon?12:wineStage?10:4,spacing=wineStage?3.2:7.0,alongPitch=wineStage?2.25:7.0;")
  s=replace(s,"if(ready.length<(wineStage?22:7))continue;","if(ready.length<(f.polygon?18:wineStage?22:7))continue;")
  s=replace(s,"     const p=candidate(x,y,wineStage?.78:2.45,angle);if(p)ready.push({p,j,i});","     const p=candidate(x,y,wineStage?.78:2.45,angle,f.polygon);if(p)ready.push({p,j,i});")
  s=replace(s,"   previous=f.st;accepted.push(f);agricultureV138.plotStations.push(f.st);","   previous=f.st;accepted.push(f);agricultureV138.plotStations.push(f.st);if(f.polygon)agricultureV138.mappedVineyardIds.push(f.polygon.way);")
  s=replace(s,"agricultureV138.vines++;rowPlanted.set","agricultureV138.vines++;if(f.polygon)agricultureV138.mappedPlantCount++;rowPlanted.set")
  s=replace(s,"     const p=candidate(x,y,.20,f.axis);if(!p)continue;","     const p=candidate(x,y,.20,f.axis,f.polygon);if(!p)continue;")
 if useRoad:
  s=replace(s," const groves=group.map(g=>g.length/12),grove=", (HERE/'roadside-kit-v143.js').read_text()+"\n const groves=group.map(g=>g.length/12),grove=")
  s=replace(s,"mappedSettlementsV138,agricultureV138}};","mappedSettlementsV138,agricultureV138,roadsideKitV143}};")
 return s
def patch_runtime(s,workerOld,workerNew,useOsm):
 if useOsm:
  s=replace(s,"  const results=await Promise.allSettled([route,houses,visuals,cover,finer]);","  const osm=stage.id==='germany-ss17'?sidecarV137(stage,'assets/full-wrc-v143-osm/manifest.json','Mapped vineyard boundaries'):null;\n  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm]);")
  s=replace(s,"const [payload,house,visualTerrain,landCover,visualTerrainHighRes]=results.map","const [payload,house,visualTerrain,landCover,visualTerrainHighRes,osmVineyardV143]=results.map")
  s=replace(s,"  if(landCover)payload.landCover=landCover;\n  let assets;","  if(landCover)payload.landCover=landCover;\n  if(osmVineyardV143)payload.osmVineyardV143=osmVineyardV143;\n  let assets;")
 if s.count(workerOld)<2:raise ValueError('stage worker references missing')
 return s.replace(workerOld,workerNew)
def patch_html(s):
 old='</a> · <a href="assets/stage-tour/LIDAR-SOURCES.txt" target="_blank" rel="noopener">Terrain data</a>'
 new=old+' · <a href="assets/full-wrc-v143-osm/ATTRIBUTION.txt" target="_blank" rel="noopener">Dhrontal scenery: © OpenStreetMap contributors (ODbL)</a>'
 s=replace(s,old,new)
 # The attribution is in both the existing credits and the WRC menu.
 s=replace(s,'<p id="rally-data-note" hidden></p>','<p id="rally-data-note" hidden></p><small style="font-size:10px;color:#bac5c9;line-height:1.2"><a href="assets/full-wrc-v143-osm/ATTRIBUTION.txt" target="_blank" rel="noopener" style="color:inherit">Dhrontal scenery: © OpenStreetMap contributors (ODbL)</a></small>')
 return s
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path);p.add_argument('--roadside',action='store_true');p.add_argument('--osm',action='store_true');p.add_argument('--worker',default='full-wrc-stage-worker-v143.js');a=p.parse_args();assert a.roadside or a.osm
 d=a.out/'dist';d.mkdir(parents=True,exist_ok=True);s=(a.base/'dist/rally.js').read_text();old=re.search(r"new URL\('(full-wrc-stage-worker-v\d+\.js)',location.href\)",s)[1];w=(a.base/'dist'/old).read_text();sw=patch_builder(w,a.roadside,a.osm);s=patch_runtime(patch_builder(s,a.roadside,a.osm),old,a.worker,a.osm)
 (d/'rally.js').write_text(s);(d/a.worker).write_text(sw)
 for f in (a.base/'dist').iterdir():
  if f.name in ['rally.js',a.worker,'assets','index.html']:continue
  dest=d/f.name
  if not dest.exists():dest.symlink_to(f.resolve(),target_is_directory=f.is_dir())
 (d/'assets').mkdir(exist_ok=True)
 for f in (a.base/'dist/assets').iterdir():
  if f.name=='full-wrc-v143-osm' and a.osm:continue
  dest=d/'assets'/f.name
  if not dest.exists():dest.symlink_to(f.resolve(),target_is_directory=f.is_dir())
 html=(a.base/'dist/index.html').read_text()
 if a.osm:
  shutil.copytree(HERE/'assets/full-wrc-v143-osm',d/'assets/full-wrc-v143-osm',dirs_exist_ok=True)
  html=patch_html(html)
 (d/'index.html').write_text(html)
 print('runtime',hashlib.sha256((d/'rally.js').read_bytes()).hexdigest(),'worker',a.worker,hashlib.sha256((d/a.worker).read_bytes()).hexdigest())
if __name__=='__main__':main()
