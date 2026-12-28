"""Reproduce the local V95 runtime and pointer from the untouched V94 alias."""
from pathlib import Path
import hashlib, re
here=Path(__file__).resolve().parent
root=here.parents[1];dist=root/'dist';baseline='rally-cd70af236c393b43.js'
assert hashlib.sha256((dist/baseline).read_bytes()).hexdigest()=='cd70af236c393b43c889055439fb2c917b0cd6f9dca26f65966d2345598bffa6','Unexpected V94 base; do not apply'
src=(dist/baseline).read_text()
def replace(old,new):
 global src
 n=src.count(old);assert n==1,(n,old[:120]);src=src.replace(old,new,1)
replace('function Ks(r){let e=Zs()',(here/'recovery.js').read_text()+'\nfunction Ks(r){if(rallyContextV95.active){Tt=r;rallyContextV95.pad();requestAnimationFrame(Ks);return}let e=Zs()')
replace('async function Vs(r){\n rallyBootV85.begin();','async function Vs(r,residentCourseV95=null){\n if(!residentCourseV95)rallyBootV85.begin();')
replace('"course.json":RallyWorld.createCourse()', '"course.json":residentCourseV95||RallyWorld.createCourse()')
replace('function RallyWorldGLCacheV66(gl,canvas){','const installedGLCacheV95=new WeakMap();\nfunction RallyWorldGLCacheV66(gl,canvas){\n if(installedGLCacheV95.has(gl))return installedGLCacheV95.get(gl);')
replace("canvas?.addEventListener?.('webglcontextrestored',()=>{cache.clear();active=undefined;});\n return stats;", "canvas?.addEventListener?.('webglcontextrestored',()=>{cache.clear();active=undefined;});\n installedGLCacheV95.set(gl,stats);return stats;")
replace('bootTileTotalV64=0,tileWorker=null,workerJobs=[]','bootTileTotalV64=0,tileWorker=null,bootWorkerV95=null,abandonedV95=false,workerJobs=[]')
replace('const pool=globalThis.WorldGeometryWorkersV64?.start(pending.slice()','const pool=bootWorkerV95=globalThis.WorldGeometryWorkersV64?.start(pending.slice()')
replace('try{do{if(pool&&!pool.failed&&pending.length)', 'try{do{if(abandonedV95)throw Error("Renderer superseded");if(pool&&!pool.failed&&pending.length)')
replace('catch{}p=prepare(f,"worker",generated);','catch{}if(abandonedV95)throw Error("Renderer superseded");p=prepare(f,"worker",generated);')
replace('while(pcTodo.some(e=>!pcReady.has(e.k))){pcTickDecor(true);','while(pcTodo.some(e=>!pcReady.has(e.k))){if(abandonedV95)throw Error("Renderer superseded");pcTickDecor(true);')
replace('}finally{if(!tileWorker)pool?.close();}', '}finally{if(!tileWorker)pool?.close();bootWorkerV95=null;}')
replace('return{prepare,prewarm,draw,drawRoadDepthV64,drawPlants,pcVisualReady,stats,colliders:', 'return{abandonV95(){abandonedV95=true;bootWorkerV95?.close();if(tileWorker!==bootWorkerV95)tileWorker?.close();bootWorkerV95=tileWorker=null;activeLoad?.work.return();activeLoad=null;workerJobs=[];for(const j of pcJobs.values())j.it?.return?.();pcJobs.clear();},prepare,prewarm,draw,drawRoadDepthV64,drawPlants,pcVisualReady,stats,colliders:')
replace('return{prewarmDamage,prewarmCameraV85,installWorldCar:', 'return{abandonV95(){removeEventListener("resize",$t);worldRender?.abandonV95?.();},prewarmDamage,prewarmCameraV85,installWorldCar:')
replace('V("road").addEventListener("webglcontextlost",r=>{r.preventDefault(),rt(!0),st("Graphics interrupted")}),V("road").addEventListener("webglcontextrestored",()=>location.reload())','')
replace('async function Gl(){rallyBootV85.gl(V("road"));','async function Gl(){rallyContextV95.install(V("road"));rallyBootV85.gl(V("road"));')
replace('rallyBootV85.commit(RallyStage.sedan.id);bootProgress.complete();', 'rallyBootV85.commit(RallyStage.sedan.id);rallyContextV95.bootComplete();bootProgress.complete();')
replace('window.stageTest={run:T,game:Et,','window.stageTest={run:T,get game(){return Et},get recovery(){return rallyContextV95.state},')
replace('if(rallyReplay||RegionalTrialsUI.loading())return;', 'if(rallyContextV95.active||rallyReplay||RegionalTrialsUI.loading())return;')
replace('function bt(r=!1){if(rallyReplay)', 'function bt(r=!1){T.contextPracticeV95=false;if(rallyReplay)')
replace('if(T.timingLimitedV85){V("result")', 'if(T.contextPracticeV95&&!T.c.world){V("result").textContent=Di(T.clock);V("best").textContent="Practice finish · No personal best: graphics interruption. Restart for a ranked attempt.";Ce();ee.update(T,true);return;}\n if(T.timingLimitedV85){V("result")')
replace('const valid=T.done&&T.running&&start===car&&keys', 'const valid=!T.contextPracticeV95&&T.done&&T.running&&start===car&&keys')
replace('return {active,current,locked,setup,markup', "return {graphicsInterrupted(){session.invalidate('Graphics interruption · practice')},active,current,locked,setup,markup")
replace('best=0,record=false,timingLimitedV85=false,element,summary', 'best=0,record=false,timingLimitedV85=false,graphicsInvalidV95=false,element,summary')
replace("next=0;elapsed=0;record=false;timingLimitedV85=false;summary='';","next=0;elapsed=0;record=false;timingLimitedV85=false;graphicsInvalidV95=false;summary='';")
replace('record=!timingLimitedV85&&(!best||elapsed<best);','record=!graphicsInvalidV95&&!timingLimitedV85&&(!best||elapsed<best);')
replace("(timingLimitedV85?'No best: long frame interruption':record?", "(graphicsInvalidV95?'Practice · No best: graphics interruption':timingLimitedV85?'No best: long frame interruption':record?")
replace('return {active,spawn,tick,hud,geometry,reset,get state(){return {next,elapsed,record,best}}};','return {active,spawn,tick,hud,geometry,reset,graphicsInterrupted(){if(next<distances.length)graphicsInvalidV95=true},get state(){return {next,elapsed,record,best,graphicsInvalidV95,finished:next===distances.length}}};')
# Guard asynchronous menu/garage work and the lake warmup against a second loss.
replace('if(T!==car||Et!==renderer||!T.c.world)throw Error("The active drive changed")','if(T!==car||Et!==renderer||!T.c.world||rallyContextV95.active)throw Error("The active drive changed")')
replace('function rt(r){if(rallyReplay)', 'function rt(r){if(!r&&rallyContextV95.active)return;if(rallyReplay)')
replace("}catch(err){cancel();se('boot',false);if(relocated)rt(false);st('Unable to stage race:", "}catch(err){if(relocated&&rallyContextV95.active&&current()?.phase==='preparing'){session.start();se('boot',false);return true;}cancel();se('boot',false);if(relocated)rt(false);st('Unable to stage race:")
replace('let warming=null;\n async function prewarm(onProgress){','let warming=null,abandonedLakeV95=false;\n async function prewarm(onProgress){')
replace('async function lane(){for(;;){const j=next++;if(j>=all.length)break;const l=all[j]', 'async function lane(){for(;;){if(abandonedLakeV95)throw Error("Renderer superseded");const j=next++;if(j>=all.length)break;const l=all[j]')
replace('if(!g){stats.bakeFallback++;g=await runLakeSteps(buildLakeFallback(world,l,false));}', 'if(abandonedLakeV95)throw Error("Renderer superseded");if(!g){stats.bakeFallback++;g=await runLakeSteps(buildLakeFallback(world,l,false));}')
replace('await lakeTick();mesh(l,g);onProgress?.(++done,all.length);','await lakeTick();if(abandonedLakeV95)throw Error("Renderer superseded");mesh(l,g);onProgress?.(++done,all.length);')
replace('return{plan,complete,uniforms,draw,stats,active:()=>active,prewarm};', 'return{abandonV95(){abandonedLakeV95=true},plan,complete,uniforms,draw,stats,active:()=>active,prewarm};')
replace('removeEventListener("resize",$t);worldRender?.abandonV95?.();','removeEventListener("resize",$t);worldRender?.abandonV95?.();lakeRender?.abandonV95?.();')
# Native Chromium loss becomes observable on GL before the DOM event is delivered.
# Do not allocate a framebuffer, score a finish or orphan the sole RAF in that window.
replace('function Hs(r,e){const worldMode=', 'function Hs(r,e){let abandonedRendererV95=false;const worldMode=')
replace('function Z(W,j){if(!(W===N&&j===z)', 'function Z(W,j){if(abandonedRendererV95||t.isContextLost?.())return;if(!(W===N&&j===z)')
replace('t.checkFramebufferStatus(t.FRAMEBUFFER)!==t.FRAMEBUFFER_COMPLETE))throw Error("Could not allocate "+x)', 't.checkFramebufferStatus(t.FRAMEBUFFER)!==t.FRAMEBUFFER_COMPLETE)&&!abandonedRendererV95&&!t.isContextLost?.())throw Error("Could not allocate "+x)')
replace('function $t(){\n let b=perfFixedWorld', 'function $t(){\n if(abandonedRendererV95||t.isContextLost?.())return;\n let b=perfFixedWorld')
replace('return{abandonV95(){removeEventListener("resize",$t);', 'return{contextLostV95:()=>!!t.isContextLost?.(),abandonV95(){abandonedRendererV95=true;removeEventListener("resize",$t);')
replace('function Ks(r){if(rallyContextV95.active){Tt=r;rallyContextV95.pad();requestAnimationFrame(Ks);return}let e=Zs()', '''function Ks(r){
 if(rallyContextV95.active||Et?.contextLostV95?.()){Tt=r;if(rallyContextV95.active)rallyContextV95.pad();requestAnimationFrame(Ks);return;}
 try{rallyFrameV95(r)}catch(error){
  if(!rallyContextV95.active&&!Et?.contextLostV95?.())throw error;
  Tt=r;requestAnimationFrame(Ks); // Only a genuinely lost GPU may interrupt a normal paint.
 }
}
function rallyFrameV95(r){let e=Zs()''')
# Retain last published V94 alias in the candidate. Never write into its contents.
digest=hashlib.sha256(src.encode()).hexdigest();alias='rally-'+digest[:16]+'.js'
(dist/'rally.js').write_text(src);(dist/alias).write_text(src)
index=dist/'index.html';old=index.read_text();new,count=re.subn(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{alias}">',old);assert count==1
titlebase='<title>Rally World · Open World &amp; WRC Stages</title>';title='<title>Rally World V95 · Open World &amp; WRC Stages</title>'
assert new.count(titlebase)+new.count(title)==1;index.write_text(new.replace(titlebase,title))
print(digest,alias)
