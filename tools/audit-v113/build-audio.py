from pathlib import Path
import sys
p=Path(__file__).resolve().parents[2];s=Path(sys.argv[1] if len(sys.argv)>1 else p/'dist/rally-d11d2b171178bbf5.js').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a[:160],s.count(a));s=s.replace(a,b)
# Existing recordings stay unmodified; make real load state continuous but shift torque cut immediate.
sub('this.prevGear=null;this.prevPedal=0;this.downshift=false;this.lastEvent=-10;this.lastTick=null;this.armed=false;', 'this.prevGear=null;this.prevPedal=0;this.downshift=false;this.lastEvent=-10;this.lastTick=null;this.armed=false;')
sub('this.armed=false;this.prevGear=null;this.prevPedal=0;this.downshift=false;this.boost=0;return empty;', 'this.armed=false;this.prevGear=null;this.prevPedal=0;this.downshift=false;this.boost=0;return empty;')
sub('const load=this.smooth((effective-.08)/.46),powerLoad=Math.max(load,.83*match);', """// 28ms native audio gain ramps already handle the genuine on/off-load crossfade.
  // Do not double-filter load or obscure quick sequential shifts. The cut/recovery
  // follows the actual physical shift window rather than an arbitrary audio delay.
  const load=this.smooth((effective-.08)/.46),powerLoad=Math.max(load,.83*match);
  const engaged=shift?.25+.75*this.smooth((.14-d.shift)/.096):1;""")
sub('const throttleGain=shift?.48+.42*match:1;', 'const throttleGain=shift?Math.max(.33+.47*engaged,.48+.42*match):1;')
sub("put(whine,meshMix,.024+Math.min(1,speed/32)*(.028+.018*load)*(shift?.30:1),", "put(whine,meshMix,(.024+Math.min(1,speed/32)*(.028+.018*load))*(.30+.70*engaged)*(d.inside?1.10:1),")
sub('whine:whine?meshMix:this.clamp(coverage)*this.smooth(speed/4)*(1-.3*limMix)', 'whine:whine?meshMix:0')
# Cost reduction: persistent sorted arrays for tracks, not repeat per-frame filtering/sorting. Invalidate on decode.
sub('this.ctx=ctx;this.id=id;this.definition=rallyRecordedProfiles[id];this.tracks=new Map();','this.ctx=ctx;this.id=id;this.definition=rallyRecordedProfiles[id];this.tracks=new Map();this.kindCache=new Map();')
sub('this.tracks.set(t.name,entry);','this.tracks.set(t.name,entry);this.kindCache.delete(t.kind);')
sub('get(kind){return Array.from(this.tracks.values()).filter(t=>t.kind===kind);}', 'get(kind){let t=this.kindCache.get(kind);if(!t){t=Array.from(this.tracks.values()).filter(v=>v.kind===kind).sort((a,b)=>(a.rpm||0)-(b.rpm||0));this.kindCache.set(kind,t)}return t;}')
sub('list=list.filter(t=>t.rpm).sort((a,b)=>a.rpm-b.rpm);if(!list.length)return [];','if(!list.length)return [];')
# Existing road/skid loops, no extra voices; actual tyre contact slip; surfaces use appropriate acoustic model.
sub('d.sliding=Math.max(0,(Math.abs(e.side||0)-1.4)/5,e.handPressure||0,(e.burnSpeed||0)/20);', '''// Seat-of-the-pants lateral velocity alone confuses ordinary fast turns with skids.
 const abs=Math.abs,sat=x=>Math.max(0,Math.min(1,x||0)),speed=Math.max(0,Math.hypot(fw,side)),skid=e.skid;
 const slipF=skid&&Number.isFinite(skid.frontWheel)&&Number.isFinite(skid.frontContact)?abs(skid.frontWheel-skid.frontContact):0;
 const slipR=skid&&Number.isFinite(skid.wheel)?abs(skid.wheel-(skid.rearContact??fw)):0;
 const lateral=abs(Math.atan2(side,Math.max(2,abs(fw))));
 const tyreScrub=sat((lateral-.055)/.25)*sat((speed-1)/7);
 const rollingSlip=sat((Math.max(slipF,slipR)-.65)/8);
 const locked=sat(e.rearLock)*sat((speed-1)/7);
 const burn=sat((e.burnSpeed||0)/14);
 d.sliding=e.airborne?0:Math.max(tyreScrub,rollingSlip,locked,burn);
 d.slipEnergy=e.airborne?0:Math.max(sat((Math.max(slipF,slipR)-.35)/12),tyreScrub,burn);
 d.burnSlip=burn;''')
