// V85: validate an entire car footprint against the local collision witnesses
// and resident traffic. This runs only on map placement/tow, never per frame.
function openWorldClearV85(w,x,z,y,heading){
 const traffic=RallyWorldTraffic.active(w);if(traffic.contacts(x,z,y,7).length)return false;
 if(typeof WorldRender==='undefined')return true;
 const o=WorldRender.colliders(w,x,z,6);
 return !o.some(a=>worldNear(a,[x,z,y],heading));
}
function safeRoadPose(car){
 const c=car.c,w=c.world,here=c.pose,nearest=w.nearestRoad(here.x,here.y);
 if(!nearest?.edge)return null;
 const edges=[nearest.edge],seen=new Set([nearest.edge.id]);let probes=0;
 // Local nearest indexed projection first, then both directions and adjacent
 // graph edges. No 2.5 km cap; no global scan in the regular simulation tick.
 for(let i=0;i<edges.length&&i<32&&probes<144;i++){
  const e=edges[i],m0=i?e.length*.5:nearest.distanceAlong,dir=Math.cos(nearest.heading-here.heading)>=0?1:-1,positions=new Set;
  for(const ds of [0,9,-9,19,-19,34,-34,56,-56,90,-90,e.length*.25,-e.length*.25]){
   const m=clamp(m0+ds,0,e.length);if(positions.has(m))continue;positions.add(m);
   for(const direction of [dir,-dir]){
    const p=RallyWorldTraffic.locate(e,m,direction),x=p.x,z=p.z;if(!Number.isFinite(x)||!Number.isFinite(z)||w.junctionAt?.(x,z,2))continue;
    const s=w.sample(x,z);if(s.water||s.roadWeight<.85)continue;
    probes++;if(!openWorldClearV85(w,x,z,RallyWorld.height(c,x,z),p.heading))continue;
    return {x,z,heading:p.heading};
   }
  }
  for(const n of [e.a,e.b])for(const id of w.nodes[n].links)if(!seen.has(id)){seen.add(id);edges.push(w.edges[id]);}
 }
 return null;
}
function safeMapStart(w,spawn){
 const c={world:w,pose:{x:spawn.x,y:spawn.z,heading:spawn.heading}},valid=(p)=>openWorldClearV85(w,p.x,p.z,RallyWorld.height(c,p.x,p.z),p.heading);
 if(valid(spawn))return spawn;
 // Reposition a footprint that actually lies inside a building, rock, tree or
 // occupied lane; clicking open land must remain exact, even kilometres from roads.
 for(const r of [3.5,7,13,24,44])for(let i=0;i<12;i++){
  const a=i*Math.PI/6,x=spawn.x+r*Math.sin(a),z=spawn.z+r*Math.cos(a);if(w.lakeAt(x,z).water)continue;
  const p=w.spawn(x,z);if(valid(p))return {...p,adjustment:'nearby clear ground'};
 }
 const p=safeRoadPose({c});return p?{...w.spawn(p.x,p.z),heading:p.heading,adjustment:'clear road'}:spawn;
}
