# apply_world.py imports this file with rep() and load() in scope.
rep('  function update(dt,player){\n   if(!(dt>0',load('traffic_helpers.js')+'  function update(dt,player){\n   if(!(dt>0','traffic spatial safeguards')
rep('''   const candidates=new Map();
   for(const c of cars){if(c.impact)continue;const end=c.dir>0?c.edge.length-c.s:c.s,node=c.dir>0?c.edge.b:c.edge.a,radius=conflictRadius(node,c.edge);
    if(end<radius+c.length*.5+2&&(!candidates.has(node)||end<candidates.get(node).end))candidates.set(node,{id:c.id,end,radius});
   }''','''   const candidates=new Map();
   for(const c of cars){if(c.impact)continue;
    const end=c.dir>0?c.edge.length-c.s:c.s,node=c.dir>0?c.edge.b:c.edge.a,radius=conflictRadius(node,c.edge);
    if(end<Math.max(radius+7,18)){
     c.plan??=planTurn(c,route(c));
     if(c.waitNodeV85!==node){c.waitNodeV85=node;c.waitSinceV85=clock;}
     // Never reserve an exit lane already occupied by a queue. No starvation
     // from geometric tie-breaking: first eligible arrival wins, then stable ID.
     if(holds.has(node)||!exitClearV85(c,c.plan,player))continue;
     const old=candidates.get(node),since=c.waitSinceV85;
     if(!old||since<old.since||since===old.since&&(end<old.end||end===old.end&&c.id<old.id))
       candidates.set(node,{id:c.id,end,radius:Math.max(radius,c.plan.span),since});
    }else c.waitNodeV85=null;
   }''','admit only on clear exit; fair arrival ordering')
rep('''if(!c||c.impact||Math.hypot(c.x-p.x,c.z-p.z)>claim.radius+c.length*.5+2)holds.delete(node);''','''if(!c||c.impact||((c.dir>0?c.edge.b:c.edge.a)!==node||!c.plan)&&Math.hypot(c.x-p.x,c.z-p.z)>claim.radius+c.length*.5+2)holds.delete(node);''','persist reservation on approach until rear clears')
rep('''    let desired=c.target;const end=''', '''    if(clock>=(c.nextPolicyV85??0)){
     c.nextPolicyV85=clock+.40+(c.id%7)*.017;
     const q=player?.weather,sat=n=>clamp(Number(n)||0,0,1);let weather=1;
     if(q){const t=q.extreme?.tornado,b=q.extreme?.sandstorm,local=Math.max(sat(t?.local),sat(b?.local));
      weather=clamp(1-.17*sat(q.wetness)-.17*sat(q.snowCover)-.13*sat(q.fog)-.23*local,.48,1);}
     const look=Math.max(6,c.speed*.7),p0=rawLane(c.edge,c.s,c.dir),p1=rawLane(c.edge,c.s+look*c.dir,c.dir);
     const curvature=Math.abs(wrap(p1.heading-p0.heading))/Math.max(4,look);
     c.policySpeedV85=Math.min(c.target*weather,Math.sqrt(4.4*weather/Math.max(.0001,curvature)));
    }
    let desired=Math.min(c.target,c.policySpeedV85);const end=''','local weather and curve speed policy, throttled independently per vehicle')
rep('if(holds.has(node)&&holds.get(node).id!==c.id&&end<40)', 'if((!holds.has(node)||holds.get(node).id!==c.id)&&end<30)','approach a closed intersection gate gently')
rep('if(c.plan&&holds.has(node)&&holds.get(node).id!==c.id){','if(c.plan&&(!holds.has(node)||holds.get(node).id!==c.id)){','no reservation means stop at entry')
rep('if(claim&&claim.id!==c.id){distance=0;c.speed=0;}','if(!claim||claim.id!==c.id){distance=0;c.speed=0;}','require reservation on transition')
rep('''    if(distance>=end){
      const plan=c.plan??planTurn(c,route(c)),claim=holds.get(node);''','''    const prevEdge=c.edge,prevS=c.s,prevDir=c.dir,prevPlan=c.plan,prevExit=c.exitTurn,prevTarget=c.target,prevTransitions=transitions;
    if(distance>=end){
      const plan=c.plan??planTurn(c,route(c)),claim=holds.get(node);''','save path state for swept occupancy')
