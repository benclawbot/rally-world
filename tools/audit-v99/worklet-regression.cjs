// No browser dependency: exercise the real registered processor at exact simulation quanta.
// The companion seek-gear.cjs repeats the boundary in native Chromium/Web Audio.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const root=path.resolve(process.argv[2]||'dist'),sha=s=>createHash('sha256').update(s).digest('hex');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8'),entry=html.match(/src="(rally-([a-f0-9]{16})\.js)"/),app=fs.readFileSync(path.join(root,entry[1]),'utf8'),asset=app.match(/assets\/rally-audio-([a-f0-9]{16})\.js/),src=fs.readFileSync(path.join(root,asset[0]),'utf8');
assert.equal(sha(app).slice(0,16),entry[2]);assert.equal(sha(src).slice(0,16),asset[1]);assert.equal(fs.readFileSync(path.join(root,'rally.js'),'utf8'),app);assert.equal(fs.readFileSync(path.join(root,'../tools/audio_worklet_source.js'),'utf8'),src);
const old=fs.readFileSync(path.join(root,'assets/rally-audio-4ff254a4801ba00c.js'),'utf8');assert.equal(sha(old),'4ff254a4801ba00cc4839de9816805090fe3d03957f5c64e47f1e011c8336688');
for(const sampleRate of [44100,48000]){
 function instantiate(code){let Processor;const context={sampleRate,AudioWorkletProcessor:class{constructor(){this.port={}}},registerProcessor:(name,c)=>{assert.equal(name,'fir-pass-drive');Processor=c;}};vm.runInNewContext(code,context);return new Processor();}
 const base=instantiate(old),next=instantiate(src);
 let compared=0,peak=0;
 // A full load/lift, gear change, jump and impact on an uninterrupted timeline.
 // Both production kernels use deterministic seeds: compare actual stereo PCM, not tolerances.
 for(const [gear,gas,hit,land,airborne] of [[1,0,0,0,false],[3,.8,0,0,false],[6,1,0,0,false],[7,1,0,0,false],[6,.1,0,0,true],[5,.7,1,1,false],[1,0,1,1,false]]){
  const message={data:{active:true,gear,gas,vel:gear*9,rpm:1300+gear*900,hitSerial:hit,landingSerial:land,landingImpact:7,airborne,tyres:{rough:.6,wet:.2,soft:.1}}};base.port.onmessage(message);next.port.onmessage(message);
  const a=[new Float32Array(128),new Float32Array(128)],b=[new Float32Array(128),new Float32Array(128)];
  for(let k=0;k<74;k++){base.process([],[a]);next.process([],[b]);for(let ch=0;ch<2;ch++){assert.deepEqual(a[ch],b[ch]);for(const val of a[ch])peak=Math.max(peak,Math.abs(val));}compared+=128;}
 }
 assert(peak>.01&&peak<1);
 const p=instantiate(src),s=p.synth,frames=[new Float32Array(128),new Float32Array(128)];
 const msg=(active,gear,gas,hit=0,land=0)=>p.port.onmessage({data:{active,gear,gas,rpm:gear===7?6000:7300,vel:57,hitSerial:hit,landingSerial:land,landingImpact:6}});
 const render=n=>{for(let i=0;i<n;i++){assert(p.process([],[frames]));for(const a of frames)assert(a.every(x=>Number.isFinite(x)&&Math.abs(x)<=1))}};
 const counts=()=>JSON.stringify(s.eventCounts);msg(true,6,1);render(95);msg(true,7,1);render(12);msg(true,6,1);render(30);const before=counts(),blips=s.blipCount;assert.equal(s.eventCounts.shift,2);assert.equal(blips,1);
 // Discontinuous scrub; then hidden/muted ticks and resume. No progress through those
 // states must be mistaken for audible gear changes, impacts, throttle lifts or landings.
 msg(false,2,0);msg(true,2,0);render(6);assert.equal(counts(),before);assert.equal(s.blipCount,blips);
 msg(false,2,0);msg(false,7,0,9,3);render(110);msg(true,7,0,9,3);assert.equal(counts(),before);
 msg(true,6,0,10,4);render(26);assert.equal(s.eventCounts.shift,3);assert.equal(s.eventCounts.impact,1);assert.equal(s.eventCounts.landing,1);
 // Real high-load lift continues to fire once outside a discontinuity.
 msg(true,6,1,10,4);render(120);msg(true,6,1,10,4);render(2);msg(true,6,0,10,4);assert.equal(s.eventCounts.lift,1);render(28);
 console.log(sampleRate+' Hz: '+compared+' stereo frames bit-identical while continuously active; exact runtime/worklet identity and 6↔7, seeks, mute, resume, real impact/landing/lift PASS.');
}
