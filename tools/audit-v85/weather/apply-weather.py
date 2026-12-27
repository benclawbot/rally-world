#!/usr/bin/env python3
"""Apply Rally World V85's weather changes to the V82 runtime or an independently patched derivative.
Every anchor must be unique and match the previous behavior. Never writes the input.
Usage: python apply-weather.py input.js output.js
"""
import pathlib,sys,math,struct,base64
src,dest=map(pathlib.Path,sys.argv[1:])
if src.resolve()==dest.resolve():raise ValueError('Never overwrite input')
s=src.read_text()
def rep(old,new):
 global s
 n=s.count(old)
 if n!=1: raise ValueError(f'expected one match ({n}): {old[:100]}')
 s=s.replace(old,new,1)
def between(a,b,replacement):
 global s
 assert s.count(a)==s.count(b)==1,(a[:45],b[:45])
 i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+replacement+s[j:]
# A persistent phase clock. Both the physical water and visible linkage sample the same clock
# in world mode. Fixed-weather WRC stages retain their original phase/time alignment.
rep('function rallyWiperRest(){', '''/* RALLY_WEATHER_V85: shared Schmitt-triggered phase clock and finish-to-park motor. */
function rallyWiperMotorV85(owner,t,rain,dynamic=true,seek=false){
 let m=owner._glassMotorV85;
 if(!dynamic){if(!m||m.dynamic||m.wet!==!!rain)m=owner._glassMotorV85={dynamic:false,wet:!!rain,start:rain?-Infinity:Infinity,end:rain?Infinity:-Infinity,mode:rain?'cycle':'parked',t};return m;}
 const v=Math.max(0,Math.min(1,Number(rain)||0));
 if(!m||!m.dynamic||seek||t<m.t-1e-5){
  const wet=v>=.026;
  m=owner._glassMotorV85={dynamic:true,wet,start:wet?t-t%rallyWiperPeriod:Infinity,end:wet?Infinity:-Infinity,mode:wet?'cycle':'parked',t};
 }else{
  const wet=m.wet?v>.012:v>=.026;
  if(wet&&!m.wet){if(t>=m.end)m.start=t;m.end=Infinity;}
  if(!wet&&m.wet){const turns=Math.ceil(Math.max(0,(t-m.start)/rallyWiperPeriod-1e-9));m.end=m.start+turns*rallyWiperPeriod;}
  m.wet=wet;m.t=t;m.mode=wet?'cycle':t<m.end?'finishing':'parked';
 }
 return m;
}
function rallyWiperPoseV85(m,at){
 if(!m||at<m.start-1e-7||at>=m.end-1e-8)return rallyWiperRest();
 return nt(!m.dynamic?at:at-m.start);
}
function rallyWiperRest(){''')
rep('{angle:Yt,extension:Ke,rate:Zt}=this.c.stage?.rain===false?rallyWiperRest():nt(u)',"""glassMotorV85=rallyWiperMotorV85(this,u,this.c.world?(this.c.weather?.rain||0)+.25*(this.c.weather?.snow||0):(this.c.stage?.rain!==false),!!this.c.world,!!this.replaySeeking),{angle:Yt,extension:Ke,rate:Zt}=rallyWiperPoseV85(glassMotorV85,u)""")
rep('It.glassMotion={forward:this.vel,side:this.side,yawRate:this.slip,roll:this.roll,steer:this.steer};','It.glassMotion={forward:this.vel,side:this.side,yawRate:this.slip,roll:this.roll,steer:this.steer,motor:glassMotorV85};')
# No brute-force warmup. Reconstruct bounded, deterministic, already-swept initial beads
# (including some side-glass runnels); subsequently use original per-bead simulation and contacts.
a='reset(e=0,motion=null){this.seed=83952,this.beads=[],this.credit=0,this.t=-Math.ceil(rallyWiperPeriod/Ti)*Ti,'
b=' const forward=Number.isFinite(motion?.forward)?motion.forward:t,side='
between(a,b,'''reset(e=0,motion=null,at=0){
 this.t=at;this.credit=0;this.seedIntensity=this.intensity;
 let seed=(83952^Math.imul(Math.floor(at*60+1e-6),2654435761))>>>0;
 const mul=Math.imul,rand=()=>((seed=mul(1664525,seed)+1013904223>>>0)*2.3283064365386963e-10);
 const old=this.beads||[];old.length=0;this.beads=old;this.rebuilds=(this.rebuilds||0)+1;this.lastSteps=0;
 const m=motorFor(this,motion,at),pose=rallyWiperPoseV85(m,at);this.prev=pose;
 const R=wn(this.intensity||0,0,1);if(R<=0){this.seed=seed;return;}
 // Cold camera re-entry should not empty the glass. Match V82's measured heavy-rain
 // split between nuclei and filaments without 155 historical full solver passes.
 const flow=wn((motion?.forward??e)/36,0,1.56),cross=wn(-(motion?.side||0)*.043-(motion?.yawRate||0)*.105,-.62,.62),ff=flow*flow;
 const nHeads=Math.round((this.worldWeather?1675:1760)*R**.84),nTracks=Math.round((2020+550*wn(Math.abs(e)/36,0,1))*R**.96);
 const active=this.activeSeedV85||=([]),pool=this.resetPoolV85||=([]);active.length=0;let pc=0;
 // Only retain the last bounded reconstruction; no per-seek allocation of thousands of heads.
 const place=(x,y,r,side,dx,dy,trail,key,life,age,slip)=>{
  let b=pool[pc];if(!b)pool[pc]=b={x,y,r,side,dx,dy,trail,key,life,age,slip};
  else{b.x=x;b.y=y;b.r=r;b.side=side;b.dx=dx;b.dy=dy;b.trail=trail;b.key=key;b.life=life;b.age=age;b.slip=slip;}pc++;old.push(b);return b;};
 const start=m.dynamic?m.start:0,cycle=((at-start)/rallyWiperPeriod%1+1)%1,cut=m.mode!=='parked';
 const table=glassPhaseTableV85();
 for(let k=0;old.length<nHeads&&k<nHeads*3+16;k++){
  const side=rand()<.24,x=side?.874+rand()*.747:-.821+rand()*1.536,y=rand()*.763-.005;
  const size=rand(),r=(.00102+.0031*size*size+.00012*rand())*(side?1.22:1.06),age=rand()*2.4;
  if(!side&&cut){
   const A=Sl(x,y);if(A>rallyWiperPark&&A<rallyWiperFar){
    const rad=As(x*x+y*y),idx=wn(Math.round((A-rallyWiperPark)*(255/(rallyWiperFar-rallyWiperPark))),0,255)*2,ext=table[idx],f=table[idx+1];
    if(rad>=rallyWiperRubberInner+ext-r&&rad<=rallyWiperRubberOuter+ext+r){
     const since=En((cycle-f+1)%1,(cycle+f)%1)*rallyWiperPeriod;
     if(age>since&&(!m.dynamic||at-start>=since))continue;
    }
   }
  }
  const key=rand(),slip=rand()*.00168+.00227,slide=wn((r-slip+.00074*ff)*1410,0,1),drag=wn((r-.0024)*424,0,1);
  const dx=slide*(side?-.33*ff+cross*.30:x*.185*ff+cross),dy=slide*((side?.015:.403)*ff-.062-drag*.205);
  const head=place(x,y,r,side,dx,dy,false,key,1.71+key*7.6,En(age,1.69+key*7.5),slip);if(slide>.22)active.push(head);
 }
 const n=active.length;
 for(let k=0;k<nTracks&&n;k++){
  const h=active[(rand()*n)|0],behind=.012+rand()*.106,key=rand(),age=.013+rand()*.22;
  const x=h.x-h.dx*behind+(rand()-.5)*h.r*.62,y=h.y-h.dy*behind;
  if(y<-.015||y>.775||(!h.side&&x>.767)||(h.side&&x<.85))continue;
  place(x,y,h.r*(.34+.24*rand()),h.side,h.dx*.48,h.dy*.48,true,key,.31+key*.43,age,h.slip);
 }
 this.seed=seed;
}
update(e,t,n,motion=null){this.t+=e;
 const motor=motorFor(this,motion,this.t);
 if(this.intensity===0&&!this.beads.length){this.prev=rallyWiperPoseV85(motor,this.t);return}
 let i=rallyWiperPoseV85(motor,this.t),s=this.prev;
''')
# The static crossing phase/extension tables are tiny; positions and speeds still come from
# current car motion and its actual linkage. Normal per-frame physics retains exact contours.
rep('function rallyWiperRest(){', """let glassPhaseCacheV85;
function glassPhaseTableV85(){if(glassPhaseCacheV85)return glassPhaseCacheV85;const a=new Float32Array(512);for(let i=0;i<256;i++){const t=i/255,A=rallyWiperPark+t*(rallyWiperFar-rallyWiperPark);a[i*2]=rallyWiperExtension(A);a[i*2+1]=Math.acos(1-2*t)/(2*Math.PI);}return glassPhaseCacheV85=a;}
function rallyWiperRest(){""")
rep('Tn=/* RALLY_GLASS_RUNOFF_V78 */class', '''motorFor=(sheet,motion,time)=>motion?.motor||rallyWiperMotorV85(sheet,time,sheet.worldWeather?sheet.intensity:1,sheet.worldWeather),Tn=/* RALLY_GLASS_RUNOFF_V78 */class''')
a='advance(e,t,n,motion=null){for((e<this.t-1e-5||e-this.t>2.2'
b='let i=this.buffer,s=0;for(let a of this.beads)'
between(a,b,'''advance(e,t,n,motion=null){
 // Keep normal 60-Hz integration; for a late frame compress the remaining elapsed
 // time to at most two solver passes. Real camera cuts reconstruct instantly.
 this.lastSteps=0;const elapsed=e-this.t;
 if(this.first===undefined||(this.first===true&&this.seedIntensity!==this.intensity)||elapsed< -1e-5||elapsed>.23){this.reset(t,motion,e);this.first=false;}
 else if(elapsed>=Ti-1e-6){
  this.first=false;const count=Math.min(2,Math.max(1,Math.floor((elapsed+1e-6)/Ti)));
  const dt=elapsed>2*Ti?elapsed/count:Ti;
  for(let j=0;j<count;j++){this.update(dt,t,n,motion);this.lastSteps++;}
 }
 ''')
