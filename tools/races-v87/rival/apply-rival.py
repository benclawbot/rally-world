"""Insert the isolated runtime and adapt the resident traffic object, exactly once.
Usage: python apply-rival.py /path/to/checkout/dist/rally.js; retain source separately.
"""
import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
module=(Path(__file__).parent/'trial-rival.js').read_text()
assert 'globalThis.RallyTrialRival=(()=>{' not in s
anchor='/* OPEN_WORLD_TRAFFIC */'
assert s.count(anchor)==1
s=s.replace(anchor,module+'\n'+anchor)
# Rendering holds the same traffic instance returned at world startup. Keep
# identity and all legacy defaults. One optional event-owned list instead of
# creating/teleporting or overwriting ordinary traffic.
def once(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
once('function update(dt,player){\n   if(!(dt>0&&Number.isFinite(dt)))return;','function update(dt,player){\n   if(globalThis.RallyTrialRival?.carsFor(world))return;\n   if(!(dt>0&&Number.isFinite(dt)))return;')
once('function visible(x,z,radius=210,limit=10){return cars.filter(','function visible(x,z,radius=210,limit=10){return (globalThis.RallyTrialRival?.carsFor(world)??cars).filter(')
once('function contacts(x,z,y=0,radius=8){return cars.filter(','function contacts(x,z,y=0,radius=8){return (globalThis.RallyTrialRival?.carsFor(world)??cars).filter(')
once('spawn,add,cars:()=>cars,stats:()=>({cars:cars.length,transitions,spawns,clock})','spawn,add,releaseTrial:p=>{cars=cars.filter(c=>Math.hypot(c.x-p.x,c.z-p.z)>14);for(const [node,claim] of holds)if(!cars.some(c=>c.id===claim.id))holds.delete(node);spawnClock=0;},cars:()=>globalThis.RallyTrialRival?.carsFor(world)??cars,stats:()=>({cars:(globalThis.RallyTrialRival?.carsFor(world)??cars).length,transitions,spawns,clock})')
p.write_text(s)
