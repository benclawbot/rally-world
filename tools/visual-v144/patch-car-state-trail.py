#!/usr/bin/env python3
"""V143 isolated vehicle dirt state and stage trail lighting (no GPU atlas). Separate modes
dirt / trail / both. No rain droplet shader, particle geometry or physics edits."""
from pathlib import Path
import hashlib,sys

def patch(s,dirt=True,trail=True):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n!=1:raise ValueError(f'Expected exactly one anchor, found {n}: {a[:110]}')
  s=s.replace(a,b,1)
 if dirt:
  rep('rackTrim:0,dirtFront:0,dirtRear:0,dirtWake:0,roadWheelAngle:null','rackTrim:0,dirtFront:0,dirtRear:0,dirtWake:0,_dirtActiveV143:false,roadWheelAngle:null')
  a=s.index('function rallyDirtTick(car,dt){');b=s.index('\nvar{sin:le,cos:vs,abs:xl',a)
  old=s[a:b];assert 'function rallyDirtRead' in old and 'Math.max(expected' in old
  s=s[:a]+'''// RW_DIRT_WASH_V143: real wheel slip and local wetness deposit grime;
// actual falling rain and clean wet surfaces remove it. No physical force
// reads these visual state variables. Retain the existing three tape fields.
function rallyDirtWeatherV143(car){
 const w=car.c.world?car.c.weather:RallyStageWeatherV124.cached(car,car.c.stage,car.t||0);
 const sat=x=>Math.max(0,Math.min(1,Number.isFinite(x)?x:0));
 return {wet:sat(w?.wetness),rain:sat(w?.rain)};
}
function rallyDirtStepV143(load,dt,gain,loss){
 gain=Math.max(0,gain);loss=Math.max(0,loss);const rate=gain+loss;
 if(rate<1e-9)return load;
 const eq=gain/rate;return Math.max(0,Math.min(1,eq+(load-eq)*Math.exp(-rate*dt)));
}
function rallyDirtTick(car,dt){
 if(!(dt>0))return;
 const m=rallyDirtSource(car),v=Math.abs(car.vel||0),lateral=Math.abs(car.side||0),clamp=x=>Math.max(0,Math.min(1,x));
 const {wet,rain}=rallyDirtWeatherV143(car),speed=clamp(v/28),ground=car.airborne?0:1;
 // Actual moving tyres throw wetter, heavier aggregate. A clean wet road
 // has little source material; standing rain can wash even a parked car.
 const fw=Math.abs(car.skid?.frontWheel??car.vel??0),rw=Math.abs(car.burnSpeed||car.skid?.wheel||v*(1-(car.rearLock||0)));
 const transport=m.density*(1+.72*wet*Math.min(1,m.density))*ground;
 const f=(fw+.42*Math.abs(fw-v)+.50*lateral)*transport;
 const r=(rw+.74*Math.abs(rw-v)+.72*lateral)*transport;
 const clean=clamp(1.-2.1*m.density);
 const wash=rain*(.019+.012*speed)+ground*clean*wet*.023*speed;
 // Start-of-preview seed remains deterministic, but don't impose an
 // ever-growing distance floor on a running/replayed wet car.
 if(!car._dirtActiveV143){
  if(car.demo&&!car.c.world&&car.d>4){
   const d=Math.max(0,car.d),seed=rate=>1-Math.exp(-m.density*d*rate);
   car.dirtFront=Math.max(car.dirtFront||0,seed(.0025));
   car.dirtRear=Math.max(car.dirtRear||0,seed(.0036));
   car.dirtWake=Math.max(car.dirtWake||0,seed(.0020));
  }
  car._dirtActiveV143=true;
 }
 car.dirtFront=rallyDirtStepV143(car.dirtFront||0,dt,f*.0025,wash*.95);
 car.dirtRear=rallyDirtStepV143(car.dirtRear||0,dt,r*.0036,wash*.72);
 car.dirtWake=rallyDirtStepV143(car.dirtWake||0,dt,(.20*f+.80*r)*.0020,wash*.48);
}
function rallyDirtRead(car){
 const m=rallyDirtSource(car);
 // Replays carry the original three fields; running, completed, or actual
 // stepped states never use the preview-only seed. Open World road station
 // is not travelled distance, so it must not invent instant grime.
 if(car._dirtActiveV143||car.running||car.done||car.c.world)
  return [car.dirtFront||0,car.dirtRear||0,car.dirtWake||0,m.snow];
 const travel=Math.max(0,car.d||0),expected=rate=>1-Math.exp(-m.density*travel*rate);
 return [Math.max(expected(.0025),car.dirtFront||0),Math.max(expected(.0036),car.dirtRear||0),Math.max(expected(.0020),car.dirtWake||0),m.snow];
}'''+s[b:]
 if trail:
  # Inject at existing pre-CSM shader stage, where existing world-specific
  # V111 trail handling is already established. Keep OW byte-identical.
  anchor="   if(world&&name==='Tyre trail'&&vert.includes('out vec3 lightField;')){"
  rep(anchor,'''   if(!world&&name==='Tyre trail'&&vert.includes('out vec3 lightField;')){
    // RW_TRAIL_STAGE_WEATHER_V143: WRC trail used fixed initial climate
    // constants, even though the stage sun/sky/headlamps changed in play.
    // Use the already updated weather uniforms; no extra particle draws.
    const sun=vert.match(/dot\\((vec3\\([^)]*\\)),dx\\)/)?.[1];
    if(sun){
     vert=vert.replaceAll(sun,'sunlight');
     const nightTrail=vert.includes('out vec3 localLight;');
     if(nightTrail){
      vert=vert.replace('out vec3 lightField;','uniform vec3 sunlight;uniform vec4 rwStageWx;uniform mat4 vSun;uniform highp sampler2DShadow sunDepth;\\nout vec3 lightField;');
      vert=vert.replace('float exposure=0.;',`vec3 st=(vSun*vec4(sampleP+normalize(sunlight)*.065,1.)).xyz*.5+.5;
      float border=max(abs(st.x-.5),abs(st.y-.5)),exposure=1.;
      if(border<.494&&st.z>.001&&st.z<.999)exposure=mix(texture(sunDepth,vec3(st.xy,st.z-.00036)),1.,smoothstep(.425,.494,border));`)
       .replace('localLight=headlamps(sampleP)+','localLight=rwStageWx.z*headlamps(sampleP)+')
       .replace('tail*(.045+.55*groundPlane.z)','tail*(.045*rwStageWx.z+.55*groundPlane.z)');
      frag=frag.replace('in vec3 lightField;','uniform vec3 ambientLight,keyLight;uniform vec4 rwStageWx;\\nin vec3 lightField;')
       .replace(/vec3 fill=vec3\\([^)]*\\)\\*\\(volume\\?\\.27:\\.32\\);/,`vec3 fill=ambientLight*mix(volume?.27:.32,volume?.78-.16*optical:.75,rwStageWx.y);
        float direct=(.68*(.52+.48*lit)+phase*phase*(volume?1.35:.34)*2.7)*(volume?1.-.43*optical:.86);`)
       .replace('scattered=pixel.rgb*(fill+localLight*aperture);','scattered=pixel.rgb*(fill+localLight*aperture+sunlight*keyLight*direct);');
     }else{
      // Same world position and chassis-aligned lamp geometry, valid when
      // a daylight stage progresses into dusk or night. Soft ambient.
      const lamp=`uniform vec3 sunlight;uniform vec4 rwStageWx,stageAim,beamOrigin;
      out vec3 rwTrailLampV143;
      vec3 rwTrailHeadV143(vec3 point){
       vec3 p=point-beamOrigin.xyz;float planar=max(length(stageAim.xy),.001);vec2 f=stageAim.xy/planar;
       float z=dot(p.xy,f);if(z<0.||z>110.)return vec3(0.);
       float y=p.z-z*stageAim.z/planar,x=abs(dot(p.xy,vec2(f.y,-f.x)));
       vec2 fan=vec2(max(x-.71,0.)/(1.45+.49*z),(y+.10*z)/(.84+.108*z));
       vec2 spot=vec2((x-.71-.033*z)/(.78+.112*z),(y+.012*z)/(.52+.061*z));
       float low=exp(-1.48*dot(fan,fan))/(1.+.00077*z*z),high=exp(-1.64*dot(spot,spot))/(1.+.000192*z*z);
       return rwStageWx.z*smoothstep(0.,.9,z)*(1.-smoothstep(86.,110.,z))*(vec3(1.70,1.68,1.54)*low+vec3(4.45,4.54,4.43)*high);
      }`;
      vert=vert.replace('out vec3 lightField;',lamp+'\\nout vec3 lightField;');
      vert=vert.replace('lightField=vec3(exposure,forward,mu);',`lightField=vec3(exposure,forward,mu);
       vec3 dp=sampleP-beamOrigin.xyz;vec2 aim=normalize(stageAim.xy+vec2(1e-5));
       float ahead=dot(dp.xy,aim),acrossLamp=dot(dp.xy,vec2(aim.y,-aim.x));
       vec3 tailP=vec3(abs(acrossLamp)-.76,ahead+3.45,dp.z+.04);
       float tail=(1.-smoothstep(-.70,.22,ahead+3.27))/(1.+2.3*dot(tailP,tailP));
       rwTrailLampV143=rwTrailHeadV143(sampleP)+vec3(.84,.030,.009)*tail*(.045*rwStageWx.z+.55*groundPlane.z);`);
      frag=frag.replace('in vec3 lightField;','uniform vec3 ambientLight,keyLight;\\nin vec3 rwTrailLampV143;\\nin vec3 lightField;')
       .replace(/vec3 sky=vec3\\([^)]*\\);/,'vec3 sky=ambientLight;')
       .replace(/vec3 key=vec3\\([^)]*\\);/,'vec3 key=keyLight;')
       .replace('scattered=pixel.rgb*(indirect+sunlight*direct);','scattered=pixel.rgb*(indirect+sunlight*direct+rwTrailLampV143*(.80+.20*lit));');
     }
    }
   }
'''+anchor)
 return s
if __name__=='__main__':
 source,out=map(Path,sys.argv[1:3]);mode=sys.argv[3] if len(sys.argv)>3 else 'both'
 out.write_text(patch(source.read_text(),mode in ('both','dirt'),mode in ('both','trail')))
 print('base',hashlib.sha256(source.read_bytes()).hexdigest(),'candidate',hashlib.sha256(out.read_bytes()).hexdigest())
