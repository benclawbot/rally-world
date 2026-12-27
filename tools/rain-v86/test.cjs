'use strict';
// Exercised from the actual assembled player runtime, not a duplicated physics mock.
const assert=require('node:assert/strict'),{performance}=require('node:perf_hooks'),fs=require('node:fs');
const src=fs.readFileSync(process.argv[2]||'rally.js','utf8'),part=src.split('// RALLY_BODY_WATER_V86_BEGIN')[1].split('// RALLY_BODY_WATER_V86_END')[0];
const R=new Function(part+';return RallyBodyRainV86;')(),I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],force=(velocity,side=0,acc=0,lateral=0,wx=0,wy=0)=>R.forces({model:I,velocity,side,waterAccel:acc,waterLateral:lateral},{weather:{wind:[wx,wy]}},new Float32Array(3));
const ids=['works','a3','gr','i20','bmw','ferrari'],wet=.88,rain=.68;
const round=n=>Math.round(n*10000)/10000,stats={},sum=a=>a.reduce((x,y)=>x+y,0);
for(let id of ids){
 const profile=R.profile(id);assert(profile.grid.every(Number.isFinite));assert(profile.bytes.filter(x=>x>=128).length,JSON.stringify(id));
 const s=R.create(id);assert.equal(R.update(s,10,force(0),0,0),true);assert.equal(s.drops,0);
 R.update(s,9,force(0),rain,wet);assert(s.drops>100);const frozen=s.u.slice();
 assert.equal(R.update(s,9,force(0),rain,wet),false);assert.deepEqual(frozen,s.u);
 let samples=[];for(let i=1;i<=24*8;i++){let t=performance.now();assert(R.update(s,9+i/24,force(0),rain,wet));R.raster(s);samples.push(performance.now()-t);}
 assert(s.stats.merged>0,id+' merge');assert(s.stats.transportZ<0,id+' gravity down');
 const parked={n:s.drops,water:round(sum(s.mass)),merged:s.stats.merged,edge:s.stats.edgeHolds,transportZ:round(s.stats.transportZ)};
 const py=s.stats.transportY,px=s.stats.transportX,pz=s.stats.transportZ;
 for(let i=1;i<=24*5;i++){let t=performance.now();R.update(s,17+i/24,force(36,4,1,6),rain,wet);R.raster(s);samples.push(performance.now()-t);}
 const rear=s.stats.transportY-py,left=s.stats.transportX-px;assert(rear<-1,id+' rear');assert(left<-1,id+' corner');
 let e=Math.abs(sum(s.mass)+s.stats.drained+s.stats.evaporated-s.stats.supply);assert(e<.6,'mass ledger '+e);
 let forceReverse=force(-22);assert(forceReverse[1]>0);assert(force(0,0,-8)[1]>0);assert(force(0,0,8)[1]<0);
 const turns=R.create(id);R.update(turns,4,force(30),rain,wet);let n0=turns.drops;
 R.update(turns,4.065,force(30),0,0);assert(turns.power>0&&turns.drops>=.88*n0);
 // Long camera interval retains wet occupancy, long dry parking empties it.
 R.update(turns,8.4,force(0),rain,wet);assert(turns.stats.ticks<10);assert(turns.drops>80);
 R.update(turns,1500,force(0),0,0);assert.equal(turns.drops,0);assert.equal(turns.power,0);
 const t0=R.create(id),t1=R.create(id);
 for(let i=0;i<=90;i++){R.update(t0,i/30,force(20),rain,wet);R.update(t1,i/30,force(20),rain,wet);}
 assert.deepEqual(R.raster(t0),R.raster(t1));
 let p=R.profile(id);const unique=new Set(p.bytes);assert(unique.size>30);
 samples=samples.slice(40).sort((a,b)=>a-b);stats[id]={parked,fast:{n:s.drops,running:s.motion.reduce((a,b)=>a+b,0),transfer:s.stats.transfer,edge:s.stats.edgeHolds,release:s.stats.edgeReleased,merged:s.stats.merged,afterwardY:round(rear),outwardX:round(left),downwardZ:round(s.stats.transportZ-pz)},bakedGeometryLevels:unique.size,profileShape:[...p.e],massLedgerError:round(e),simPlusRasterMs:{p50:round(samples[samples.length*.5|0]),p95:round(samples[samples.length*.95|0])},atlasBytes:s.atlas.byteLength};
}
assert(force(30,0,0,0,0,30)[1]===0);assert(force(30)[1]<0&&force(-30)[1]>0);
console.log(JSON.stringify(stats,null,2));
