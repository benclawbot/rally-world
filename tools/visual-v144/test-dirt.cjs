'use strict';
// Real source functions, controlled weather/surface fixtures.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2]||'candidate.js','utf8'),a=s.indexOf('function rallyDirtSource(car){'),b=s.indexOf('\nvar{sin:le,cos:vs',a);
let wx={wetness:0,rain:0};
const ctx={RallyStage:{surface:()=>({grip:.78})},RallyStageWeatherV124:{cached:()=>wx},RallyWorld:{materials:{tarmac:{density:.12,snow:0}}}};vm.createContext(ctx);vm.runInContext(s.slice(a,b)+'\nglobalThis.tick=rallyDirtTick;globalThis.read=rallyDirtRead;',ctx);
function car(typ,load=0,vel=0,slip=0,side=0){return {c:{stage:{typ}},d:0,t:0,running:true,demo:false,vel,side,skid:{frontWheel:vel,wheel:vel+slip},off:0,airborne:false,dirtFront:load,dirtRear:load,dirtWake:load};}
function run(typ,load,vel,slip,side,weather,seconds,hz=120,airborne=false){
 wx=weather;const c=car(typ,load,vel,slip,side);c.airborne=airborne;
 for(let i=0;i<seconds*hz;i++){c.t+=1/hz;c.d+=vel/hz;ctx.tick(c,1/hz);}
 return {car:c,soil:Array.from(ctx.read(c))};
}
const dry=run('ger',.85,0,0,0,{wetness:0,rain:0},60);
assert(dry.soil.slice(0,3).every(x=>x===.85),'dry stationary dirt not retained');
const wet=run('ger',.85,0,0,0,{wetness:.90,rain:1},60);
assert(wet.soil[0]<.34&&wet.soil[1]<.4&&wet.soil[2]<.52,'rain wash missing');
assert(wet.soil[0]<wet.soil[1]&&wet.soil[1]<wet.soil[2],'rear shelter ordering');
const noSlip=run('fin',0,18,0,0,{wetness:.7,rain:0},10);
const slide=run('fin',0,18,9,3,{wetness:.7,rain:0},10);
assert(slide.soil[1]>noSlip.soil[1]&&slide.soil[2]>noSlip.soil[2]);
const dryGravel=run('fin',0,18,0,0,{wetness:0,rain:0},10);
assert(noSlip.soil[0]>dryGravel.soil[0]&&noSlip.soil[1]>dryGravel.soil[1]);
const airborne=run('fin',.8,18,9,3,{wetness:.6,rain:1},10,120,true);
assert(airborne.soil.every(x=>x<=.8),'no tyre deposition in air');
const invariant=[];
for(const hz of [30,60,120,144])invariant.push(run('fin',.33,16,4,2,{wetness:.65,rain:.45},20,hz).soil);
for(const a of invariant)for(let i=0;i<3;i++)assert(Math.abs(a[i]-invariant[0][i])<1e-11);
const preview=car('fin');preview.running=false;preview.d=555;
const expected=ctx.read(preview);assert(expected[0]>.6&&expected[1]>.75);
preview._dirtActiveV143=true;assert.equal(ctx.read(preview)[0],0,'preview distance floor revived on washed state');
const world=car('fin');world.running=false;world.c={world:true,stage:{worldMaterial:{density:.88,snow:0}},weather:wx};world.d=13000;
assert.equal(ctx.read(world)[0],0,'open world station invented dirt');
const replay=car('fin');replay.d=15000;replay.dirtFront=.04;replay.dirtRear=.06;replay.dirtWake=.08;
assert.deepEqual(Array.from(ctx.read(replay).slice(0,3)),[.04,.06,.08]);
const before=car('fin',.3,23,5,1.5),props=Object.keys(before).filter(k=>!k.startsWith('dirt'));
const saved=JSON.stringify(Object.fromEntries(props.map(k=>[k,before[k]])));ctx.tick(before,1/120);
assert.equal(JSON.stringify(Object.fromEntries(props.map(k=>[k,before[k]]))),saved,'nonvisual state modified');
console.log(JSON.stringify({dryParked60s:dry.soil,rainParked60s:wet.soil,wetNoSlip10s:noSlip.soil,wetSlide10s:slide.soil,dryGravel10s:dryGravel.soil,airborneRain10s:airborne.soil,frameRates:[30,60,120,144],invariant,previewSeed:expected,washedReplay:ctx.read(replay),worldStationZero:ctx.read(world),physicalFieldsUntouched:true},null,2));
