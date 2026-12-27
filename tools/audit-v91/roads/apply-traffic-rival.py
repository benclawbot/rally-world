#!/usr/bin/env python3
"""Scoped V91 traffic junction clearance and NPC cornering reserve; no geometry edits."""
from pathlib import Path
import hashlib,sys
p,q=map(Path,sys.argv[1:]);s=p.read_text();expect='5d1b37bb606d8e558a464be44f6b44b75c50712cfbe3fffce7c65df110acb08b'
assert hashlib.sha256(s.encode()).hexdigest()==expect,'unexpected base'
def replace(a,b):
 global s
 assert s.count(a)==1, a[:80]
 s=s.replace(a,b)
replace('  const conflictRadius=(node,e)=>Math.min(e.length*.40,junctionRadius.get(node)??Math.max(6,e.width*.72));', '''  const conflictRadius=(node,e)=>Math.min(e.length*.40,junctionRadius.get(node)??Math.max(6,e.width*.72));
  // V91: leave a full opposing-car swept-turn receiver at a junction, not
  // just the center-line spline span. The yield position is independent of
  // arrival order, so an opposite-lane queue cannot strand the reservation.
  const yieldDistanceV91=(c,node)=>Math.min(c.edge.length*.45,Math.max(conflictRadius(node,c.edge),c.plan?.span??0)+c.length*.5+.5+Math.min(5.5,c.edge.width*.78));''')
replace('    if(end<Math.max(radius+7,18)){','    if(end<Math.max(yieldDistanceV91(c,node)+7,radius+7,18)){')
replace('if((!holds.has(node)||holds.get(node).id!==c.id)&&end<30)desired=Math.min(desired,Math.sqrt(Math.max(0,end-conflictRadius(node,c.edge)-c.length*.5-1.0)*4.2));','if((!holds.has(node)||holds.get(node).id!==c.id)&&end<Math.max(30,yieldDistanceV91(c,node)+10))desired=Math.min(desired,Math.sqrt(Math.max(0,end-yieldDistanceV91(c,node))*4.2));')
replace('const safe=Math.max(0,end-c.plan.span-c.length*.5-.5);','const safe=Math.max(0,end-yieldDistanceV91(c,node));')
replace('  q.plan[i]=Math.min(q.spec.max, Math.sqrt(9.81*g*q.level.turn/Math.max(.00002,k)));','''  // Reserve lateral force through tighter bends: pure-pursuit line correction
  // plus finite steering/longitudinal braking consumes the same grip circle.
  // All difficulty tiers retain strictly ordered grip utilization.
  const bendReserve=1-.12*clamp((k-.009)/.038,0,1);
  q.plan[i]=Math.min(q.spec.max, Math.sqrt(9.81*g*q.level.turn*bendReserve/Math.max(.00002,k)));''')
q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s);print(hashlib.sha256(s.encode()).hexdigest())
