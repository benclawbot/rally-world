'use strict';
const fs=require('node:fs'),vm=require('node:vm');const s=fs.readFileSync(process.argv[2],'utf8'),i=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WorldGeography=api;}"),j=s.indexOf('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',i),c={Math};vm.createContext(c);vm.runInContext(s.slice(i,s.indexOf('});',j)+3),c);const w=c.WorldGeography.create(61),plan=JSON.parse(fs.readFileSync(process.argv[3]));
const rows=[];
for(const q of plan.connectors){
 const pts=q.points.filter((p,i)=>i%2===0||i===q.points.length-1).map(([x,z])=>[x,z,w.roadHeight(x,z),w.terrainHeight(x,z),w.rawHeight(x,z),w.lakeAt(x,z).signedDistance]);
 const a=w.nodes[q.a],b=w.nodes[q.b]||plan.splits.find(t=>t.node===q.b);
 if(!a||!b)throw Error('Missing endpoint');
 const nearEnd=[a,b].map(n=>n.links?.map(id=>w.edges[id])||[w.edges[b.edge]]);
 const mid=pts[Math.floor(pts.length/2)],biome=w.biomeAt(mid[0],mid[1]);
 const endpoints=nearEnd.map(es=>es.some(e=>e.major)),same=nearEnd[0].map(e=>e.surface).find(t=>nearEnd[1].some(e=>e.surface===t));
 const major=endpoints.every(Boolean)&&q.length>500;
 let surface=biome==='snow'?'snow':same&&(same!=='snow')?same:biome==='desert'?(major?'tarmac':'sand'):major?'tarmac':'gravel';
 const width=major?(surface==='snow'?12.4:13.2):(surface==='snow'?8.2:surface==='tarmac'?8.8:6.8);
 rows.push({...q,points:pts,aY:a.y,bY:b.y,major,surface,width,biome});
}
fs.writeFileSync(process.argv[4],JSON.stringify({...plan,connectors:rows}));console.log(JSON.stringify({connectors:rows.length,points:rows.reduce((n,q)=>n+q.points.length,0),minLake:Math.min(...rows.flatMap(q=>q.points.map(p=>p[5])))},null,2))
