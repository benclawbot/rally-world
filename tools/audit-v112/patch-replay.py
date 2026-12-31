"""Deterministic replay-only broadcast and dynamic directors. Apply to V111 or combined V112 source."""
from pathlib import Path
import sys
def js_patch(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:100],s.count(a))
  s=s.replace(a,b,1)
 rep('function cineShot(car){','''// V112: The director chooses shot holds from the tape, never the live clock.
const cineDirectorPlansV112=new WeakMap();
const cineDirectorStylesV112={
 television:["telephoto","low-pass","rear-telephoto","head-on","low-pass","rear-telephoto"],
 dynamic:["side-track","follow","body-mount","low-pass","orbit","aerial","head-on","side-track"]
};
function cineDirectedShotV112(car,mode){
 const tape=car.replayTimeline;
 if(!tape||typeof tape.sample!=="function"||!Number.isFinite(tape.duration))return null;
 const time=cineClamp(Number.isFinite(car.replayTime)?car.replayTime:car.t||0,0,tape.duration);
 let modes=cineDirectorPlansV112.get(tape);if(!modes){modes=new Map();cineDirectorPlansV112.set(tape,modes)}
 let list=modes.get(mode);if(!list){list=[];modes.set(mode,list)}
 const types=cineDirectorStylesV112[mode],tv=mode==="television",base=tv?300000:600000;
 // Generate only a compact interval list, not camera paths or scene scans.
 // All expensive clearance checks remain lazy and cached for the visible shot.
 while(!list.length||list[list.length-1].end<=time&&list[list.length-1].end<tape.duration){
  const index=list.length,start=index?list[index-1].end:0,first=tape.sample(start);
  const velocity=Math.hypot(first.vel||0,first.side||0);
  const ahead=tape.sample(Math.min(tape.duration,start+2.6));
  const bend=Math.abs(Math.atan2(Math.sin(ie(car.c,ahead.d)[3]-ie(car.c,first.d)[3]),Math.cos(ie(car.c,ahead.d)[3]-ie(car.c,first.d)[3])));
  let kind=types[index%types.length],hold=tv?cineClamp(72/Math.max(10,velocity),3.15,5.8):cineClamp(61/Math.max(10,velocity),3.25,4.9);
  if(!tv&&kind==="aerial")hold=5.6;
  if(kind==="body-mount")hold=3.6;
  if(tv&&bend>.8){kind="low-pass";hold=Math.min(hold,3.8)}
  // A jump is one continuous shot: choose telephoto or the dynamic side rail
  // for the complete approach, flight and landing rather than cutting in air.
  let air=false,lastAir=-1;
  for(let k=.2;k<=hold+.7;k+=.2){const t=start+k;if(t>=tape.duration)break;const r=tape.sample(t);if(r.airborne||(r.air||0)>.12){air=true;lastAir=k}}
  if(air){kind=tv?"low-pass":"side-track";hold=Math.max(hold,lastAir+.65)}
  let end=Math.min(tape.duration,start+Math.min(7,hold));
  if(tape.duration-end<1.5)end=tape.duration;
  list.push({kind,id:base+index*3,start,end,side:(index%2===0?1:-1),mode});
  if(end>=tape.duration)break;
 }
 let a=0,b=list.length-1;while(a<b){const m=(a+b)>>1;if(time<list[m].end)b=m;else a=m+1}
 const shot=list[a],progress=cineClamp((time-shot.start)/Math.max(.001,shot.end-shot.start),0,1);
 return {...shot,progress};
}
function cineShot(car,mode="cinematic"){
 if(mode!=="cinematic"){const directed=cineDirectedShotV112(car,mode);if(directed)return directed}
''')
 rep('const c=car.c,low=shot.kind==="low-pass",head=shot.kind==="head-on";','const c=car.c,low=shot.kind==="low-pass",head=shot.kind==="head-on",rear=shot.kind==="rear-telephoto";')
 rep('[12,21,6,0].map(m=>samples[samples.length-1].d+m);','rear?[12,21,6,0].map(m=>samples[0].d-m):[12,21,6,0].map(m=>samples[samples.length-1].d+m);')
 rep('  case "telephoto":\n   label="long-track";','  case "rear-telephoto":\n   label="rear-long-track";back=-24+11*e;side=sideSign*width*.62;height=2.2;break;\n  case "telephoto":\n   label="long-track";')
 rep('function cinematicFrame(frame,car,aspect){\n let shot=cineShot(car);','function cinematicFrame(frame,car,aspect,mode="cinematic"){\n let shot=cineShot(car,mode);')
 rep('const at=ie(c,s),speed=frame.vehicle.speed;\n let eye,label=shot.kind,tripod=null;','const at=ie(c,s),speed=frame.vehicle.speed;\n if(mode==="dynamic"&&shot.kind==="body-mount"){\n  bodyCameraFrameV112(frame,car,aspect,true,shot.side);\n  frame.cinematicShot="body-mount";frame.cinematicShotId=shot.id;frame.cinematicDirector=mode;frame.cinematicTripod=false;\n  return;\n }\n let eye,label=shot.kind,tripod=null;')
 rep('/* PLAYER_RUN_TAPE */', '// Door/sill action camera, faithfully attached to the recorded rigid body.\n// A close foreground wing/mirror is intentional, as in real rally footage.\nfunction bodyCameraFrameV112(frame,car,aspect,inDirector=false,side=-1){\n const model=new O().fromArray(frame.vehicle.model),mountX=side*1.25;\n const eye=new C(mountX,-.52,1.12).applyMatrix4(model);\n const target=new C(mountX-side*.98,8.4,.20).applyMatrix4(model);\n const up=new C(0,0,1).transformDirection(model);\n const view=new O().lookAt(eye,target,up).setPosition(eye);\n const near=inDirector?.086:.035,q=.51*Math.max(1,Math.min(1.7,1.38/aspect));\n const projection=new O().makePerspective(-near*q*aspect,near*q*aspect,near*q,-near*q,near,4096),vp=projection.multiply(view.clone().invert());\n frame.roof=true;frame.fp=false;frame.chase=true;frame.bodyCam=true;frame.cinematic=inDirector;\n frame.eye=[...eye.toArray(),frame.vehicle.speed];frame.world=vp.elements;frame.view=vp.elements;frame.inv=vp.clone().invert().elements;\n return frame;\n}\n/* PLAYER_RUN_TAPE */')
 rep('if(["telephoto","low-pass","head-on"].includes(shot.kind)){\n  tripod=cineTripod(car,shot);','''if(["telephoto","low-pass","head-on","rear-telephoto"].includes(shot.kind)&&!(mode==="dynamic"&&shot.kind==="low-pass")){
  tripod=cineTripod(car,shot);''')
 rep('if(!tripod&&car.replayTimeline&&shot.end-shot.start>2.5){','if(!tripod&&car.replayTimeline&&shot.end-shot.start>(mode==="television"?3.4:2.5)){')
 rep('if(a||b){\n    const secondHalf=shot.progress>=.5;','if(a&&b||mode!=="television"&&(a||b)){\n    const secondHalf=shot.progress>=.5;')
 rep('const lead=(.23-.46*eased)*fixedLens*eye.distanceTo(center)*aspect;','''// A TV camera pans with travel direction, leaving genuine lead room.
  // Derive screen travel direction from the recorded route, not camera side.
  const ahead=ie(c,s+2.5),screenTravel=(ahead[0]-at[0])*right.x+(ahead[1]-at[1])*right.y;
  const lead=(mode==="television"?.18*Math.tanh(screenTravel*.55):.23-.46*eased)*fixedLens*eye.distanceTo(center)*aspect;''')
 rep('frame.cinematic=true;frame.cinematicShot=label;frame.cinematicShotId=shot.id;frame.cinematicTripod=Boolean(tripod);','frame.cinematic=true;frame.cinematicShot=label;frame.cinematicShotId=shot.id;frame.cinematicTripod=Boolean(tripod);frame.cinematicDirector=mode;')
 rep('frame(e,t=!1){const cinema=t==="cinematic",roof=t==="roof",chase=t==="chase"||cinema||roof;', 'frame(e,t=!1){const cinemaMode=t,cinema=t==="cinematic"||t==="television"||t==="dynamic",roof=t==="roof",body=t==="body",chase=t==="chase"||cinema||roof||body;')
 rep('if(roof)roofCameraFrame(It,this,e);','if(roof)roofCameraFrame(It,this,e);if(body)bodyCameraFrameV112(It,this,e);')
 rep('if(cinema)RallyStage.cinematicFrame(It,this,e);','if(cinema)RallyStage.cinematicFrame(It,this,e,cinemaMode);')
 rep('const rallyReplayViews=Object.freeze(["cinematic","chase","driver","behind","roof"]);','const rallyReplayViews=Object.freeze(["cinematic","television","dynamic","chase","driver","behind","roof","body"]);')
 rep('this.view=view; // Camera selection does not change the physical timeline.','this.view=view;this.visualReset=true; // Camera selection resets visual history only, not the physical or audio timeline.')
 rep('replay-view-cinematic","replay-view-chase"', 'replay-view-cinematic","replay-view-television","replay-view-dynamic","replay-view-body","replay-view-chase"')
 rep('replayViewNames={cinematic:"Cinematic",chase:"Chase"', 'replayViewNames={cinematic:"Cinematic",television:"TV Broadcast",dynamic:"Dynamic",body:"Door cam",chase:"Chase"')
 return s
def html_patch(s):
 a='<button id="replay-view-chase" type="button" aria-pressed="false">Chase</button>'
 assert s.count(a)==1
 return s.replace(a,'<button id="replay-view-television" type="button" aria-pressed="false">TV Broadcast</button><button id="replay-view-dynamic" type="button" aria-pressed="false">Dynamic</button><button id="replay-view-body" type="button" aria-pressed="false">Door cam</button>'+a,1)
if __name__=='__main__':
 src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.mkdir(exist_ok=True,parents=True)
 (dst/'rally.js').write_text(js_patch((src/'rally.js').read_text()))
 (dst/'index.html').write_text(html_patch((src/'index.html').read_text()))
