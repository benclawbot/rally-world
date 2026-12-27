#!/usr/bin/env python3
"""Guarded V87 regional-event slice for js/html. Other V87 slices may follow."""
from pathlib import Path
import sys
base=Path(__file__).parent
p=Path(sys.argv[1]);h=Path(sys.argv[2]) if len(sys.argv)>2 else p.with_name('index.html')
s=p.read_text();html=h.read_text()
if 'RALLY_REGIONAL_TRIALS_V87' in s:raise SystemExit('already integrated')
def sub(a,b):
 global s
 n=s.count(a)
 if n!=1: raise RuntimeError(f'{n} matches {a[:160]}')
 s=s.replace(a,b,1)
def ht(a,b):
 global html
 n=html.count(a)
 if n!=1:raise RuntimeError(f'{n} html matches {a[:150]}')
 html=html.replace(a,b,1)
sub('const RallyWorld=(()=>{',(base/'trial-core.js').read_text()+'\n'+(base/'trial-ui.js').read_text()+'\nconst RallyWorld=(()=>{')
sub('if(Greenvale.active)return Greenvale.spawn(get());const q=', '''if(Greenvale.active)return Greenvale.spawn(get());const wanted=new URLSearchParams(location.search),trial=RallyRegionalTrials.get(get(),wanted.get('trial'));if(trial){const p=RallyRegionalTrials.grid(get(),trial,wanted.get('race')==='duel'?'duel':'solo').player;return {...get().spawn(p.x,p.z),heading:p.heading};}const q=''')
# Avoid building the full catalog for ordinary world entry.
sub("trial=RallyRegionalTrials.get(get(),wanted.get('trial'));","trial=wanted.has('trial')?RallyRegionalTrials.get(get(),wanted.get('trial')):null;")
sub('const c=car.c,old=c.pose;if(!c.sample)updateMaterial(car);','const c=car.c,old=c.pose;if(RegionalTrialsUI.preStep(car,dt))return;if(!c.sample)updateMaterial(car);')
sub('if(Greenvale.active&&!car.damageDNF)Greenvale.tick(car,old,nx,ny,dt);c.pose={x:nx,y:ny,heading};','if(Greenvale.active&&!car.damageDNF)Greenvale.tick(car,old,nx,ny,dt);c.pose={x:nx,y:ny,heading};if(!Greenvale.active&&RegionalTrialsUI.active())RegionalTrialsUI.physics(car,old,nx,ny,dt);')
sub('if(!road)return false;c.pose={x:road.x,y:road.z,heading:road.heading};const keep=', 'if(!road)return false;RegionalTrialsUI.recover();c.pose={x:road.x,y:road.z,heading:road.heading};const keep=')
sub('return {enabled,get,locationSpawn,createCourse,point,height,reset,recover,tick,contact,roadFeel,materials};','return {enabled,get,locationSpawn,createCourse,point,height,reset,recover,tick,contact,roadFeel,materials,updateMaterial};')
sub('function eventTimed(car){return !car?.c?.world||Greenvale.active;}','function eventTimed(car){return !car?.c?.world||Greenvale.active||RegionalTrialsUI.active();}')
sub('if(RallyStage.sedan.id===id)return Promise.resolve(false);\n if(Greenvale.active','if(RallyStage.sedan.id===id)return Promise.resolve(false);\n RegionalTrialsUI.carChanging();\n if(Greenvale.active')
# Preserve loaded world and existing navigation route across the event.
sub('function follow(r){route=r;rIndex=0;done=false;prevTick=-1}', '''function follow(r){route=r;rIndex=0;done=false;prevTick=-1}
 let trialReturn=null;
 function followTrialCourse(trial){if(!trialReturn)trialReturn={route,rIndex,done};follow(trial.route);}
 function finishTrialCourse(){done=true;prevTick=-1;}
 function restoreTrialRoute(){if(trialReturn){({route,rIndex,done}=trialReturn);trialReturn=null;prevTick=-1;lastRoute=-2000;}}
''')
sub('now-lastRoute>1200&&!Greenvale.active','now-lastRoute>1200&&!Greenvale.active&&!RegionalTrialsUI.active()')
sub('if(Math.hypot(route.finish.x-p.x,route.finish.z-p.z)<15){done=true;', 'if(!RegionalTrialsUI.active()&&Math.hypot(route.finish.x-p.x,route.finish.z-p.z)<15){done=true;')
sub('if(routeEdited&&!Greenvale.active){follow(plan);','if(routeEdited&&!Greenvale.active&&!RegionalTrialsUI.active()){follow(plan);')
sub('if(fitting||finish&&!plan)return;\n  const id=',"if(fitting||finish&&!plan)return;\n  if(RegionalTrialsUI.active()&&moveStart){st('Leave the race before moving the starting point');return;}\n  const id=")
sub("ctx.restore();\n  ctx.beginPath();ctx.moveTo(128,139)","RegionalTrialsUI.mini(ctx,xy);ctx.restore();\n  ctx.beginPath();ctx.moveTo(128,139)")
sub('return {setup,begin,edit,pick,apply,overlay,tick,save};','return {setup,begin,edit,pick,apply,overlay,tick,save,followTrialCourse,finishTrialCourse,restoreTrialRoute};')
# Main menu, map pin, keyboard, controller and UI integration.
sub('function spawn(pos,event=false,destination=null){const u=new URL(location.href);','''function spawn(pos,event=false,destination=null,trial=null){const u=new URL(location.href);for(const k of ['trial','race','difficulty'])u.searchParams.delete(k);if(trial){u.searchParams.set('trial',trial.trial.id);u.searchParams.set('race',trial.mode);u.searchParams.set('difficulty',trial.difficulty);}''')
sub('RallyNav.overlay(canvas,viewport());V("world-map-zoom-level")','RallyNav.overlay(canvas,viewport());RegionalTrialsUI.render(canvas,viewport());V("world-map-zoom-level")')
sub('RallyNav.setup(w);RallyNav.begin(cursor,draw);','RallyNav.setup(w);RegionalTrialsUI.setup(w);RegionalTrialsUI.openMap();RallyNav.begin(cursor,draw);')
sub('step=w.width/100;cursor.x','step=w.width/(100*zoom);cursor.x')
sub('canvas,V("gv-start"),V("world-map-spawn")].filter(b=>!b.disabled)','canvas,V("gv-start"),...RegionalTrialsUI.ids.map(V),V("world-map-spawn")].filter(b=>!b.disabled&&!b.hidden)')
sub('if(e.target?.id==="world-map-car"&&e.code!=="Escape"', 'if((e.target?.id==="world-map-car"||RegionalTrialsUI.ids.slice(0,3).includes(e.target?.id))&&e.code!=="Escape"')
sub("'world-map-car','gv-start','world-map-spawn','world-map-back','world-map-home'","'world-map-car','gv-start',...RegionalTrialsUI.ids,'world-map-spawn','world-map-back','world-map-home'")
sub("if(b===V('world-map-car'))cycleWorldCar(1);else if(b", "if(b===V('world-map-car'))cycleWorldCar(1);else if(RegionalTrialsUI.ids.slice(0,3).includes(b?.id))RegionalTrialsUI.selectCycle(b.id);else if(b")
sub('V("stage-open")','V("stage-open")') if False else None
sub('if(T.c.world)RallyNav.setup(RallyWorld.get());V("world-map-back").onclick=close;', 'if(T.c.world){RallyNav.setup(RallyWorld.get());RegionalTrialsUI.setup(RallyWorld.get());}RegionalTrialsUI.markup(draw,spawn,close);V("world-map-back").onclick=close;')
sub('if(!opened)return;const b=el.getBoundingClientRect();cursor=fromScreen','if(!opened)return;if(RegionalTrialsUI.pick(el,e)){draw();return;}const b=el.getBoundingClientRect();cursor=fromScreen')
sub('if(Greenvale.active)Greenvale.hud(car);const w=car.c.weather;','if(Greenvale.active)Greenvale.hud(car);else RegionalTrialsUI.hud(car);const w=car.c.weather;')
sub('V("gv-start").onclick=()=>spawn(Greenvale.spawn(RallyWorld.get()),true);','V("gv-start").onclick=()=>{RegionalTrialsUI.cancel();spawn(Greenvale.spawn(RallyWorld.get()),true);};')
sub('if(r==="KeyR"){bt();return}','if(r==="KeyR"){if(!RegionalTrialsUI.restart())bt();return}')
sub('if(rallyReplay)return;\n if(r==="KeyJ")','if(rallyReplay||RegionalTrialsUI.loading())return;\n if(RegionalTrialsUI.resultOpen()){if(r==="KeyR"||r==="Enter")RegionalTrialsUI.restart();else if(r==="Escape"||r==="KeyP")RegionalTrialsUI.leave();return;}\n if(RegionalTrialsUI.locked()&&["Backspace","KeyQ","KeyE","KeyV"].includes(r))return;\n if(r==="KeyJ")')
sub('r==="KeyV"){bt(!0);return}','r==="KeyV"){RegionalTrialsUI.cancel();bt(!0);return}')
sub('se("menu",Se&&!replaying),','se("menu",Se&&!replaying&&!RegionalTrialsUI.resultOpen()&&!RegionalTrialsUI.loading()),')
sub('if(rallyReplay)return "replay";','if(rallyReplay)return "replay";\n if(RegionalTrialsUI.resultOpen())return "trial-result";')
sub('const ids=scope==="preview"?','const ids=scope==="trial-result"?["regional-trial-retry","regional-trial-leave"]:scope==="preview"?')
sub('scope==="pause"?["resume","recover","restart",','scope==="pause"?["resume","recover","restart","regional-trial-exit",')
sub('if(edges[1]||edges[9]){\n  if(scope==="garage")','if((edges[1]||edges[9])&&scope==="trial-result"){RegionalTrialsUI.leave();return true;}\n if(edges[1]||edges[9]){\n  if(scope==="garage")')
sub('function Zs(){\n let r=', 'function Zs(){\n if(RegionalTrialsUI.loading())return {turn:0,gas:0,brake:0,slide:0,back:0,auto:Be,brakeAssist};\n let r=')
sub('if(graphicsPanelKey(r)||WorldMenu.key(r)||handlingSettingsKey(r)||cameraPanelKey(r)||replayKey(r))return;', 'if(RegionalTrialsUI.key(r)||graphicsPanelKey(r)||WorldMenu.key(r)||handlingSettingsKey(r)||cameraPanelKey(r)||replayKey(r))return;')
sub('location.search.includes("qa=1")&&(window.stageTest={run:T,game:Et,','(T.c.world&&RegionalTrialsUI.deepLink()),location.search.includes("qa=1")&&(window.stageTest={run:T,game:Et,get trial(){return RegionalTrialsUI.current()},get trialRival(){return RegionalTrialsUI.rivalStatus()},get trialPins(){return RegionalTrialsUI.pins()},')
# Resident repeat warm-up: cancel old workers/unfinished tiles and prevent RAF
# from preparing the same shared terrain while the asynchronous queue drains.
sub('pcActive=!small&&!!globalThis.WorldUnderstory?.buildSteps;pcBootMode=pcActive;let p=prepare(f,"queue")', 'if(tileWorker){tileWorker.close();tileWorker=null;}if(activeLoad){activeLoad.work.return();activeLoad=null;}workerJobs=[];for(const j of pcJobs.values())j.it?.return?.();pcJobs.clear();pcActive=!small&&!!globalThis.WorldUnderstory?.buildSteps;pcBootMode=pcActive;let p=prepare(f,"queue")')
sub('updateRoad(performance.now());if(Xt){','updateRoad(performance.now());if(Xt&&!RegionalTrialsUI.loading()){')
# Remove stale race params from genuine departure routes.
sub('["mode","stage","x","z","start","event","tx","tz","storm","extremeV81"]','["mode","stage","x","z","start","event","tx","tz","storm","extremeV81","trial","race","difficulty"]')
sub('["mode","x","z","storm","extremeV81"]','["mode","x","z","storm","extremeV81","trial","race","difficulty","event"]')
# Use a single static semantic select section; ARIA + keyboard focus. Map panel footer wraps.
markup='''<div id="regional-trial-controls" aria-label="Regional races">
  <label for="regional-trial-select">RACE <select id="regional-trial-select" aria-label="Regional race">
    <option value="white-ridge-frost">White Ridge Frost Run</option><option value="highland-hairpins">Highland Hairpins</option><option value="pinehaven-forest">Pinehaven Forest Sprint</option><option value="lake-shore">Lake District Lakeside Sprint</option><option value="copper-ascent">Copper Creek Ascent</option><option value="dunes-sprint">Saffron Dunes Sprint</option><option value="redstone-canyon">Redstone Canyon Sprint</option><option value="mesa-sunset">Sunset Mesa Ridge Run</option>
  </select></label><label for="regional-trial-mode">MODE <select id="regional-trial-mode"><option value="solo">Solo time trial</option><option value="duel">Head-to-head</option></select></label>
  <label for="regional-trial-difficulty">RIVAL <select id="regional-trial-difficulty" disabled><option value="rookie">1 · Rookie</option><option value="club">2 · Club</option><option value="sport" selected>3 · Sport</option><option value="pro">4 · Pro</option><option value="elite">5 · Elite</option></select></label>
  <button type="button" id="regional-trial-arm">Start race</button><button type="button" id="regional-trial-cancel" hidden>Leave race</button><span id="regional-trial-info" role="status"></span></div>'''
