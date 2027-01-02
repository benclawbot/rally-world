const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const s=fs.readFileSync(process.argv[2],'utf8'),i=s.indexOf('function rwPhase0RoadWearBuffer'),j=s.indexOf('globalThis.RallyPhase0RoadWearBuffer=',i);
const box={wrcSurfaceBufferV65:raw=>raw};vm.createContext(box);vm.runInContext(s.slice(i,j)+';globalThis.wrap=rwPhase0RoadWearBuffer',box);
const limit=96*1024*1024,raw=new ArrayBuffer(limit+48);
const v=new Float32Array(raw);v[7]=5;v[10]=.82;v[11]=1;
const course={road:new Array(100).fill([0,0,0,.3,0,3])},ranges=[[0,0,1,1]];
const got=box.wrap(raw,{typ:'ger',fullWrc:true},course,ranges);
assert.equal(got,raw);assert.equal(v[10],Math.fround(.82));
console.log(JSON.stringify({guardBytes:limit,fixtureBytes:raw.byteLength,sameArrayBuffer:true,originalVertexUnchanged:true,guardVerified:true}));
