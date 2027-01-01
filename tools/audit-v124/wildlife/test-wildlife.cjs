const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let code=fs.readFileSync('wildlife-v124.js','utf8').replace('__PACKED__',fs.readFileSync('atlas-packed.b64','utf8'));
const ctx=vm.createContext({Math,Uint8Array,decodeRallyBytes:b=>Uint8Array.from(Buffer.from(b,'base64'))});
vm.runInContext(code+';globalThis.W=RallyWildlifeV124;',ctx);
const W=ctx.W,tex=W.decode();assert.equal(tex.length,384*384*4);
let transparent=0,opaque=0;for(let i=3;i<tex.length;i+=4){if(tex[i]===0)transparent++;if(tex[i]>200)opaque++;}
assert(opaque>15000&&transparent>50000);
const valid={biomeAt:(x,y)=>x%2>.5?'meadow':'forest',lakeAt:()=>({water:false}),nearestRoad:()=>({distance:30,width:7}),terrainHeight:(x,y)=>.1*x+.05*y};
let count=0,seeded=0;
for(let i=-50;i<50;i++)for(let j=-10;j<10;j++){
 const a=W.worldRoots(valid,i,j),b=W.worldRoots(valid,i,j);assert.deepEqual(a,b);for(const root of a){assert(Number.isFinite(root.z));assert.equal(root.z,valid.terrainHeight(root.x,root.y));assert([0,1].includes(root.species));count++;}seeded++;
}
for(const invalid of [{biomeAt:()=> 'desert'},{lakeAt:()=>({water:true})},{nearestRoad:()=>({distance:5,width:7})},{terrainHeight:(x,y)=>x+y}])assert.equal(W.worldRoots({...valid,...invalid},0,0).length,0);
console.log(JSON.stringify({texels:tex.length/4,transparent,opaque,deterministicCells:seeded,rootCandidates:count,rejections:4}));
