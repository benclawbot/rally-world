"""Regenerate the V96 runtime and shell deterministically from the exact V95 runtime and index. No publishing."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[2]; here=Path(__file__).resolve().parent;dist=root/'dist';baseline='rally-cec9a8873de3149b.js';oldhash='cec9a8873de3149b5502e4c345fbeab2650849dbaa9f21d36a8266597f7ba5ce';s=(dist/baseline).read_text()
assert hashlib.sha256(s.encode()).hexdigest()==oldhash
# Size table is encoded car body bytes, not inflated mesh/GPU bytes or elapsed time.
rally=[*sorted((dist/'assets').glob('*wheel-roles-*.bin.gz')),*[dist/'assets'/p for p in ['world-traffic/bmw-author-player-487b9c0fb95a.bin.gz','world-traffic/ferrari-ao-v66-72a1c2bc0a5a28b0.bin.gz']]]
cars={p.relative_to(dist/'assets').as_posix():p.stat().st_size for p in rally if p.name[:4] in ['work','i20-','a3-w','gr-w','bmw-','ferr'] and p.name in s};assert len(cars)==6,cars

def one(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b,1)
one('const rallyBootV85=(()=>{','const rallyCarPackBytesV96='+json.dumps(cars,separators=(',',':'),sort_keys=True)+';\n'+(here/'loading.js').read_text()+'\nconst rallyBootV85=(()=>{')
one('return {seen,begin,commit,cancel,gl,errorUI,proc}','return {seen,begin,commit,cancel,gl,errorUI,proc,url}')
one('rallyBootV85.seen(input);return globalThis.fetch(input,...options)','rallyBootV85.seen(input);if(rallyLoadJobV96?.active&&rallyBootV85.url(input))return globalThis.fetch(input,rallyLoadJobV96.options(options[0]));return globalThis.fetch(input,...options)')
a=s.index('/* V89: monotonic weighted phases.');b=s.index('/* V89 PC benchmark.',a);s=s[:a]+s[b:]
one('async function kl(r,spec=RallyStage.sedan){','async function kl(r,spec=RallyStage.sedan,boot=null){')
one('const compressed=await (await ks(r)).arrayBuffer();','const response=await ks(r),compressed=boot?await boot.carBody(response):await response.arrayBuffer();')
one('async function rallyProcAsset(n){\n try {let a=await kl(n);','async function rallyProcAsset(n,boot=null){\n try {let a=await kl(n,RallyStage.sedan,boot);')
one('async function Vs(r,residentCourseV95=null){','async function Vs(r,residentCourseV95=null,boot=null){')
one('const wreckPromise=RallyStage.loadWreckSidecarV3(RallyStage.sedan);', '''const wreckPromise=RallyStage.loadWreckSidecarV3(RallyStage.sedan);
 async function asset(n){const data=await rallyProcAsset(n,boot);if(boot){boot.check();if(n===RallyStage.sedan.file)boot.carPart('model');if(n===RallyStage.sedan.paint)boot.carPart('paint');}return data;}''')
assert s.count('t[n]=await rallyProcAsset(n);r(++e/total,e,total)')==2;s=s.replace('t[n]=await rallyProcAsset(n);r(++e/total,e,total)','t[n]=await asset(n);r(++e/total,e,total)')
one('checkCockpitMesh(t["cabin.raw"],t["indices.raw"],t["cabin.json"]);','checkCockpitMesh(t["cabin.raw"],t["indices.raw"],t["cabin.json"]);boot?.carPart("cockpit");')
one('t["cabin.variant"]=v}).catch(error=>{console.warn("Using original cockpit fallback:",error.message)}).finally(()=>r(++e/total,e,total))','t["cabin.variant"]=v;boot?.carPart("variant")}).catch(error=>{boot?.check();console.warn("Using original cockpit fallback:",error.message);boot?.carPart("variant",true)}).finally(()=>r(++e/total,e,total))')
one('loadCockpitPack().then(mesh=>{Object.assign(t,mesh);r(++e/total,e,total)})','loadCockpitPack().then(mesh=>{Object.assign(t,mesh);boot?.carPart("cockpit");r(++e/total,e,total)})')
one('if(wreck)t["wreck.pack"]=wreck;r(++e/total,e,total);return t;','if(wreck)t["wreck.pack"]=wreck;boot?.carPart("damage");r(++e/total,e,total);return t;')
# Only first entry overlaps independent catalog and traffic reads. Preserve V95 restoration ordering.
one('t["world.assets"]=await RallyWorldAssets.load();t["world-assets.json"]=t["world.assets"];t.worldAssets=t["world.assets"];t.worldTraffic=await RallyWorldTrafficRender.load();', '''if(boot){[t["world.assets"],t.worldTraffic]=await Promise.all([RallyWorldAssets.load(),RallyWorldTrafficRender.load()]);}else{t["world.assets"]=await RallyWorldAssets.load();t.worldTraffic=await RallyWorldTrafficRender.load();}t["world-assets.json"]=t["world.assets"];t.worldAssets=t["world.assets"];''')
one('progress(pcActive?.97*p.done:p.done,p.total);','progress(pcActive?.97*p.done:p.done,p.total,{kind:"tiles",done:p.done,total:p.total});')
one('progress(p.total*(.97+.03*(1-pcTodo.filter(e=>!pcReady.has(e.k)).length/Math.max(1,total))),p.total);','const completed=total-pcTodo.filter(e=>!pcReady.has(e.k)).length;progress(p.total*(.97+.03*completed/Math.max(1,total)),p.total,{kind:"decor",done:completed,total});')
# Only embed a current, fully verified canonical disk bake. Keep the existing
# seed/shape/source guards and V95 renderer-abandon logic intact.
import gzip
M=json.loads((dist/'assets/openworld/lake-bakes-v1.json').read_text());assert M['seed']==61 and M['format']==1 and len(M['lakes'])==12
assert M['codeKey']!=827214841, 'Obsolete V95 bake. Regenerate all 12 against canonical current source.'
for m in M['lakes']:
 raw=(dist/'assets/openworld'/m['file']).read_bytes();assert len(raw)==m['bytes'] and hashlib.sha256(gzip.decompress(raw)).hexdigest()==m['sha256'];assert m['file']=='lake-v1-'+m['sha256'][:20]+'.bin.gz'
ix={m['id']:[m['n'],m['bytes'],m['sha256'],m['shape']] for m in M['lakes']};old=re.search(r'const bakedLakeIndex=\{[^;]*\},bakedCode=827214841;',s);assert old;one(old[0],'const bakedLakeIndex='+json.dumps(ix,separators=(',',':'))+',bakedCode='+str(M['codeKey'])+';')
one('prewarmWorld:worldRender?async(f,progress,lakes)=>{await worldRender.prewarm(f,progress);await lakeRender.prewarm(lakes);}', 'prewarmWorld:worldRender?async(f,progress,lakes,onLakes)=>{await worldRender.prewarm(f,progress);onLakes?.(l?0:e["course.json"].world.lakes?.length||0);await lakeRender.prewarm(lakes);}')
one('return{contextLostV95:()=>!!t.isContextLost?.(),','return{startupFenceV96:()=>RallyLoadingV96.gpuFence(t),contextLostV95:()=>!!t.isContextLost?.(),')
one('function prewarmDamage(x){','function prewarmDamage(x,deferRestore=false){')
one('  if(shown){\n   const restore=x.replayReset;', '  if(shown&&!deferRestore){\n   const restore=x.replayReset;')
one('function prewarmCameraV85(driver,initial,behind){','function prewarmCameraV85(driver,initial,behind,deferFinal=false){')
one('driver.replayReset=true;js(driver);initial.replayReset=true;js(initial);return true;','driver.replayReset=true;js(driver);if(!deferFinal){initial.replayReset=true;js(initial);}return true;')
trip_a=s.index(' async function start(o,prewarm=true){');trip_b=s.index(' function deepLink()',trip_a);trip=s[trip_a:trip_b];assert trip.count("se('boot',false)")==3;trip=trip.replace("se('boot',false)","dismissTrip()").replace("const car=T;let relocated=false;job={};","const car=T;let relocated=false;job={};const dismissTrip=()=>{if(typeof rallyLoadJobV96==='undefined'||!rallyLoadJobV96?.active)se('boot',false)};");s=s[:trip_a]+trip+s[trip_b:]
# The pre-render uses the real driving pose; hold its output/controls without
# changing the normal physics/render loop. Native buttons in the loader retain
# Enter/Space/Tab defaults, since these handlers return before preventDefault.
guard="typeof rallyInputHeldV96==='function'&&rallyInputHeldV96()"
one('wake(){\n  if(this.muted||document.hidden)return;', 'wake(){\n  if(('+guard+')||this.muted||document.hidden)return;')
one('function wt(r){\n if(rallyContextV95.active', 'function wt(r){\n if(('+guard+')||rallyContextV95.active')
one('addEventListener("keydown",r=>{if(RegionalTrialsUI.key(r)', 'addEventListener("keydown",r=>{if('+guard+')return;if(RegionalTrialsUI.key(r)')
one('addEventListener("pointerdown",r=>{if(r.pointerType==="touch"', 'addEventListener("pointerdown",r=>{if('+guard+')return;if(r.pointerType==="touch"')
one('r.onpointerdown=t=>{r.setPointerCapture(t.pointerId),fe.add(e)', 'r.onpointerdown=t=>{if('+guard+')return;r.setPointerCapture(t.pointerId),fe.add(e)')
one('function syncMenuMusic(gesture=false){if(menuMusic)menuMusic.sync((!directStageStart', "function syncMenuMusic(gesture=false){if(menuMusic)menuMusic.sync(!(typeof rallyBootSilentV96==='function'&&rallyBootSilentV96())&&(!directStageStart")
one('Tt=performance.now(),Ks(Tt)}installMenuMusic();','Tt=performance.now(),requestAnimationFrame(Ks)}installMenuMusic();')
a=s.index('/* WORLD_BOOT_V64 */',s.index('async function Gl()'));b=s.index('location.search.includes("qa=1")&&(window.stageTest',a);s=s[:a]+(here/'boot.js').read_text()+' '+s[b:];
one('Gl().catch(r=>{rallyBootFailedV89=true;menuMusic.sync(false);console.error(r);','''Gl().catch(r=>{rallyBootFailedV89=true;menuMusic.sync(false);if(rallyLoadJobV96?.state==='cancelled')return;const wasGraphics=rallyContextV95.active;rallyLoadJobV96?.stop(false);rallyBootV85.cancel();Et?.abandonV95?.();V('boot-cancel').hidden=true;V('boot').setAttribute('aria-busy','false');V('boot-detail').textContent='';if(wasGraphics)return;console.error(r);''')
name='rally-'+hashlib.sha256(s.encode()).hexdigest()[:16]+'.js';(dist/'rally.js').write_text(s);(dist/name).write_text(s)
html=dist/'index.html';old=html.read_text()
oldBoot='<div id="load"><i></i></div><p id="message" role="status">Loading Rally World…</p><div id="boot-actions" hidden>'
newBoot='<div id="load" role="progressbar" aria-label="Startup work completed" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div><p id="message" role="status">Loading Rally World…</p><div id="boot-metrics" hidden><span id="boot-percent">0%</span><span id="boot-detail"></span></div><button id="boot-cancel" type="button" hidden>Cancel loading</button><div id="boot-actions" hidden>'
priorV96Boot=newBoot
newBoot=priorV96Boot.replace('<span id="boot-detail"></span>','<span id="boot-detail"></span><span id="boot-gpu-note"><span id="boot-gpu-activity" aria-hidden="true"></span>Graphics processor: finishing the first frame. You can cancel without losing your saved times.</span>')
css='''<style>\n#boot-metrics{font:500 12px/1.5 system-ui;color:#d4dce0;font-variant-numeric:tabular-nums;max-width:48ch;margin:.4rem auto}#boot-metrics[hidden],#boot-cancel[hidden]{display:none}#boot-percent{color:var(--gold,#ffd454);font-weight:750;margin-right:.65rem}#boot-cancel{border:1px solid #fff5;border-radius:4px;padding:.4rem .8rem;margin:.5rem auto;background:#111b20;color:#e9edef;cursor:pointer}#boot-cancel:focus-visible{outline:2px solid #ffd454;outline-offset:3px}
#boot-gpu-note{display:none}#boot[aria-busy="true"] #load[aria-valuenow="99"]~#boot-metrics #boot-gpu-note{display:flex;align-items:center;justify-content:center;gap:.55rem;margin-top:.4rem;color:#f1e2b9}#boot-gpu-activity{flex:0 0 .75rem;width:.75rem;height:.75rem;border:2px solid #d5bd79;border-right-color:transparent;border-radius:50%}@media(prefers-reduced-motion:no-preference){#boot-gpu-activity{animation:rally-gpu-wait 1.1s linear infinite}}@keyframes rally-gpu-wait{to{transform:rotate(360deg)}}\n</style>\n'''
if newBoot in old or priorV96Boot in old:
 old=old.replace(newBoot if newBoot in old else priorV96Boot,oldBoot,1);old=re.sub(r'<style>\n#boot-metrics\{[^<]*</style>\n','',old,count=1);old=old.replace('<title>Rally World V96 ','<title>Rally World V95 ',1);old=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{baseline}">',old,count=1)
assert hashlib.sha256(old.encode()).hexdigest()=='93d5dedc20554a09218f5d32e8aa7aa6acdec14990aeefcc2d0b5a23d946d476','Unexpected V95 shell: do not rewrite it.'
new=old.replace('<title>Rally World V95 ','<title>Rally World V96 ',1).replace('src="'+baseline+'"','src="'+name+'"',1);assert new.count(oldBoot)==1;new=new.replace(oldBoot,newBoot,1).replace('</head>',css+'</head>',1);html.write_text(new)
print(name,hashlib.sha256(s.encode()).hexdigest())
