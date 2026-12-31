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
/* Original compact route signs. Runtime events contain only authored phrase text,
 * so classify that exact text, never predict new directions or distances. */
function rallyPaceSignsV112(note){
 const paths={
  '6':{line:'M24 43 L24 30 Q24 20 28 13 L33 5',tip:'M23 9 L35 2 L38 16Z'},
  '5':{line:'M24 43 L24 30 Q24 21 33 14 L39 7',tip:'M27 7 L42 3 L41 18Z'},
  '4':{line:'M20 43 L20 29 Q20 20 30 16 L41 12',tip:'M31 5 L46 10 L36 21Z'},
  '3':{line:'M17 43 L17 26 Q17 18 28 18 L42 18',tip:'M34 8 L47 18 L34 28Z'},
  '2':{line:'M14 43 L14 26 Q14 12 27 12 Q35 12 41 25',tip:'M29 22 L44 30 L45 15Z'},
  '1':{line:'M12 43 L12 24 Q12 10 25 10 Q39 10 39 29 L39 33',tip:'M29 27 L39 42 L49 27Z'},
  'HP':{line:'M12 43 L12 16 Q12 7 25 7 Q38 7 38 17 L38 35',tip:'M28 31 L38 46 L48 31Z'},
  'SQ':{line:'M14 43 L14 15 L40 15',tip:'M33 5 L47 15 L33 25Z'}
 };
 const icon=(shape,mirror=false)=>'<svg aria-hidden="true" viewBox="0 0 50 50" xmlns="http://www.w3.org/2000/svg"><g '+(mirror?'transform="translate(50 0) scale(-1 1)"':'')+'>'+shape+'</g></svg>';
 const line=(d,w=3.5)=>'<path d="'+d+'" fill="none" stroke="currentColor" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>';
 const fill=d=>'<path d="'+d+'" fill="currentColor"/>';
 const turn=(g,left)=>icon(line(paths[g].line,7.3)+fill(paths[g].tip),left);
 const caution=icon(line('M25 5 L45 42 H5 Z')+line('M25 18 V28',5)+fill('M22.5 33h5v5h-5Z'));
 const snow=icon(line('M25 6 V44 M8 16 L42 34 M8 34 L42 16 M19 9 L25 15 L31 9 M19 41 L25 35 L31 41 M8 23 L15 20 L14 12 M42 27 L35 30 L36 38 M8 27 L15 30 L14 38 M42 23 L35 20 L36 12',2.8));
 const water=icon(fill('M25 4 C19 15 12 23 12 31 A13 13 0 0 0 38 31 C38 23 31 15 25 4Z')+'<path d="M18 31q0 8 8 8" fill="none" stroke="#183d4b" stroke-width="3" stroke-linecap="round"/>');
 const gravel=icon(fill('M6 37 L12 25 L22 25 L25 37Z M20 23 L26 11 L35 13 L39 23Z M29 41 L36 28 L43 31 L46 42Z M6 17 L11 11 L16 13 L18 19Z'));
 const road=icon(fill('M19 5 H31 L43 45 H7 Z')+'<path d="M25 10 V20 M25 27 V40" stroke="#183d4b" stroke-width="3" stroke-dasharray="5 4"/>');
 const crest=icon(line('M5 35 Q13 35 18 22 Q25 6 32 22 Q37 35 45 35',5));
 const jump=icon(line('M4 37 L17 22 M32 36 L45 36',5)+line('M16 16 Q26 4 39 23',3)+fill('M31 20 L43 26 L40 14Z'));
 const finish=icon(line('M10 45 V7',4)+fill('M12 8H24V18H12ZM24 18H36V28H24ZM36 8H46V18H36ZM12 28H24V38H12ZM36 28H46V38H36Z'));
 const words={one:'1',two:'2',three:'3',four:'4',five:'5',six:'6'};
 const out=[];
 const card=(kind,svg,g='',danger=false)=>{
  out.push('<div class="pace-sign" aria-hidden="true" data-kind="'+(danger?'hazard':kind)+'" data-grade="'+g+'" data-next="'+(out.length?'true':'false')+'">'+svg+'<span class="pace-grade">'+g+'</span></div>');
 };
 for(const e of note.events?.length?note.events:[note]){
  const t=String(e.text||'').toLowerCase();
  const bend=/^(left|right) (one|two|three|four|five|six)\b/.exec(t),hp=/^(hairpin|square) (left|right)\b/.exec(t);
  if(bend){const g=words[bend[2]];card('turn',turn(g,bend[1]==='left'),g);}
  else if(hp){const g=hp[1]==='hairpin'?'HP':'SQ';card('turn',turn(g,hp[2]==='left'),g);}
  else if(t.includes('jump'))card('crest',jump,'',t.includes('caution'));
  else if(t.includes('crest'))card('crest',crest,'',t.includes('caution'));
  else if(t.includes('finish'))card('finish',finish);
  else if(/ice|snow/.test(t))card('surface',snow,'',t.includes('caution'));
  else if(/water splash/.test(t))card('surface',water,'',true);
  else if(/gravel/.test(t))card('surface',gravel);
  else if(/tarmac/.test(t))card('surface',road,'',/slippery|caution/.test(t));
  else if(t.includes('grip improves'))card('surface',icon(line('M7 35 L21 21 L30 30 L44 9',5)+fill('M32 9 H44 V21Z')));
  else card('hazard',caution);
  const distance=/\b(\d{1,4}) meters\b/.exec(t);
  if(distance)out.push('<span class="pace-distance" aria-hidden="true">'+distance[1]+'</span>');
 }
 // A straight distance may belong to the compound note rather than to an event.
 const distance=String(note.text||'').match(/, (\d{1,4}) meters$/);
 if(distance&&!out.some(x=>x.includes('pace-distance')))out.push('<span class="pace-distance" aria-hidden="true">'+distance[1]+'</span>');
 return out.join('');
}

class RallyPaceGuideV92{
 constructor(owner){this.owner=owner;this.cursor=null;this.program=null;this.identity=null;this.seek=-1;this.recovered=-1;this.captionUntil=-1;this.pending=null;this.voice=null;this.ctx=null;this.buffer=null;this.loadJob=null;this.currentCue=null;this.stageActive=false;
  this.enabled=true;this.volume=.75;try{const p=JSON.parse(localStorage.getItem('rally.paceV92')||'null');if(p&&typeof p.enabled==='boolean')this.enabled=p.enabled;if(p&&[0,.25,.5,.75,1].includes(p.volume))this.volume=p.volume}catch{}
 }
 element(){return typeof document!=='undefined'?document.getElementById?.('rally-pacenote-v92'):null;}
 caption(cue){const el=this.element();if(!el)return;if(!cue||!this.enabled){el.hidden=true;return;}if(el.dataset?.note!==cue.note.text){el.innerHTML=rallyPaceSignsV112(cue.note);el.setAttribute?.('data-note',cue.note.text);el.setAttribute?.('aria-label',cue.note.text);}el.hidden=false;}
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
