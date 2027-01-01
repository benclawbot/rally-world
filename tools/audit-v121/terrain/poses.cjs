const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(process.argv[2],'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
vm.createContext(c);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();})();',c);
let w=c.W;
for(const id of ['greenvale','highland','pinehaven']){
 let r=w.regions.find(v=>v.id===id),p=w.nearestRoad(r.x+300,r.z+300);
 console.log(id,JSON.stringify({x:p.x,z:p.z,heading:p.heading}),r);
}
