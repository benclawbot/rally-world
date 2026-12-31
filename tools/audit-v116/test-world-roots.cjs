'use strict';const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const [base,candidate]=process.argv.slice(2);
function open(f){const s=fs.readFileSync(f,'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};vm.createContext(c);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();})();',c);return {w:c.W,r:c.WorldRender};}
const A=open(base),B=open(candidate);
const ha=A.r.layout(A.w).houses,hb=B.r.layout(B.w).houses;assert.equal(JSON.stringify(ha),JSON.stringify(hb));
let trees=0,changedTrees=0,rootMaxDelta=0,rootBaseSeatError=0,rootNewSeatError=0;const counts=[];
for(const [name,X,Z] of [['Pinehaven',-11246,-2602],['Highland',-2240,-4500],['Glacier',-8148,-5571],['LakeDistrict',4800,-2520],['Greenvale',-3840,900]]){
 let n=0,changed=0;
 for(const ix of [Math.floor(X/256)-1,Math.floor(X/256),Math.floor(X/256)+1])for(const iz of [Math.floor(Z/256)-1,Math.floor(Z/256),Math.floor(Z/256)+1]){
  const aa=A.r.features(A.w,ix,iz,{},{}).filter(o=>o.kind==='tree'),bb=B.r.features(B.w,ix,iz,{},{}).filter(o=>o.kind==='tree');
  const aMap=new Map(aa.map(p=>[p.x+':'+p.z,p]));
  for(const b of bb){const a=aMap.get(b.x+':'+b.z);if(!a)continue;n++;trees++;const oldSeat=a.y-(A.r.lattice(A.w,a.x,a.z)-.055),newSeat=b.y-(B.r.lattice(B.w,b.x,b.z)-.055),d=b.y-a.y;
   assert(Number.isFinite(newSeat));rootBaseSeatError=Math.max(rootBaseSeatError,Math.abs(oldSeat));rootNewSeatError=Math.max(rootNewSeatError,Math.abs(newSeat));rootMaxDelta=Math.max(rootMaxDelta,Math.abs(d));
   if(Math.abs(d)>1e-7){changed++;changedTrees++}
  }
 }
 counts.push({name,matchedTrees:n,reseatedTrees:changed});
}
const out={houses:ha.length,housesByteExact:true,trees,changedTrees,rootMaxDelta,rootBaseSeatError,rootNewSeatError,counts,pass:trees>0&&changedTrees>0&&rootNewSeatError<1e-7};
console.log(JSON.stringify(out,null,2));assert(out.pass);
