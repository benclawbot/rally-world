const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const root=path.resolve(process.argv[2]||'.'),docs=JSON.parse(fs.readFileSync(path.join(root,'docs/pace-notes-v1.json'))),src=fs.readFileSync(path.join(root,'dist/rally.js'),'utf8');
const from=src.indexOf('/* RALLY_CODRIVER_V92'),to=src.indexOf('/* END_RALLY_CODRIVER_V92',from),{RallyPaceDataV92:D,RallyPaceGuideV92:G,rallyPaceSignsV112:S}=new Function(src.slice(from,to)+';return {RallyPaceDataV92,RallyPaceGuideV92,rallyPaceSignsV112}')();
const actual=Object.values(D.stages).flat(),authored=Object.values(docs.stages).flatMap(x=>x.notes);
assert.equal(actual.length,authored.length);
let turns=0,hazards=0,distances=0,compound=0;
for(let i=0;i<actual.length;i++){
 const n=actual[i],original=authored[i];assert.equal(n.text,original.text);const signs=S(n);
 const count=(signs.match(/class="pace-sign"/g)||[]).length;
 assert.equal(count,n.events.length);assert.equal((signs.match(/<svg /g)||[]).length,count);
 assert.equal((signs.match(/data-next="false"/g)||[]).length,1);
 if(count>1)compound++;
 for(const e of original.events){
  if(e.type==='turn'){turns++;assert(signs.includes('data-grade="'+(e.grade===0?'HP':e.grade)+'"'));if(e.direction==='left')assert(signs.includes('translate(50 0) scale(-1 1)'));}
  if(/caution|slippery/.test(e.text)){hazards++;assert(signs.includes('data-kind="hazard"'));}
 }
 if(/\d+ meters/.test(n.text)){assert(signs.includes('pace-distance'));distances++;}
}
const mock={hidden:true,dataset:{},setAttribute(k,v){this[k]=v;if(k==='data-note')this.dataset.note=v;}};
global.document={getElementById:()=>mock};const guide=new G({});const cue={note:actual.find(x=>x.text==='left two')};guide.caption(cue);assert(!mock.hidden);assert.equal(mock['aria-label'],'left two');assert(mock.innerHTML.includes('data-grade="2"'));let prior=mock.innerHTML;guide.caption(cue);assert.equal(mock.innerHTML,prior);guide.caption(null);assert(mock.hidden);guide.caption(cue);assert(!mock.hidden);guide.enabled=false;guide.caption(cue);assert(mock.hidden);
const base=fs.readFileSync(path.join(root,'dist/rally-9d52aaadbf569206.js'),'utf8'),d0=base.slice(base.indexOf('const RallyPaceDataV92='),base.indexOf('class RallyPaceGuideV92{'));const d1=src.slice(src.indexOf('const RallyPaceDataV92='),src.indexOf('/* Original compact route signs'));assert.equal(d0.trim(),d1.trim());
console.log({notes:actual.length,turns,hazards,distances,compound,ariaAndVisibility:'pass',cursorDataByteIdentical:true});
