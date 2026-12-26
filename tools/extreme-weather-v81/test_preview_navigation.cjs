// Execute exact production navigation functions against captured outgoing URLs.
const fs=require('fs'),vm=require('vm'),A=require('assert').strict;
const src=fs.readFileSync(process.argv[2]||'rally.js','utf8');
const take=(a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);A(i>=0&&j>i);return src.slice(i,j)};
const code=take(' function home(){',' function viewport(){')+'\n'+take(' const urlFor=it=>',' const esc=')+'\nglobalThis.go={home,spawn,urlFor};';
let next=null;
const ctx=vm.createContext({URL,location:{href:'',assign(url){next=url}},RallyNav:{save(u,d){if(d){u.searchParams.set('tx',d.x);u.searchParams.set('tz',d.z)}else{u.searchParams.delete('tx');u.searchParams.delete('tz')}}},getWorldCar:()=>'works',localStorage:{setItem(){}},rallyFullscreen(){}});
vm.runInContext(code,ctx);
const base='https://example.invalid/',parse=u=>Object.fromEntries(new URL(u).searchParams);
const set=q=>{ctx.location.href=base+q;next=null;},map=()=>{ctx.go.spawn({x:123,z:456},false,{x:500,z:600});return parse(next)};
const checkMap=r=>{A.equal(r.mode,'world');A.equal(r.x,'123.000');A.equal(r.z,'456.000');A.equal(r.tx,'500');A.equal(r.tz,'600');A.equal(r.car,'works');A(!r.stage);A(!r.storm);};
const results={};
for(const name of ['tornado','haboob']){
 set('?mode=world&extremeV81=1&storm='+name+'&view=roof&car=works');
 let r=map();checkMap(r);A(!r.extremeV81);results[name+'-map']=r;
 set('?mode=world&extremeV81=1&storm='+name+'&view=roof');
 let url=ctx.go.urlFor({id:'panzerplatte'});r=parse(url);A.equal(r.stage,'panzerplatte');A(!r.mode&&!r.storm&&!r.extremeV81);results[name+'-wrc']=r;
 ctx.location.href=url;r=map();checkMap(r);A(!r.extremeV81);results[name+'-wrc-map']=r;
 set('?mode=world&extremeV81=1&storm='+name+'&view=roof');ctx.go.home();r=parse(next);A(!r.mode&&!r.extremeV81&&!r.storm);results[name+'-home']=r;
 set('?stage=panzerplatte&extremeV81=1&storm='+name);r=map();checkMap(r);A(!r.extremeV81);results[name+'-legacy-stale-map']=r;
}
set('?mode=world&extremeV81=1');let r=map();checkMap(r);A.equal(r.extremeV81,'1');results['general-opt-in-map']=r;
set('?mode=world&extremeV81=1');r=parse(ctx.go.urlFor({id:'fir-pass'}));A(!r.mode&&!r.stage&&!r.extremeV81&&!r.storm);results['general-opt-in-WRC']=r;
set('?mode=world&extremeV81=1&storm=invalid');r=map();checkMap(r);A(!r.extremeV81);results['invalid-scenario-map']=r;
set('?mode=world&view=chase');r=map();checkMap(r);A(!r.extremeV81);A.equal(r.view,'chase');results['normal-map']=r;
console.log(JSON.stringify({result:'PASS',checked:Object.keys(results).length,results},null,2));
