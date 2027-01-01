/* V118: match the exact late-braking controls on packed, nonflattened routes with actual collision geometry. */
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),{course,car,runHairpin}=require('../test_handbrake_rotation.cjs');
const base=fs.readFileSync('dist/rally-5df07c16e8b69a63.js','utf8'),file=process.env.RALLY_TEST_SOURCE||'dist/rally.js',files=[[file,fs.readFileSync(file,'utf8')]];
const marks={'monte-lerno':1508,'turini-entrevaux':284,'panzerplatte':360,'ouninpohja':1207};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function boot(s,id){const c={TextDecoder,URLSearchParams,location:{search:'?car='+id},console};vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.qa={Sn,ie,RallyStage};})();',c);c.qa.cache=new Map;return c.qa;}
const q=boot(base,'works'),courses={};for(const id of Object.keys(marks)){const st=q.RallyStage.find(id),z=zlib.gunzipSync(fs.readFileSync('dist/assets/stage-tour/'+st.pack)),a=q.RallyStage.parse(z.buffer.slice(z.byteOffset,z.byteOffset+z.byteLength),st);q.RallyStage.prepareBackdrop(a);courses[id]=a['course.json'];assert(courses[id].roadside.shapes.length>100);}
function pilot(q,t){
 const here=q.ie(t.c,t.d),ahead=q.ie(t.c,t.d+Math.max(3.5,2.5+t.vel*.3)),hd=here[3]+t.yaw,dx=ahead[0]-here[0]-Math.cos(here[3])*t.lat,dy=ahead[1]-here[1]+Math.sin(here[3])*t.lat;
 const demand=2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(25,dx*dx+dy*dy),limit=.465/(1+Math.abs(t.vel)**2*.0047);
 return clamp(Math.atan(demand*2.45)/limit,-1,1);
}
function bend(q,id,lead,speed){
 const c=courses[id],m=marks[id],g=car(q,c,m-lead,speed);g.gear=4;let maxLat=0,exit=false,energy=0;
 for(let t=0;t<600;t++){
  const aim=40/3.6,brake=clamp((g.vel-aim)*.9,0,1),gas=clamp((aim-g.vel)*.5,0,.4);
  g.tick(1/120,{turn:pilot(q,g),brake,gas,auto:true,brakeAssist:true});
  maxLat=Math.max(maxLat,Math.abs(g.lat));if(g.d>m+15){exit=true;break;}
 }
 return{hits:g.hits,maxLat,exit,speed:g.vel*3.6};
}
let all=Object.fromEntries(files.map(([n])=>[n,[]])),hairpins=[];
for(const id of ['works','i20','gr','a3']){
 const a=boot(base,id),b=files.map(([name,src])=>[name,boot(src,id)]);
 for(const stage of Object.keys(marks)){
  const old=runHairpin(a,stage);for(const [name,x] of b)hairpins.push({name,id,stage,old,r:runHairpin(x,stage)});
  for(const speed of [75,85,95])for(const lead of [18,24,30,36]){
   const old=bend(a,stage,lead,speed);for(const [name,x] of b)all[name].push({id,stage,speed,lead,old,r:bend(x,stage,lead,speed)});
  }
 }
 console.error(id,'done');
}
for(const [n,rows] of Object.entries(all)){
 const sum=k=>({hits:rows.reduce((a,x)=>a+x[k].hits,0),clean:rows.filter(x=>x[k].hits===0&&x[k].exit).length,lat:rows.reduce((a,x)=>a+x[k].maxLat,0)/rows.length});
 const levers=hairpins.filter(x=>x.name===n).map(x=>({id:x.id,stage:x.stage,hits:[x.old.hits,x.r.hits],side:[x.old.peakBeta,x.r.peakBeta],exit:[x.old.exit.beta,x.r.exit.beta],locked:[x.old.rollingLockedFrames,x.r.rollingLockedFrames]}));
 const before=sum('old'),after=sum('r');assert(after.hits<=before.hits&&after.clean>=before.clean&&after.lat<=before.lat,'real route guidance regressed');
 for(const x of levers){assert(x.hits[1]<=x.hits[0]&&Math.abs(x.exit[1])<5&&Math.abs(x.side[1])>15&&x.locked[1]>8,'real lever recovery '+JSON.stringify(x));}
 console.log(JSON.stringify({baseline:before,candidate:after,regressedContactsByCase:rows.filter(x=>x.r.hits>x.old.hits).length,trialCount:rows.length,leverCount:levers.length,levers,rows},null,2));
}
