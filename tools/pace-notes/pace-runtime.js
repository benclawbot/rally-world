/* RALLY_CODRIVER_V92
 * Compiled from the shipped fictional course centerlines and authored hazards.
 * Voice is a local, original offline synthetic speech atlas. No speech API,
 * no external requests, no distribution of a real driver's recordings. */
const RallyPaceDataV92=__PACE_DATA__;
const rallyPaceClipV92=n=>RallyPaceDataV92.phrases[n.clip];
class RallyPaceCursorV92{
 constructor(notes,at=-24){this.notes=notes;this.reset(at)}
 reset(at){this.index=this.notes.findIndex(n=>n.lastAt>=at-1);if(this.index<0)this.index=this.notes.length;this.active=null;this.lastD=at;this.lastTime=-Infinity;this.paused=false;}
 // If a seek or dropped frame passes the entrance of a compound note,
 // a still-ahead hazard retains its own original utterance, not stale directions.
 next(index,at){const n=this.notes[index];if(!n)return null;if(n.at>=at-1)return n;
  const event=n.events.find(e=>e.at>=at-1);return event?{...event,id:n.id,lastAt:event.at,events:[event]}:null;}
 pause(at,time){if(!this.paused&&this.active){const a=this.active;if(time<a.until&&at<a.note.at-5)this.index=Math.min(this.index,a.index);this.active=null;}this.paused=true;}
 step(at,speed,time,paused=false){
  if(!Number.isFinite(at)||!Number.isFinite(speed)||!Number.isFinite(time))return null;
  if(time<this.lastTime-.05||at<this.lastD-25)this.reset(at);
  this.lastD=at;this.lastTime=time;
  if(paused){this.pause(at,time);return null}this.paused=false;
  speed=Math.max(0,Math.min(110,speed));
  while(this.index<this.notes.length&&!this.next(this.index,at))this.index++;
  if(this.active&&time>=this.active.until)this.active=null;
  if(speed<.7||this.index>=this.notes.length)return null;
  const duration=n=>rallyPaceClipV92(n).duration;
  const lead=n=>Math.max(21,Math.min(310,speed*(2.85+duration(n)+(n.priority===3?1.15:n.priority===2?.35:0))));
  const due=n=>n.at-at<=lead(n);
  let earliest=this.next(this.index,at);if(!earliest)return null;
  // Never overlap phrases. Reserve a short window for any priority-3 hazard
  // before spending time on an ordinary bend. If a truly imminent hazard
  // arrives while a routine phrase is speaking, replace rather than talk over it.
  let selected=this.index,note=earliest;
  for(let i=this.index;i<Math.min(this.notes.length,this.index+5);i++){
   const n=this.next(i,at);if(!n||n.priority!==3)continue;
   if(n.at-at>lead(n))break;
   const available=(n.at-at)/Math.max(.7,speed),busy=this.active?Math.max(0,this.active.until-time):0;
   const prep=duration(n)+busy+(i===this.index?0:duration(earliest))+.8;
   if((this.active?this.active.note.priority<3:earliest.priority<3)&&available<prep){selected=i;note=n;break}
  }
  if(this.active&&!(note.priority===3&&this.active.note.priority<3&&(note.at-at)/speed<duration(note)+this.active.until-time+.8))return null;
  if(!due(note))return null;
  this.index=selected+1;this.active={index:selected,note,at,time,until:time+duration(note)+.12};return this.active;
 }
}
class RallyPaceGuideV92{
 constructor(owner){this.owner=owner;this.cursor=null;this.program=null;this.identity=null;this.seek=-1;this.recovered=-1;this.captionUntil=-1;this.pending=null;this.voice=null;this.ctx=null;this.buffer=null;this.loadJob=null;this.currentCue=null;this.stageActive=false;
  this.enabled=true;this.volume=.75;try{const p=JSON.parse(localStorage.getItem('rally.paceV92')||'null');if(p&&typeof p.enabled==='boolean')this.enabled=p.enabled;if(p&&[0,.25,.5,.75,1].includes(p.volume))this.volume=p.volume}catch{}
 }
 element(){return typeof document!=='undefined'?document.getElementById?.('rally-pacenote-v92'):null;}
 caption(cue){const el=this.element();if(!el)return;if(!cue||!this.enabled){el.hidden=true;return;}const text=cue.note.text[0].toUpperCase()+cue.note.text.slice(1);const span=el.querySelector?.('span');if(span&&span.textContent!==text)span.textContent=text;el.setAttribute?.('data-caution',String(cue.note.priority===3));el.hidden=false;}
 prefs(){try{localStorage.setItem('rally.paceV92',JSON.stringify({enabled:this.enabled,volume:this.volume}))}catch{};}
 setEnabled(v){this.enabled=!!v;this.prefs();if(!v)this.reset();else this.ensureBank();}
 setVolume(v){if(![0,.25,.5,.75,1].includes(v))return;this.volume=v;this.prefs();if(!v)this.stop();else this.ensureBank();}
 reset(){this.stop();this.caption(null);this.cursor=null;this.currentCue=null;this.captionUntil=-1;}
 speaking(){return !!this.voice&&this.ctx?.state==='running'&&this.ctx.currentTime<this.voice.end;}
 attach(ctx,out){if(this.ctx===ctx&&this.out===out)return;this.stop();this.ctx=ctx;this.out=out;this.buffer=null;this.loadJob=null;this.failed=false;this.ensureBank();}
 ensureBank(){const ctx=this.ctx;if(!ctx||ctx.state==='closed'||this.buffer||this.loadJob||this.failed||!this.stageActive||!this.enabled||!this.volume||!ctx.decodeAudioData||typeof fetch!=='function')return;
  this.loadJob=rallyAudioAssetV88(ctx,RallyPaceDataV92.asset,1,()=>this.ctx===ctx).then(buffer=>{
   if(this.ctx!==ctx||!buffer)return;this.buffer=buffer;
  }).catch(()=>{if(this.ctx===ctx)this.failed=true;}).finally(()=>{if(this.ctx===ctx)this.loadJob=null});
 }
 stop(quiet=false){const voice=this.voice;this.voice=null;this.pending=null;if(!voice)return;
  try{const t=voice.ctx.currentTime;voice.g.gain.cancelScheduledValues(t);voice.g.gain.setTargetAtTime(0,t,.008);voice.source.stop(t+.028)}catch{}
  if(!quiet)this.owner.level?.(true);
 }
 // Mute/pause is the same existing playback permission. Captions are independent,
 // but never leave a voice playing in preview, outside a stage, or at a paused/finished run.
 gate(active){if(!active&&this.voice)this.stop(true);}
 play(cue){const c=this.ctx,clip=rallyPaceClipV92(cue.note);if(!clip||!c||c.state!=='running'||!this.buffer||!this.enabled||!this.volume||!this.owner.active?.())return false;
  this.stop(true);let source,g;try{const now=c.currentTime;source=c.createBufferSource();g=c.createGain();source.buffer=this.buffer;source.connect(g);g.connect(this.out);
  const start=Math.min(this.buffer.duration,clip.sampleOffset/RallyPaceDataV92.sampleRate),len=Math.min(clip.duration,this.buffer.duration-start);if(len<.1){source.disconnect();g.disconnect();return false}
  const end=now+len,level=this.volume*1.12;g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(level,now+.013);g.gain.setValueAtTime(level,Math.max(now+.014,end-.022));g.gain.linearRampToValueAtTime(0,end);
  const voice={ctx:c,source,g,end,cue};this.voice=voice;source.onended=()=>{try{source.disconnect();g.disconnect()}catch{}if(this.voice===voice){this.voice=null;this.owner.level?.(true)}};
  source.start(now,start,len);this.owner.level?.(true);return true;
  }catch{this.voice=null;try{source?.disconnect();g?.disconnect()}catch{}this.owner.level?.(true);return false;}
 }
 update(e,paused,soundOn){const course=e?.c,id=course?.stage?.id||'fir-pass',program=course&&!course.world?RallyPaceDataV92.stages[id]:null;
  this.stageActive=!!program&&!e.demo;const replay=e.replayTimeline||null,time=Number.isFinite(e.replayTime)?e.replayTime:(e.t||0)+(e._replayOffsetV85||0),at=e.d||0;
  if(!this.stageActive||!this.enabled||e.done){if(this.cursor||this.voice||this.pending||this.currentCue)this.reset();this.program=program;this.identity=null;return;}
  const identity=replay||course,seek=replay?(e.replaySeekSerial||0):0,recovered=e.recoveries||0;
  if(!this.cursor||this.program!==program||this.identity!==identity||this.seek!==seek||this.recovered!==recovered||time<this.cursor.lastTime-.05){
   this.reset();this.cursor=new RallyPaceCursorV92(program,at);this.program=program;this.identity=identity;this.seek=seek;this.recovered=recovered;
  }
  if(paused){this.cursor.pause(at,time);this.stop();this.caption(null);this.currentCue=null;return;}
  if(!soundOn)this.stop();else this.ensureBank();
  const yaw=e.yaw||0,speed=Math.max(0,(e.vel||0)*Math.cos(yaw)-(e.side||0)*Math.sin(yaw));
  const cue=this.cursor.step(at,speed,time,false);
  if(cue){this.currentCue=cue;this.captionUntil=cue.until+1.4;this.caption(cue);if(soundOn&&this.volume){this.stop();this.pending=cue;}}
  if(this.pending&&soundOn&&this.volume){const p=this.pending;if(time>p.time+.70||at>p.note.at+1)this.pending=null;else if(this.play(p))this.pending=null;}
  if(this.currentCue&&(time>=this.captionUntil||at>this.currentCue.note.lastAt+18)){this.currentCue=null;this.caption(null);}
 }
 syncUI(world=false){if(typeof document==='undefined'||!document.getElementById)return;const box=document.getElementById('pace-settings-v92'),on=document.getElementById('pace-enabled-v92'),vol=document.getElementById('pace-volume-v92');if(box)box.hidden=!!world;if(on){on.textContent='Co-driver: '+(this.enabled?'On':'Off');on.setAttribute('aria-pressed',String(this.enabled));}if(vol){vol.textContent='Voice: '+Math.round(this.volume*100)+'%';vol.disabled=!this.enabled;}}
 installUI(){if(typeof document==='undefined'||!document.getElementById)return;const on=document.getElementById('pace-enabled-v92'),vol=document.getElementById('pace-volume-v92');if(on)on.onclick=()=>{this.setEnabled(!this.enabled);this.syncUI();};if(vol)vol.onclick=()=>{this.setVolume(this.volume===1?0:this.volume+.25);this.syncUI();};}
}
/* END_RALLY_CODRIVER_V92 */
