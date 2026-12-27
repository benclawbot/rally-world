"""Install V89 map-only art and vector renderer, preserving all coordinate contracts.
Usage: python install.py /path/to/checkout/dist/rally.js
Copies one 2304x1296 WebP into sibling assets/world. No world topology changes.
"""
from pathlib import Path
import shutil,sys
p=Path(sys.argv[1]);here=Path(__file__).parent
s=p.read_text()
assert 'const atlasMapCache=new WeakMap()' not in s
a=s.index("function drawMap(canvas,world,{terrainImage=null,selected=null}={}){")
b=s.index('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',a)
assert 'return canvas}' in s[a:b] and b-a<4000
s=s[:a]+(here/'cartography.js').read_text()+"\nfunction drawMap(canvas,world,options){return paintMapV89(canvas,world,options);}\n"+s[b:]
def once(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new)
once("function loadMapTerrain(url='assets/world/map-terrain-61.webp')","function loadMapTerrain(url='assets/world/map-atlas-61-v89.webp')")
once("const map=url('assets/world/map-terrain-61.webp');","const map=url('assets/world/map-atlas-61-v89.webp');")
# Preserve viewport math, but apply it before drawing (crisp zoom labels/road vectors).
once('WorldGeography.drawMap(canvas,w,{selected:cursor,terrainImage});','WorldGeography.drawMap(canvas,w,{selected:cursor,terrainImage,view:viewport()});')
once('const p=w.worldToMap(x,z),a=p.u*canvas.width,b=p.v*canvas.height;if(p.u<0||p.u>1||p.v<0||p.v>1)return;','const p=w.worldToMap(x,z),v=viewport(),u=(p.u-v.u)/v.size,zp=(p.v-v.v)/v.size,a=u*canvas.width,b=zp*canvas.height;if(u<0||u>1||zp<0||zp>1)return;')
once('  if(zoom>1){const r=viewport(),ctx=canvas.getContext("2d"),ww=canvas.width,hh=canvas.height;ctx.drawImage(canvas,r.u*ww,r.v*hh,r.size*ww,r.size*hh,0,0,ww,hh);}\n','')
p.write_text(s)
target=p.parent/'assets/world/map-atlas-61-v89.webp';target.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(here/'map-atlas-61-v89.webp',target)
