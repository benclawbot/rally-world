"use strict";
const fs=require('node:fs'),vm=require('node:vm');
const s=fs.readFileSync(process.argv[2],'utf8'),i=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WorldGeography=api;}"),j=s.indexOf('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',i),c={Math};if(i<0||j<0)throw Error('WorldGeography not found');vm.createContext(c);vm.runInContext(s.slice(i,s.indexOf('});',j)+3),c);const w=c.WorldGeography.create(61);
fs.writeFileSync(process.argv[3],JSON.stringify({settlements:w.settlements,lakes:w.lakes.map(l=>({name:l.name,x:l.x,z:l.z,rx:l.rx,rz:l.rz,maxDepth:l.maxDepth,boundary:l.shoreline.map(p=>[p.x,p.z])})),regions:w.regions}));