ht('<div id="world-map-actions"><label','<div id="world-map-actions">'+markup+'<label')
ht('<button class="secondary" id="restart">Restart</button>','<button class="secondary" id="restart">Restart</button><button class="secondary" id="regional-trial-exit" hidden>Leave race</button>')
ht('<div id="progress" hidden>','<div id="regional-trial-hud" hidden></div><div id="regional-trial-nearby" hidden></div><div id="progress" hidden>')
ht('<section id="replay-panel"','''<section id="regional-trial-result" role="dialog" aria-modal="true" aria-labelledby="regional-trial-result-title" hidden><article class="trial-result-card"><div class="stamp">RALLY WORLD · REGIONAL RACE</div><h2 id="regional-trial-result-title"></h2><p id="regional-trial-result-name"></p><strong id="regional-trial-result-time"></strong><p id="regional-trial-result-note"></p><div class="actions"><button class="primary" id="regional-trial-retry">Race again</button><button class="secondary" id="regional-trial-leave">Resume free drive</button></div></article></section>
<section id="replay-panel"''')
css='''
#regional-trial-controls{flex:1 1 100%;display:flex;justify-content:flex-end;align-items:end;gap:7px;flex-wrap:wrap;border-top:1px solid #71818355;padding-top:7px}
#regional-trial-controls label{font:700 10px var(--mono);color:#e7d5a5;display:grid;gap:3px}#regional-trial-controls select{max-width:min(38vw,290px);min-height:33px;padding:4px 7px;background:#121e25;color:#fff;border:1px solid #6d8491;border-radius:4px}#regional-trial-controls select:disabled{opacity:.55}#regional-trial-arm{background:#ffcf65!important;color:#182025!important;font-weight:800}#regional-trial-info{font:600 11px var(--mono);color:#e4dcc0;white-space:nowrap}#regional-trial-controls #regional-trial-info{flex:1 1 100%;text-align:right}
#regional-trial-hud,#regional-trial-nearby{position:fixed;top:max(9%,62px);left:50%;transform:translateX(-50%);white-space:pre-line;text-align:center;max-width:85vw;pointer-events:none;z-index:4;font:700 clamp(12px,1.3vw,19px)/1.45 var(--mono);padding:9px 16px;color:#fff7d9;background:#071821df;border-left:3px solid #ffd36b;box-shadow:0 6px 26px #0005;border-radius:5px}
#regional-trial-nearby{font-size:clamp(10px,1.1vw,14px)}
#regional-trial-result{position:fixed;inset:0;display:grid;place-items:center;z-index:45;background:#08121bd5;padding:12px;color:#fff}#regional-trial-result[hidden]{display:none}.trial-result-card{width:min(550px,96vw);padding:clamp(18px,4vw,36px);background:#15232b;border:1px solid #efcc6c80;border-radius:14px;box-shadow:0 20px 70px #0009;text-align:center}.trial-result-card h2{color:#ffd36b;font:900 italic clamp(28px,5vw,47px) Arial;margin:15px 0 2px}.trial-result-card strong{font:800 clamp(26px,4vw,40px) var(--mono)}.trial-result-card .actions{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}.trial-result-card button{min-height:44px}.trial-result-card button:focus-visible,.trial-result-card button[data-pad-focus]{outline:2px solid #ffd36b;outline-offset:3px}
@media(max-height:500px){#regional-trial-controls{gap:4px;padding-top:3px}#regional-trial-controls select{min-height:28px;font-size:12px}#regional-trial-hud{top:48px;font-size:12px;padding:5px 9px}}
'''
ht('</style></head>',css+'\n</style></head>')
p.write_text(s);h.write_text(html);print('Integrated regional race lifecycle and controls')