rep('''    const delta=wrap(p.heading-c.heading),yaw=clamp(delta,-dt*1.65,dt*1.65);
    const wheel=''','''    const moved=Math.hypot(p.x-oldX,p.z-oldZ),travel=moved>.0001?Math.atan2(p.x-oldX,p.z-oldZ):p.heading,
     // Follow the actual chassis trajectory; a hard global yaw clamp previously
     // let the body travel sideways at tight graph turns despite the correct path.
     targetHeading=wrap(travel+.38*wrap(p.heading-travel)),yaw=moved>.0001?wrap(targetHeading-c.heading):0;
    if(moved>1e-7&&sweepBlockedV85(c,p,wrap(c.heading+yaw),moved)){
     c.s=prevS;c.edge=prevEdge;c.dir=prevDir;c.plan=prevPlan;c.exitTurn=prevExit;c.target=prevTarget;transitions=prevTransitions;
     c.roll-=c.speed*dt/.34;c.brake=true;c.speed=0;c.vx=c.vz=c.omega=0;continue;
    }
    const wheel=''','wheelbase trajectory heading plus swept vehicle footprints')

rep('''  const h=Math.atan2(b.x-a.x,b.z-a.z);
  const offset=edge.width*.25;''','''  // Use the continuous centreline chord, not raw offset lanes whose normals
  // change at segment boundaries. Place the wheelbase-width lane offset last.
  const offset=edge.width*.25,
   dx=b.x-a.x-offset*(Math.cos(b.heading)-Math.cos(a.heading)),
   dz=b.z-a.z+offset*(Math.sin(b.heading)-Math.sin(a.heading)),
   h=Math.atan2(dx,dz);''','continuous tangent and position at segment boundaries')
rep('if(o.edge===c.edge&&o.dir===c.dir){along=', 'if(o.edge===c.edge&&o.dir===-c.dir&&!c.exitTurn)return;\n     if(o.edge===c.edge&&o.dir===c.dir){along=','do not form phantom queues across the two lanes')
rep('''if(Math.abs(projected.side-lane)<(c.width+(o.width||1.8))*.5+.6){along=(projected.s-c.s)*c.dir;lateral=Math.abs(projected.side-lane);}''','''if(Math.abs(projected.side-lane)<(c.width+(o.width||1.8))*.5+.6){along=(projected.s-c.s)*c.dir;lateral=Math.abs(projected.side-lane);}
       else if(!c.exitTurn)return;''','oncoming player not a stopped lead vehicle')
rep('targetHeading=wrap(travel+.38*wrap(p.heading-travel)),yaw=moved>.0001?wrap(targetHeading-c.heading):0;', 'targetHeading=wrap(travel+.38*wrap(p.heading-travel)),yaw=moved>.0001?clamp(wrap(targetHeading-c.heading),-dt*2.1,dt*2.1):0;', 'bound chassis yaw while tracking actual path')
rep('else if(!c.exitTurn)return;', 'else return;','oncoming player remains in opposite lane even around an outgoing turn')
rep('''    if(player)ahead(player);
    if(c.exitTurn)desired=''','''    if(player){
     ahead(player);
     // Junctions: predict a short swept path to a moving player's future
     // footprint, not just today's forward cone. Ordinary physical impact
     // remains active: a player driving into traffic can still hit it.
     const pdx=player.x-c.x,pdz=player.z-c.z,bend=c.exitTurn||c.plan;
     if(bend&&pdx*pdx+pdz*pdz<45*45&&player.speed>.7&&c.speed>.35){
      const cur=c.exitTurn?(c.dir>0?c.s:c.edge.length-c.s):-end;
      const ds=Math.min(1.5,Math.max(.8,c.speed*.15)),h=player.heading||0,ps=Math.sin(h)*player.speed,pc=Math.cos(h)*player.speed;
      for(let time=.25;time<=1.6;time+=.25){
       const along=cur+c.speed*time,qp=along<=-bend.span?locate(c.edge,c.s+c.dir*c.speed*time,c.dir):
         along>=bend.span?locate(bend.edge,bend.dir>0?along:bend.edge.length-along,bend.dir):bend.sample(along);
       const dx=qp.x-(player.x+ps*time),dz=qp.z-(player.z+pc*time);
       if(dx*dx+dz*dz<Math.pow((c.width+(player.width||1.85))*.5+ds,2)){
        desired=Math.min(desired,Math.max(0,c.speed-3.2*(1.65-time)));break;
       }
      }
     }
    }
    if(c.exitTurn)desired=''','moving player predicted cross-path clearance at junctions')
