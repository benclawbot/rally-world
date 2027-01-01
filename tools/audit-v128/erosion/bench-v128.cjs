const fs=require('fs'),vm=require('vm'),performance=require('perf_hooks').performance;
for(const f of process.argv.slice(2)){
 const src=fs.readFileSync(f,'utf8'),c={console,Math,performance,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
 vm.createContext(c);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();globalThis.skyline=RallyWorldWeather.skyline;})();',c);
 console.log(JSON.stringify({file:f,...vm.runInContext(`(()=>{const eye=[-3823,532,W.terrainHeight(-3823,532)+1.5],row=new Uint8Array(1024*24);skyline(eye,row,4050);const stripe=${src.includes('skylinePackedV128')?128:256};const times=[];for(let j=0;j<84;j++){let i=j%(1024/stripe),at=performance.now();skyline([eye[0]+j*3,eye[1],eye[2]],row,4050,i*stripe,(i+1)*stripe);if(j>12)times.push(performance.now()-at)}times.sort((a,b)=>a-b);return {stripe,median:times[times.length>>1],p95:times[Math.ceil(times.length*.95)-1],max:times.at(-1)};})()`,c)}));
}
