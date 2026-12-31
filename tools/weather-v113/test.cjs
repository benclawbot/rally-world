'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8');
const block=src.slice(src.indexOf('// RALLY_SNOW_COVER_V113_BEGIN'),src.indexOf('// RALLY_SNOW_COVER_V113_END'));
const S=new Function(block+'return RallySnowCoverV113;')();
function run(hz,seconds,fall,speed,load=0){
  const s={time:0,load,warm:.35};
  for(let i=1;i<=seconds*hz;i++)S.update(s,i/hz,fall,speed);
  return s;
}
const parked=run(60,60,.64,0).load,fast=run(60,60,.64,35).load;
assert(parked>.9,'parked car collects snow');
assert(fast<parked*.6,'airflow strips snow at speed');
assert(Math.abs(run(30,20,.64,12).load-run(144,20,.64,12).load)<1e-9,'frame-rate independent');
assert.equal(run(60,30,0,0).load,0,'no snowfall, no snow');
assert(run(60,60,0,30,1).load<.01,'snow sheds once it stops');
const seek=run(60,60,.64,0);S.update(seek,5,.64,0);
assert(seek.load>.4&&seek.load<.6,'replay seek re-primes');
assert.equal(S.snowfall({},{typ:'swe',rain:false},'swe'),.64,'Sweden snows');
assert.equal(S.snowfall({},{typ:'fin'},'fin'),0,'dry stages stay dry');
assert.equal(S.snowfall({weather:{snow:.3}},{world:true},'fin'),.3,'world follows forecast');
console.log('PASS V113 snow cover: parked %s, at 126 km/h %s',parked.toFixed(2),fast.toFixed(2));
