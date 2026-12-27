"""Render actual before/after WorldGeography canvas code at two canvas display sizes.
This is isolated native 2D-canvas rendering, not the full game chrome.
Gameplay agent's full native game screenshots supply integration verification.
"""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(sys.argv[1]);after=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
lead="(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WorldGeography=api;}"
tail='return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};'
def geography(source):
 s=source.read_text();i=s.index(lead);j=s.index(tail,i);return s[i:s.index('});',j)+3]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-extensions'])
 errors=[]
 for name,p in [('before',base),('after',after)]:
  src=geography(p/'rally.js')
  tex=(p/'assets/world'/('map-terrain-61.webp' if name=='before' else 'map-atlas-61-v89.webp')).read_bytes()
  uri='data:image/webp;base64,'+base64.b64encode(tex).decode()
  for vw,vh,cw in [(1440,900,1280),(800,450,560)]:
   c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=1);page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.set_content(f'<html><style>html,body{{padding:0;margin:0;background:#131f2a;height:100%;display:grid;place-items:center}}canvas{{display:block;width:{cw}px;height:auto;aspect-ratio:16/9}}</style><canvas id="atlas" width="1280" height="720"></canvas></html>')
   page.add_script_tag(content=src)
   result=page.evaluate("""async ({uri,rev})=>{
    const canvas=document.querySelector('canvas'),world=WorldGeography.create(61),img=new Image();img.src=uri;await img.decode();
    const t=performance.now();WorldGeography.drawMap(canvas,world,{terrainImage:img,selected:{x:0,z:0},view:{u:0,v:0,size:1}});
    const first=performance.now()-t;let ms=[];
    for(let i=0;i<8;i++){const t=performance.now();WorldGeography.drawMap(canvas,world,{terrainImage:img,selected:{x:i*3,z:0},view:{u:0,v:0,size:1}});ms.push(performance.now()-t)}
    window.__mapRender=(view)=>WorldGeography.drawMap(canvas,world,{terrainImage:img,selected:{x:0,z:0},view});
    return {first,ms,rect:canvas.getBoundingClientRect().toJSON()};
   }""",{'uri':uri,'rev':name})
   tag=f'{name}-{vw}x{vh}'
   page.locator('#atlas').screenshot(path=str(out/(tag+'.png')))
   if name=='after':page.evaluate("window.__mapRender({u:.38,v:.28,size:.25})");page.locator('#atlas').screenshot(path=str(out/(tag+'-zoom4.png')))
   print(tag,json.dumps(result),flush=True);c.close()
 b.close()
 if errors:raise RuntimeError(errors)
