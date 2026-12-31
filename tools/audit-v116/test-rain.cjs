'use strict';
const fs=require('fs'),assert=require('node:assert/strict'),vm=require('vm'),{performance}=require('perf_hooks');
const src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8');
let x=src.indexOf('// RALLY_RAIN_PARTICLES_V115_END'),a=src.indexOf('const RallyRainParticlesV115=');
assert(a>=0&&x>a);
const {pool,terminal}=new Function(src.slice(a,x)+'return RallyRainParticlesV115')();
assert(terminal(.65)>2&&terminal(3.8)<9&&terminal(3.8)>terminal(.65)*2.5);
function frame(t,x=0,y=0,z=2){return {t,eye:[x,y,z,0],vehicle:{ground:0}};}
let stationary=pool(1152),q=stationary.update(1152,frame(0),0,0,true);
assert(q.meanTerminal>3&&q.meanTerminal<8);
const id=22,first=[...q.data.slice(id*8,id*8+8)],one=stationary.update(1152,frame(.01),0,0,false);
assert(Math.abs(one.data[id*8]-first[0])<.001);assert(Math.abs(one.data[id*8+1]-first[1])<.001);
assert(Math.abs(one.data[id*8+2]-first[2]-first[6]*.01)<.00001,'actual vertical particle movement');
assert.equal(one.data[id*8+3],first[3]);assert.equal(one.data[id*8+6],first[6]);
let wind=pool(1152),impactCount=0,wrapCount=0,start=performance.now();
for(let i=0;i<600;i++){q=wind.update(1152,frame(i/60,0,i*.5),8,-3,i===0);impactCount+=q.impacts;wrapCount+=q.wrapped;assert(q.data.every(Number.isFinite));}
const elapsed=performance.now()-start;
const meanX=Array.from({length:1152},(_,i)=>q.data[i*8+4]).reduce((a,b)=>a+b,0)/1152;
const meanY=Array.from({length:1152},(_,i)=>q.data[i*8+5]).reduce((a,b)=>a+b,0)/1152;
assert(meanX>7.6&&meanX<8.4);assert(meanY>-3.4&&meanY<-2.6);assert(impactCount>100&&wrapCount>100);
assert(q.data.every((v,i)=>i%8!==7||v>=0&&v<=1));
const warm=wind.update(1152,frame(9.99,0,300),8,-3,false),shifted=warm.data.slice();
q=wind.update(1152,frame(10.0,0,300),8,-3,false);
assert(q.data.some((v,i)=>i%8===2&&v!==shifted[i]));
const reset=wind.update(1152,frame(3),0,0,true),fresh=pool(1152).update(1152,frame(3),0,0,true);
assert.deepEqual(reset.data,fresh.data,'replay cut deterministic');
const ctx={console,TextDecoder,URLSearchParams,URL,Float32Array,Float64Array,performance,location:{search:'?mode=world&extremeV81=1'},document:{createElement:()=>({getContext:()=>({})})},matchMedia:()=>({matches:false}),navigator:{},addEventListener(){},setTimeout,clearTimeout};
vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.qa={rallyAirWeather,rallyAirWeatherV80};})();',ctx);
let recorded=[];
const GL=new Proxy({VERTEX_SHADER:35633,FRAGMENT_SHADER:35632,COMPILE_STATUS:1,LINK_STATUS:2,TRIANGLE_STRIP:5,FLOAT:5126,createShader:k=>({k}),shaderSource:(sh,s)=>sh.src=s,createProgram:()=>({}),getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(p,n)=>n,createVertexArray:()=>({}),createBuffer:()=>({}),bufferSubData:(...x)=>recorded.push({type:'upload',count:x[4],bytes:x[4]*4}),drawArraysInstanced:(...x)=>recorded.push({type:'draw',count:x[3]}),uniform4f:(n,...x)=>{if(n==='viewportTime')recorded.push({type:n,x})}},{get:(a,n)=>n in a?a[n]:()=>{}}); 
const matrix=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
for(const name of ['rallyAirWeather','rallyAirWeatherV80']){
 const r=ctx.qa[name](GL,{typ:'fin'},false);recorded=[];
 let f={...frame(0),world:matrix,ambient:1,weather:{rain:0,snow:0},chassis:matrix};r.draw(f,true,1600,900);assert.equal(recorded.length,0,'dry path no draw/upload');
 f.weather.rain=.8;r.draw(f,true,1600,900);
 assert.equal(recorded.filter(x=>x.type==='draw').length,1);assert.equal(recorded.filter(x=>x.type==='upload').length,1);
 assert(recorded.find(x=>x.type==='upload').bytes<=36864);
 const upload=recorded.find(x=>x.type==='upload').bytes;
 f={...f,t:1/60,eye:[0,.3,2.05,0]};recorded=[];r.draw(f,false,1600,900);
 assert.equal(recorded.filter(x=>x.type==='draw').length,1);
 assert(Math.abs(recorded.find(x=>x.type==='viewportTime').x[3]-3)<1e-6,'vertical camera speed');
 assert.equal(r.stats.uploadedBytes,upload*2);
 f.weather={rain:0,snow:.8};recorded=[];r.draw(f,false,1600,900);
 assert.equal(recorded.filter(x=>x.type==='upload').length,0);assert.equal(recorded.filter(x=>x.type==='draw').length,1);
}
console.log(JSON.stringify({passed:true,terminalVelocities:[.65,1,2,3,3.8].map(d=>[d,terminal(d)]),impactCount,wrapCount,meanWind:[meanX,meanY],pooledParticles:1152,simulationMsPerFrameWithTestScan:elapsed/600,uploadBytesLimit:36864,dryDraws:0,dryUploads:0,snowUpload:0,renderers:2},null,2));
