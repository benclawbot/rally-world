"use strict";
// Derive a map-only elevation/biome atlas from the exact game world. No roads,
// settlements or heights are invented. The generated floats are intermediate.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const src=fs.readFileSync(process.argv[2],'utf8'),start=src.indexOf('(function(root,factory){const api=factory();if(typeof module===\'object\'&&module.exports)module.exports=api;else root.WorldGeography=api;}'),end=src.indexOf('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',start);
if(start<0||end<0)throw Error('Missing WorldGeography');
const context={console,Math};vm.createContext(context);vm.runInContext(src.slice(start,src.indexOf('});',end)+3),context);
const world=context.WorldGeography.create(61),w=+(process.argv[4]||1152),h=w*9/16,rows=new Float32Array(w*h*10),names=['snow','alpine','forest','meadow','desert','canyon'],bounds=world.bounds;
const far={lake:{level:0},signedDistance:9e9,water:false,shoreWidth:0,bankWidth:0};let time=Date.now(),near=0,maxBank=0;
for(const l of world.lakes)for(const p of l.shoreline)maxBank=Math.max(maxBank,p.bankWidth);
const reach=1150+maxBank+100;
for(let j=0;j<h;j++){for(let i=0;i<w;i++){
 const x=bounds.minX+(i+.5)/w*world.width,z=bounds.minZ+(j+.5)/h*world.depth;
 const close=world.lakes.some(l=>{const b=l.bounds,dx=Math.max(0,b.minX-x,x-b.maxX),dz=Math.max(0,b.minZ-z,z-b.maxZ);return dx*dx+dz*dz<reach**2});
 const water=close?world.lakeAt(x,z):far;if(close)near++;
 const height=world.rawHeight(x,z,water),mix=world.biomeMix(x,z),k=10*(j*w+i);
 rows[k]=height;rows[k+1]=water.water?1:0;rows[k+2]=water.depth||0;rows[k+3]=water.water?water.waterLevel:0;
 for(let l=0;l<6;l++)rows[k+4+l]=mix[names[l]];
 }if(j%120===0)console.error('rows',j,h,Date.now()-time);}
fs.writeFileSync(process.argv[3],Buffer.from(rows.buffer));console.error(JSON.stringify({w,h,maxBank,near,sampleCount:w*h,timeMs:Date.now()-time}));
