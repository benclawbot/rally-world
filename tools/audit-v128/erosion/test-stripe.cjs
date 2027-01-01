const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('crypto');
const src=fs.readFileSync(process.argv[2],'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
vm.createContext(c);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();globalThis.skyline=RallyWorldWeather.skyline;})();',c);
const a=new Uint8Array(1024*24),b=new Uint8Array(a.length);
for(const start of [2140,4050])for(const p of [[-337.4,2031.7],[-5481.5,-6769.2],[15999,8999],[-15999,-8999]]){
 const eye=[...p,c.W.terrainHeight(...p)+1.5];
 c.skyline(eye,a,start);b.fill(31);
 for(let i=0;i<8;i++)c.skyline(eye,b,start,i*128,(i+1)*128);
 assert.deepEqual(a,b);console.log(JSON.stringify({eye,start,sha:crypto.createHash('sha256').update(a).digest('hex')}))
}
