'use strict';
// Exercise the shipped main-thread contract. No GL commands are issued until a whole packet is valid.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(path.resolve(__dirname,'../../dist/rally.js'),'utf8'),mark=s.indexOf('/* WORLD_GEOMETRY_WORKERS_V64'),src=s.slice(s.indexOf('(function(root){',mark),s.indexOf('/* END_WORLD_GEOMETRY_WORKERS_V64'));
const worker=s.match(/const rallyGeometryWorkerFileV85=['"]([^'"]+)['"]/)[1];let cases=0;
function fixture(mode,flags={}){const workers=[];
 const klass=class{constructor(){workers.push(this);this.jobs=[]}postMessage(m){if(m.type==='tile')this.jobs.push(m);else this.init=m}terminate(){this.closed=true}};
 const ctx={ArrayBuffer,Float64Array,Float32Array,Uint16Array,Uint32Array,document:{baseURI:'http://local.invalid/'},URL,navigator:{hardwareConcurrency:4,deviceMemory:8},setTimeout,clearTimeout,Worker:klass};
 vm.createContext(ctx);vm.runInContext('const rallyGeometryWorkerFileV85='+JSON.stringify(worker)+';'+src,ctx);
 const p=ctx.WorldGeometryWorkersV64.start([[3000,10,5,32]],{roadWireV98:mode});const t=workers[0];assert.equal(t.init.roadWireV98,mode);
 const respond=x=>t.onmessage({data:x}),hello=()=>respond({type:'ready',fingerprint:ctx.WorldGeometryWorkersV64.fingerprint,roadWireV98:mode});
 const packet=()=>({type:'result',id:t.jobs[t.jobs.length-1].id,gridN:9,terrain:new Float64Array(9*9*13),facies:new Float32Array(9*9*7),
    roadWire:{roadWireV98:1,verts:new Float32Array(8*20),bounds:[-1,-1,-1,1,1,1],low:mode===2?{indices:Uint16Array.from([0,1,2,0,2,3]),maxErr:.01}:null},
    features:[],objectPack:{verts:new Float32Array(),indices:new Uint16Array(),vertices:0,n:0}});
 return {ctx,p,t,workers,respond,hello,packet};
}
(async()=>{
 for(const mode of [1,2]){const {p,hello,respond,packet}=fixture(mode);const waiting=p.takeBootTile();hello();const k=packet();respond(k);
 const a=await waiting;assert.equal(a.value.road,k.roadWire);assert(!p.failed);cases++;
 assert(p.retain());const opts={small:false,full:false,fine:false,flora:false,decor:false,needTerrain:false,needRoad:false};
 const live=p.generate(-2,3,32,opts),upgrade=packet();upgrade.terrain=new Float64Array();upgrade.facies=new Float32Array();upgrade.gridN=undefined;upgrade.roadWire=null;respond(upgrade);
 const result=await live;assert.equal(result.road,null);assert.equal(result.terrain,null);assert(!p.failed);p.close();cases++;}
 const casesBad=[
   [2,m=>{m.roadWire.low.indices[5]=8}], // reports eight vertices: [0,7] is the only legal range
   [2,m=>{m.roadWire.low.indices[0]=65535}], [2,m=>{m.roadWire.low.indices=new Uint32Array(6)}],
   [2,m=>{m.roadWire.low.indices=new Uint16Array(5)}],[2,m=>{m.roadWire.low.indices=new Uint16Array(12)}],
   [1,m=>{m.roadWire.low={indices:new Uint16Array(6),maxErr:.1}}],
   [2,m=>{m.roadWire.low.maxErr=.160001}],[2,m=>{m.roadWire.low.maxErr=NaN}],
   [1,m=>{m.roadWire.bounds[0]=NaN}],[1,m=>{m.roadWire.bounds[0]=1000}],
   [1,m=>{m.roadWire.verts=new Float64Array(8*20)}],[1,m=>{m.roadWire.verts=new Float32Array(79)}],
   [1,m=>{m.roadWire=null}],[1,m=>{m.gridN=8}],[2,m=>{m.id++}],
   [1,m=>{m.roadWire.verts=new Float32Array();m.roadWire.bounds=[0,0,0,0,0,0]}],
 ];
 for(const [mode,edit] of casesBad){const {p,hello,respond,packet,workers}=fixture(mode);const waiting=p.takeBootTile();hello();const k=packet();edit(k);respond(k);
  assert.equal(await waiting,null);assert(p.failed);assert(workers.every(w=>w.closed));assert.equal(await p.takeBootTile(),null);cases++;}
 for(const opt of ['stale','different-mode','cancel','empty','stale-after-close']){
  const {p,hello,respond,packet,ctx,workers}=fixture(2);const waiting=p.takeBootTile();
  if(opt==='stale'||opt==='different-mode')respond({type:'ready',fingerprint:opt==='stale'?'v97':ctx.WorldGeometryWorkersV64.fingerprint,roadWireV98:opt==='different-mode'?1:2});
  else if(opt==='cancel')p.close();
  else if(opt==='empty'){hello();const k=packet();k.roadWire={roadWireV98:1,verts:new Float32Array(),bounds:null,low:null};respond(k);assert((await waiting).value.road.verts.length===0);p.close();cases++;continue;}
  else{hello();const k=packet();p.close();respond(k);}
  assert.equal(await waiting,null);assert(workers.every(w=>w.closed));cases++;
 }
 console.log('PASS',cases,'V98 actual-pool negotiation, packed bounds/types, compact index value/length, malformed data fallback, empty road, late packet and cancellation tests.');
})().catch(err=>{console.error(err);process.exitCode=1;});