sub("this.loop('spray',touch*wet*(1-snow)*.45,rate,now,.07);\n  this.loop('snow',touch*snow*.98,rate*.97,now,.04);\n  this.loop('gravel',touch*loose*(.78+.31*gas)*(1-.26*wet),rate*1.19,now,.035);\n  this.loop('skid',touch*sat(d.sliding)*.35*(1-snow)*(1-.9*loose)*(1-.53*wet),.83+.25*speed,now,.044);", """const slip=sat(d.sliding),friction=sat(d.slipEnergy??slip),burn=d.airborne?0:sat(d.burnSlip),scrub=Math.max(touch*slip,burn*.66);
  // On loose surfaces the same shear makes stone ticks/snow crunch, not rubber squeal.
  this.loop('spray',(touch*.45+scrub*.16)*wet*(1-snow),rate*(1+.10*friction),now,.07);
  this.loop('snow',(touch*.83+scrub*.18)*snow,rate*(.97+.13*friction),now,.04);
  this.loop('gravel',(touch*(.78+.26*gas)+scrub*.27)*loose*(1-.26*wet),rate*(1.19+.10*friction),now,.035);
  this.loop('skid',scrub*.43*(1-snow)*(1-.94*loose)*(1-.61*wet),.80+.25*speed+.07*friction,now,.044);""")
# Camera-specific lowpass/shelf on actual recorded + worklet engine paths. No cabin reverb resource.
sub('this.out=destination;\n  this.carTicket=0;', 'this.out=destination;\n  this.carTicket=0;') # marker confirms location
sub("const c=this.ctx,s=c.createBufferSource(),g=c.createGain();\n  s.buffer=rec.buffer;s.playbackRate.value=rate;s.connect(g);g.connect(this.out);g.gain.value=gain;", """const c=this.ctx,s=c.createBufferSource(),g=c.createGain();
  s.buffer=rec.buffer;s.playbackRate.value=rate;s.connect(g);g.connect(this.out);g.gain.value=gain;
  // Two-millisecond onset only, preserves authentic impact envelope and avoids clicks.
  g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(gain,now+.002);""")
sub("const level=(.23+.68*k)*(soft?.77:1),rate=(1.19-.34*k)*trim;", "const level=(.085+.76*k**.78)*(soft?.70:1)*(d.inside?1:.92),rate=(1.19-.34*k)*trim;")
# New bus: physical attenuation of exterior engine highs when behind closed glass.
# Keep co-driver and scene ambience on their existing routes, not processed twice.
sub('this.node=new RallyNativeAudio(c);this.node.connect(this.gain);this.live=true;', 'this.node=new RallyNativeAudio(c);this.node.connect(this.driveInputV113||this.gain);this.live=true;')
sub('new RallyRecordedEngine(c,this.gain,id,()=>{if(c===this.ctx){this.send();this.level(true)}})', 'new RallyRecordedEngine(c,this.driveInputV113||this.gain,id,()=>{if(c===this.ctx){this.send();this.level(true)}})')
sub('new RallyRecordedEngine(c,this.gain,id,()=>{if(c===this.ctx){this.send();this.level(true);}})', 'new RallyRecordedEngine(c,this.driveInputV113||this.gain,id,()=>{if(c===this.ctx){this.send();this.level(true);}})')
sub('this.gain.connect(guard);guard.connect(c.destination);this.pace.attach(c,guard);', '''this.gain.connect(guard);guard.connect(c.destination);this.pace.attach(c,guard);
    this.driveInputV113=null;this.driveShelfV113=null;this.drivePerspectiveV113=null;
    if(c.createBiquadFilter){
     const lp=this.driveInputV113=c.createBiquadFilter(),shelf=this.driveShelfV113=c.createBiquadFilter();
     lp.type='lowpass';lp.frequency.value=15500;lp.Q.value=.60;
     shelf.type='lowshelf';shelf.frequency.value=125;shelf.gain.value=-.7;
     lp.connect(shelf);shelf.connect(this.gain);
    }''')
sub('n.connect(this.gain);this.node=n;this.live=true;', 'n.connect(this.driveInputV113||this.gain);this.node=n;this.live=true;')
sub('this.pace.gate(this.active());if(!this.node||!this.data)return;\n  const d={...this.data,active:this.active(),limiting:this.atLimit};', '''this.pace.gate(this.active());if(!this.node||!this.data)return;
  const d={...this.data,active:this.active(),limiting:this.atLimit};
  if(this.driveInputV113&&this.drivePerspectiveV113!==!!d.inside){
   this.drivePerspectiveV113=!!d.inside;const now=this.ctx.currentTime;
   // One existing stereo signal, two cheap native biquads. 85ms perspective ramp.
   this.driveInputV113.frequency.setTargetAtTime(d.inside?5200:15500,now,.085);
   this.driveShelfV113.gain.setTargetAtTime(d.inside?2.1:-.7,now,.085);
  }''')
Path(sys.argv[2] if len(sys.argv)>2 else 'audio-v113-candidate.js').write_text(s)
