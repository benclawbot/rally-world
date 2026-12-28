'use strict';
// Supplemental native validation, separate from timing. All of these probes are absent from shipped bytes.
module.exports=function visualObserver(){
  const o=window.__q97visual={cells:[],coverage:[],frames:[],gpuInputs:[],actualPoses:[],errors:[],heldRaf:0,measure:true};
  const now=()=>Math.round(performance.now()*100)/100;
  let liveMap,world,engine,system,heldLoop=null,hold=true,measuringGPU=false,commits=0;
  const origRAF=requestAnimationFrame.bind(window);
  window.requestAnimationFrame=function(fn){if(hold&&fn?.name==='Ks'&&performance.getEntriesByName('rally-v96:ready').length){heldLoop=fn;o.heldRaf++;return 1073741824;}return origRAF(fn);};
  o.release=()=>{hold=false;if(heldLoop){const f=heldLoop;heldLoop=null;origRAF(f);}};
  const set=Map.prototype.set;
  Map.prototype.set=function(k,v){const r=set.apply(this,arguments);if(v?.terrain&&typeof k==='string'&&Number.isInteger(v.ix)&&Number.isInteger(v.iz)&&v.ix+':'+v.iz===k){liveMap=this;commits++;if(o.cells.length<1800)o.cells.push([k,v.step,now()]);}return r;};
  for(const name of ['bufferData','bufferSubData']){const gl=WebGL2RenderingContext.prototype,fn=gl[name];gl[name]=function(...args){
    const val=fn.apply(this,args);if(!measuringGPU)return val;
    let a=args[name==='bufferData'?1:2];if(!ArrayBuffer.isView(a)||!a.byteLength)return val;
    // Whole-buffer fingerprints: covers every byte (no asynchronous readback or GPU queries).
    const b=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let h=2166136261,j=2236822519;
    for(let i=0;i<b.length;i++){h=Math.imul(h^b[i],16777619)>>>0;j=(Math.imul(j,33)^b[i])>>>0;}
    o.gpuInputs.push([name,args[0],args[1]?.constructor===Number&&name==='bufferSubData'?args[1]:0,a.constructor.name,b.length,h,j]);
    return val;
  };}
  function check(f,r){if(!world||!liveMap)return;const x=f.probeWorldOrigin?.[0]??f.eye[0],z=f.probeWorldOrigin?.[1]??f.eye[1],R=(r.stats.drawRange||2100)+256,b=world.bounds,ix=Math.floor(x/256),iz=Math.floor(z/256),span=Math.ceil(R/256)+1;
    let required=0,gaps=0,nearGaps=0,badNear=0;for(let i=ix-span;i<=ix+span;i++)for(let j=iz-span;j<=iz+span;j++){
     let cx=(i+.5)*256,cz=(j+.5)*256,d=Math.hypot(cx-x,cz-z);if(d>=R||cx<b.minX-256||cx>b.maxX+256||cz<b.minZ-256||cz>b.maxZ+256)continue;
     required++;const t=liveMap.get(i+':'+j);if(!t?.terrain){gaps++;if(d<850)nearGaps++;}else if(d<790&&t.step!==8)badNear++;
    }o.coverage.push([x,z,required,gaps,nearGaps,badNear,!!liveMap.get(ix+':'+iz)?.terrain]);}
  Object.defineProperty(globalThis,'WorldRender',{configurable:true,get:()=>system,set(v){
    system=v;const old=v.create;
    v.create=function(gl,w,loaded,args){const r=old.apply(v,arguments);world=w;engine=r;const prep=r.prepare,boot=r.prewarm,draw=r.draw;
      r.prewarm=async function(){measuringGPU=true;try{return await boot.apply(r,arguments);}finally{measuringGPU=false;}};
      r.prepare=function(f,slice){const result=prep.apply(r,arguments);if(!slice&&o.coverage.length<400)check(f,r);return result;};
      r.draw=function(program,m,pass){const result=draw.apply(r,arguments);if(pass===0&&o.frames.length<200)o.frames.push([now(),r.stats.tiles,r.stats.draws,r.stats.pending,commits]);return result;};
      return r;};
  }});
  o.takeSamples=()=>{
    if(!world||!liveMap)return {stageOnly:true,held:o.heldRaf};const p=window.stageTest.run.c.spawn,land=[],collisions=[];
    for(const z of [-256,-140,-65,0,50,128,265])for(const x of [-230,-115,-47,0,43,117,249]){
      const X=p.x+x,Z=p.z+z,s=world.sample(X,Z),H=window.stageTest.run.c.heightAt(X,Z);
      land.push([x,z,H,s.surface,s.grip,s.roadWeight,s.onRoad,s.water]);const items=system.colliders(world,X,Z,33).map(a=>[a.kind,a.asset??'',a.x,a.z,a.r??'',a.h??'',a.y??'',a.angle??'']);collisions.push([x,z,items]);
    }
    const cells=[...liveMap.entries()].map(([k,t])=>[k,t.step,t.full,t.fine,t.flora,...['terrain','road','objects'].map(n=>{const m=t[n];return m?[m.count??null,m.quads??null,m.bytes??null,m.indexType??null]:null;})]);
    return {start:[p.x,p.z,p.heading],held:o.heldRaf,tileLength:liveMap.size,cellSet:cells.sort((a,b)=>a[0].localeCompare(b[0])),cellsInDrawOrder:[...liveMap.keys()],contactSamples:collisions,terrainSamples:land};
  };
  o.scriptedDrive=async()=>{
    // A repeatable 300 m out-and-back streaming fixture on a real road, NOT a driving-FPS or handling test.
    const car=window.stageTest.run,c=car.c,original=c.pose;
    if(!world||!engine||!original)return null;const start=world.nearestRoad(original.x,original.y,400),edge=start?.edge;
    if(!edge||edge.points.length<2)throw Error('no real road for stream course');
    const points=edge.points,L=points.at(-1).distance,D=Math.min(300,Math.max(start.distanceAlong,L-start.distanceAlong)),dir=(L-start.distanceAlong)>=start.distanceAlong?1:-1;
    const set=[];let pre=o.coverage.length,rendered=[];
    for(let i=0;i<=150;i++){
      const meter=Math.max(0,Math.min(L,start.distanceAlong+dir*D*(1-Math.abs(1-i/75))));
      let at=points.findIndex(p=>p.distance>=meter);if(at<1)at=Math.max(1,at<0?points.length-1:at);
      const a=points[at-1],b=points[at],k=(meter-a.distance)/Math.max(.000001,b.distance-a.distance),h=Math.atan2(b.x-a.x,b.z-a.z)+(dir<0?Math.PI:0)+(i>75?Math.PI:0);
      c.pose={x:a.x+k*(b.x-a.x),y:a.z+k*(b.z-a.z),heading:h};const f=car.frame(innerWidth/innerHeight,'roof');f.t=i/60;f.vel=60;
      engine.prepare(f);if(i%25===0||i===74||i===76){f.replayReset=true;rendered.push([i,window.stageTest.game.paint(f)!==false,c.pose.x,c.pose.y]);}
      if(i%10===0){const t=liveMap?.get(Math.floor(c.pose.x/256)+':'+Math.floor(c.pose.y/256));const a=system.colliders(world,c.pose.x,c.pose.y,20);set.push([i,c.pose.x,c.pose.y,c.heightAt(c.pose.x,c.pose.y),t?.step??-1,a.map(v=>[v.kind,v.x,v.z,v.r??null])]);}
      await new Promise(resolve=>setTimeout(resolve,16));
    }
    const cov=o.coverage.slice(pre);c.pose=original;return {edge:edge.id,oneWay:D,cells:cov,contacts:set,rendered,draws:engine.stats.draws,pending:engine.stats.pending,lateTiles:engine.stats.pcDecor?.lateTiles||0,underCarMiss:cov.filter(c=>!c[6]).length,anyMissing:cov.filter(c=>c[3]).length,nearMissing:cov.filter(c=>c[4]).length,non8mNear:cov.filter(c=>c[5]).length};
  };
  o.paintView=(heading)=>{
    const t=window.stageTest,view=t.data.view,c=t.run.c,b=c.pose;
    if(b&&heading!==0){c.pose={...b,heading:b.heading+heading};}
    const f=t.run.frame(innerWidth/innerHeight,view==='chase'||view==='roof'?view:view==='driver');f.replayReset=true;
    const painted=t.game.paint(f)!==false;const s={view,drawn:painted,headingApplied:heading,pose:c.pose?[c.pose.x,c.pose.y,c.pose.heading]:null,eye:Array.from(f.eye).slice(0,4),t:f.t,world:o.coverage.at(-1),draw:o.frames.at(-1)};
    o.actualPoses.push(s);if(b&&heading!==0)c.pose=b;return s;
  };
};
