#!/usr/bin/env python3
"""Apply audio-only patch to a candidate repository. Exact anchors; all or nothing.
No hashed entry or release manifest rewrite; release owner runs their normal sealing process.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1])
files={}
def get(rel):
 return files.setdefault(rel,(root/rel).read_text())
def insert(rel,old,new):
 src=get(rel)
 if src.count(old)!=1: raise RuntimeError(f'{rel}: expected one anchor; got {src.count(old)}: {old[:120]}')
 files[rel]=src.replace(old,new,1)

# Retained playback assets only. Limit both fetch and decode concurrency, avoid stale
# car completions, and retain recently used car buffers (12 MiB) but not ambient files.
loader='''/* RALLY_V88_AUDIO_LOADS: per-context bounded PCM acquisition. */
const rallyAudioQueuesV88=new WeakMap();
function rallyAudioAssetV88(ctx,url,priority=2,valid=()=>true,retain=false){
 let q=rallyAudioQueuesV88.get(ctx);
 if(!q){q={active:0,waiting:[],cache:new Map(),bytes:0};rallyAudioQueuesV88.set(ctx,q)}
 const alive=()=>ctx.state!=="closed"&&valid();
 const cached=q.cache.get(url);
 if(alive()&&cached){q.cache.delete(url);q.cache.set(url,cached);return Promise.resolve(cached.buffer)}
 return new Promise((resolve,reject)=>{
  q.waiting.push({priority,run:async()=>{
   if(!alive())return null;
   const response=await fetch(url);if(!response.ok)throw Error("Audio unavailable: "+url);
   if(!alive())return null;
   const raw=await response.arrayBuffer();if(!alive())return null;
   const buffer=await ctx.decodeAudioData(raw);if(!alive())return null;
   const bytes=buffer.length*buffer.numberOfChannels*4;
   if(retain&&Number.isFinite(bytes)&&bytes>0&&bytes<=12*1024*1024){
    const same=q.cache.get(url);if(same){q.bytes-=same.bytes;q.cache.delete(url)}
    while(q.bytes+bytes>12*1024*1024&&q.cache.size){const key=q.cache.keys().next().value;q.bytes-=q.cache.get(key).bytes;q.cache.delete(key)}
    q.cache.set(url,{buffer,bytes});q.bytes+=bytes;
   }
   return buffer;
  },resolve,reject});
  // Let the current wake submit its minimum core and the whole bank before ordering.
  queueMicrotask(function pump(){
   q.waiting.sort((a,b)=>a.priority-b.priority);
   while(q.active<4&&q.waiting.length){const job=q.waiting.shift();q.active++;
    job.run().then(job.resolve,job.reject).finally(()=>{q.active--;pump()});
   }
  });
 });
}
'''
# Existing tools template is still used by bank regeneration.
for rel in ['dist/rally.js','tools/audio/recorded_engine.js']:
 insert(rel,'class RallyRecordedEngine {',loader+'class RallyRecordedEngine {')
 insert(rel,'''    const response=await fetch('assets/recorded-engine/'+t.asset);
    if(!response.ok)throw Error('Could not load '+t.name);
    const b=await ctx.decodeAudioData(await response.arrayBuffer());if(ctx.state==='closed'||this.disposed)return;''','''    const b=await rallyAudioAssetV88(ctx,'assets/recorded-engine/'+t.asset,t.loop?1:2,()=>!this.disposed,true);
    if(!b||ctx.state==='closed'||this.disposed)return;''')
js='dist/rally.js'
insert(js,'gear=bounded(d.gear,-1,6,1),sr=','gear=bounded(d.gear,-1,9,1),sr=')
insert(js,'''   const r=await fetch('assets/scene-sound-v1/'+name+'.wav');
   if(!r.ok)throw Error(name);
   const buffer=await ctx.decodeAudioData(await r.arrayBuffer());
   if(ctx.state==='closed'||(isCar&&(ticket!==this.carTicket||name!==this.car)))return;''','''   const valid=()=>!isCar||(ticket===this.carTicket&&name===this.car);
   const priority=isCar?0:['jump','land','crash','scrape','gravel','snow','rain','skid','spray'].includes(name)?2:3;
   const buffer=await rallyAudioAssetV88(ctx,'assets/scene-sound-v1/'+name+'.wav',priority,valid,isCar);
   if(!buffer||ctx.state==='closed'||!valid())return;''')
insert(js,'''    if(typeof fetch==="function"&&c.decodeAudioData)fetch("assets/limiter-v27.wav")
     .then(r=>r.arrayBuffer()).then(b=>c.decodeAudioData(b)).then(buffer=>{
      if(c!==this.ctx||c.state==="closed")return;''','''    if(typeof fetch==="function"&&c.decodeAudioData)rallyAudioAssetV88(c,"assets/limiter-v27.wav",1,()=>c===this.ctx)
     .then(buffer=>{
      if(!buffer||c!==this.ctx||c.state==="closed")return;''')
insert(js,''' d.inside=typeof ze!=='undefined'&&typeof ze==='boolean';''',''' // The selected replay camera owns the listening perspective; live camera
 // continues to own it outside replay (including behind-driver cabin view).
 const view=typeof rallyReplay!=='undefined'&&rallyReplay?rallyReplay.view:null;
 d.inside=view?view==='driver'||view==='behind':typeof ze!=='undefined'&&typeof ze==='boolean';''')
# Add in-memory impact journal without changing the existing row stride.
for rel in [js,'tools/replay/run_tape.js']:
 insert(rel,'''  this.pending=this.read(car);
 }''','''  this.pending=this.read(car);this.impactTimeline=[];this.captureImpactV88(car,this.pending.t);
 }
 captureImpactV88(car,t){
  const a=this.impactTimeline,serial=Number.isFinite(car.impactSerial)?car.impactSerial:0;
  if(a.at(-1)?.serial===serial)return;
  // Latest event per 120 Hz physics sample, as observed by the live audio bridge.
  // Sidecar only; no row-stride or persisted replay-format change.
  if(a.length>=8192){this.invalid=true;return;}
  a.push({t,serial,kind:typeof car.lastImpactKind==="string"?car.lastImpactKind:null,
   strength:Number.isFinite(car.lastImpactStrength)?Math.max(0,Math.min(1,car.lastImpactStrength)):0});
 }
 impactAtV88(t){
  const a=this.impactTimeline||[];let lo=0,hi=a.length;
  while(lo<hi){const mid=(lo+hi)>>1;if(a[mid].t<=t+1e-8)lo=mid+1;else hi=mid;}
  return lo?a[lo-1]:{serial:0,kind:null,strength:0};
 }''')
 insert(rel,'  const next=this.read(car);','  const next=this.read(car);this.captureImpactV88(car,next.t);if(this.invalid)return;')
 insert(rel,'''  out.skid=out.skidPresent?{wheel:out.skidWheel,frontWheel:out.skidFront}:null;''','''  const impact=this.impactAtV88(target);out.impactSerial=impact.serial;out.lastImpactKind=impact.kind;out.lastImpactStrength=impact.strength;
  out.skid=out.skidPresent?{wheel:out.skidWheel,frontWheel:out.skidFront}:null;''')
 # old replay template lacks the damage timeline, so guard each original anchor.
 src=get(rel); anchor='this.chunks=[];this.length=0;this.pending=null;'
 if src.count(anchor)!=1: raise RuntimeError(rel+' overflow anchor')
 insert(rel,anchor,anchor+'this.impactTimeline=[];')
# Existing material metadata; limited shaping using already shipped crash/scrape, no new samples.
insert(js,'d.clock=e.clock||0;d.impact=e.impactSerial||0;d.strength=e.lastImpactStrength||0;',
'''d.clock=e.clock||0;d.impact=e.impactSerial||0;d.strength=e.lastImpactStrength||0;d.impactKind=e.lastImpactKind||null;''')
insert(js,'''  if((d.impact>p.impact||d.hitSerial>p.hitSerial)&&now-this.lastHit>.21){
   const k=sat(d.strength||.24+speed*.45),hard=k>.47;
   this.cue(hard?'crash':'scrape',.23+.68*k,1.19-.34*k,now);
   this.lastHit=now;
  }''','''  const newImpact=d.impact>p.impact;
  if((newImpact||d.hitSerial>p.hitSerial)&&now-this.lastHit>.21){
   const k=sat(newImpact?d.strength:.24+speed*.45),kind=newImpact?d.impactKind:null;
   const soft=kind==='marker'||kind==='bale'||kind==='safety-net';
   const hard=k>.47&&kind!=='marker'&&(!soft||k>.75),tag=hard?'crash':'scrape';
   // Subtle variations of the approved samples, not fabricated material recordings.
   const trim=kind==='marker'?1.09:(kind==='bale'||kind==='timber'||kind==='trunk')?.91:1;
   const level=(.23+.68*k)*(soft?.77:1),rate=(1.19-.34*k)*trim;
   this.cue(tag,level,rate,now);
   this.lastHit=now;
  }''')
# Seek discards old event cooldown, but not source counters. Pause/mute unchanged.
for rel in [js,'tools/replay/ui.js']:
 insert(rel,''' ee.count=state.hits||0;ee.landingCount=state.landingCount||0;ee.landingImpact=0;ee.update(state,true);''',''' ee.count=state.hits||0;ee.landingCount=state.landingCount||0;ee.landingImpact=0;
 if(ee.scene){ee.scene.lastHit=-Infinity;ee.scene.lastJump=-Infinity;}
 ee.update(state,true);''')
# HTML must not initiate an unconditional 4.84 MB MP3 fetch when going straight into a race.
insert('dist/index.html','id="menu-track" preload="auto" loop src=','id="menu-track" preload="none" loop data-src=')
insert(js,'''  try{attempt=this.media.play()}catch(error){''','''  try{
   // Assign during the same synchronous gesture; no await that can lose autoplay permission.
   if(!this.media.getAttribute("src")&&this.media.dataset.src)this.media.setAttribute("src",this.media.dataset.src);
   attempt=this.media.play();
  }catch(error){''')
# Write candidate only after all guards succeed.
for rel,src in files.items():(root/rel).write_text(src)
print('Patched',', '.join(files))
