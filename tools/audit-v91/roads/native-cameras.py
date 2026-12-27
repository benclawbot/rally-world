"""Actual native game camera captures on the three largest measured cut
locations. Uses direct legitimate world entry, game controls and real map UI."""
import json,threading,traceback,time,sys
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
repo=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True);scenes=json.loads(Path(sys.argv[3]).read_text())
class Server(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Server,directory=str(repo/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start()
result=[]
FLAG=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-extensions','--mute-audio']
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=FLAG)
 for i,t in enumerate(scenes):
  c=b.new_context(viewport={'width':960,'height':540},device_scale_factor=1,service_workers='block');page=c.new_page();page.set_default_timeout(120000)
  errors=[];fail=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('requestfailed',lambda r:fail.append([r.url,r.failure]))
  try:
   u=f"http://127.0.0.1:{server.server_port}/?mode=world&x={t['x']}&z={t['z']}&start=1&qa=1&graphics=high&car=works&view=chase"
   start=time.monotonic();page.goto(u,wait_until='domcontentloaded',timeout=120000)
   page.wait_for_function('()=>!!window.stageTest',timeout=160000,polling=200);page.wait_for_timeout(450)
   state=page.evaluate("""()=>{const t=stageTest.run,w=t.c.world,p=t.c.pose,r=w.nearestRoad(p.x,p.y);return {p,roads:w.edges.length,nodes:w.nodes.length,dead:w.nodes.filter(n=>n.links.length===1).length,onConnector:!!r?.edge?.v91Connector,edge:r?.edgeId,roadDistance:r?.distance,worldDistance:t.worldDistance,hits:t.hits,speed:t.vel*3.6,gl:document.getElementById('road').getContext('webgl2').getError(),loading:document.querySelector('#boot')?.hidden}}""")
   assert state['onConnector'] and state['dead']==0 and state['roads']==684 and state['gl']==0
   name=f"{i+1}-{t['a']}-{t['b']}"
   page.screenshot(path=str(out/(name+'-road.png')),timeout=120000)
   page.keyboard.down('ArrowUp');page.wait_for_timeout(4000);page.keyboard.up('ArrowUp')
   after=page.evaluate("""()=>{const t=stageTest.run,w=t.c.world,p=t.c.pose;return {p,speed:t.vel*3.6,dist:t.worldDistance,hits:t.hits,edge:w.nearestRoad(p.x,p.y)?.edgeId,gl:document.getElementById('road').getContext('webgl2').getError()}}""")
   page.screenshot(path=str(out/(name+'-drive.png')),timeout=120000)
   if i==0:
    page.set_viewport_size({'width':1440,'height':900});page.keyboard.press('KeyN');page.locator('#world-map-panel').wait_for(state='visible');page.wait_for_timeout(400)
    text=page.locator('#world-map-stats').inner_text();assert '684' in text
    page.screenshot(path=str(out/'atlas-final.png'),timeout=120000)
   data={'scene':t,'state':state,'after':after,'durationS':time.monotonic()-start,'errors':errors,'fail':fail};result.append(data);print(json.dumps(data),flush=True)
  except Exception as e:
   result.append({'scene':t,'error':traceback.format_exc(),'errors':errors,'fail':fail});print(result[-1],flush=True)
  finally:
   (out/'native-results.json').write_text(json.dumps(result,indent=2));c.close()
 b.close()
 if any('error' in x for x in result):raise SystemExit(1)
