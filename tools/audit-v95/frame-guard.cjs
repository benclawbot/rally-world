/* Exercise the exact RAF guard added after Chrome surfaced an allocation
   error between device loss and asynchronous DOM event dispatch. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const dist=path.resolve(__dirname,'../../dist'),s=fs.readFileSync(path.join(dist,'rally.js'),'utf8'),base=fs.readFileSync(path.join(dist,'rally-cd70af236c393b43.js'),'utf8');
const sha=str=>crypto.createHash('sha256').update(str).digest('hex');
const original=base.slice(base.indexOf('function Ks(r){')+'function Ks(r){'.length,base.indexOf('async function Gl()'));
const candidate=s.slice(s.indexOf('function rallyFrameV95(r){')+'function rallyFrameV95(r){'.length,s.indexOf('async function Gl()'));
assert.equal(sha(candidate),sha(original),'normal input, stepping, rendering, replay and presentation body must remain byte-identical');
let lost=false,n=0,raf=0,pad=0,nextAction=null;
const ctx={Tt:0,Et:{contextLostV95:()=>lost},rallyContextV95:{active:false,pad(){pad++}},
 requestAnimationFrame(){raf++},rallyFrameV95(){n++;nextAction?.()}};
vm.createContext(ctx);vm.runInContext(s.slice(s.indexOf('function Ks(r){'),s.indexOf('function rallyFrameV95(r){')),ctx);
ctx.Ks(11);assert.equal(n,1);lost=true;ctx.Ks(25);assert.equal(n,1);assert.equal(raf,1);assert.equal(ctx.Tt,25);assert.equal(pad,0);
ctx.rallyContextV95.active=true;ctx.Ks(50);assert.equal(n,1);assert.equal(raf,2);assert.equal(pad,1);
ctx.rallyContextV95.active=false;lost=false;nextAction=()=>{lost=true;throw Error('GPU lost mid allocation')};ctx.Ks(70);assert.equal(n,2);assert.equal(raf,3);
lost=false;nextAction=()=>{throw Error('ordinary rendering defect')};assert.throws(()=>ctx.Ks(80),/ordinary rendering defect/);assert.equal(raf,3);
console.log('PASS lost-before-DOM suppression, lost-during-paint RAF survival, modal input exclusivity and no masking of unrelated paint failures. Unchanged normal frame body SHA-256:',sha(candidate));
