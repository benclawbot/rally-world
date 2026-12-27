#!/usr/bin/env python3
'''Local real Chromium smoke of unmodified candidate gameplay/DOM; software GL
only. The live 120-second retention is covered by deterministic unit fixture;
this test stops and downloads a genuine short in-game run to test integration.'''
from pathlib import Path
import json,threading,traceback,re,time,sys
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];ROOT=R/'browser-dist';O=R/'deliverable'
class S(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(S,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
init='''window.bootV89Audit=[];const capture=()=>{const boot=document.getElementById('boot'),bar=document.querySelector('#load i'),msg=document.getElementById('message');if(!boot||!bar||!msg)return;const next={at:performance.now(),percent:parseFloat(bar.style.width)||0,label:msg.textContent.trim(),hidden:boot.classList.contains('hidden')||boot.hidden};const last=window.bootV89Audit.at(-1);if(!last||last.percent!==next.percent||last.label!==next.label||last.hidden!==next.hidden)window.bootV89Audit.push(next);};new MutationObserver(capture).observe(document,{subtree:true,attributes:true,childList:true,characterData:true});setInterval(capture,50);'''
checks=[]
with sync_playwright() as pw:
 for mode,path in [('wrc','stage=fafe&car=works&view=chase&benchmark=1'),('world','mode=world&x=-5372.782&z=1166.924&car=works&view=chase')]:
  b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-extensions','--mute-audio']);ctx=b.new_context(viewport={'width':800,'height':450},device_scale_factor=1,service_workers='block',accept_downloads=True);ctx.add_init_script(init);p=ctx.new_page();errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if re.search('GL_INVALID|GL_OUT_OF_MEMORY|shader ERROR|CONTEXT_LOST',msg.text,re.I) else None)
  try:
   p.goto(base+'/?'+path+'&start=1&qa=1&graphics=high',wait_until='domcontentloaded',timeout=120000);p.wait_for_function('!!window.stageTest',timeout=180000,polling=1000);p.locator('#boot').wait_for(state='hidden',timeout=30000);p.wait_for_timeout(250)
   row=p.evaluate('''()=>({timeline:bootV89Audit,ready:!!stageTest,stats:stageTest.game.stats,script:[...document.scripts].map(x=>x.src).find(x=>/rally-[a-f0-9]{16}\\.js/.test(x)),legacyPerf:!!document.querySelector('#rally-perf-v64')})''');seq=[v for v in row['timeline'] if v['percent']>0];assert seq and seq[-1]['percent']==100,(mode,seq[-5:]);assert all(seq[i]['percent']>=seq[i-1]['percent'] for i in range(1,len(seq))), (mode,seq);assert all(v['label']=='Ready to drive' for v in seq if v['percent']==100),seq[-4:];assert any('Loading and decoding assets' in v['label'] for v in seq);assert row['stats']['graphics']=='high' and not row['legacyPerf'];row['mode']=mode
   if mode=='wrc':
    p.keyboard.down('ArrowUp');p.wait_for_timeout(5000);p.keyboard.up('ArrowUp');p.keyboard.press('Escape');
    p.locator('#graphics-pause').wait_for(state='visible',timeout=30000);p.locator('#graphics-pause').click();p.locator('#graphics-panel').wait_for(state='visible');assert 'Stop & save' in p.locator('#benchmark-start').inner_text();p.locator('#benchmark-start').click();
    r=p.evaluate("()=>JSON.parse(localStorage.getItem('rallyWorld.pcBenchmarkV89')||'null')");assert r and r['reason']=='stopped' and r['activeMs']>0 and r['counts']['completedIntervals']>0,(r,errors);assert r['metrics']['maxMs']>0 and r['counts']['overflow']==0 and r['device']['renderer'];assert not r['complete'];assert 'SwiftShader' in r['device']['renderer'];assert any(x['graphics']=='high' and x['camera']=='chase' for x in r['metadata']);
    with p.expect_download(timeout=20000) as dl:p.locator('#benchmark-download').click()
    download=dl.value;download.save_as(O/'actual-browser-short-test.json');saved=json.loads((O/'actual-browser-short-test.json').read_text());assert saved==r
    row['benchmark']={k:r[k] for k in ['reason','activeMs','counts','metrics','device','build']};row['download']=download.suggested_filename
    p.screenshot(path=str(O/'benchmark-ui-real-browser.jpg'),quality=92,timeout=30000)
   row['errors']=errors;assert not errors,errors;checks.append(row);(O/'browser-smoke.json').write_text(json.dumps(checks,indent=2));print(mode,'PASS',len(seq),'progress updates',flush=True)
  except Exception as e:
   try:(O/('browser-'+mode+'-failure.json')).write_text(json.dumps(p.evaluate('()=>({timeline:window.bootV89Audit,message:document.querySelector("#message")?.textContent})'),indent=2))
   except: pass
   print(mode,'FAIL',repr(e),errors,flush=True);traceback.print_exc();raise
  finally:b.close()
srv.shutdown()
