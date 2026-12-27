  function exitClearV85(c,turn,player){
   const e=turn.edge,dir=turn.dir,need=turn.span+c.length+3.2;
   for(const o of cars){if(o===c||o.impact||o.edge!==e||o.dir!==dir)continue;const along=dir>0?o.s:e.length-o.s;if(along<need+o.length*.5)return false;}
   if(player&&player.speed>1.2){
    const node=world.nodes[c.dir>0?c.edge.b:c.edge.a],dx=node.x-player.x,dz=node.z-player.z,h=player.heading||0,
     forward=dx*Math.sin(h)+dz*Math.cos(h),lateral=Math.abs(dx*Math.cos(h)-dz*Math.sin(h));
    // A moving player already entering this junction has priority. A stationary
    // player before the yield line does not tie up perpendicular approaches.
    if(forward>=-3&&forward<Math.min(28,3+player.speed*1.8)&&lateral<Math.max(5,c.edge.width*.78))return false;
   }
   // A stationary player on the exit lane counts as an occupied receiver, not
   // a blocked node for the entire map. Far-off spectators don't affect traffic.
   if(player&&Math.abs(player.speed||0)<.8){const n=world.nodes[dir>0?e.a:e.b];if(Math.hypot(n.x-player.x,n.z-player.z)<need+7){
    const end=locate(e,dir>0?need:e.length-need,dir),f=locate(e,dir>0?turn.span:e.length-turn.span,dir);
    const dx=end.x-f.x,dz=end.z-f.z,t=clamp(((player.x-f.x)*dx+(player.z-f.z)*dz)/(dx*dx+dz*dz||1),0,1);
    if(Math.hypot(player.x-f.x-dx*t,player.z-f.z-dz*t)<(c.width+(player.width||1.85))*.5+.22)return false;
   }}
   return true;
  }
  // Four separating axes for two actual oriented vehicle footprints. A cheap
  // conservative circle rejects distant cars before trig/SAT; y distinguishes
  // an independent road under a bridge. Positive return is signed penetration.
  function penV85(x,z,h,l,w,o){
   const sa=Math.sin(h),ca=Math.cos(h),sb=Math.sin(o.heading),cb=Math.cos(o.heading),dx=o.x-x,dz=o.z-z,
    cs=Math.abs(ca*cb+sa*sb),sn=Math.abs(sa*cb-ca*sb),a=l*.5,b=w*.5,A=o.length*.5,B=o.width*.5;
   return Math.min(a+A*cs+B*sn-Math.abs(dx*sa+dz*ca),b+B*cs+A*sn-Math.abs(dx*ca-dz*sa),
    A+a*cs+b*sn-Math.abs(dx*sb+dz*cb),B+b*cs+a*sn-Math.abs(dx*cb-dz*sb));
  }
  function sweepBlockedV85(c,p,h,moved){
   const dx=p.x-c.x,dz=p.z-c.z,dh=wrap(h-c.heading),samples=Math.max(1,Math.ceil(moved/.65),Math.ceil(Math.abs(dh)/.18)),rad=5.6+moved;
   for(const o of cars){if(o===c||Math.abs(o.y-p.y)>2.7)continue;const x=o.x-p.x,z=o.z-p.z;if(x*x+z*z>rad*rad)continue;
    const before=penV85(c.x,c.z,c.heading,c.length,c.width,o);
    // If impact physics put two bodies in contact, never hold a move that
    // increases separation. Do not teleport or take over the player's impulses.
    const cap=Math.max(-.055,before+.0001);
    for(let i=1;i<=samples;i++){const t=i/samples;if(penV85(c.x+dx*t,c.z+dz*t,c.heading+dh*t,c.length,c.width,o)>cap)return true;}
   }
   return false;
  }
