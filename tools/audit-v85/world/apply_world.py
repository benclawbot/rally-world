#!/usr/bin/env python3
"""Rally World V85: guarded Open World source transforms. Never edits input in place.
Usage: python3 apply_world.py {runtime,worker} INPUT OUTPUT
For immutable workers, name output by its SHA256 and update the bundle manifest/URL.
"""
from pathlib import Path
import argparse, json, hashlib
P=Path(__file__).resolve().parent
a=argparse.ArgumentParser()
a.add_argument('mode',choices=['runtime','worker'])
a.add_argument('source',type=Path);a.add_argument('destination',type=Path)
a=a.parse_args()
assert a.source.resolve()!=a.destination.resolve()
s=a.source.read_text(); log=[]
def rep(old,new,label,n=1):
 global s
 if s.count(old)!=n: raise RuntimeError(f'{label}: expected {n} anchors, got {s.count(old)}')
 s=s.replace(old,new);log.append(label)
def swap_block(start,stop,new,label):
 if s.count(start)!=1 or s.count(stop)!=1:raise RuntimeError(f'{label}: ambiguous function anchors')
 i=s.index(start);j=s.index(stop,i);rep(s[i:j],new,label)
def load(name):return (P/name).read_text().rstrip()+'\n'

rep('if(l.water)return y-.28*step(0,2.5,-d);','if(l.water)return y-l.depth;','use measured shore bathymetry instead of flat 28cm bed')
rep('  mixInto(weights,{[off]:1},1-total);let primary=', '''  // V85: one normalized climate field drives terrain art and tyre response.
  // Avoid hard gravel-to-sand grip or texture changes at the dominant-label bisector.
  if(total<1){if(lake.water)weights.water=(weights.water||0)+1-total;
   else {const q=biomeMix(x,z),f=1-total;
    weights.snow=(weights.snow||0)+q.snow*f;weights.grass=(weights.grass||0)+(q.alpine+q.meadow)*f;
    weights.dirt=(weights.dirt||0)+q.forest*f;weights.sand=(weights.sand||0)+q.desert*f;weights.gravel=(weights.gravel||0)+q.canyon*f;}}
  let primary=''','continuous off-road surface mixture')
rep(' function spawnFromMap(u,v)',load('dry_spawn.js')+' function spawnFromMap(u,v)','map-safe water placement')
rep('querySegments,queryRoads:(a,b,c,d)', 'querySegments,drySpawn,queryRoads:(a,b,c,d)','expose verified dry placement')
rep('''  const p=grid[j*N+i],l=grid[j*N+Math.max(0,i-1)],r=grid[j*N+Math.min(N-1,i+1)],d=grid[Math.max(0,j-1)*N+i],u=grid[Math.min(N-1,j+1)*N+i],
   nx=(l.y-r.y)/Math.max(step,r.x-l.x),ny=(d.y-u.y)/Math.max(step,u.z-d.z),n=Math.hypot(nx,ny,1);p.normal=[nx/n,ny/n,1/n];''','''  // V85: derivatives agree at identical coordinates, including fine/coarse
  // neighbors. Interiors reuse existing grid heights; only tile rims need halo samples.
  const p=grid[j*N+i],rim=i===0||j===0||i===N-1||j===N-1,delta=rim?STEP:step;
  const lh=rim?landHeight(world,p.x-delta,p.z):grid[j*N+i-1].y,rh=rim?landHeight(world,p.x+delta,p.z):grid[j*N+i+1].y,
   dh=rim?landHeight(world,p.x,p.z-delta):grid[(j-1)*N+i].y,uh=rim?landHeight(world,p.x,p.z+delta):grid[(j+1)*N+i].y;
  const nx=(lh-rh)/(2*delta),ny=(dh-uh)/(2*delta),n=Math.hypot(nx,ny,1);p.normal=[nx/n,ny/n,1/n];''','global lattice shading normals')
if a.mode=='runtime':
 swap_block('function safeRoadPose(car){','function repairWorld(car){',load('safe_road.js'),'shared collision-safe road/blocked map placement')
 rep('applyWreck,repairWorld,snapshot','applyWreck,repairWorld,safeRoadPose,safeMapStart,snapshot','export single recovery policy')
 rep('const spawn=w.spawn(Number.isFinite(x)?x:0,Number.isFinite(z)?z:0);','const picked=w.drySpawn(Number.isFinite(x)?x:0,Number.isFinite(z)?z:0),spawn=RallyDamagePrototype.safeMapStart(w,picked);','apply dry/obstruction checks to direct coordinates')
 rep(" const snap=p=>{const r=world.nearestRoad(p.x,p.z);return {x:r.x,z:r.z}};", """ const snap=p=>{const r=world.nearestRoad(p.x,p.z);return {x:r.x,z:r.z}};
 const free=p=>{if(el('nav-snap')?.checked)return snap(p);const g=world.drySpawn(p.x,p.z),q=typeof RallyDamagePrototype==='undefined'?g:RallyDamagePrototype.safeMapStart(world,g);return {x:q.x,z:q.z,adjustment:q.adjustment||null};};""",'separate route graph snap from actual playable spawn')
 rep('active?pos():snap(center)','active?pos():free(center)','initial/reset map marker',2)
 rep("start=snap(p);moveStart", "start=free(p);moveStart",'selected starting position')
 rep(":'Select a starting road'",":'Select a starting point'",'pick prompt') if ":'Select a starting road'" in s else rep("?'Select a starting road':'Pick a destination or drive freely'","?'Choose a starting point anywhere':start?.adjustment?'Safe start: '+start.adjustment+' · Pick a destination or drive freely':'Pick a destination or drive freely'",'dry/fallback messaging')
 rep('road=verifiedPose||c.world.nearestRoad(p.x,p.y,2500);if(road)c.pose=', 'road=verifiedPose||RallyDamagePrototype.safeRoadPose(car);if(!road)return false;c.pose=','worldwide verified manual recovery, no false success')
 rep('const p=safeRoadPose(car);if(!p)return false;', 'const p=safeRoadPose(car);if(!p){run.nextRepair=car.t+1.8;return false;}','throttle failed blocked recovery probes')
 rep(' function tick(car,dt,input){if(dt>1/120',load('water_policy.js')+' function tick(car,dt,input){if(dt>1/120','ford/weather-independent deep water policy')
 rep('car.d=car.lat=car.yaw=0;updateMaterial(car);RallyWorldTraffic.active(c.world).update(dt,','car.d=car.lat=car.yaw=0;updateMaterial(car);if(waterContactV85(car,dt))return;RallyWorldTraffic.active(c.world).update(dt,','dispatch shallow/deep water after actual pose update')
 rep('RallyWorldTraffic.active(c.world).update(dt,{x:nx,z:ny,heading,speed:','RallyWorldTraffic.active(c.world).update(dt,{x:nx,z:ny,heading,weather:c.weather,speed:','cheap local weather feed for NPCs')
 exec(load('traffic_changes.py'))
a.destination.parent.mkdir(parents=True,exist_ok=True)
a.destination.write_text(s)
print(json.dumps(dict(source=a.source.name,output=a.destination.name,sha256=hashlib.sha256(s.encode()).hexdigest(),changes=log)))

