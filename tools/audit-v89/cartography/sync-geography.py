"""Optional source-of-truth sync for tools/world/geography.js; game bundle
installer remains install.py. Worker geometry is unaffected by 2D functions.
"""
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text();src=(Path(__file__).parent/'cartography.js').read_text()
assert 'const atlasMapCache=new WeakMap()' not in s
a=s.index("function drawMap(canvas,world,{terrainImage=null,selected=null}={}){")
b=s.index('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',a)
assert 'return canvas}' in s[a:b] and b-a<4000
s=s[:a]+src+"\nfunction drawMap(canvas,world,options){return paintMapV89(canvas,world,options);}\n"+s[b:]
old="function loadMapTerrain(url='assets/world/map-terrain-61.webp')"
assert s.count(old)==1
p.write_text(s.replace(old,"function loadMapTerrain(url='assets/world/map-atlas-61-v89.webp')"))
