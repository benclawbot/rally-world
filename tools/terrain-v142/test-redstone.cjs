(async()=>{
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('crypto');
const [base,candidate,worker,bakeFile]=process.argv.slice(2),bake=JSON.parse(fs.readFileSync(bakeFile,'utf8')),m=bake.meta;
async function main(path,enabled=true){const s=fs.readFileSync(path,'utf8'),c={console,Math,TextDecoder,URLSearchParams,URL,Uint8Array,Int16Array,Uint32Array,Float64Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:crypto.webcrypto,fetch:async url=>new Response(fs.readFileSync(require("node:path").join(require("node:path").dirname(path),String(url)))),atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};vm.createContext(c);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis._capture=()=>rallyBootV85.begin();globalThis._init=()=>whiteRidgePreloadV141();globalThis._world=()=>RallyWorld.get();globalThis._far=()=>RallyWorldWeather.farDataV130();})();',c);if(enabled){c._capture();assert(await c._init());}c.W=c._world();c.F=c._far();return c;}
const a=await main(base,true),b=await main(candidate,true),A=a.W,B=b.W;
const c={console,Math,TextDecoder,URLSearchParams,URL,Uint8Array,Int16Array,Uint32Array,Float64Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:crypto.webcrypto,fetch:async()=>new Response(fs.readFileSync(require("node:path").join(__dirname,"heightfield-white-ridge-v141.bin.gz"))),atob:b=>Buffer.from(b,'base64').toString('binary'),postMessage(){},location:{search:'?mode=world'}};vm.createContext(c);vm.runInContext(fs.readFileSync(worker,'utf8')+';globalThis.build=()=>WorldGeography.create(61);',c);assert(c.WorldGeography.installReliefV141(b.WorldGeography.reliefPackV141()));c.W=c.build();
const W=c.W;
// Prior White Ridge arrays byte-for-byte, not a resampled approximation.
const old=a.WorldGeography.reliefPackV141(),combined=b.WorldGeography.reliefPackV141();
assert.equal(old.regions.length,1);assert.equal(combined.regions.length,2);const white=old.regions[0],whiteNew=combined.regions[0];
assert.deepEqual(Buffer.from(white.grid.buffer),Buffer.from(whiteNew.grid.buffer));assert.deepEqual(Buffer.from(white.far.buffer),Buffer.from(whiteNew.far.buffer));
let priorSamples=0;
for(let j=0;j<white.nz;j+=4)for(let i=0;i<white.nx;i+=4){const x=white.ox+i*white.step,z=white.oz+j*white.step;assert.equal(A.terrainHeight(x,z),B.terrainHeight(x,z));priorSamples++}
let worldBoundaryChecks=0;
for(let x=-16000;x<=16000;x+=64)for(const z of [-9000,9000]){assert.equal(A.terrainHeight(x,z),B.terrainHeight(x,z));worldBoundaryChecks++}
for(let z=-9000;z<=9000;z+=64)for(const x of [-16000,16000]){assert.equal(A.terrainHeight(x,z),B.terrainHeight(x,z));worldBoundaryChecks++}
console.log('PRIOR WHITE RIDGE exact grid bytes',white.grid.byteLength,'far bytes',white.far.byteLength,'actual height samples',priorSamples,'nominal world boundary exact',worldBoundaryChecks);

const digest=o=>crypto.createHash('sha256').update(JSON.stringify(o)).digest('hex');
const topology=w=>({nodes:w.nodes.map(p=>[p.id,p.x,p.z,p.y,p.links]),edges:w.edges.map(e=>[e.id,e.a,e.b,e.surface,e.width,e.length,e.points]),settlements:w.settlements,lakes:w.lakes.map(l=>[l.id,l.x,l.z,l.level,l.radii,l.shoreline])});
assert.equal(digest(topology(A)),digest(topology(B)));
let roadCount=0,roadMeshChecks=0,roadMax=0,lakeCount=0,lakeMax=0,settlementCount=0,settlementMax=0,outsideCount=0,changedCount=0,workerCount=0,workerMax=0,meshCount=0,meshMax=0,pointErr=0,farCount=0,farMax=0,farUnchanged=0;
const inPilot=(x,z,buff=0)=>x>=m.ox-buff&&x<=m.ox+(m.nx-1)*m.step+buff&&z>=m.oz-buff&&z<=m.oz+(m.nz-1)*m.step+buff;
function diff(x,z,wheel=false){const u=A.terrainHeight(x,z),v=B.terrainHeight(x,z);let d=Math.abs(v-u);if(wheel)d=Math.max(d,Math.abs(a.WorldRender.driveHeight(A,x,z)-b.WorldRender.driveHeight(B,x,z)),Math.abs(A.roadHeight(x,z)-B.roadHeight(x,z)));return d;}
const roadTiles=new Set();
for(const e of A.edges){const ps=e.points;for(let i=0;i<ps.length;i+=5){const p=ps[i];if(!inPilot(p.x,p.z,160))continue;
 const q=ps[Math.max(0,i-1)],r=ps[Math.min(ps.length-1,i+1)],dx=r.x-q.x,dz=r.z-q.z,l=Math.hypot(dx,dz)||1,nx=-dz/l,nz=dx/l;
 for(const off of [-e.width*.5-4,-e.width*.5,-2,0,2,e.width*.5,e.width*.5+4]){const x=p.x+nx*off,z=p.z+nz*off,d=diff(x,z,true);roadMax=Math.max(roadMax,d);roadCount++;}
 roadTiles.add(Math.floor(p.x/256)+':'+Math.floor(p.z/256));
}}
assert(roadCount>100&&roadMax<1e-10);
for(const key of [...roadTiles].filter((_,i)=>i%Math.max(1,Math.floor(roadTiles.size/12))===0)){const [ix,iz]=key.split(':').map(Number),x=a.WorldRender.makeRoad(A,ix,iz),y=b.WorldRender.makeRoad(B,ix,iz);assert.equal(x.length,y.length);for(let j=0;j<x.length;j++)assert.equal(x[j],y[j]);roadMeshChecks++;}
for(const l of A.lakes)for(let j=0;j<192;j++){const p=A.lakeBoundary(l,j/192);if(!p||!inPilot(p.x,p.z,400))continue;for(const off of [-20,0,p.shoreWidth*.5,p.shoreWidth,p.bankWidth,p.bankWidth+20]){
 const x=p.x+p.nx*off,z=p.z+p.nz*off;lakeMax=Math.max(lakeMax,diff(x,z,true));lakeCount++;
}}
assert(lakeMax<1e-10);
for(const s of A.settlements){for(let j=0;j<64;j++)for(let r of [0,(s.radius||270)*.5,(s.radius||270), (s.radius||270)+80]){const x=s.x+Math.cos(j*Math.PI/32)*r,z=s.z+Math.sin(j*Math.PI/32)*r;settlementMax=Math.max(settlementMax,diff(x,z));settlementCount++;}}
assert(settlementMax<1e-10);
for(let i=0;i<m.nx;i+=3)for(let j of [-2,-1,0,m.nz-1,m.nz,m.nz+1]){assert(diff(m.ox+i*m.step,m.oz+j*m.step)<1e-10);outsideCount++;}
for(let j=0;j<m.nz;j+=3)for(let i of [-2,-1,0,m.nx-1,m.nx,m.nx+1]){assert(diff(m.ox+i*m.step,m.oz+j*m.step)<1e-10);outsideCount++;}
const encoded=Buffer.from(bake.deltaB64,'base64'),g=new Int16Array(m.N);let cursor=0;for(let i=0;i<encoded.length&&cursor<g.length;){let cmd=encoded[i++],n=(cmd&127)+1;if(cmd&128)cursor+=n;else for(let j=0;j<n;j++){g[cursor++]=encoded.readInt16LE(i);i+=2;}}assert.equal(cursor,m.N);
for(let j=0;j<m.nz;j+=5)for(let i=0;i<m.nx;i+=5){const x=m.ox+i*m.step,z=m.oz+j*m.step,baseH=A.terrainHeight(x,z),newH=B.terrainHeight(x,z),delta=g[j*m.nx+i]/16;
 pointErr=Math.max(pointErr,Math.abs((newH-baseH)-delta));workerMax=Math.max(workerMax,Math.abs(newH-W.terrainHeight(x,z)));workerCount++;if(delta!==0)changedCount++;
}
assert(pointErr<1e-9&&workerMax<1e-9&&changedCount>100);
const farPatch=Buffer.from(bake.farB64,'base64'),seen=new Set();for(let i=0;i<farPatch.length;i+=6){let k=farPatch.readUInt32LE(i),q=farPatch.readUInt16LE(i+4);seen.add(k);let x=-16128+(k%505)*64,z=-9152+Math.floor(k/505)*64;
 assert.equal(b.F[k*3]+256*b.F[k*3+1],q);farMax=Math.max(farMax,Math.abs(q*.25-256-B.terrainHeight(x,z)));farCount++;}
for(let i=0;i<505*287;i++){assert.equal(a.F[i*3+2],b.F[i*3+2]);if(!seen.has(i)){assert.equal(a.F[i*3],b.F[i*3]);assert.equal(a.F[i*3+1],b.F[i*3+1]);farUnchanged++;}}
assert.equal(farCount,bake.farUpdatedNodes);assert(farMax<=.126);
for(let iz=Math.floor(m.oz/256)+2;iz<Math.floor((m.oz+(m.nz-1)*m.step)/256);iz+=3)for(let ix=Math.floor(m.ox/256)+2;ix<Math.floor((m.ox+(m.nx-1)*m.step)/256);ix+=4){
 const main=b.WorldRender.makeTerrain(B,ix,iz,32,true),workerMesh=c.WorldRender.makeTerrain(W,ix,iz,32,true);assert.equal(main.length,workerMesh.length);for(let j=0;j<main.length;j++)meshMax=Math.max(meshMax,Math.abs(main[j]-workerMesh[j]));
 meshCount++;
}
assert(meshMax<1e-10);
let offroadContactChecks=0,changedDriveHeightChecks=0,maxGroundContactError=0,plantContactChecks=0,maxPlantContactError=0;
for(let iz=Math.floor(m.oz/256)+2;iz<Math.floor((m.oz+(m.nz-1)*m.step)/256);iz+=4)for(let ix=Math.floor(m.ox/256)+2;ix<Math.floor((m.ox+(m.nx-1)*m.step)/256);ix+=5){
 const data=b.WorldRender.makeTerrain(B,ix,iz,8,true),g=b.WorldRender.plantGridV121(data,ix,iz,8);
 for(let j=2;j<32;j+=4)for(let i=2;i<32;i+=4){
  const x=ix*256+i*8,z=iz*256+j*8,r=B.nearestRoad(x,z,130),l=B.lakeAt(x,z);if(r&&r.distance-r.width*.5<105||l.signedDistance<105)continue;
  const physical=b.WorldRender.driveHeight(B,x,z),original=a.WorldRender.driveHeight(A,x,z),surface=data[(j*33+i)*13+2]+.065;
  maxGroundContactError=Math.max(maxGroundContactError,Math.abs(physical-surface));offroadContactChecks++;if(Math.abs(physical-original)>.001)changedDriveHeightChecks++;
  const xx=x+3.0,zz=z+2.0,mesh=b.WorldRender.plantHeightV121(g,xx,zz,x,z)+.065,ground=b.WorldRender.driveHeight(B,xx,zz);
  maxPlantContactError=Math.max(maxPlantContactError,Math.abs(mesh-ground));plantContactChecks++;
 }
}
assert(maxGroundContactError<.001&&maxPlantContactError<.001&&changedDriveHeightChecks>0);
console.log(JSON.stringify({roadGraphSHA:digest(topology(A)),roadContactChecks:roadCount,maxRoadHeightOrContactDelta:roadMax,roadMeshTilesExact:roadMeshChecks,lakeRimAndBankChecks:lakeCount,maxLakeDelta:lakeMax,settlementSamples:settlementCount,maxSettlementDelta:settlementMax,pilotBoundaryAndOutsideChecks:outsideCount,changedPhysicalSamples:changedCount,maxBakedResidualError:pointErr,workerPointChecks:workerCount,maxWorkerHeightDelta:workerMax,workerMeshTiles:meshCount,maxWorkerMeshVertexDelta:meshMax,farUpdatedNodes:farCount,maxFarQuantizationError:farMax,farUnchangedNodes:farUnchanged,climateBytesUnchanged:true,offroadContactChecks,changedDriveHeightChecks,maxGroundContactError,plantContactChecks,maxPlantContactError},null,2))

})().catch(e=>{console.error(e);process.exitCode=1})
