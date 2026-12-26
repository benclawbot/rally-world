const assert=require('assert'),fs=require('fs'),vm=require('vm'),zlib=require('zlib');
const path=require('path'),dir=path.resolve(__dirname,'../../dist/assets'),src=fs.readFileSync(path.join(__dirname,'../../dist/rally.js'),'utf8');
const meshPath=src.match(/const PROC_MESH="([^"]+)";/)[1],meshRaw=zlib.gunzipSync(fs.readFileSync(path.join(dir,meshPath+'.gz'))),meshAB=meshRaw.buffer.slice(meshRaw.byteOffset,meshRaw.byteOffset+meshRaw.byteLength);
const raw=zlib.gunzipSync(fs.readFileSync(path.join(dir,'plants.raw.gz'))),meta=JSON.parse(fs.readFileSync(path.join(dir,'plants.json'))),data=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength);
const a=src.indexOf('const PROC_META='),b=src.indexOf('var RallyNaturalTrees=',a),c=src.indexOf('globalThis.RallyNaturalTrees=RallyNaturalTrees;',b);
assert(a>=0&&b>a&&c>b);
const nat=src.indexOf('const NATURAL_TREE_DATA=');assert(nat>=0&&nat<a);
const m=src.indexOf('const NATURAL_TREE_META=',nat),end=src.indexOf('};',m)+2;
const ctx={location:{search:''},URLSearchParams,Float32Array,DataView,Math,Array,Object,Map,Set,decodeRallyBytes:s=>new Uint8Array(Buffer.from(s,'base64'))};ctx.globalThis=ctx;
vm.createContext(ctx);vm.runInContext(src.slice(nat,end)+'\n'+src.slice(a,c+'globalThis.RallyNaturalTrees=RallyNaturalTrees;'.length),ctx);
const {RallyNaturalTrees:t,RallyProcTrees:p}=ctx;assert(p.enabled);
const reports=[];
for(const stage of ['fir','fin','por','sar','alp','swe','ger','wal','world']){
 const world=stage==='world',old=t.build({data,meta},stage,world),next=p.build(old,stage,world,meshAB);
 assert(next.meta.length>old.meta.length);
 const arr=new Float32Array(next.data);
 for(let g=0;g<next.meta.length;g++){
  const row=next.meta[g];assert(row[0]+row[1]+row[2]<=arr.length/12);assert((row[1]+row[2])%3===0);
  if(row[7])assert(row[6]+row[7]<=arr.length/12&&row[7]%3===0);
  for(let i=row[0]*12;i<(row[0]+row[1]+row[2])*12;i+=12){
   for(let j=0;j<12;j++)assert(Number.isFinite(arr[i+j]));
   const d=Math.hypot(...arr.subarray(i+3,i+6));assert(d>.98&&d<1.02,stage+' normal '+g+' '+d);
   if(arr[i+11]>=80&&arr[i+11]<180)assert(Math.hypot(arr[i],arr[i+1])<=row[4]+.01&&arr[i+2]<=row[3]+.05);
  }
 }
 assert(p.groundGroup(1)>=0);
 assert(p.coverWeight(0,true)===1&&p.coverWeight(40,true)===0);
 reports.push({stage,oldModels:old.meta.length,newModels:next.meta.length,oldVertices:old.data.byteLength/48,newVertices:arr.length/12,fern:p.groundGroup(1),grass:p.groundGroup(0)});
}
console.log(JSON.stringify(reports,null,2));
