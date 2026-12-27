'use strict';
/* Exact built runtime QA; optional arg3 output dir to emit real shader pairs. */
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),crypto=require('crypto'),zlib=require('zlib'),path=require('path');
const src=fs.readFileSync(process.argv[2],'utf8'),out=process.argv[3];
const ctx={console,TextDecoder,URLSearchParams,URL,Float32Array,Float64Array,performance,location:{search:'?mode=world&extremeV81=1'},document:{createElement:()=>({getContext:()=>({})})},matchMedia:()=>({matches:false}),navigator:{},addEventListener(){},setTimeout,clearTimeout};
vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.qa={WorldGeography,RallyWorldWeather,RallyWorldExtreme,RallySceneSound,rallySceneState,rallyStageTyres,RallyStage,Sn,Tn,nt,rallyWiperRest,rallyWiperContacts,rallyAirWeather,RallyExtremeSharedV81};})();',ctx);
const {Tn,nt,rallyWiperRest:park,rallyWiperContacts:contact,rallyWiperMotorV85:motor,rallyWiperPoseV85:pose,WorldGeography:G,RallyWorldWeather:W,RallyWorldExtreme:E,RallySceneSound:A,rallySceneState:S,rallyStageTyres,RallyStage}=ctx.qa,dt=1/60,world=G.create(61),motion={forward:25,side:0,yawRate:0,roll:0};

for(const rain of [.15,.68,1]){const r=new Tn(true);r.intensity=rain;r.advance(4,25,0,motion);const t=performance.now();r.advance(30,25,0,motion);const c=r.beads.length,tn=r.beads.filter(b=>b.trail).length,a=Array.from(r.buffer.subarray(0,Math.min(8,c)*8));console.log(JSON.stringify({rain,c,tn,ms:performance.now()-t}));}
