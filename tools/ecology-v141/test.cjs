const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
function ctx(path,isWorker=false){const s=fs.readFileSync(path,'utf8'),c={console,Math,TextDecoder,URLSearchParams,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){},postMessage(){}};vm.createContext(c);vm.runInContext(isWorker?s+';globalThis.W=WorldGeography.create(61);':s.slice(0,s.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();})();',c);return c;}
const A=ctx(process.argv[2]),B=ctx(process.argv[3]),C=ctx(process.argv[4],true);
let totalA=0,totalB=0,protectedN=0,removed=0,moved=0,workerN=0,groundN=0,colliderN=0,maxHeight=0;
const assetsA={},assetsB={},assetsC={},key=o=>o.x.toFixed(8)+':'+o.z.toFixed(8),map=q=>new Map(q.map(o=>[key(o),o]));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const protect=(w,o)=>{if(o.biome!=='alpine'||o.y<780||o.x<=-3104||o.x>=1440||o.z<=-6688||o.z>=-3104)return true;
 if((w.settlements||[]).some(q=>Math.hypot(o.x-q.x,o.z-q.z)<(q.radius||270)+96))return true;
 const l=w.lakeAt(o.x,o.z),r=w.nearestRoad(o.x,o.z,180);
 return !l||l.water||!Number.isFinite(l.signedDistance)||l.signedDistance<Math.max(128,(l.bankWidth||0)+80)||r&&r.distance-r.width*.5<144;
};
for(const [ix,iz] of [[-12,-20],[-11,-20],[-10,-20],[-9,-20],[-8,-20],[-7,-20],[-6,-20],[-11,-19],[-10,-19],[-9,-19],[-8,-19],[-7,-19],[-10,-18],[-9,-18],[-8,-18],[-7,-18],[-9,-17],[-8,-17],[-13,-18],[-4,-12],[-16,-20],[2,-15]]){
 const a=A.WorldRender.features(A.W,ix,iz,assetsA).filter(o=>o.kind==='tree'),b=B.WorldRender.features(B.W,ix,iz,assetsB).filter(o=>o.kind==='tree'),c=C.WorldRender.features(C.W,ix,iz,assetsC).filter(o=>o.kind==='tree');
 assert.ok(b.length<=a.length,'tree cap');assert.equal(JSON.stringify(b),JSON.stringify(c),'main-worker tree parity');
 totalA+=a.length;totalB+=b.length;workerN+=b.length;const am=map(a),bm=map(b);
 for(const o of a){if(protect(A.W,o)){protectedN++;assert.ok(same(o,bm.get(key(o))),'protected tree mutated');}else if(!bm.has(key(o)))removed++;}
 for(const o of b)if(!am.has(key(o))){
  moved++;assert.ok(!protect(B.W,o),'new protected location');assert.ok(o.y<852);
  const expected=B.WorldRender.lattice(B.W,o.x,o.z)-.055;maxHeight=Math.max(maxHeight,Math.abs(o.y-expected));groundN++;
  if(colliderN<6){const colliders=B.WorldRender.colliders(B.W,o.x,o.z,1);assert.ok(colliders.some(q=>q.kind==='tree'&&key(q)===key(o)),'new tree missing physical collider');colliderN++;}
 }
}
assert.ok(removed>0&&moved>0&&protectedN>0&&maxHeight<1e-9);
console.log(JSON.stringify({totalA,totalB,protectedN,removed,moved,workerN,groundN,maxHeight,colliderN},null,2));
