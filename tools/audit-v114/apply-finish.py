"""V114 actual-tape finishing cinema, isolated presentation-only state."""
from pathlib import Path
import sys
def js_patch(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:160],s.count(a))
  s=s.replace(a,b,1)
 rep('function cineShot(car,mode="cinematic"){', '''// V114: one continuous, genuinely static pass-by shot on the actual tape.
const cineFinishPlansV114=new WeakMap();
function finishClipV114(car){
 const tape=car.replayTimeline;
 if(!tape||!Number.isFinite(tape.duration)||tape.duration<2.4)return null;
 if(cineFinishPlansV114.has(tape))return cineFinishPlansV114.get(tape);
 const end=tape.duration,last=tape.sample(end),look=tape.sample(Math.max(0,end-2));
 const speed=Math.max(3,Math.hypot(last.vel||0,last.side||0),(last.d-look.d)/2);
 const nominal=Math.min(5.8,64/Math.max(11,speed),end);
 let plan=null;
 // Prefer the widest actual approach and departure with a full clear body
 // view. If vegetation or a tight bend blocks it, use a shorter real clip;
 // never cut to a different view or move the tripod during the pass.
 for(const factor of [1,.85,.70,.54,.42]){
  const span=Math.min(end,Math.max(1.65,nominal*factor)),start=end-span,first=tape.sample(start);
  if(last.d-first.d<10||first.recoveries!==last.recoveries)continue;
  for(const side of [-1,1]){
   const shot={kind:"low-pass",id:900000+Math.round(span*1000)*4+(side>0?1:0),start,end,progress:0,side,mode:"finish"};
   const tripod=cineTripod(car,shot);
   if(!tripod)continue;
   const firstPoint=cineRecordedPoint(car.c,first),lastPoint=cineRecordedPoint(car.c,last);
   // Confirm the car is actually moving past the planned camera's anchor.
   if(!(first.d<tripod.anchor&&last.d>tripod.anchor))continue;
   if(firstPoint.distanceTo(tripod.eye)<tripod.minDist-.02||lastPoint.distanceTo(tripod.eye)<tripod.minDist-.02)continue;
   plan=shot;break;
  }
  if(plan)break;
 }
 cineFinishPlansV114.set(tape,plan);return plan;
}
function cineShot(car,mode="cinematic"){
 if(mode==="finish"){
  const shot=finishClipV114(car);
  if(shot)return {...shot,progress:cineClamp((car.replayTime-shot.start)/Math.max(.001,shot.end-shot.start),0,1)};
  mode="cinematic"; // only direct QA invocations can reach no-plan fallback
 }
''')
 rep('fleet,chaseFrame,cinematicFrame,chaseDefaults,','fleet,chaseFrame,cinematicFrame,finishClipV114,chaseDefaults,')
 # Finish-specific alternative static positions (still outside road and checked
 # against loaded scenery). The standard television director stays unchanged.
 rep('const extra=low?[.45,1.3,2.3,-.28]:[.45,1.1,2.3,-.20];','const extra=shot.mode==="finish"?[.45,1.3,2.3,3.5,4.6]:low?[.45,1.3,2.3,-.28]:[.45,1.1,2.3,-.20];')
 rep('if(!tripod&&car.replayTimeline&&shot.end-shot.start>', 'if(!tripod&&mode!=="finish"&&car.replayTimeline&&shot.end-shot.start>')
 rep('const cinemaMode=t,cinema=t==="cinematic"||t==="television"||t==="dynamic",','const cinemaMode=t,cinema=t==="cinematic"||t==="television"||t==="dynamic"||t==="finish",')
 # V114 private presentation lifecycle, never exposed as a manual replay mode.
 rep('let rallyTape=null,rallyReplay=null;', '''let rallyTape=null,rallyReplay=null,finishCinematicV114=null;
function finishStartV114(){
 if(finishCinematicV114||rallyReplay||!T.done||T.demo||T.c.world||T.damageDNF||
    !rallyTape?.playable||rallyTape.duration<2.4)return false;
 const session=new RallyReplaySession(rallyTape),plan=RallyStage.finishClipV114(session.state);
 if(!plan)return false;const start=plan.start;
 session.seek(start);session.view="finish";session.playing=true;
 finishCinematicV114={start,hold:0};rallyReplay=session;
 fe.clear();rallyTouchReset();clearPadFocus();stopRoad();Cn=[];ee.pace?.reset?.();
 V("finish-cinema-stage").textContent=T.c.stage?.name||"Fir Pass";
 V("finish-cinema-time").textContent=Di(T.clock);
 V("finish-cinema-progress").style.width="0%";V("finish-cinema-fade").style.opacity="0";
 Tt=performance.now();Xt=true;return true;
}
function finishEndV114(focus=true){
 if(!finishCinematicV114)return false;
 finishCinematicV114=null;replayExit(false);
 if(focus)V("again").focus();
 return true;
}
function finishProgressV114(){
 const f=finishCinematicV114,r=rallyReplay;if(!f||!r)return;
 const span=Math.max(.001,r.tape.duration-f.start);
 V("finish-cinema-progress").style.width=100*cineClamp((r.time-f.start)/span,0,1)+"%";
 const fade=Y((r.time-(r.tape.duration-.60))/.60,0,1);V("finish-cinema-fade").style.opacity=String(fade*fade*(3-2*fade));
}
''')
 # cineClamp is module-local; use top-level Y for display progress.
 s=s.replace('100*cineClamp((r.time-f.start)/span,0,1)', '100*Y((r.time-f.start)/span,0,1)')
 rep('function Vl(){rallyTape?.seal(T);const full=', 'function Vl(){rallyTape?.seal(T);finishStartV114();const full=')
 # Results calculations still execute immediately; Ce shows presentation
 # instead of either the result or normal replay panel until it resolves.
 rep('se("finish",T.done&&!replaying),se("replay-panel",replaying);','se("finish",T.done&&!replaying),se("replay-panel",replaying&&!finishCinematicV114),se("finish-cinema",!!finishCinematicV114);')
 rep('function rt(r){if(!r&&rallyContextV95.active)return;if(rallyReplay){','function rt(r){if(!r&&rallyContextV95.active)return;if(finishCinematicV114){if(r)finishEndV114(false);return}if(rallyReplay){')
 rep('if(rallyReplay)return "replay";','if(finishCinematicV114)return "finish-cinema";\n if(rallyReplay)return "replay";')
 rep('scope==="finish"?["again","replay","stage-finish","garage-finish"]:', 'scope==="finish-cinema"?["finish-cinema-skip"]:\n scope==="finish"?["again","replay","stage-finish","garage-finish"]:')
 rep('const scope=padMenuScope();if(scope==="worldmap"){WorldMenu.pad(o,pressed,edges);return true;}','const scope=padMenuScope();if(scope==="finish-cinema"){if(edges[0]||edges[1]||edges[9])finishEndV114();return true;}if(scope==="worldmap"){WorldMenu.pad(o,pressed,edges);return true;}')
 rep('function replayExit(focus=true){\n if(!rallyReplay)return;\n rallyReplay=null;', 'function replayExit(focus=true){\n if(!rallyReplay)return;\n finishCinematicV114=null;rallyReplay=null;')
 rep('function replayPause(paused=true){\n if(!rallyReplay)return;', 'function replayPause(paused=true){\n if(!rallyReplay)return;\n if(finishCinematicV114){if(paused)finishEndV114(false);return;}')
 rep('function replayKey(event){\n if(!rallyReplay)return false;', '''function replayKey(event){
 if(!rallyReplay)return false;
 if(finishCinematicV114){
  if(event.altKey||event.ctrlKey||event.metaKey)return true;
  if(event.code==="Tab")return true;
  if(["Escape","Space","Enter","KeyP"].includes(event.code)){event.preventDefault();if(!event.repeat)finishEndV114();return true}
  if(event.code==="KeyF"&&!event.repeat)rallyFullscreen(true);
  if(event.code==="KeyM"&&!event.repeat)ee.toggle(rallyReplay.playing);
  event.preventDefault();return true;
 }
''')
 rep('function installReplayUI(){\n V("replay").onclick=', 'function installReplayUI(){\n V("finish-cinema-skip").onclick=()=>finishEndV114();\n V("replay").onclick=')
 # Keep existing replay tick in one helper. First finish render occurs in
 # the same animation callback as the race completes (no stale image frame).
 start=s.index('function rallyFrameV95(r){')
 a=s.index(' if(rallyReplay){',start);b=s.index(' if(Se||T.done||T.demo',a)
 old=s[a:b]
 assert 'requestAnimationFrame(Ks);return;' in old and 'replay.advance(elapsed)' in old
 helper='''function rallyReplayFrameV114(r,elapsed,t){
 const replay=rallyReplay;if(!replay)return;
 if(!replay.playing)RallyFPSIndicator.hide();Tt=r;stopRoad();pollChaseCamera(Oe,t,r);
 const wasPlaying=replay.playing;
 if(replay.advance(elapsed))Xt=true;
 if(Xt){
  if(replay.audioReset){replayAudioBaseline(replay.state);replay.audioReset=false}
  const frame=replay.frame(innerWidth/innerHeight,cameraTunings.chase,cameraTunings);
  Cn=[];if(replay.playing)Et.observe(elapsed*1000);
  RallyFPSIndicator.tick(r,replay.playing,Et,Et.paint(frame)!==false,frame,true);
  Xt=false;ee.update(replay.state,!replay.playing);
  if(!finishCinematicV114)replaySync();
 }
 if(finishCinematicV114){
  finishProgressV114();
  // Fade reaches black on the last authentic pose, then resolves results.
  if(!replay.playing){if(!wasPlaying)finishCinematicV114.hold+=elapsed;if(finishCinematicV114.hold>=.16)finishEndV114();}
 }
}
'''
 s=s[:a]+''' if(rallyReplay){rallyReplayFrameV114(r,elapsed,t);requestAnimationFrame(Ks);return;}
'''+s[b:]
 # Insert helper before frame.
 rep('function rallyFrameV95(r){',helper+'function rallyFrameV95(r){')
 rep('T.done&&Vl(),Xt=!0}syncRallyCrestAdviceV88', 'T.done&&Vl(),Xt=!0}if(finishCinematicV114&&rallyReplay){rallyReplayFrameV114(r,0,0);V("finish-cinema-skip").focus();requestAnimationFrame(Ks);return;}syncRallyCrestAdviceV88')
 return s