# Gated terrain reads. Active storm position/base is exactly the V82 sample.
rep('base=world?.terrainHeight?.(cx,cz)||0,core=','base=strength>0?(world?.terrainHeight?.(cx,cz)||0):0,core=')
rep('base:world?.terrainHeight?.(x,zfull)||0,height:340','base:sstrength>0?(world?.terrainHeight?.(x,zfull)||0):0,height:340')
# Deterministic baked prefix integral of V81 velocity field along actual three curved-core
# rings and near-ground dust ring. Float32, 311 x 6; linear within 1s; never integrate a seek.
def sm(lo,hi,v):
 t=max(0,min(1,(v-lo)/(hi-lo)));return t*t*(3-2*t)
def dsm(lo,hi,v):
 t=max(0,min(1,(v-lo)/(hi-lo)));return 6*t*(1-t)/(hi-lo)
def rates(q):
 H=850+95*math.sin(q*.02);R0=72+14*math.sin(q*.038);strength=sm(0,42,q)*(1-sm(268,310,q))
 shape=[119+29*math.sin(q*.027)+12*math.sin(q*.091),64+39*math.sin(q*.018+1.2),-33+26*math.sin(q*.044+1.4),24+30*math.cos(q*.039+.63)]
 vals=[];ax=ra=0
 for k,u in enumerate([.08,.43,.82,6/H]):
  h=u*H;R=R0*(1+1.36*u*u);Rp=2.72*R0*u/H
  cx=shape[0]*u*u+shape[2]*4*u*(1-u);cz=shape[1]*u*u+shape[3]*4*u*(1-u)
  r=R if k<3 else math.hypot(R0-cx,-cz)
  gr=r/R;q2=gr**2;g=math.exp(-.5*q2);boundary=strength*(1-sm(220,880,r))
  top=1-sm(.84,1.09,u);topd=-dsm(.84,1.09,u)/H;rise=1-math.exp(-h/38);rd=math.exp(-h/38)/38
  P=rise*top;pd=rd*top+rise*topd
  vr=-.5*37*boundary*r*g*(pd+P*r*r*Rp/(R**3));vz=37*boundary*g*P*(1-.5*q2)
  vt=63*boundary*(2*gr/(1+q2))*(1-.22*u)*top
  if k<3:
   vals.append(vt/max(12,R));ax+=vz/(3*max(18,R0));ra+=vr/(3*max(18,R))
  else: vals.extend([ax,ra,vt/max(14,R0)])
 return vals
