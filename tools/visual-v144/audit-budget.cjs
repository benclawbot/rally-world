'use strict';
const fs=require('fs'),vm=require('vm'),path=require('path'),{imageSize}=require('image-size');
const base=path.resolve('../rally-v136-cloud/dist'),s=fs.readFileSync(path.join(base,'rally.js'),'utf8');
const c={console,TextDecoder,URLSearchParams,URL,location:{href:'http://localhost/?mode=world&graphics=high',search:'?mode=world&graphics=high'},document:{createElement:()=>({getContext:()=>({})})},matchMedia:()=>({matches:false}),navigator:{hardwareConcurrency:8,deviceMemory:8},innerWidth:1600,innerHeight:900,devicePixelRatio:1,addEventListener(){},setTimeout,clearTimeout};vm.createContext(c);
vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.audit={maps:RallyStage.maps,An,sedan:RallyStage.sedan,full:fullTextureManifestV119};})();',c);
const maps={...c.audit.An,...c.audit.maps({typ:'fir',world:true})};if(c.audit.sedan?.paint)maps.livery=c.audit.sedan.paint;
const alias={'boughs.webp':'boughs-b541578563e352e7.webp','forest.webp':'forest-d76636a6ebdb21ad.webp','bark.jpg':'bark-c8bed663ed7c398c.webp'};
const mipBytes=(w,h)=>{let b=0;for(;;){b+=w*h*4;if(w===1&&h===1)return b;w=Math.max(1,w>>1);h=Math.max(1,h>>1)}};
const list=[];
for(const [role,name] of Object.entries(maps)){
 const file=alias[name]||name,p=path.join(base,'assets',file),im=fs.existsSync(p)?imageSize(fs.readFileSync(p)):null,full=c.audit.full[name];
 if(!im&&!full)throw Error('missing '+file);
 const row={role,file,baseline:im?[im.width,im.height]:null,enhanced:full?.size||null,baseBytes:im?mipBytes(im.width,im.height):null,hqBytes:full?mipBytes(...full.size):mipBytes(im.width,im.height)};list.push(row);
}
const sum=(k)=>list.reduce((n,r)=>n+(r[k]||0),0);
console.log(JSON.stringify({textureRoles:list.length,assetMipRGBABytesBaseline:sum('baseBytes'),assetMipRGBABytesIfAllHQ:sum('hqBytes'),excludes:['render targets, depth/MSAA, dynamic sky/probes, NPC atlas, GPU driver alignment, vertex/index buffers, vehicle geometry'],details:list},null,2));
