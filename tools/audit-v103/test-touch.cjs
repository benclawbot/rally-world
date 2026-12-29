/* Real released entry, instrumented DOM/GL, with independent multi-pointer interactions. */
const assert=require('node:assert/strict'),{context,html}=require('../test_stage_entry.cjs');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function ready(sys){for(let i=0;i<6000&&!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'));i++)await wait(10);assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'))}
function pointers(sys){
 const stick=sys.node('#mobile-stick'),hand=sys.node('#mobile-handbrake');
 for(const el of [stick,hand]){const captures=new Set;el.setPointerCapture=id=>captures.add(id);el.hasPointerCapture=id=>captures.has(id);el.releasePointerCapture=id=>{captures.delete(id);el.onlostpointercapture?.({pointerId:id})};el.style.setProperty=(k,v)=>el.style[k]=v}
 stick.getBoundingClientRect=()=>({left:10,top:200,width:150,height:150});
 const event=(id,x=85,y=275)=>({pointerId:id,button:0,clientX:x,clientY:y,preventDefault(){}});
 const down=(dx,dy,id=1)=>stick.onpointerdown(event(id,85+dx*51,275+dy*51));
 const move=(dx,dy,id=1)=>stick.onpointermove(event(id,85+dx*51,275+dy*51));
 const up=(id=1)=>{stick.onpointerup(event(id));stick.releasePointerCapture(id)};
 return {stick,hand,event,down,move,up};
}
(async()=>{
 assert(!html.includes('data-key="KeyW"'));assert(html.includes('id="mobile-stick"')&&html.includes('id="mobile-handbrake"'));
 const sys=context('fafe',{'firPass.controls':'{"auto":false}'},true,null,{mobile:true});await ready(sys);
 const {c,node}=sys,p=pointers(sys),poll=()=>c.stageTest.controls(),run=c.stageTest.run;
 assert.equal(node('#touch').hidden,false);assert.equal(poll().auto,true);assert.equal(sys.store.get('firPass.controls'),'{"auto":false}');
 p.down(0,0);assert.equal(poll().gas,0);assert.equal(poll().turn,0);
 p.move(.5,-1);let q=poll();assert(q.turn>0&&q.turn<.5);assert(q.gas>.999);assert.equal(q.brake,0);
 p.hand.onpointerdown(p.event(2));assert.equal(poll().slide,1);assert(poll().gas>.999);
 p.move(-1,-1);assert(poll().turn<-.999);assert(poll().gas>.999);
 p.hand.onpointercancel(p.event(2));assert.equal(poll().slide,0);assert(poll().turn<-.999);
 p.move(1,1,99);assert(poll().turn<-.999,'unrelated pointer ignored');
 p.up();assert.equal(poll().turn,0);assert.equal(poll().gas,0);
 p.down(-.7,1);assert(poll().brake>.999);assert(poll().turn<0);
 Object.assign(run,{gear:1,vel:0,d:90,lat:0,yaw:0,side:0,slip:0,steer:0,airborne:false,rearLock:0,handPressure:0,skid:null,reverse:0,reverseByBrake:false,launchHold:false,launchBrakeOnly:0,burnSpeed:0});
 for(let i=0;i<100;i++)run.tick(1/120,poll());assert.equal(run.gear,-1);assert(run.vel<0);p.up();
 p.down(.9,-.9);p.hand.onpointerdown(p.event(2));node('#pause').click();assert.equal(poll().gas,0);assert.equal(poll().slide,0);assert.equal(node('#touch').hidden,true);node('#resume').click();assert.equal(poll().gas,0);assert.equal(poll().slide,0);
 p.down(0,-1);p.hand.onpointerdown(p.event(3));p.stick.onlostpointercapture(p.event(1));assert.equal(poll().gas,0);assert.equal(poll().slide,1);p.hand.onpointerup(p.event(3));assert.equal(poll().slide,0);
 p.down(0,-1);p.hand.onpointerdown(p.event(4));sys.connect();poll();assert.equal(node('#touch').hidden,true);assert.equal(poll().gas,0);assert.equal(poll().slide,0);assert.equal(poll().auto,false,'saved manual preference remains on physical controller');
 sys.pad.axes[0]=.8;sys.pad.buttons[7].value=.77;assert(poll().turn>0);assert.equal(poll().gas,.77);
 const desktop=context('fafe',{'firPass.controls':'{"auto":false}'},true,null,{mobile:false});await ready(desktop);assert.equal(desktop.node('#touch').hidden,true);assert.equal(desktop.c.stageTest.controls().auto,false);desktop.keyEvent('keydown','KeyW');assert.equal(desktop.c.stageTest.controls().gas,1);desktop.keyEvent('keyup','KeyW');assert.equal(desktop.c.stageTest.controls().gas,0);
 if(process.argv.includes('--world')){
 const world=context('',{},true,{x:-11246,z:-2602},{mobile:true});await ready(world);const w=pointers(world),wp=()=>world.c.stageTest.controls(),car=world.c.stageTest.run;
 assert.equal(world.node('#touch').hidden,false);w.down(.15,-1);for(let i=0;i<240;i++)car.tick(1/120,wp());assert(car.worldDistance>1);w.hand.onpointerdown(w.event(2));assert.equal(wp().slide,1);w.up();assert.equal(wp().gas,0);assert.equal(wp().slide,1);w.hand.onpointerup(w.event(2));assert.equal(wp().slide,0);
 console.log('PASS actual Open World entry joystick driving and independent handbrake');
 }
 console.log('PASS real released WRC mobile joystick: neutral, progressive steering, simultaneous full throttle and handbrake, independent release/cancel, reverse, pause/resume, lost capture, controller handoff and untouched desktop keyboard/manual preference.');
})().catch(e=>{console.error(e);process.exitCode=1});