p=[0.]*6;raw=[*p]
for i in range(310*8):
 r=rates((i+.5)/8)
 r[4]+=(p[1]%(2*math.pi))*.045
 p=[v+d/8 for v,d in zip(p,r)]
 if i%8==7:raw.extend(p)
data=base64.b64encode(struct.pack('<'+'f'*len(raw),*raw)).decode()
a=' function prepareState(frame,world,e,time){'
b=' function fill(frame,world,out){\n  const e=frame.weather?.extreme?.tornado;'
between(a,b,''' // Baked certified event-time integral. Lazy decode only in the opt-in active funnel.
 const phaseDataV85="'''+data+'''";let phaseAtlasV85;
 function phaseAtlas(){
  if(!phaseAtlasV85){const ab=new ArrayBuffer(311*6*4),u=new Uint8Array(ab),alpha="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let bits=0,acc=0,j=0;
   for(const c of phaseDataV85){const v=alpha.indexOf(c);if(v<0)break;acc=(acc<<6)|v;bits+=6;if(bits>=8){bits-=8;u[j++]=(acc>>bits)&255;}}
   const view=new DataView(ab);phaseAtlasV85=new Float32Array(311*6);for(let i=0;i<phaseAtlasV85.length;i++)phaseAtlasV85[i]=view.getFloat32(i*4,true);
  }return phaseAtlasV85;
 }
 function prepareState(frame,world,e,time){
  const owner=world&&typeof world==='object'?world:fallback,weather=frame.weather||{};
  let s=states.get(owner);if(!s){s={phase:[0,0,0],slopeX:0,slopeZ:0,lastTerrain:-Infinity,dustSource:.52};states.set(owner,s);}
  const q=clamp(e.phase??0,0,310),whole=Math.floor(q),f=q-whole,aq=phaseAtlas(),i=whole*6,j=Math.min(310,whole+1)*6;
  for(let k=0;k<3;k++)s.phase[k]=period(mix(aq[i+k],aq[j+k],f));
  s.axial=mix(aq[i+3],aq[j+3],f);s.radial=period(mix(aq[i+4],aq[j+4],f));s.dustPhase=period(mix(aq[i+5],aq[j+5],f));
  // Fixed-quarter-second geographical anchor, independent of dropped frames/seek history.
  const sampleQ=Math.floor(q*4)*.25,baseX=e.x-10.1*(q-sampleQ),baseZ=e.z-2.3*(q-sampleQ)-100*(Math.sin(q*.037)-Math.sin(sampleQ*.037));
  if((s.lastTerrain!==sampleQ||Math.abs(baseX-s.cx)>.01||Math.abs(baseZ-s.cz)>.01)&&world?.terrainHeight){
   const d=48;s.slopeX=clamp((world.terrainHeight(baseX+d,baseZ)-world.terrainHeight(baseX-d,baseZ))/(2*d),-.38,.38);
   s.slopeZ=clamp((world.terrainHeight(baseX,baseZ+d)-world.terrainHeight(baseX,baseZ-d))/(2*d),-.38,.38);
   const b=world.biomeMix?.(baseX,baseZ)||{};s.dustSource=clamp(.63+.20*(b.desert||0)+.18*(b.canyon||0)-.27*(b.forest||0)-.56*(b.snow||0),.10,.95);
   s.lastTerrain=sampleQ;s.cx=baseX;s.cz=baseZ;
  }
  relativeFlow(e,e.x+e.radius,e.z,6,vf);
  s.water=clamp(.40+.45*(weather.cover??.65)+.21*(weather.rain||0),.31,1)*(.62+.38*e.strength);
  s.dust=clamp((Math.abs(vf[4])+Math.abs(vf[3])-14)/52)*s.dustSource*(1-.68*(weather.wetness||0))*(1-.83*(weather.snowCover||0));
  return s;
 }
''')
# Use local relative wind in severe weather. Keep the prior ordinary wind mix exact.
rep("d.birds=(s.biome==='desert'||s.biome==='canyon'||w.daylight<.25)?0:1;",'''const ex=w.extreme,wx=ex?.wind?.[0]||0,wz=ex?.wind?.[1]||0,storm=Math.max(0,Math.min(1,Math.max(ex?.tornado?.local||0,ex?.sandstorm?.local||0)));
 const head=(c.pose?.heading||0)+(e.yaw||0),sin=Math.sin(head),cos=Math.cos(head),fw=e.vel||0,side=e.side||0;
 d.stormWind=storm;d.relativeAir=storm?Math.hypot(wx-(fw*sin+side*cos),wz-(fw*cos-side*sin)):Math.abs(fw);
 const daylight=w.daylight??(c.stage?.typ==='alp'?0:1),dawn=Math.max(0,Math.min(1,(daylight-.18)/.16));
 d.birds=(s.biome==='desert'||s.biome==='canyon'?0:dawn)*(1-storm)*(1-storm);
''')
rep("this.loop('wind',(.012+.255*speed**1.6+(d.airborne?.14:0))*(d.inside?.56:1),.76+.44*speed,now,.12);",'''const gale=sat(d.stormWind),air=speed+(sat((d.relativeAir||0)/52)-speed)*gale;
  this.loop('wind',(.012+.255*air**1.6+gale*.085+(d.airborne?.14:0))*(d.inside?.56:1),.76+.44*air+.07*gale,now,.12);''')
