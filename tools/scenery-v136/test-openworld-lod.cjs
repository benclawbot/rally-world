const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),perf=require('node:perf_hooks').performance;
const s=fs.readFileSync(process.argv[2],'utf8'),c={console,Math,atob:b=>Buffer.from(b,"base64").toString("binary"),TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:960,innerHeight:540,devicePixelRatio:1,addEventListener(){}};
vm.createContext(c);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.Far=RallyFarTerrainV130;globalThis.data=RallyWorldWeather.farDataV130();})();',c);
const t=perf.now(),m=c.Far.terrain(c.data),ms=perf.now()-t,V=m.verts,NX=505;let decoded=0,norm=0,edges=0,triangles=0,orientation=0,maxErr=0,boundsErr=0;
for(let i=0;i<V.length/7;i++){const j=i*7,h=(c.data[i*3]+256*c.data[i*3+1])*.25-256;decoded=Math.max(decoded,Math.abs(h-V[j+2]));norm=Math.max(norm,Math.abs(Math.hypot(V[j+3],V[j+4],V[j+5])-1));}
const edge=(x,z,e)=>{let a=[];m.appendBlock(a,x,z,0);let q=z*NX+x,which=[[q,q+1,q+2],[q+2,q+NX+2,q+2*NX+2],[q+2*NX,q+2*NX+1,q+2*NX+2],[q,q+NX,q+2*NX]][e];return which.map(i=>a.includes(i));};
for(let z=3;z<283;z+=2)for(let x=2;x<502;x+=2){
 const a=[];m.appendBlock(a,x,z,0);triangles+=a.length/3;
 if(x<500){assert.deepEqual(edge(x,z,1),edge(x+2,z,3));edges++}if(z<281){assert.deepEqual(edge(x,z,2),edge(x,z+2,0));edges++}
 for(let j=0;j<4;j++){const b=[];m.appendBlock(b,x,z,j);assert.equal(b.length,a.length);orientation++;}
 const id=((z-3)/2)*250+(x-2)/2;if(m.coarse[id]){
  const q=z*NX+x,H=i=>V[i*7+2],a=H(q),b=H(q+2),cc=H(q+2*NX+2),d=H(q+2*NX);
  const er=Math.max(Math.abs(H(q+1)-(a+b)*.5),Math.abs(H(q+NX+2)-(b+cc)*.5),Math.abs(H(q+2*NX+1)-(cc+d)*.5),Math.abs(H(q+NX)-(d+a)*.5),Math.abs(H(q+NX+1)-(a+cc)*.5));maxErr=Math.max(maxErr,er);
 }
}
for(const t of m.tiles)for(const idx of t.idx){assert.equal(idx.length,t.n);for(const i of idx){const j=i*7,B=t.bounds;boundsErr=Math.max(boundsErr,B[0]-V[j],V[j]-B[3],B[1]-V[j+1],V[j+1]-B[4],B[2]-V[j+2],V[j+2]-B[5]);}}
const result={nodes:V.length/7,tiles:m.tiles.length,triangles,baselineTriangles:280000,coarseBlocks:m.coarseCount,sharedEdges:edges,orientationChecks:orientation,maxError:maxErr,decodedError:decoded,normalError:norm,boundsErr,offlineGeometryMs:ms};console.log(JSON.stringify(result,null,2));assert.equal(decoded,0);assert.equal(boundsErr,0);assert(maxErr<=6);assert(triangles===m.count/3);
