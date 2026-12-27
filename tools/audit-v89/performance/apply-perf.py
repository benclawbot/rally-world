#!/usr/bin/env python3
'''Guarded V89 loader/benchmark patch; only explicitly named outputs written.'''
import sys,pathlib,hashlib
if len(sys.argv)!=5:raise SystemExit('usage: apply-perf.py INPUT_JS INPUT_HTML OUTPUT_JS OUTPUT_HTML')
i,h,o,p=[pathlib.Path(x).resolve() for x in sys.argv[1:]]
if len({i,h,o,p})!=4:raise SystemExit('inputs and outputs must differ')
R=pathlib.Path(__file__).resolve().parent;s=i.read_text();html=h.read_text()
def replace(old,new):
 global s
 n=s.count(old)
 if n!=1:raise RuntimeError('source anchor mismatch '+str(n)+': '+old[:160])
 s=s.replace(old,new,1)
def hr(old,new):
 global html
 n=html.count(old)
 if n!=1:raise RuntimeError('HTML anchor mismatch '+str(n)+': '+old[:160])
 html=html.replace(old,new,1)
# Place reusable pure progress + opt-in benchmark before the existing lightweight frame counter.
replace('const RallyFPSIndicator=(()=>{',(R/'boot-progress.js').read_text()+'\n'+(R/'pc-benchmark.js').read_text()+'\nconst RallyFPSIndicator=(()=>{')
# Complete actual load unit counting. No fake percentage or byte estimate.
start=s.index('async function Vs(r){');end=s.index('// Exact original FIRCOCK6 static mounting components',start);v=s[start:end]
def vr(old,new,count=1):
 global v
 if v.count(old)!=count:raise RuntimeError('Vs anchor mismatch '+old[:80]);
 v=v.replace(old,new)
