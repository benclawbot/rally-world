'use strict';
// Matched CPU adapter compares actual final VBO/IBO data including compact alternate indices.
// Hashing incurs extra work: elapsed from these runs is NOT a performance measurement.
const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),dist=path.join(root,'dist'),base=path.join(dist,'rally-579509b4ba501fdb.js'),release=path.resolve(process.argv[2]||path.join(dist,'rally.js')),evidence=process.env.QA_EVIDENCE;
const bytes=p=>Object.entries(p).reduce((n,[k,v])=>n+(k==='jobs'?0:v),0);
function run(entry,p,ver){const raw=execFileSync(process.execPath,[path.join(__dirname,'profile-fields.cjs'),entry,p,'geometry'],{cwd:root,env:{...process.env,RALLY_PROFILE_DIST:dist},encoding:'utf8',timeout:240000});
 if(evidence)fs.writeFileSync(path.join(evidence,ver+'-'+p+'-parity.json'),raw);return JSON.parse(raw);}
for(const p of ['compact','full']){const a=run(base,p,'v97'),b=run(release,p,'v98');
 assert.equal(a.runtime,'579509b4ba501fdbff1dfb90d42ca8ddbb348fe95a09b442cfe638c2901886d8');
 for(const k of ['tiles','workers','uploadCalls','uploadBytes','residentBytes','drawBucketSizes','canonicalOrder','geometryUploadsSha','placementsSha','collisionQueriesSha','roadMeta']){assert.deepEqual(a[k],b[k],p+': '+k);}
 assert.equal(b.pageRoad.bytes,a.pageRoad.bytes);assert.equal(b.pageRoad.calls,a.pageRoad.calls);
 assert(a.pageRoad.bytes>0&&a.pageRoad.reusedBytes===0&&a.pageRoad.separateBytes===a.pageRoad.bytes);
 assert.equal(b.pageRoad.reusedBytes,b.pageRoad.bytes);assert.equal(b.pageRoad.separateBytes,0);
 assert.match(b.roadMeta,/^[0-9a-f]{64}$/);assert.equal(b.tiles,p==='full'?953:292);assert.equal(b.mainFallbacks,0);
 const total=j=>bytes(j.fieldTotals.near)+bytes(j.fieldTotals.far);assert(total(b)<total(a)*.75);assert.equal(b.fieldTotals.near.road,undefined);
 if(p==='full'){assert.equal(b.fieldTotals.far.jobs,619);assert(bytes(b.fieldTotals.far)<bytes(a.fieldTotals.far)*.60);}
 console.log('PASS',p,b.tiles+' tiles',total(a)+' -> '+total(b)+' worker typed bytes; unchanged '+b.residentBytes+' resident bytes; identical final mesh, bounds, features and colliders',b.geometryUploadsSha);
}
