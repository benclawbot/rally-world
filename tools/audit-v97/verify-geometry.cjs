'use strict';
// Re-run both frozen implementations against same actual worker/geography/assets.
// A future release can supply its runtime as an explicit third argument when studying
// similar work. An intentional terrain redesign does not silently change this benchmark.
const {execFileSync}=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),dist=path.join(root,'dist'),base=path.join(dist,'rally-a685ceba9f3bcc34.js'),release=path.resolve(process.argv[2]||path.join(dist,'rally-579509b4ba501fdb.js'));
function probe(file,p){return JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'profile.cjs'),file,p,'geometry'],{cwd:root,env:{...process.env,RALLY_PROFILE_DIST:dist},encoding:'utf8',timeout:150000}));}
for(const p of ['compact','full']){const a=probe(base,p),b=probe(release,p);for(const k of ['worker','tiles','workers','uploadCalls','uploadBytes','residentBytes','drawBucketSizes','canonicalOrder','geometryUploadsSha','placementsSha','collisionQueriesSha'])assert.deepEqual(a[k],b[k],p+': '+k);
 assert.equal(a.tiles,p==='full'?953:292);assert.equal(a.outOfOrderInstalls,0);assert.equal(b.mainFallbacks,0);
 console.log('PASS',p,b.tiles+' tiles',b.residentBytes+' resident bytes',b.geometryUploadsSha,b.placementsSha,b.collisionQueriesSha);}