vr('let e=0,t={},world=','let e=0,total=0,t={},world=')
vr('await Promise.all(requested.map(async n=>{t[n]=await rallyProcAsset(n);r(++e/requested.length)}));','total=requested.length+1+(selected.id!=="fir-pass"?1:0);\n  await Promise.all(requested.map(async n=>{t[n]=await rallyProcAsset(n);r(++e/total,e,total)}));')
vr('total=rest.length+1+(custom?1:0)+(cockpitVariants[RallyStage.sedan.id]?1:0);','unusedTotalV89=0;\n  total=rest.length+2+(custom?1:0)+(cockpitVariants[RallyStage.sedan.id]?1:0);')
# Remove extraneous temporary declaration by keeping existing comma-list valid.
vr(',unusedTotalV89=0;',';')
vr('r(++e/total)','r(++e/total,e,total)',5)
vr('if(globalThis.BUNDLE&&selected.id!=="fir-pass")Object.assign(t,await RallyStage.fetchPack(selected));','if(globalThis.BUNDLE&&selected.id!=="fir-pass"){Object.assign(t,await RallyStage.fetchPack(selected));r(++e/total,e,total);}')
vr('const wreck=await wreckPromise;if(wreck)t["wreck.pack"]=wreck;return t;', 'const wreck=await wreckPromise;if(wreck)t["wreck.pack"]=wreck;r(++e/total,e,total);return t;')
s=s[:start]+v+s[end:]
replace('progress=(v,label)=>{bar.style.width=Math.max(0,Math.min(100,v)).toFixed(1)+"%";if(label)message.textContent=label;},yieldPaint=', 'bootProgress=RallyBootProgressV89.create(worldBoot,(v,label)=>{bar.style.width=v.toFixed(1)+"%";if(label)message.textContent=label;}),yieldPaint=')
replace('let r=await Vs(e=>progress(worldBoot?e*25:Math.round(e*100),worldBoot?"Loading game assets · "+Math.round(e*100)+"%":undefined));\n if(worldBoot){progress(27,"Preparing the graphics engine…");await yieldPaint();}\n else message.textContent="Preparing the cockpit…";', 'let r=await Vs((fraction,done,total)=>bootProgress.update("assets",fraction,"Loading and decoding assets · "+done+" / "+total+" tasks"));\n bootProgress.update("engine",0,"Preparing the graphics engine…");await yieldPaint();')
replace('Et=Hs(V("road"),r);Hl();stageUI();garageUI();WorldMenu.install();Ce();','Et=Hs(V("road"),r);Hl();stageUI();garageUI();WorldMenu.install();Ce();\n bootProgress.update("engine",1,"Graphics engine prepared");await yieldPaint();')
replace('progress(32,"Building your world…");','bootProgress.update("terrain",0,"Building your world…");')
replace('await Et.prewarmWorld(bootFrame,(done,total)=>progress(32+55*done/Math.max(1,total),"Building terrain and roads · "+done+" / "+total+" tiles"),(done,total)=>progress(87+7*done/Math.max(1,total),"Loading baked lake geometry · "+done+" / "+total));','await Et.prewarmWorld(bootFrame,(done,total)=>bootProgress.update("terrain",done/Math.max(1,total),"Building terrain and roads · "+done+" / "+total+" tiles"),(done,total)=>bootProgress.update("lakes",done/Math.max(1,total),"Loading baked lake geometry · "+done+" / "+total));')
replace('progress(94,"Preparing vegetation and reflections…");','bootProgress.update("vegetation",0,"Preparing vegetation and reflections…");')
replace('Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));progress(97,"Warming cockpit, mirrors and dashboard…");','Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));bootProgress.update("cockpit",0,"Warming cockpit, mirrors and dashboard…");')
replace('progress(100,"Ready to drive");await yieldPaint();','bootProgress.update("cockpit",1,"Finishing world setup…");')
replace('if(!worldBoot){progress(94,"Preparing vehicle shaders…");await yieldPaint();Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));\n  progress(98,"Warming cockpit, mirrors and dashboard…");await yieldPaint();Et.prewarmCameraV85(T.frame(innerWidth/innerHeight,true),T.frame(innerWidth/innerHeight,ze),T.frame(innerWidth/innerHeight,false));}', 'if(!worldBoot){bootProgress.update("vegetation",0,"Preparing vehicle shaders…");await yieldPaint();Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));\n   bootProgress.update("cockpit",0,"Warming cockpit, mirrors and dashboard…");await yieldPaint();Et.prewarmCameraV85(T.frame(innerWidth/innerHeight,true),T.frame(innerWidth/innerHeight,ze),T.frame(innerWidth/innerHeight,false));bootProgress.update("cockpit",1,"Finishing stage setup…");}')
replace('rallyBootV85.commit(RallyStage.sedan.id);se("boot",!1);','rallyBootV85.commit(RallyStage.sedan.id);bootProgress.complete();await yieldPaint();se("boot",!1);')
# Terminal loader failure: pending parallel asset callbacks may arrive after
# the central Gl.catch displayed its actionable diagnostic or retry message.
# Never let their percentages/labels overwrite a definitive startup failure.
replace('async function Gl(){rallyBootV85.gl(V("road"));','let rallyBootFailedV89=false;\nasync function Gl(){rallyBootV85.gl(V("road"));')
replace('bootProgress=RallyBootProgressV89.create(worldBoot,(v,label)=>{bar.style.width=v.toFixed(1)+"%";','bootProgress=RallyBootProgressV89.create(worldBoot,(v,label)=>{if(rallyBootFailedV89)return;bar.style.width=v.toFixed(1)+"%";')
replace('Gl().catch(r=>{menuMusic.sync(false);console.error(r);','Gl().catch(r=>{rallyBootFailedV89=true;menuMusic.sync(false);console.error(r);')
# Lightweight call only checks active; GL info is requested lazily when the explicit benchmark starts.
replace('function hide(){if(typeof RallyPerfV64', 'function hide(){if(typeof RallyPCBenchmarkV89!=="undefined"&&RallyPCBenchmarkV89.active)RallyPCBenchmarkV89.pause();if(typeof RallyPerfV64')
replace('function tick(now,active,renderer,presented=true){\n  if(typeof RallyPerfV64','function tick(now,active,renderer,presented=true,frame=null,replay=false){\n  if(typeof RallyPCBenchmarkV89!=="undefined"&&RallyPCBenchmarkV89.active)RallyPCBenchmarkV89.present(performance.now(),active,renderer,presented,frame,replay);\n  if(typeof RallyPerfV64')
replace('RallyFPSIndicator.tick(r,replay.playing,Et,Et.paint(frame)!==false);','RallyFPSIndicator.tick(r,replay.playing,Et,Et.paint(frame)!==false,frame,true);')
replace('RallyFPSIndicator.tick(r,!Se&&!T.done&&!T.demo&&!V("garage").open,Et,Et.paint(n)!==false),','RallyFPSIndicator.tick(r,!Se&&!T.done&&!T.demo&&!V("garage").open,Et,Et.paint(n)!==false,n,false),')
replace('const perfV64=RallyPerfV64.make(t,i,s?"software":o?"touch":"desktop");','const perfV64=RallyPerfV64.make(t,i,s?"software":o?"touch":"desktop");RallyPCBenchmarkV89.attach(t,i,s?"software":o?"touch":"desktop",{world:worldMode,stage:terrain?.id||(!worldMode?"fir-pass":null),condition:terrain?.condition||(!worldMode?"Rain / forest":null)});')
# Desktop controller users can reach the new buttons; hidden/no-report actions
# never become a focus target.
replace('if(scope==="graphics")return [...graphicsChoices.map(k=>V("graphics-"+k)),V("graphics-apply"),V("graphics-cancel")];','if(scope==="graphics")return [...graphicsChoices.map(k=>V("graphics-"+k)),V("benchmark-start"),V("benchmark-download"),V("graphics-apply"),V("graphics-cancel")].filter(b=>b&&!b.hidden&&!b.disabled);')
# UI action fits existing graphics dialog. Native keyboard/tab works without new control mappings;
# install once on opening to avoid any work for ordinary users not viewing the panel.
replace('V("graphics-panel").hidden=false;syncGraphicsPanel();clearPadFocus();','V("graphics-panel").hidden=false;syncGraphicsPanel();RallyPCBenchmarkV89.install();clearPadFocus();')
hr('<p id="graphics-note"></p><div class="graphics-actions">','<p id="graphics-note"></p><div class="graphics-actions" style="flex-wrap:wrap;justify-content:flex-start"><button id="benchmark-start" type="button">Record 2-minute PC test</button><button id="benchmark-download" type="button" hidden>Download last benchmark</button></div><p id="benchmark-status" aria-live="polite" style="font-size:12px;color:#c4cbd0;margin:6px 0 12px">Record a 2-minute normal-play performance test. Nothing is uploaded.</p><div class="graphics-actions">')
for src,out,data in [(i,o,s),(h,p,html)]:out.parent.mkdir(parents=True,exist_ok=True);out.write_text(data);print(src.name,hashlib.sha256(src.read_bytes()).hexdigest(),'->',out.name,hashlib.sha256(out.read_bytes()).hexdigest())
