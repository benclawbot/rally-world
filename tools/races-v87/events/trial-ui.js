/* RALLY_REGIONAL_TRIALS_V87 — event lifecycle shared by actual world physics and map. */
const RegionalTrialsUI=(()=>{
 const api=globalThis.RallyRegionalTrials,session=api.createSession(typeof localStorage!=='undefined'?localStorage:null),el=id=>document.getElementById(id);
 const id=()=>el('regional-trial-select').value||api.catalog[0].id,current=()=>session.state,active=()=>session.active,locked=()=>['preparing','countdown','finished'].includes(current()?.phase);
 const mode=()=>el('regional-trial-mode').value==='duel'?'duel':'solo',difficulty=()=>api.difficulties.includes(el('regional-trial-difficulty').value)?el('regional-trial-difficulty').value:'sport';
 const time=n=>n==null?'—':Di(n),opts=(trial,mode,difficulty)=>({trial,mode,difficulty});
 let world,pins=[],hudLabel='',hudAt=-1,nearAt=-1,job=null,drawMap,closeMap,goAt=-1,lastMode='solo',lastDifficulty='sport';
 try{lastMode=localStorage.getItem('rallyWorld.trial.mode')==='duel'?'duel':'solo';let d=localStorage.getItem('rallyWorld.trial.difficulty');if(api.difficulties.includes(d))lastDifficulty=d}catch{}
 function remember(){lastMode=mode();lastDifficulty=difficulty();try{localStorage.setItem('rallyWorld.trial.mode',lastMode);localStorage.setItem('rallyWorld.trial.difficulty',lastDifficulty)}catch{}}
 function rivalStatus(){return typeof RallyTrialRival!=='undefined'?RallyTrialRival.status():null}
 function stopRival(car){if(typeof RallyTrialRival!=='undefined')RallyTrialRival.stop(car)}
 function rules(car,options){const w=car.c.weather,cond=car.c.sample?.surface||options.trial.surface;
  const condition=w?.extreme?.active&&(w.extreme?.tornado?.active||w.extreme?.sandstorm?.active)?'extreme':w?.snow>.12?'snow':w?.rain>.12||w?.wetness>.35?'wet':cond==='snow'||cond==='ice'?'snow':'dry';
  return {car:RallyStage.sedan.id,mode:options.mode,difficulty:options.difficulty,damage:RallyDamagePrototype.activeMode(car),condition,gearbox:Be?'auto':'manual',brakeAssist,steering:handlingSettings.steeringSensitivity,balance:handlingSettings.handlingBalance};
 }
 function setup(w){world=w;api.routes(w)}
 function hideHUD(){el('regional-trial-hud').hidden=true;el('regional-trial-nearby').hidden=true;hudLabel='';}
 function removePanel(){el('regional-trial-result').hidden=true;el('regional-trial-exit').hidden=true;}
 function cancel(){if(!current())return;session.cancel();stopRival(T);RallyNav.restoreTrialRoute();hideHUD();removePanel();goAt=-1;}
 function recover(){session.invalidate('Recovered car');}
 function carChanging(){if(active())throw Error('Leave or finish the race before changing car');}
 function stateForPick(){const t=api.get(world,id());return t?opts(t,mode(),difficulty()):null;}
 function setChoices(o){el('regional-trial-select').value=o.trial.id;el('regional-trial-mode').value=o.mode;el('regional-trial-difficulty').value=o.difficulty;remember()}
 function place(car,o){
  const c=car.c,grid=api.grid(c.world,o.trial,o.mode),p=grid.player;
  // Reset the vehicle for a fresh attempt, but not the loaded world's weather,
  // traffic/terrain state or exploration clock/distance. New repair state is
  // intentional before start. Do not retain damage or velocities from last run.
  const keep={t:car.t,clock:car.clock,worldDistance:car.worldDistance||0};Object.assign(car,yi(),keep);
  car.demo=false;car.done=false;car.running=false;car.airWorld=null;car.air=car.airV=car.airTrim=0;car.airborne=false;car.bump=0;
  car._simCarryV85=0;car._droppedFrameV85=0;car._wallStepV85=undefined;car.timingLimitedV85=false;
  RallyBarriers.reset(car);RallyDamagePrototype.reset(car,false);c.pose={x:p.x,y:p.z,heading:p.heading};RallyWorld.updateMaterial(car);
  session.arm(o.trial,rules(car,o));
  if(o.mode==='duel'){
   if(typeof RallyTrialRival==='undefined'){session.cancel();throw Error('Rival unavailable. Choose Solo.')}
   RallyTrialRival.start(car,o.trial,o.difficulty,grid);
  }else if(typeof RallyTrialRival!=='undefined')RallyTrialRival.closeCourse(car);
  RallyNav.followTrialCourse(o.trial);el('regional-trial-exit').hidden=false;fe.clear();goAt=-1;hudAt=-1;hudLabel='';
  return grid;
 }
 function syncPosition(car){try{const u=new URL(location.href);for(const n of ['trial','race','difficulty','event','start','storm','extremeV81','resumeDrive'])u.searchParams.delete(n);u.searchParams.set('mode','world');u.searchParams.set('car',RallyStage.sedan.id);u.searchParams.set('x',car.c.pose.x.toFixed(3));u.searchParams.set('z',car.c.pose.y.toFixed(3));history.replaceState(history.state,'',u.href);}catch{}}
 function closeAndResume(){closeMap?.();rt(false);}
 async function start(o,prewarm=true){
  if(job||Greenvale.active||!T.c.world)return false;
  const car=T;let relocated=false;job={};
  try{
   const gap=Math.hypot(car.c.pose.x-o.trial.approach.x,car.c.pose.y-o.trial.approach.z);
   cancel();if(prewarm)rt(true);
   place(car,o);relocated=true;syncPosition(car);closeMap?.();if(prewarm)rt(true);
   // Reuse resident renderer, objects and resources, warm destination tiles
   // while the player is paused before countdown. Do not rebuild whole world.
   if(prewarm&&gap>160&&Et.prewarmWorld){se('boot',true);el('message').textContent='Preparing race start…';Ui('#load i').style.width='0%';
    const frame=car.frame(innerWidth/innerHeight,ze);await Et.prewarmWorld(frame,(done,total)=>{Ui('#load i').style.width=(90*done/Math.max(1,total))+'%';el('message').textContent='Preparing race start · '+done+' / '+total+' tiles';},(done,total)=>{Ui('#load i').style.width=(90+10*done/Math.max(1,total))+'%'});
   }
   session.start();se('boot',false);closeAndResume();hud(car);return true;
  }catch(err){cancel();se('boot',false);if(relocated)rt(false);st('Unable to stage race: '+(err?.message||err));return false;}
  finally{job=null;drawMap?.();}
 }
 function deepLink(){const q=new URLSearchParams(location.search),t=api.get(world||RallyWorld.get(),q.get('trial'));if(!t||!T.c.world||Greenvale.active)return;
  const o=opts(t,q.get('race')==='duel'?'duel':'solo',api.difficulties.includes(q.get('difficulty'))?q.get('difficulty'):'sport');setChoices(o);start(o,false);
 }
 function restart(){const e=current();if(!e||job)return false;start(opts(e.trial,e.mode,e.difficulty));return true;}
 function leave(){if(job)return false;const was=resultOpen();cancel();if(T.damageDNF){T.damageDNF=false;T.done=false;RallyDamagePrototype.reset(T,false);RallyWorld.recover(T);}if(was||Se)rt(false);syncPosition(T);return true;}
 function resultOpen(){return current()?.phase==='finished'}
 function preStep(car,dt){
  const e=current();if(!e)return false;if(e.phase==='preparing'||e.phase==='finished')return true;
  if(e.phase==='countdown'){
   if(dt>0){session.countdown(car._wallStepV85??dt);if(e.phase==='running'){goAt=performance.now();car.running=true;}}
   return true; // no player/AI motion or race timer until the next fixed step
  }
  return false;
 }
 const a={x:0,z:0},b={x:0,z:0};
 function physics(car,old,x,z,dt){
  const e=current();if(e?.phase!=='running'||dt<=0)return;
  const r=rules(car,e);r.condition=e.rules.condition; // category describes actual starting weather
  if(api.ruleKey(r)!==api.ruleKey(e.rules))session.invalidate('Driving rules changed during race');
  const wall=car._wallStepV85??dt;
  if(e.mode==='duel')RallyTrialRival.tick(car,dt);
  a.x=old.x;a.z=old.y;b.x=x;b.z=z;const done=session.tick(a,b,dt,wall,car._droppedFrameV85>0)==='finished';
  if(car.damageDNF){session.invalidate('Vehicle wrecked');finish(car,'DNF');return;}
  if(done){const r=rivalStatus();e.rivalResult=r?{...r}:null;finish(car,e.mode==='duel'?(r?.finished&&r.elapsed<e.elapsed?'SECOND PLACE':'FIRST PLACE'):'FINISHED');}
 }
 function finish(car,outcome){session.finish(outcome);RallyNav.finishTrialCourse();car.done=false;car.running=false;Se=true;fe.clear();Tt=performance.now();Ce();result();}
 function result(){const e=current();if(!resultOpen())return;el('regional-trial-result-title').textContent=e.outcome;el('regional-trial-result-name').textContent=e.trial.name;el('regional-trial-result-time').textContent=time(e.elapsed);el('regional-trial-result-note').textContent=(e.valid?(e.record?'NEW PERSONAL BEST':'Personal best '+time(e.best)):(e.reason+' · No personal best'))+(e.mode==='duel'?' · '+(e.rivalResult?.finished?'Rival '+time(e.rivalResult.elapsed):'Rival behind'):'');el('regional-trial-result').hidden=false;el('regional-trial-retry').focus?.();}
 function key(event){if(job){event.preventDefault();return true;}if(!resultOpen())return false;
  if(event.code==='Escape'){event.preventDefault();leave();return true}if(event.code==='KeyR'||event.code==='Enter'&&event.target?.tagName!=='BUTTON'){event.preventDefault();restart();return true}
  if(event.code==='Tab'){event.preventDefault();el(document.activeElement===el('regional-trial-retry')?'regional-trial-leave':'regional-trial-retry').focus?.();return true;}return event.target?.tagName!=='BUTTON';
 }
 function selectCycle(name){const e=el(name),values=name==='regional-trial-select'?api.catalog.map(o=>o.id):name==='regional-trial-mode'?['solo','duel']:api.difficulties;e.value=values[(values.indexOf(e.value)+1)%values.length];remember();drawMap?.()}
 const ids=['regional-trial-select','regional-trial-mode','regional-trial-difficulty','regional-trial-arm','regional-trial-cancel'];
 function markup(refresh,launch,close){drawMap=refresh;closeMap=close;
  el('regional-trial-select').value=api.catalog[0].id;el('regional-trial-mode').value=lastMode;el('regional-trial-difficulty').value=lastDifficulty;
  for(const name of ids.slice(0,3))el(name).onchange=()=>{remember();refresh()};
  el('regional-trial-arm').onclick=async()=>{
   if(job||Greenvale.active)return;const o=stateForPick();if(!o)return;
   if(!T.c.world){launch(o.trial.approach,false,null,o);return;}
   const chosen=el('world-map-car').value;cancel();if(chosen!==RallyStage.sedan.id){el('regional-trial-arm').disabled=true;try{await switchResidentCar(chosen)}catch(err){st('Could not fit car: '+err.message);return}finally{el('regional-trial-arm').disabled=false;}}await start(o);
  };
  el('regional-trial-cancel').onclick=()=>{cancel();refresh()};el('regional-trial-exit').onclick=()=>{cancel();rt(false)};el('regional-trial-retry').onclick=restart;el('regional-trial-leave').onclick=leave;
 }
 function openMap(){if(!world||!T.c.world)return;const e=current();if(e)setChoices(opts(e.trial,e.mode,e.difficulty));else{const p=T.c.pose;const near=api.routes(world).find(r=>Math.hypot(r.start.x-p.x,r.start.z-p.y)<140);if(near)el('regional-trial-select').value=near.id;}}
 function render(canvas,view){if(!world)return;const o=stateForPick(),chosen=o?.trial,ctx=canvas.getContext('2d');const xy=p=>{const q=world.worldToMap(p.x,p.z);return [(q.u-view.u)*canvas.width/view.size,(q.v-view.v)*canvas.height/view.size]};pins=[];ctx.save();const r=canvas.getBoundingClientRect(),markerScale=Math.max(.6,Math.min(8,Math.max(canvas.width/Math.max(1,r.width),canvas.height/Math.max(1,r.height))));
  if(chosen){ctx.beginPath();chosen.route.points.forEach((p,i)=>{const v=xy(p);if(!i)ctx.moveTo(...v);else ctx.lineTo(...v)});ctx.strokeStyle='#122035';ctx.lineWidth=8;ctx.stroke();ctx.strokeStyle='#ffcf65';ctx.lineWidth=4;ctx.stroke();}
  for(const t of api.routes(world)){const [x,y]=xy(t.start);if(x<0||y<0||x>canvas.width||y>canvas.height)continue;pins.push({id:t.id,x,y});ctx.beginPath();ctx.arc(x,y,(t===chosen?11:9.5)*markerScale,0,Math.PI*2);ctx.fillStyle=t===chosen?'#ffcf65':'#087da4';ctx.fill();ctx.strokeStyle=t===chosen?'#fff0c7':'#d6f6ff';ctx.lineWidth=1.5*markerScale;ctx.stroke();ctx.fillStyle=t===chosen?'#18223b':'#fff';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold '+(12*markerScale)+'px Arial';ctx.fillText(t.type==='Hill climb'?'▲':'T',x,y+markerScale*.7);}
  ctx.restore();el('regional-trial-arm').disabled=!!job||Greenvale.active;el('regional-trial-difficulty').disabled=mode()==='solo';el('regional-trial-cancel').hidden=!current();if(chosen){const condition=T.c.world&&current()?.trial===chosen?current().rules.condition:null;el('regional-trial-info').textContent=Greenvale.active?'Exit Greenvale to enter a regional race':(chosen.length/1000).toFixed(2)+' km · '+chosen.surface+' · '+(chosen.elevation>=0?'+':'')+Math.round(chosen.elevation)+' m · Closed course · T sprint / ▲ climb'+(condition?' · '+condition:'');}}
 function pick(canvas,e){const b=canvas.getBoundingClientRect(),sx=b.width/canvas.width,sy=b.height/canvas.height,x=e.clientX-b.left,y=e.clientY-b.top;let p=null,nearest=14.5;for(const pin of pins){const distance=Math.hypot(pin.x*sx-x,pin.y*sy-y);if(distance<=nearest){p=pin;nearest=distance;}}if(!p)return false;el('regional-trial-select').value=p.id;return true;}
 function mini(ctx,xy){const e=current();if(!e||e.phase==='finished')return;const g=e.trial.gates[e.next];if(g){const [x,y]=xy(g.x,g.z);ctx.beginPath();ctx.arc(x,y,5,0,Math.PI*2);ctx.fillStyle='#ffcf65';ctx.fill();ctx.lineWidth=2;ctx.strokeStyle='#17222e';ctx.stroke();}const rival=rivalStatus();if(e.mode==='duel'&&rival?.active&&Number.isFinite(rival.x)&&Number.isFinite(rival.z)){const [x,y]=xy(rival.x,rival.z);ctx.beginPath();ctx.arc(x,y,5,0,Math.PI*2);ctx.fillStyle='#ff785f';ctx.fill();}}
 function hud(car){const e=current(),now=performance.now(),p=car.c.pose;if(!e){el('regional-trial-hud').hidden=true;if(now-nearAt<600||!world)return;nearAt=now;const t=api.routes(world).find(r=>Math.hypot(r.start.x-p.x,r.start.z-p.y)<140);const n=el('regional-trial-nearby');n.hidden=!t||Se||!In;if(t)n.textContent=t.name+' nearby · Open map (N)';return;}
  el('regional-trial-nearby').hidden=true;if(e.phase==='preparing'||e.phase==='finished'){el('regional-trial-hud').hidden=true;return;}if(now-hudAt<80&&goAt<0)return;hudAt=now;
  const g=e.trial.gates[e.next],d=g?Math.round(Math.hypot(p.x-g.x,p.y-g.z)):0,delta=g?Math.atan2(Math.sin(Math.atan2(g.x-p.x,g.z-p.y)-p.heading),Math.cos(Math.atan2(g.x-p.x,g.z-p.y)-p.heading)):0,arrow=Math.abs(delta)>1.9?'TURN BACK':delta<-.22?'↖':delta>.22?'↗':'↑';
  const r=rivalStatus(),last=e.trial.gates[Math.max(0,e.next-1)],playerProgress=Math.max(0,Math.min(e.trial.length,last.m+(p.x-last.x)*last.fx+(p.y-last.z)*last.fz)),rank=r?.finished?'2 / 2':(r?.progress??-1)>playerProgress?'2 / 2':'1 / 2';
  const main=e.phase==='countdown'?String(Math.max(1,Math.ceil(e.countdown))):now-goAt<600?'GO!':time(e.elapsed)+' · CP '+Math.min(e.next,e.trial.gates.length)+' / '+e.trial.gates.length+'   '+arrow+' '+d+' m';
  const text=e.trial.name+'\n'+main+'\n'+(e.mode==='duel'?(r?.name||r?.model||'Rival')+' · '+e.difficulty.toUpperCase()+' · '+rank:'SOLO · Closed course')+' · '+(e.valid?'PB '+time(e.best):e.reason);
  const box=el('regional-trial-hud');box.hidden=Se||!In;if(text!==hudLabel){box.textContent=text;hudLabel=text;}}
 return {active,current,locked,setup,markup,openMap,render,pick,mini,hud,preStep,physics,recover,carChanging,deepLink,restart,leave,cancel,resultOpen,key,selectCycle,ids,rivalStatus,loading:()=>!!job,pins:()=>pins.slice()};
})();
