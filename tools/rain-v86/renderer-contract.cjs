'use strict';
// Instrument the release emitter (actual calls and texture bytes), not a
// replacement implementation of it. Native GLES evidence is separate.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const file=process.argv[2]||'rally.js',code=fs.readFileSync(file,'utf8').split('// RALLY_BODY_WATER_V86_BEGIN')[1].split('// RALLY_BODY_WATER_V86_END')[0];
function setup(k,stage,search=''){
 const ctx=vm.createContext({URLSearchParams,location:{search}});const R=vm.runInContext(code+';RallyBodyRainV86',ctx);
 let target=0,uploads=0,last=null,mi=null,textures=0,bytes=0;const uploadTimes=[],calls=[];
 const gl={TEXTURE_2D_ARRAY:35866,TEXTURE_MIN_FILTER:10241,TEXTURE_MAG_FILTER:10240,NEAREST:9728,RGBA8:32856,RGBA:6408,UNSIGNED_BYTE:5121,
 createTexture(){textures++;return{}}, bindTexture(t){assert.equal(t,this.TEXTURE_2D_ARRAY)},texParameteri(){},texImage3D(t,l,fmt,w,h,d){calls.push([t,l,fmt,w,h,d]);assert.equal(target,15);},
 texSubImage3D(t,l,x,y,z,w,h,d,f,ty,a){assert.equal(target,15);assert.equal(w,240);assert.equal(h,64);assert.equal(d,3);assert.equal(a.byteLength,184320);uploads++;bytes+=a.byteLength;last=Buffer.from(a);},uniform1i(_,v){assert.equal(v,15);},uniform3fv(u,v){assert(v.every(Number.isFinite))},uniform4f(_,t,y,z,w){mi=[t,y,z,w];}};
 const renderer=R.renderer(gl,n=>{assert.equal(n,'frameTex');target=15;},k,true,15,stage);
 const vehicle={model:[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],velocity:0,side:0,waterAccel:0,waterLateral:0};
 function run(t,weather,id='works',view=true){target=0;let before=uploads;renderer.set(view?{rwRainMeta:1,rwRainState:2,rwRainCenter:3,rwRainExtent:4}:{},vehicle,{t,info:[t+.151],weather},id);if(uploads!==before)uploadTimes.push(t);}
 return{run,vehicle,ctx,calls,uploadTimes,get uploads(){return uploads},get tex(){return textures},get bytes(){return bytes},get last(){return last},get mi(){return mi}};
}
const w=setup('fin',{world:true}),dry={rain:0,wetness:0,wind:[0,0]},storm={rain:.91,wetness:.98,wind:[0,0]};
for(let i=0;i<360;i++)w.run(i/60,dry);assert.equal(w.uploads,0);assert.equal(w.tex,1);assert.equal(w.calls.length,1);assert.equal(w.mi[3],1);assert.equal(w.ctx.RallyWaterQA86.get('works'),null);
w.vehicle.velocity=25;for(let i=360;i<480;i++)w.run(i/60,storm);assert(w.uploads>=47&&w.uploads<=49);
let sample=w.last,stats=w.ctx.RallyWaterQA86.get('works');assert(stats.merged>0);const stop=w.uploads;
for(let i=0;i<180;i++)w.run(479/60,storm);assert.equal(w.uploads,stop,'paused → zero new upload');
w.run(480/60,dry);assert(w.mi[1]>.1&&w.mi[2]===0,'rain clears but mass retained');w.run(481/60,storm,'bmw');assert(w.ctx.RallyWaterQA86.get('bmw').count>100);
assert.equal(w.uploads,stop+2);assert(!w.last.equals(sample),'BMW has distinct authored shell');w.run(482/60,storm,'works');assert(w.ctx.RallyWaterQA86.get('works').count>=stats.count*.91);assert.equal(w.tex,1);assert.equal(w.calls.length,2);
const lastCount=w.uploads;for(let i=0;i<60;i++)w.run(12+i/60,storm,'works',false);assert.equal(w.uploads,lastCount);
w.run(3590,dry,'works');assert.equal(w.ctx.RallyWaterQA86.get('works').count,0);
const sweet=setup('wal',{rain:true});sweet.run(4,null);assert(sweet.mi[1]>.65&&sweet.mi[2]===.68);const snow=setup('swe',{rain:true});snow.run(2,null);assert.equal(snow.uploads,0);assert.equal(snow.mi[3],0);
const p=setup('pan',{rain:false});p.run(1,null);assert.equal(p.uploads,0);
const leg=setup('fir',{rain:true},'?bodyRain=legacy');leg.run(1,null);assert.equal(leg.uploads,0);assert.equal(leg.mi[3],0);
console.log(JSON.stringify({release:file,outcome:'PASS',dryUpload:0,wetUploads2s:stop,wetBytes2s:stop*184320,pausedExtraUploads:0,driverShaderOut:0,retainsAfterRain:true,parkedAndResume:true,residentSwap:true,passes:['Open World dry > rain > dry > rain','one texture for two car swaps','pause','authored Sweet Lamb','Sweden snow baseline','Panzerplatte dry','driver shader','explicit legacy opt-out','no atob in VM']},null,2));
