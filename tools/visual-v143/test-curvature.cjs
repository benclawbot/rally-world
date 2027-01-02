const fs=require('fs'),path=require('path'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),crypto=require('crypto');
const repo=process.argv[2],src=fs.readFileSync(process.argv[3],'utf8'),i=src.indexOf('function rwPhase0RoadWearBuffer'),j=src.indexOf('globalThis.RallyPhase0RoadWearBuffer=',i);
const box={wrcSurfaceBufferV65(raw){return raw;}};vm.createContext(box);vm.runInContext(src.slice(i,j)+';globalThis.wrap=rwPhase0RoadWearBuffer;',box);
const tests=[];let stages=new Set();
function run(c,r,raw,id,typ){
 const buf=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),orig=new Float32Array(buf),before=crypto.createHash('sha256').update(raw).digest('hex');
 const t=performance.now(),out=box.wrap(buf,{typ,fullWrc:true},c,r),ms=performance.now()-t;
 const p=new Float32Array(out);let road=0,changed=0,positive=0,negative=0,straight=0,max=0,station=new Map();
 assert.equal(p.length,orig.length);
 const cold=['swe','alp'].includes(typ);
 for(let i=0;i<p.length;i++){
  if(p[i]===orig[i])continue;
  assert.equal(i%12,10);assert.equal(orig[i+1],1);assert(!cold);
  const v=p[i]-4;assert(Math.abs(v)<=1.00001);changed++;max=Math.max(max,Math.abs(v));
  if(v>0.000001)positive++;else if(v<-.000001)negative++;else straight++;
 }
 for(let i=0;i<p.length;i+=12)if(p[i+11]===1){road++;if(!cold){assert(p[i+10]>=3&&p[i+10]<=5);let key=p[i+7];if(station.has(key))assert.equal(station.get(key),p[i+10]);station.set(key,p[i+10]);}}
 assert.equal(crypto.createHash('sha256').update(Buffer.from(buf)).digest('hex'),before);
 if(cold)assert.equal(out,buf);else assert.equal(changed,road);
 tests.push({id,typ,vertices:p.length/12,roadVertices:road,changed,positive,negative,straight,max,ms,sameStationParity:true,originalHashUnchanged:true});
}
const a=path.join(repo,'dist/assets');
run(JSON.parse(fs.readFileSync(path.join(a,'course.json'))),JSON.parse(fs.readFileSync(path.join(a,'ranges.json'))),zlib.gunzipSync(fs.readFileSync(path.join(a,'earth.raw.gz'))),'fir-pass','fir');
for(const f of fs.readdirSync(path.join(a,'stage-tour')).filter(x=>x.endsWith('.bin.gz'))){
 const b=zlib.gunzipSync(fs.readFileSync(path.join(a,'stage-tour',f)));if(b.toString('ascii',0,8)!=='FIRTOUR1')continue;
 const n=b.readUInt32LE(8),g=b.readUInt32LE(12),m=JSON.parse(b.toString('utf8',20,20+n)),id=m.course.stage.id,typ=m.course.stage.typ;if(stages.has(id))continue;stages.add(id);run(m.course,m.ranges,b.subarray(20+n,20+n+g),id,typ);
}
console.log(JSON.stringify(tests,null,2))
