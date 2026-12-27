#!/usr/bin/env python3
import argparse, json, threading, traceback, time, contextlib
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('candidate',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--after-only',action='store_true');ap.add_argument('--sizes',default='1920x1080,1440x900,800x450,390x844');args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
class S(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
servers=[]
for root in [args.base,args.candidate]:
 s=ThreadingHTTPServer(('127.0.0.1',0),partial(S,directory=str(root.resolve()/'dist')));threading.Thread(target=s.serve_forever,daemon=True).start();servers.append(s)
report={};sizes=[tuple(map(int,a.split('x'))) for a in args.sizes.split(',')]
flags=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-extensions','--mute-audio']
def save(): (args.out/'report.json').write_text(json.dumps(report,indent=2))
with sync_playwright() as pw:
 for typ,server in zip(['before','after'],servers):
  if typ=='before' and args.after_only:continue
  # Run one context at a time: native software WebGL plus normal CSS/Canvas map.
  b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=flags)
  try:
   co=b.new_context(viewport={'width':800,'height':450},device_scale_factor=1,service_workers='block');p=co.new_page();p.set_default_timeout(120000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f'http://127.0.0.1:{server.server_port}/?stage=fafe&qa=1&graphics=high',wait_until='domcontentloaded',timeout=150000);p.wait_for_function('()=>!!window.stageTest',timeout=185000,polling=200);atlasLoadedBefore=p.evaluate("()=>performance.getEntriesByType('resource').some(e=>e.name.includes('map-atlas-61-v89.webp'))");p.locator('#drive').click();p.locator('#world-map-panel').wait_for(state='visible');
   if typ=='after': p.wait_for_function("()=>performance.getEntriesByType('resource').some(e=>e.name.includes('map-atlas-61-v89.webp'))",timeout=30000);p.wait_for_timeout(700)
   else: p.wait_for_timeout(350)
   current=report[typ]={'errors':errors,'layouts':[],'atlasLoadedBeforeMap':atlasLoadedBefore};
   if typ=='after':assert not atlasLoadedBefore,'map asset unnecessarily loaded at WRC boot'
   print(typ,'loaded',flush=True)
   for width,height in sizes:
    if typ=='before' and width not in (1920,800):continue
    p.set_viewport_size({'width':width,'height':height});p.locator('#world-map-panel').evaluate('(e)=>{e.scrollTop=0}');p.wait_for_timeout(300)
    if typ=='after':p.locator('#atlas-tab-drive').click()
    entry={'width':width,'height':height,'titleVisible':p.locator('#world-map-title').is_visible(),'map':p.locator('#world-map-canvas').bounding_box(),'driveVisible':p.locator('#world-map-spawn').is_visible()};p.screenshot(path=str(args.out/f'{typ}-{width}x{height}-drive.png'),timeout=120000);current['layouts'].append(entry);save()
    if typ=='after':
     # Actual pointer action: choose a painted course marker.
     info=p.evaluate('()=>stageTest.trialPins.find(x=>x.id==="dunes-sprint")');bb=p.locator('#world-map-canvas').bounding_box();p.locator('#world-map-canvas').click(position={'x':bb['width']*info['x']/1280+(17 if width==800 else 0),'y':bb['height']*info['y']/720});assert p.locator('#atlas-race-pane').is_visible();assert p.locator('#regional-trial-select').input_value()=='dunes-sprint';assert p.locator('#regional-trial-arm').is_visible();p.locator('#regional-trial-mode').select_option('duel');p.locator('#regional-trial-difficulty').select_option('elite')
     entry['race']={'selected':p.locator('#atlas-race-name').text_content(),'difficulty':p.locator('#regional-trial-difficulty').input_value(),'visibleAction':p.locator('#regional-trial-arm').bounding_box(),'sidebar':p.locator('#world-map-actions').evaluate('(e)=>({height:e.clientHeight,scrollHeight:e.scrollHeight,scrollTop:e.scrollTop,bounds:e.getBoundingClientRect().toJSON()})'),'viewport':p.evaluate('({w:innerWidth,h:innerHeight})')};p.screenshot(path=str(args.out/f'{typ}-{width}x{height}-race.png'),timeout=120000);save();print(typ,width,height,entry['race'],flush=True);
     if width>=800: assert entry['race']['visibleAction']['y']+entry['race']['visibleAction']['height']<=height+1,'Start action not within viewport';assert entry['race']['sidebar']['scrollHeight']<=entry['race']['sidebar']['height']+2,'Desktop race side scrolls'
     else: p.locator('#regional-trial-arm').scroll_into_view_if_needed();assert p.locator('#regional-trial-arm').bounding_box()['y']<height; p.locator('#world-map-title').scroll_into_view_if_needed()
     # Tab switches preserve choice and no navigation; accessible active pane only.
     url=p.url;p.locator('#atlas-tab-drive').click();assert p.locator('#atlas-drive-pane').is_visible() and p.locator('#atlas-race-pane').is_hidden();p.locator('#atlas-tab-race').click();assert p.locator('#regional-trial-select').input_value()=='dunes-sprint';assert p.locator('#regional-trial-difficulty').input_value()=='elite';assert p.url==url
     if width==800:
      p.locator('#world-map-zoom-in').click();assert p.locator('#world-map-zoom-level').text_content()=='2×';assert p.evaluate('()=>stageTest.trialPins.some(x=>x.id==="dunes-sprint")');p.locator('#world-map-zoom-out').click();assert p.locator('#world-map-zoom-level').text_content()=='1×'
    else:print(typ,width,height,entry,flush=True)
   if typ=='after':
    p.set_viewport_size({'width':800,'height':450});p.locator('#atlas-tab-race').click();p.locator('#regional-trial-select').select_option('white-ridge-frost');assert p.locator('#atlas-race-name').text_content()=='White Ridge Frost Run'
    # Verify actual start URL contract through route choice, no world boot cost.
    nav=[];p.route('**/*',lambda route: (nav.append(route.request.url),route.abort()) if route.request.is_navigation_request() else route.continue_());p.locator('#regional-trial-arm').click();p.wait_for_timeout(350);assert any('trial=white-ridge-frost' in u and 'difficulty=elite' in u and 'race=duel' in u for u in nav);current['launchURL']=nav
   current['glErrors']=p.evaluate('()=>document.getElementById("road").getContext("webgl2").getError()') if typ=='before' else 'navigation blocked after capturing launch URL';save()
  except Exception:
   report.setdefault(typ,{})['error']=traceback.format_exc();save();print(report[typ]['error'],flush=True)
  finally:b.close()