# Match existing per-chassis optical origin/axis in world units (x,y,z-up). No new draw,
# texture sample, geometry, shadow, or volumetric passes. Bind only on active FX draw.
marker='function rallyAirWeather(gl,stage,small){'
rep(marker,'''/* Bounded backscatter in the actual car's dipped beam, evaluated only where weather already draws.
The optical field is shared by droplets, flakes, sand and the opt-in existing storm integrator. */
const rallyWxLampShaderV85=`
 uniform vec4 rwWxLampPos,rwWxLampAim;
 float rwWxLampV85(vec3 pos){
  if(rwWxLampPos.w<=0.)return 0.;
  vec3 q=pos-rwWxLampPos.xyz;float z=dot(q,rwWxLampAim.xyz);
  if(z<0.||z>58.)return 0.;
  vec3 off=q-rwWxLampAim.xyz*z;
  float x=dot(q.xy,vec2(rwWxLampAim.y,-rwWxLampAim.x));
  vec2 d=vec2(x/(1.8+.21*z),(off.z+.024*z)/(.8+.060*z));
  float r2=dot(d,d);if(r2>=1.)return 0.;
  return rwWxLampPos.w*(1.-r2)*(1.-r2)*smoothstep(.2,2.,z)*(1.-smoothstep(30.,58.,z))/(1.+.0014*z*z);
 }`;
function rallyWxLampV85(gl,u,frame,stage){
 const m=frame.chassis,w=frame.weather,k=stage?.typ,power=Math.max(0,Math.min(1,w?.lamps??(k==="alp"?1:0)));
 if(!power||!m){gl.uniform4f(u.rwWxLampPos,0,0,0,0);return;}
 gl.uniform4f(u.rwWxLampPos,m[12]+1.63*m[4],m[13]+1.63*m[5],m[14]-.565+1.63*m[6],power);
 const len=Math.hypot(m[4],m[5],m[6])||1;gl.uniform4f(u.rwWxLampAim,m[4]/len,m[5]/len,m[6]/len,0);
}
'''+marker)
rep('uniform vec4 habSoil; // x,y actual sampled ground anchor','${rallyWxLampShaderV85}\n uniform vec4 habSoil; // x,y actual sampled ground anchor')
rep('uv=quad;look=vec4(salt?3.:float(kind),opacity,d,ambient);','float lamp=rwWxLampV85(pos);uv=quad;look=vec4(salt?3.:float(kind),opacity*(1.+lamp*.82),d,ambient+lamp*.90);')
rep("'ambientWind','saltOffset','soilSlope','habSoil'","'ambientWind','saltOffset','soilSlope','habSoil','rwWxLampPos','rwWxLampAim'")
rep('  // Upload only where dust actually exists; normal air output remains exact.','  rallyWxLampV85(gl,uniforms,frame,stage);\n  // Upload only where dust actually exists; normal air output remains exact.')
rep('uniform vec4 stormEye,stormLight,stormAmbient,stormKey;','uniform vec4 stormEye,stormLight,stormAmbient,stormKey;\n ${rallyWxLampShaderV85}')
rep('   L+=T*a*clamp(lit,vec3(.003),vec3(1.));','   if(rwWxLampPos.w>0.)lit+=scatter.rgb*vec3(.74,.66,.51)*rwWxLampV85(p);\n   L+=T*a*clamp(lit,vec3(.003),vec3(1.));')
rep("'stormActive','stormStepCap','stormHDR',...torNames","'stormActive','stormStepCap','stormHDR','rwWxLampPos','rwWxLampAim',...torNames")
rep('gl.uniform4f(u.stormEye,frame.eye[0],frame.eye[1],frame.eye[2],1);','gl.uniform4f(u.stormEye,frame.eye[0],frame.eye[1],frame.eye[2],1);rallyWxLampV85(gl,u,frame,null);')
# Add forward-scattered light to *existing* Open World fog even without flakes or rain.
# No camera-space spray or extra pass. World weather already binds both player headlamp uniforms.
rep("if(x==='Lens'||x==='Chase lens'){\n  E=E.replace('void main(){','uniform highp sampler3D filmLUT;",'''if(worldMode&&E.includes('vec3 atmosphere(vec3 c,vec3 ray,float dist,int pass){')&&E.includes('uniform vec4 stageAim,beamOrigin;')&&E.includes('worldSky')){
  const fogOpen='vec3 atmosphere(vec3 c,vec3 ray,float dist,int pass){';
  const fogCode=rallyWxLampShaderV85.replace('uniform vec4 rwWxLampPos,rwWxLampAim;','').replaceAll('rwWxLampPos.w','worldWeather.w').replaceAll('rwWxLampPos.xyz','beamOrigin.xyz').replaceAll('rwWxLampAim.xyz','stageAim.xyz').replaceAll('rwWxLampAim.y','stageAim.y').replaceAll('rwWxLampAim.x','stageAim.x')+`
  vec3 rwWxFogV85(vec3 c,vec3 ray,float d,int pass){
   if(pass!=0||worldSky.z<.035||worldWeather.w<=.075||worldSky.x>=.62||d<1.)return c;
   // Two bounded samples over only the visible 60m of the view segment; never behind the surface.
   float len=min(d,60.);vec3 dir=ray/max(.01,d);
   float b=.5*(rwWxLampV85(eye.xyz+dir*(len*.25))+rwWxLampV85(eye.xyz+dir*(len*.70)));
   float scatter=b*.12*(1.-exp(-len*.022*worldSky.z))*(1.-smoothstep(.18,.62,worldSky.x));
   return sqrt(c*c+vec3(.94,.83,.65)*scatter);
  }`;
  E=E.replace(fogOpen,fogCode+'\\n'+fogOpen)
     .replace('c=mix(c,air,airAmount);\\n #endif','c=mix(c,air,airAmount);\\n #endif\\n c=rwWxFogV85(c,ray,dist,pass);')
     .replace('c=sqrt(mix(c*c,air*air,haze*.62));','c=sqrt(mix(c*c,air*air,haze*.62));c=rwWxFogV85(c,ray,d,passKind);');
 }
 if(x==='Lens'||x==='Chase lens'){
  E=E.replace('void main(){','uniform highp sampler3D filmLUT;''')
dest.write_text(s)
