'use strict';
// Observes real seeded worker tiles. Native delivery/driver timing is measured separately.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
const base=path.join(__dirname,'../audit-v97/profile.cjs');let text=fs.readFileSync(base,'utf8');
text=text.replace('let geom,placements,collisions;if(proof){','let roadMeta,geom,placements,collisions;if(proof){const rm=crypto.createHash("sha256");');
text=text.replace('features.update(k+JSON.stringify(t.features))','rm.update(JSON.stringify([k,t.road?.lowMaxError??null,t.road?.lowCount??null,t.road?.bounds??null]));features.update(k+JSON.stringify(t.features))');
text=text.replace("geom=mesh.digest('hex');","roadMeta=rm.digest('hex');geom=mesh.digest('hex');");
text=text.replace('geometryUploadsSha:geom','roadMeta,geometryUploadsSha:geom');
// Observe whether the ARRAY_BUFFER data submitted for this road is literally the
// worker-transferred view, or a separately constructed page-side vertex array.
text=text.replace("new Function('module',src.slice", "one('const m=makeMesh(gl,data);if(!m||!leanWorld)return m;', 'trace.roadUploadSource=data;const m=makeMesh(gl,data);trace.roadUploadSource=null;if(!m||!leanWorld)return m;');\nnew Function('module',src.slice");
text=text.replace('function upload(kind,t,v,srcOffset=0,len){gpuUploads++;', `function upload(kind,t,v,srcOffset=0,len){gpuUploads++;
 if(trace.roadUploadSource&&t===34962&&v instanceof Float32Array){pageRoad.calls++;pageRoad.bytes+=v.byteLength;if(v===trace.roadUploadSource.verts||v===trace.roadUploadSource)pageRoad.reusedBytes+=v.byteLength;else pageRoad.separateBytes+=v.byteLength;}`);
const key="const id=m.id,d=this.inflight;";if(text.split(key).length!==2)throw new Error('schema');
text=text.replace(key,key+`const dist=Math.hypot((d.ix+.5)*256-(-11246),(d.iz+.5)*256-(-2602)); const zone=dist>=2650?'far':'near';
 const totals=fieldTotals[zone]; totals.jobs=(totals.jobs||0)+1;
 for(const [name,a] of Object.entries({terrain:m.terrain,facies:m.facies,road:m.road,transition:m.transition,alternate:m.roadWire?.verts,compactIndices:m.roadWire?.low?.indices,objV:m.objectPack.verts,objI:m.objectPack.indices,dec:m.decor?.rows,verge:m.decor?.verge})){
 if(!a)continue;totals[name]=(totals[name]||0)+a.byteLength;}
 `);
text=text.replace('this.inflight={id:m.id,t:p.now(),key}','this.inflight={id:m.id,t:p.now(),key,ix:m.ix,iz:m.iz}');
text=text.replace('console.log(JSON.stringify({profile,runtime,worker,workers','console.log(JSON.stringify({fieldTotals,pageRoad,profile,runtime,worker,workers');
const m=new Module(base,module);m.filename=base;m.paths=Module._nodeModulePaths(path.dirname(base));m._compile("const pageRoad={calls:0,bytes:0,reusedBytes:0,separateBytes:0},fieldTotals={near:{},far:{}};\n"+text,base);
