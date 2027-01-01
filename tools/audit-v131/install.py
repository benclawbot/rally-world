from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
anchor='function prepareBackdrop(a){'
assert s.count(anchor)==1
s=s.replace(anchor,Path(__file__).with_name('apron.js').read_text()+'\n'+anchor)
anchor='stageStoryV113(a);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n stageTerrainApronV131(a);')
anchor='for(let i=first;i<last;i+=512){\n    const end=Math.min(i+512,last);'
assert s.count(anchor)==1
s=s.replace(anchor,'const pageSizeV131=row[8]===131?4096:512;\n   for(let i=first;i<last;i+=pageSizeV131){\n    const end=Math.min(i+pageSizeV131,last);')
anchor='pages.push([i,end,x0,y0,z0,x1,y1,z1]);'
assert s.count(anchor)==1
s=s.replace(anchor,'pages.push([i,end,x0,y0,z0,x1,y1,z1,row[8]===131]);')
anchor='let road=landscape.road,land=landscape.land,readyPlants=null;'
assert s.count(anchor)==1
s=s.replace(anchor,'let road=landscape.road,land=E===0?landscape.land:stageNoApronLandV131,readyPlants=null;')
anchor='const landscape=RallyStage.landscapePages(e["earth.raw"],e["ranges.json"]),'
assert s.count(anchor)==1
s=s.replace(anchor,'const landscape=RallyStage.landscapePages(e["earth.raw"],e["ranges.json"]),stageNoApronLandV131=landscape.land.filter(page=>!page[8]),')
anchor='drawLandscape(terrainPages.land,planes,draw);'
assert s.count(anchor)==1
s=s.replace(anchor,'drawLandscape(terrainPages.land.filter(page=>!page[8]),planes,draw);')
Path(sys.argv[2]).write_text(s)
