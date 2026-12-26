if(process.env.QA_NPC_LAMPS==='1'){
 const {RallyWorldWeather:M,RallyWorld:RW}=ctx.qa,w=game.c.world,traffic=ctx.RallyWorldTraffic.active(w),D=ctx.RallyDamagePrototype;
 const input=JSON.parse(fs.readFileSync(process.env.QA_EXTREME_FIXTURE)),storm=process.env.QA_STORM||'tornado',label=process.env.QA_EXTREME_CASE||'distant',data=input[storm].find(k=>k.label===label);if(!data)throw Error('unknown event fixture '+storm+'/'+label);
 const count=+(process.env.QA_COUNT||6),fps=+(process.env.QA_FPS||24),warm=+(process.env.QA_WARM||2),view=process.env.QA_VIEW||'roof',cam=view==='driver'?true:view,matched=process.env.QA_MATCH_TRACE?JSON.parse(fs.readFileSync(process.env.QA_MATCH_TRACE)):null;
 const clear=process.env.QA_CLEAR==='1',t0=clear?45:data.t,weatherInitial=M.sample(data.t,{x:data.x,z:data.z,world:w}),ext=weatherInitial.extreme;
 data.heading=storm==='tornado'?Math.atan2(ext.tornado.x-data.x,ext.tornado.z-data.z):Math.atan2(-ext.sandstorm.nx,-ext.sandstorm.nz);
 if(storm==='sandstorm'&&data.distance<-200)data.heading=Math.atan2(ext.sandstorm.nx,ext.sandstorm.nz);
 function setup(){D.setMode('off',true);game.reset(false);traffic.cars().length=0;game.c.pose={x:data.x,y:data.z,heading:data.heading+(process.env.QA_SIDE==='1'?Math.PI/2:0)};game.c.sample=null;game.c.weatherElapsed=t0;game.c.weather=M.sample(t0,{x:game.c.pose.x,z:game.c.pose.y,world:w});game.running=true;game.vel=Number(process.env.QA_SPEED||18);game.gear=3;game.rev=3800;game.steer=0;game.side=0;game.d=0;game.lat=0;game.yaw=0;}
 setup();const init=game.frame(aspect,cam);if(renderer.prewarmWorld)await renderer.prewarmWorld(init,()=>{},()=>{});renderer.prewarmDamage?.(game.frame(aspect,'chase')); 
 const states=[],snapshots=[],stateKeys=['t','clock','d','lat','yaw','vel','side','roll','pitch','slip','air','airV','steer','gear','rev','gas','brake','off','hits','landingShake','rough','bump','crossfall','grade','heave','worldDistance','frontSpin','rearSpin','shift'];
 const captureState=()=>({pose:{...game.c.pose},elapsed:game.c.weatherElapsed,props:Object.fromEntries(stateKeys.map(k=>[k,game[k]??null]))});
 const applyState=st=>{game.c.pose={...st.pose};game.c.weatherElapsed=st.elapsed;game.c.weather=M.sample(st.elapsed,{x:st.pose.x,z:st.pose.y,world:w});for(const [k,v] of Object.entries(st.props))if(v!==null)game[k]=v;};
 function tick(){const substeps=Math.round(120/fps);for(let k=0;k<substeps;k++){M.advance(game,1/120);game.tick(1/120,{auto:false,gas:.38,brake:0,turn:0,slide:0});}}
 for(let i=-warm;i<count;i++){
  if(i>-warm&&process.env.QA_EXTREME_STATIC!=='1')tick();if(matched&&i>=0)applyState(matched.states[i].state);
  const f=game.frame(aspect,cam);if(i===-warm)f.replayReset=true;
  const begin=commands.length,t=performance.now();commands.push(i<0?['qaDamageWarm',i]:['qaDamageStart',i]);const shown=renderer.paint(f),ms=performance.now()-t;if(shown===false)throw Error('production frame not shown '+i);
  if(i>=0){commands.push(['qaDamageEnd',i,false,label,0]);const calls=commands.slice(begin),un={};for(const c of calls)if(c[0].startsWith('uniform')&&c[1]?.s&&/tornado|haboob|severe|vortex|storm|extreme/i.test(c[1].s))un[c[1].s]=c.slice(2);
   const ex=f.weather?.extreme||game.c.weather.extreme,sup=JSON.parse(JSON.stringify(renderer.stats||{}));
   states.push({i,state:captureState(),eye:f.eye,view:f.view,world:f.world,weather:{elapsed:f.weather?.elapsed,hour:f.weather?.hour,lamps:f.weather?.lamps,rain:f.weather?.rain,fog:f.weather?.fog,cover:f.weather?.cover,daylight:f.weather?.daylight,extreme:ex},un,stats:{extremeVolume:sup.extremeVolume,extreme:sup.extreme,airWeather:sup.airWeather,world:sup.world?{tiles:sup.world.tiles,pending:sup.world.pending}:null},ms});
   if(i===0||i===count-1||process.env.QA_MOVIE==='1'){let n=label+'-'+String(i).padStart(4,'0');commands.push(['qaDamageShot',n]);snapshots.push(n);}
  }
 }
 fs.writeFileSync(out+'-extreme-fixture.json',JSON.stringify({storm,label,view,clear,t0,count,fps,warm,fixture:data,states,snapshots},null,2));console.log('EXTREME FIXTURE '+storm+'/'+label+' '+count+' actual frames, captures '+snapshots.length);
}
