'use strict';
const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict'),crypto=require('crypto');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist'),orig=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v141.js'),'utf8'),next=fs.readFileSync(path.join(base,'rally-v142-shoulder/worker.js'),'utf8');
const open=' const scopedFoldV142=',close=' }}:foldRepair;',i=next.indexOf(open),j=next.indexOf(close,i)+close.length;
A(i>0&&j>i);
const comment=' // V142 opt-in list from the locked native hairpin audit, not a map-wide';
const u=next.indexOf(comment);A(u>0&&u<i);
// Exact V141 code restored by removing V142 wrapper and swapping single
// edited call site. All routes outside explicit list use their old call.
const rebuilt=next.slice(0,u)+next.slice(j+1);
A.equal(rebuilt.replace('  if(editFoldV142)for(let k=nr*12;k<geo.length;k+=12)editFoldV142.edit(geo,k);','  if(foldRepair)for(let k=nr*12;k<geo.length;k+=12)foldRepair.edit(geo,k);'),orig);
const helper=(s)=>s.slice(s.indexOf('function foldRepairV141('),s.indexOf('function build(stage,data){'));A.equal(helper(orig),helper(next));
const anchor=' // Terrain: one world-space tile grid, no intersecting corridor strip on a';
function boot(s){let m={exports:{}};new Function('module','globalThis',s.replace(anchor,' {const ribbon=new Float32Array(floats);let out=0;for(const p of parts){ribbon.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":ribbon.buffer};}\n'+anchor))(m,{});return m.exports;}
const old=boot(orig),now=boot(next),manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages;
const ids=['monte-carlo-ss14','corsica-ss08','sweden-ss08','germany-ss03','portugal-ss03'],r=[];
for(const id of ids){
 const st=manifest.find(s=>s.id===id),data=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,st.fullPack)))),f=path.join(root,'assets/full-wrc-v136',st.id+'.json.gz');if(fs.existsSync(f))data.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));
 const a=old.build(JSON.parse(JSON.stringify(st)),data),b=now.build(JSON.parse(JSON.stringify(st)),data);
 A.equal(JSON.stringify(a['course.json']),JSON.stringify(b['course.json']));A.equal(JSON.stringify(a['ranges.json']),JSON.stringify(b['ranges.json']));A(Buffer.from(a['earth.raw']).equals(Buffer.from(b['earth.raw'])));
 r.push({id,vertices:a['earth.raw'].byteLength/48,allRoadAndShoulderBytesExact:true,courseAndRangesExact:true});
}
const report={originalV141HelperExact:true,sourceRestoresExactlyByRemovingWrapper:true,controls:r};fs.writeFileSync(path.join(base,'rally-v142-shoulder/proof/scope-controls.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
