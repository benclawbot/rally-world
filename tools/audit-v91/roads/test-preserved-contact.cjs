"use strict";
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');function load(f){const s=fs.readFileSync(f,'utf8'),ctx={Math,console,TextDecoder,URLSearchParams,URL,performance,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false}),innerWidth:1920,innerHeight:1080,devicePixelRatio:1,addEventListener(){}};vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.audit={RallyWorld};})();',ctx);return {w:ctx.audit.RallyWorld.get(),R:ctx.WorldRender};}
const A=load(process.argv[2]),B=load(process.argv[3]),newJ=B.w.junctions.filter(j=>!A.w.junctions.some(k=>k.id===j.id&&k.arms.length===j.arms.length)||j.arms.some(a=>B.w.edges[a.edgeId]?.v91Connector));
let tested=0,maxDelta=0,nearNewJ=0,nearMax=0,changed=[];
for(const e of A.w.edges){let last=-150;for(const p of e.points){
 if(p.distance-last<100)continue;last=p.distance;
 const ay=A.R.driveHeight(A.w,p.x,p.z),by=B.R.driveHeight(B.w,p.x,p.z),d=Math.abs(ay-by);
 if(newJ.some(j=>Math.hypot(j.x-p.x,j.z-p.z)<35)){nearNewJ++;nearMax=Math.max(nearMax,d);continue;}
 tested++;maxDelta=Math.max(maxDelta,d);if(d>.015)changed.push({id:e.id,x:p.x,z:p.z,d:Math.abs(ay-by)});
}}
console.log(JSON.stringify({oldRoadCenterChecks:tested,maxDeltaAwayFromNewJunctionM:maxDelta,changed,nearNewJunctionChecks:nearNewJ,nearNewJunctionMaxDeltaM:nearMax},null,2));
assert(maxDelta<.02,'Old road contact changed away from new junctions')
