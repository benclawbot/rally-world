 /* V91 road network completion. Existing authored full roads remain immutable
  * for race grids, trials and replay identities. Physical road graph is the
  * actual set of original and newly surveyed connections, shared by every
  * spatial query, renderer, traffic solver and route planner. */
 const authoredEdgesV91=edges.slice();
 const topologyPlanV91=/*V91_PLAN*/null;
 if(seed===61){
  const plan=topologyPlanV91,originalCount=edges.length;
  if(nodes.length!==476||originalCount!==562||plan.v!==91)throw Error('Unrecognised V91 original geography');
  for(const [x,z,y] of plan.nodes)nodes.push({id:nodes.length,x,z,y,region:regionAt(x,z).id,links:[]});
  const byEdge=new Map();for(const [id,m,node] of plan.splits){if(!byEdge.has(id))byEdge.set(id,[]);byEdge.get(id).push({m,node});}
  // Split original centreline *only* at actual added junctions. Preserve
  // existing vertex locations, vertical datum and texture classes; the
  // authoredEdgesV91 alias preserves the exact original racing station axis.
  for(const [id,cuts] of byEdge){
   const old=authoredEdgesV91[id];cuts.sort((a,b)=>a.m-b.m);
   const bounds=[{m:0,node:old.a},...cuts,{m:old.length,node:old.b}];
   for(let i=1;i<bounds.length;i++){
    const a=bounds[i-1],b=bounds[i],na=nodes[a.node],nb=nodes[b.node];
    const p=[{x:na.x,z:na.z,y:na.y,distance:0}];
    for(const v of old.points)if(v.distance>a.m+1e-6&&v.distance<b.m-1e-6)p.push({...v,distance:v.distance-a.m});
    p.push({x:nb.x,z:nb.z,y:nb.y,distance:b.m-a.m});
    const eid=i===1?id:edges.length;
    edges[eid]={...old,id:eid,a:a.node,b:b.node,points:p,length:b.m-a.m,v91OriginalId:id,v91StationStart:a.m};
   }
  }
  // Compact base64 signed 16-bit deltas of decimetre points; no API/network
  // or floating-point dependency for offline map/geometry workers.
  const abc='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  function decode(text){
   if(typeof atob==='function'){const s=atob(text),r=new Uint8Array(s.length);for(let i=0;i<s.length;i++)r[i]=s.charCodeAt(i);return r;}
   const out=[];let bits=0,n=0;for(let i=0;i<text.length;i++){const c=abc.indexOf(text[i]);if(c<0)break;bits=(bits<<6)|c;n+=6;if(n>=8){n-=8;out.push((bits>>>n)&255);}}return Uint8Array.from(out);
  }
  for(const [a,b,major,surface,width,data] of plan.links){
   const A=nodes[a],B=nodes[b],raw=decode(data),view=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
   let X=Math.round(A.x*10),Z=Math.round(A.z*10),Y=Math.round(A.y*10);
   let ps=[{x:A.x,z:A.z,y:A.y,distance:0}],d=0;
   for(let i=0;i<raw.length;i+=6){
    X+=view.getInt16(i,true);Z+=view.getInt16(i+2,true);Y+=view.getInt16(i+4,true);
    const v=i+6===raw.length?{x:B.x,z:B.z,y:B.y}:{x:X/10,z:Z/10,y:Y/10};
    const last=ps.at(-1),d0=Math.hypot(v.x-last.x,v.z-last.z),n=Math.max(1,Math.ceil(d0/8.5));
    for(let k=1;k<=n;k++){const t=k/n,P={x:lerp(last.x,v.x,t),z:lerp(last.z,v.z,t),y:lerp(last.y,v.y,t),distance:d+d0*t};ps.push(P);}d+=d0;
   }
   const id=edges.length;edges.push({id,a,b,major,surface,width,points:ps,length:d,v91Connector:true});
  }
  // Node incidences/arms are rebuilt from actual geometry; never leave a
  // visually connected but topology-disconnected crossing.
  for(const n of nodes)n.links=[];
  arms.length=nodes.length;for(let i=0;i<nodes.length;i++)arms[i]=[];
  for(const e of edges){for(const [id,reverse] of [[e.a,false],[e.b,true]]){nodes[id].links.push(e.id);const p=reverse?e.points.slice().reverse():e.points,dir=unit(vec(p[0],p[1]));arms[id].push({edgeId:e.id,reverse,direction:dir,original:dir});}}
 }
 const v91InfluenceCells=new Set(),v91Cell=128,v91EarthReach=285;
 // Spatial admission avoids new nearest-road or blend work throughout the
 // unchanged world. Only cells intersecting a new local earthwork corridor
 // ever evaluate the connector-specific compositing.
 if(seed===61)for(const e of edges)if(e.v91Connector)for(let k=1;k<e.points.length;k++){
  const a=e.points[k-1],b=e.points[k];
  for(let z=Math.floor((Math.min(a.z,b.z)-v91EarthReach)/v91Cell);z<=Math.floor((Math.max(a.z,b.z)+v91EarthReach)/v91Cell);z++)
   for(let x=Math.floor((Math.min(a.x,b.x)-v91EarthReach)/v91Cell);x<=Math.floor((Math.max(a.x,b.x)+v91EarthReach)/v91Cell);x++)v91InfluenceCells.add(x+','+z);
 }
 function authoredEdgeV91(id){return authoredEdgesV91[id]??edges[id];}
