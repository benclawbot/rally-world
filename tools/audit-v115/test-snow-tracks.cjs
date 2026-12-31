'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const src=fs.readFileSync('dist/rally.js','utf8');
const start=src.indexOf('function makeTracks('),end=src.indexOf('// V34 contact-plume',start);
const make=new Function(src.slice(start,end)+';return makeTracks;')();
let capacity=0,used=0,draw=0,contents=null;
const gl=new Proxy({ARRAY_BUFFER:1,DYNAMIC_DRAW:2,FLOAT:3,TRIANGLES:4},{get(o,k){
 if(k in o)return o[k];return (...a)=>{if(k==='bufferData')capacity=a[1];if(k==='bufferSubData'){used=a[4];assert(used*4<=capacity);contents=a[2].slice(0,used)}if(k==='drawArrays')draw=a[2];}
}});
const factory=(s)=>make(gl,s,()=>({u:{vp:1,snowDaylight:2}}));
function frame(t,x,snow=false,temperature=-5,wetness=0,grip=.7){return {t,world:[],weather:{snowCover:snow?.7:0,temperature,wetness,daylight:.6},vehicle:{rearLock:0,side:0,slip:0,grounded:true,ford:false,grip,rough:.5,pivots:[[x,0,0],[x,2,0]],model:[1,0,0],worldMaterial:{typ:snow?'swe':'fin'}}}}
const stamp=factory('fin');const styles=()=>new Set(Array.from(contents||[]).filter((_,i)=>i%6===5).map(x=>Math.floor(x*.5)));
for(let i=0;i<=200;i++)stamp(frame(i/10,i*.1,true),i===0);
assert(styles().has(1));assert(draw>120*12/10);const minX=()=>Math.min(...Array.from(contents).filter((_,i)=>i%6===0));
assert(minX()<3,'snow ribbon remains over 17s at slow speed');
for(let i=201;i<=250;i++)stamp(frame(i/10,i*.1,true));
assert(minX()>1,'expired snow history removed');
stamp(frame(25.1,0,true,1,.4),true);stamp(frame(25.2,.6,true,1,.4));assert(styles().has(2),'slush style retained');
stamp(frame(26,0,true,-5,0,.3),true);stamp(frame(26.1,.6,true,-5,0,.3));assert(styles().has(4),'ice style retained');
const dry=factory('fin');
for(let i=0;i<=260;i++)dry(frame(i/10,i*.1),i===0);
assert(styles().has(0));assert(minX()>18,'dry trails keep short lifetime');
assert(draw<=120*12,'dry bound');console.log('PASS snow duration, expiry, dry budget, slush and ice styling');
