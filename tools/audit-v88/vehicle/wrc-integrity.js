/* RALLY_WRC_RECORDS_V88 */
const RallyWRCRecordsV88=(()=>{
 // Game classes, not claims of historic FIA homologation. Each car also has
 // its own record. Normal driving aids (Auto, brake assist) remain allowed.
 const cars=Object.freeze({
  works:{label:"Impreza 22B",group:"classic",groupLabel:"Classic rally"},
  a3:{label:"Audi A3",group:"concept",groupLabel:"Concept rally"},
  i20:{label:"Hyundai i20",group:"modern",groupLabel:"Modern rally"},
  gr:{label:"GR Yaris",group:"modern",groupLabel:"Modern rally"}
 });
 function prefix(course,mode){return rallyDamageRecordKey(course,mode==="full"?"full":"surface")+".v88"}
 function ids(course,mode,id,recovered=false){
  if(course.world||!Object.hasOwn(cars,id))return null;
  const p=prefix(course,mode),kind=recovered?"recovery":"clean";
  return {car:p+".car."+id+"."+kind,group:p+".class."+cars[id].group+"."+kind,overall:p+".overall."+kind};
 }
 function read(key){try{const n=Number(localStorage.getItem(key));return Number.isFinite(n)&&n>0?n:0}catch{return 0}}
 function save(keys,time){
  if(!keys||!Number.isFinite(time)||time<=0)return null;
  const before=read(keys.car);let persisted=false;
  try {for(const key of Object.values(keys)){const last=read(key);if(!last||time<last)localStorage.setItem(key,String(time))}
   persisted=read(keys.car)>0;
  }catch{}
  return {before,persisted};
 }
 function describe(course,mode,id){
  const clean=ids(course,mode,id),assisted=ids(course,mode,id,true),car=cars[id],legacy=read(rallyDamageRecordKey(course,mode==="full"?"full":"surface")),old=read(rallyDamageRecordKey(course,mode==="full"?"full":"surface",true));
  const fmt=(n)=>n>0?Di(n):"Not set";
  if(!car)return "Choose a rally car"+(legacy?" · previous overall "+fmt(legacy):"");
  return car.label+" · clean "+fmt(read(clean.car))+" · recovered "+fmt(read(assisted.car))+" | "+car.groupLabel+" clean "+fmt(read(clean.group))+" · overall clean "+fmt(read(clean.overall))+(legacy?" · previous overall (unqualified) "+fmt(legacy):"")+(old?" · legacy clock "+fmt(old):"");
 }
 return {cars,ids,save,read,describe};
})();
function vlWrcResultV88(){
 const full=RallyDamagePrototype.activeMode(T)==="full",mode=full?"full":"surface",car=RallyStage.sedan.id,start=rallyTape?.carId??car;
 const recoveries=Math.max(0,T.recoveries||0),assisted=recoveries>0,keys=RallyWRCRecordsV88.ids(T.c,mode,car,assisted);
 const valid=T.done&&T.running&&start===car&&keys&&Number.isFinite(T.clock)&&T.clock>0;
 const record=valid?RallyWRCRecordsV88.save(keys,T.clock):null;
 const info=RallyWRCRecordsV88.cars[car],result=record?.persisted?(!record.before||T.clock<record.before?"Personal best":"Best "+Di(record.before)):"Time recorded for this run only";
 const category=assisted?"recovered · "+recoveries+(recoveries===1?" recovery":" recoveries"):"clean (no recovery)";
 // Earlier fixed-clock overall remains unqualified and untouched. It cannot
 // seed a clean record without provenance, nor penalize a casual recovery.
 V("result").textContent=Di(T.clock);
 V("best").textContent=result+" · "+(info?.label||"Unclassified car")+" / "+category+(full?" / Full damage":"")+"   /   "+T.hits+" barrier contacts   /   Flying finish "+Math.round(Math.hypot(T.vel,T.side)*3.6)+" km/h   /   Press Enter or A to drive again";
 Ce();ee.update(T,true);
}
function rallyCrestAdviceV88(car,paused=false,replaying=false){
 // Editorial note only; does not change tyre force, geometry, timing or input.
 if(!car||car.demo||car.done||car.c.world||paused||replaying||car.c.stage?.id!=="ouninpohja"||car.d<420||car.d>565)return null;
 const speed=Math.hypot(car.vel,car.side)*3.6;
 const distance=Math.max(0,Math.round((565-car.d)/5)*5);
 return {text:distance===0?"YELLOW HOUSE CREST":"YELLOW HOUSE CREST · "+distance+" m",tip:car.d<547?(speed>78?"Brake before brow · 75 km/h suggested · keep centre":"75 km/h suggested · keep centre"):"Keep centre · no hard braking over crest",caution:speed>78&&car.d<547};
}
function syncRallyCrestAdviceV88(car,paused,replaying){
 const panel=V("rally-crest-advice-v88");if(!panel)return;
 const note=rallyCrestAdviceV88(car,paused,replaying);panel.hidden=!note;
 if(!note)return;
 if(panel.dataset.caution!==String(note.caution))panel.dataset.caution=String(note.caution);
 const line=panel.children[0],tip=panel.children[1];
 if(line.textContent!==note.text)line.textContent=note.text;if(tip.textContent!==note.tip)tip.textContent=note.tip;
}