def html_patch(s):
 a='#replay-panel{position:fixed;'
 assert s.count(a)==1
 css='''/* V114 cinematic finish, restrained rally broadcast overlay. */
#finish-cinema{position:fixed;inset:0;z-index:8;isolation:isolate;pointer-events:none;display:flex;flex-direction:column;justify-content:space-between;color:#fff;background:linear-gradient(180deg,#0009,transparent 24%,transparent 70%,#000b);padding:max(12px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) max(16px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));font-family:Arial,sans-serif}
#finish-cinema[hidden]{display:none!important}
#finish-cinema-fade{position:absolute;inset:0;background:#000;opacity:0;z-index:-1;pointer-events:none}
#finish-cinema .finish-bar{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
#finish-cinema .finish-kicker{display:inline-block;margin:8px 0 4px;padding:5px 8px;background:var(--gold);color:#121519;font:900 italic 11px Arial;letter-spacing:.12em}
#finish-cinema h2{font:900 italic clamp(21px,4vw,44px)/1.03 Arial;margin:4px 0 0;text-shadow:0 1px 6px #000;overflow-wrap:anywhere}
#finish-cinema-time{font:900 italic clamp(21px,4vw,42px)/1 var(--mono);margin-top:12px;color:#fff;text-shadow:0 2px 6px #000;white-space:nowrap}
#finish-cinema .finish-foot{display:flex;align-items:flex-end;justify-content:space-between;gap:12px}
#finish-cinema .finish-progress{width:min(190px,35vw);height:3px;background:#ffffff45;overflow:hidden;margin:0 0 8px}
#finish-cinema-progress{display:block;height:100%;width:0;background:var(--gold);transition:width .12s linear}
#finish-cinema small{font:700 10px var(--mono);letter-spacing:.08em;text-shadow:0 2px 4px #000}
#finish-cinema-skip{pointer-events:auto;touch-action:manipulation;min-height:44px;padding:0 16px;background:#101b24ed;color:#fff;border:1px solid #ffffff9c;border-bottom:2px solid var(--gold);font:800 13px Arial;white-space:nowrap}
#finish-cinema-skip:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
@media(prefers-reduced-motion:reduce){#finish-cinema-progress{transition:none}}
@media(max-height:430px){#finish-cinema h2{font-size:22px}#finish-cinema-time{font-size:22px}#finish-cinema-skip{min-height:38px}}
'''
 s=s.replace(a,css+a,1)
 a='<div id="finish" hidden>'
 assert s.count(a)==1
 markup='''<section id="finish-cinema" hidden aria-label="Finishing cinematic">
 <div id="finish-cinema-fade" aria-hidden="true"></div>
 <div class="finish-bar"><div><span class="finish-kicker">STAGE COMPLETE</span><h2 id="finish-cinema-stage"></h2></div><strong id="finish-cinema-time"></strong></div>
 <div class="finish-foot"><div><div class="finish-progress" aria-hidden="true"><i id="finish-cinema-progress"></i></div><small>FLYING FINISH · ACTUAL RUN</small></div><button id="finish-cinema-skip" type="button" aria-label="Skip cinematic and show results">Results ▸</button></div>
</section>
'''
 return s.replace(a,markup+a,1)
if __name__=="__main__":
 src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.mkdir(parents=True,exist_ok=True)
 (dst/'rally.js').write_text(js_patch((src/'rally.js').read_text()))
 (dst/'index.html').write_text(html_patch((src/'index.html').read_text()))
