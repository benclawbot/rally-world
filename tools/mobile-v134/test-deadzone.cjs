'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const src=fs.readFileSync('dist/rally.js','utf8'),start=src.indexOf('/* RALLY_V103_TOUCH:'),end=src.indexOf('/* END_RALLY_V103_TOUCH */',start);
assert(start>=0&&end>start);
const captures=new Map,make=id=>({hidden:false,classList:{add(){},remove(){}},style:{setProperty(k,v){this[k]=v}},setAttribute(){},setPointerCapture(i){captures.set(i,id)},hasPointerCapture(i){return captures.get(i)===id},releasePointerCapture(i){captures.delete(i);this.onlostpointercapture?.({pointerId:i})},getBoundingClientRect(){return {left:80,top:200,width:140,height:140}}});
const stick=make('stick'),hand=make('hand'),hud=make('hud'),touch=make('touch'),nodes={'mobile-stick':stick,'mobile-handbrake':hand,hud,touch};
const c={Pn:true,ke:false,Be:false,T:{demo:false,done:false},Se:false,rallyReplay:null,rallyContextV95:{active:false},rallyInputHeldV96:()=>false,RegionalTrialsUI:{loading:()=>false},padMenuScope:()=>null,document:{hidden:false},cameraPanelOpen:false,V:id=>nodes[id],ee:{wake(){}},addEventListener(){}};vm.createContext(c);
vm.runInContext(src.slice(start,end)+'\nthis.test={axis:rallyTouchAxis,steer:rallyTouchSteerV133,vector:rallyTouchVector,read:rallyTouchRead,install:installRallyTouchV103};',c);
const {axis,steer,vector,read,install}=c.test;
let checks=0;
for(let i=0;i<=1000;i++){
 const x=i/1000,v=steer(x);assert(v>=0&&v<=1);assert.equal(steer(-x),-v);if(i>0)assert(v>=steer((i-1)/1000));
 assert.equal(vector(.9,x).y,axis(x));assert.equal(vector(-.9,-x).y,axis(-x));checks+=5;
}
assert.equal(steer(.20),0);assert(steer(.201)>0);assert.equal(steer(1),1);assert.equal(steer(-2),-1);
const old=x=>{const v=Math.min(1,Math.max(0,(Math.abs(x)-.075)/.925));return Math.sign(x)*(.18*v+.82*v*v*v);};
const samples=[.1,.25,.5,.75,1].map(x=>({deflection:x,old:+old(x).toFixed(4),new:+steer(x).toFixed(4)}));assert(steer(.5)<old(.5)*.72);assert(steer(.75)<old(.75)*.92);
install();const event=(id,x=0,y=0)=>({pointerId:id,button:0,clientX:150+x*61.6,clientY:270+y*47.6,preventDefault(){}});
stick.onpointerdown(event(1,0,0));assert.equal(read().turn,0);for(const x of [-.199,-.15,-.1,0,.1,.15,.199]){stick.onpointermove(event(1,x,-1));assert(Math.abs(read().turn)<1e-12);assert(read().gas>.999);stick.onpointermove(event(1,x,1));assert(Math.abs(read().turn)<1e-12);assert(read().brake>.999);checks+=4;}stick.onpointermove(event(1,.5,-1));assert(Math.abs(read().turn-steer(.5))<1e-12);assert(read().gas>.999);
hand.onpointerdown(event(2));assert.equal(read().slide,1);stick.onpointermove(event(1,-1,-1));assert(read().turn<-.999);assert(read().gas>.999);assert.equal(read().slide,1);
stick.onpointermove(event(3,1,1));assert(read().turn<-.999);hand.onpointercancel(event(2));assert.equal(read().slide,0);stick.onlostpointercapture(event(1));assert.equal(read().turn,0);assert.equal(read().gas,0);
stick.onpointerdown(event(4,.2,1));assert(read().brake>.999);c.Se=true;assert.equal(read().brake,0);assert.equal(read().turn,0);c.Se=false;assert.equal(read().turn,0);checks+=19;
console.log(JSON.stringify({checks,deadzone:.20,samples,fullLock:true,pedalsUnchanged:true,pointerIsolation:true,pauseReset:true},null,2));
