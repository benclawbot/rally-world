const fs=require('fs'),vm=require('vm'),perf=require('perf_hooks').performance;
for(const file of process.argv.slice(2)){
 const src=fs.readFileSync(file,'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
 vm.createContext(c);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();globalThis.skyline=RallyWorldWeather.skyline;})();',c);
 const sizes=src.includes('RW_SKY_RELIEF_V121')?24:4,row=new Uint8Array(1024*sizes),eye=[-3823,532,c.W.terrainHeight(-3823,532)+1.5],times=[];
 for(let i=0;i<38;i++){const t=perf.now();c.skyline([eye[0]+i*36,eye[1],eye[2]],row,4050,(i%4)*256,(i%4+1)*256);if(i>2)times.push(perf.now()-t);}
 times.sort((a,b)=>a-b);console.log(JSON.stringify({file,bytes:row.length,medianMs:times[times.length>>1],p95Ms:times[Math.ceil(times.length*.95)-1],minMs:times[0],maxMs:times.at(-1)}))
}
