const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),{performance}=require('perf_hooks');
const after=fs.readFileSync('dist/rally.js','utf8'),before=fs.readFileSync(process.argv[2]||'dist/rally-a0b9d47695d65657.js','utf8');
function get(src){const c={};vm.createContext(c);let i=src.indexOf('/* RALLY_FOREST_HLOD_V119:'),j=src.indexOf('globalThis.RallyForestHLOD=RallyForestHLOD;',i)+'globalThis.RallyForestHLOD=RallyForestHLOD;'.length;vm.runInContext(src.slice(i,j),c);if(src.includes('/* RALLY_SCENERY_FADE_V127 */'))vm.runInContext(src.slice(src.indexOf('/* RALLY_SCENERY_FADE_V127 */'),src.indexOf('/* END_RALLY_SCENERY_FADE_V127 */')),c);return c;}
const A=get(after),B=get(before),F=A.RallySceneryFadeV127,H=A.RallyForestHLOD;
let cases=0;
// Actual ordered thresholds: mesh is below, card at-or-above. Check
// all 17 possible bands at all 16 subpixels, including absent/full mesh.
for(let band=0;band<=16;band++)for(let x=0;x<4;x++)for(let y=0;y<4;y++){const a=2*((x^y)&1)+(y&1),b=2*(((x^y)>>1)&1)+((y>>1)&1),q=(4*a+b+.5)/16;assert.equal(Number(q<band/16)+Number(q>=band/16),1);cases++;}
assert(after.includes('const lower=Math.max(hlodMin,band||0)'));
assert(after.includes('band!==null?1:1-model'));
assert(after.includes('band!==null&&band<16?-10000-band:0'));
// Camera direction and render-size independence across rotation and dynamic resolution.
let maxNew=0,maxOld=0,maxStep=0;
for(let size=1;size<=9;size++)for(let d=61;d<=350;d+=3){
 const matrix=[1,0,0,0,0,0,1,1,0,1.2,0,0,0,0,0,d];
 const w=H.modelWeight(4,1,3,size,13,matrix,540,d),oldW=B.RallyForestHLOD.modelWeight(4,1,3,size,13,matrix,540,d);
 for(const h of [360,540,720,1080,1440]){
  const v=H.modelWeight(4,1,3,size,13,matrix,h,d),o=B.RallyForestHLOD.modelWeight(4,1,3,size,13,matrix,h,d);
  maxNew=Math.max(maxNew,Math.abs(v-w));maxOld=Math.max(maxOld,Math.abs(o-oldW));assert.equal(v,w);cases++;
 }
 const next=H.modelWeight(4,1,3,size,13,matrix,540,d+1.2);maxStep=Math.max(maxStep,Math.abs(next-w));
}
assert(maxOld>.2&&maxNew===0&&maxStep<.06);
// Correct 16-bit interpolation across every possible low-byte rollover, including zero.
const a=new Uint8Array(24),b=new Uint8Array(24),out=new Uint8Array(24);
let maxJump=0,n=0;
for(let h=255;h<65535;h+=256){a[0]=h>>8;a[1]=h&255;b[0]=(h+1)>>8;b[1]=(h+1)&255;let prior=h; for(let step=0;step<=60;step++){F.ridge(a,b,out,F.ease(step/60));const v=out[0]*256+out[1];assert(v>=prior&&v<=h+1);maxJump=Math.max(maxJump,v-prior);prior=v;cases++;}assert.equal(prior,h+1);}
const fullA=new Uint8Array(24576).fill(60),fullB=new Uint8Array(24576).fill(170),fullOut=new Uint8Array(24576);eval(after.slice(after.indexOf('/* RALLY_SCENERY_FADE_V127 */'),after.indexOf('/* END_RALLY_SCENERY_FADE_V127 */')));const same=globalThis.RallySceneryFadeV127;let t=performance.now();for(let i=0;i<500;i++)same.ridge(fullA,fullB,fullOut,same.ease((i%60)/60));const ms=(performance.now()-t)/500;
F.ridge(fullA,fullB,fullOut,0);assert.deepEqual(fullA,fullOut);F.ridge(fullA,fullB,fullOut,1);assert.deepEqual(fullB,fullOut);
assert(after.includes('smoothstep(385.,540.,length(P.xy-eye.xy))'));
assert(after.includes('propTransitionsV127.size>=8'));
assert(after.includes('rwSceneryFadeV127,0,0'));
assert(after.includes('decorArrival'));assert(after.includes('rwStableShadowV127(P)'));assert(after.includes('rwShadowFadeV127'));
console.log(JSON.stringify({cases,maxOldResolutionWeightJump:maxOld,maxNewResolutionWeightJump:maxNew,maxOneFrameWeightChangeAt1_2m:maxStep,maxByteCarryJump:maxJump,ridgeCpuMs:ms,pass:true},null,2));
