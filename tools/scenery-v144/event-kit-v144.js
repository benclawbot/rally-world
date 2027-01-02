  /* RW_STAGE_EVENT_V144: localized visual-only event pockets. Actual
   * stage positions and exact terrain/road/occupancy guards from V143.
   * All prior static geometry remains an exact prefix; append our own pages.
   * People reuse the original wardrobe atlas and billboard implementation.
   */
  const eventLimit=Math.min(1900,Math.max(180,Math.ceil(N/19))),eventPages=new Map();
  const events={pockets:0,start:0,finish:0,hairpin:0,marshals:0,spectators:0,tape:0,canopies:0,reflectors:0,quads:0,pages:0,accepted:[]};
  function eventPage(st){const k=Math.floor(st/stationPage);if(!eventPages.has(k))eventPages.set(k,[]);return eventPages.get(k);}
  function eventQuad(dst,a,b,d,e,col,tag=40,tex=uv){
   if(events.quads>=eventLimit)return false;
   const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
   for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);
   events.quads++;return true;
  }
  function eventPole(dst,p,h,w,col,tag=40){
   const a=[[p.x-w/2,p.y-w/2,p.z],[p.x+w/2,p.y-w/2,p.z],[p.x+w/2,p.y+w/2,p.z],[p.x-w/2,p.y+w/2,p.z]],b=a.map(v=>[v[0],v[1],v[2]+h]);
   for(let i=0;i<4;i++)eventQuad(dst,a[i],a[(i+1)%4],b[(i+1)%4],b[i],col,tag);
   eventQuad(dst,b[0],b[1],b[2],b[3],col,tag);
  }
  function fan(dst,p,style,size){if(events.quads>=eventLimit)return;
   const n=style%8,cold=kind==='swe'||kind==='alp',u0=(n+.012)/8,u1=(n+.988)/8,v0=(Number(cold)+.012)*.5,v1=(Number(cold)+.987)*.5,h=size*1.905,w=h*.225;
   const corners=[[-w,0,0],[w,0,0],[w,h,0],[-w,h,0]],tex=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]];
   for(let i=0;i<4;i++)dst.push(p.x,p.y,p.z,...corners[i],...tex[i],.97,.98,.96,30);
   events.quads++;
  }
  function eventRecord(p,r,type){events.accepted.push([type,Math.round(p.st),p.x,p.y,p.z,p.clearance,r]);addOcc(p.x,p.y,r+.03);}
  function shifted(p,u,v){const xyz=pt(p,u,v,0);return {...p,x:xyz[0],y:xyz[1]};}
  function eventSafe(p,r,minGap=4.4){return safe(p,r,minGap,.39);}
  function pocket(st0,type,bend=null){
   if(events.quads+120>eventLimit)return false;
   // Prefer outside of hairpin, and check actual nearby all-branch terrain.
   const side0=bend?(bend.dir==='right'?-1:1):(random(Math.round(st0),866)<.5?-1:1);
   let p=null,st=st0;
   for(const dx of [0,-3,3,-8,8,-14,14,-21,21]){
    const s=clamp(st0+dx,12,N-10);
    for(const side of [side0,-side0]){
     for(const off of [7.2,9,11,14,18,21,24]){
      const cand=eventSafe(site(s,side,off),1.15,4.3);
      if(cand){const l=landAt(cand.x,cand.y);if(!l||l.tree<.82&&l.water<.025){p=cand;st=s;break;}}
     }if(p)break;
    }if(p)break;
   }
   if(!p)return false;
   const dst=eventPage(st),marshals=type==='hairpin'?1:2,target=type==='hairpin'?5:9,front=[];
   // Try individual terrain-seated little groups, never a uniform strip.
   for(let j=0;j<target+marshals;j++){
    const row=j<marshals?0:1+Math.floor((j-marshals)/4),u=((j<marshals?j-.5:(j-marshals)%4-1.5)*.98+(random(j,Math.round(st))-.5)*.22),v=(.2+row*.95)*p.side,fp=eventSafe(shifted(p,u,v),.43,4.5);
    if(fp){const k=j<marshals?7:Math.floor(random(j,Math.round(st)+22)*7);fan(dst,fp,k,.87+.14*random(j,Math.round(st)+927));eventRecord(fp,.43,j<marshals?'marshal':'spectator');if(j<marshals)events.marshals++;else events.spectators++;}
   }
   // A short suspended safety tape, with each sample outside the road
   // envelope and both stakes seated on the original triangulated terrain.
   for(let j=0;j<5;j++){
    const t=eventSafe(shifted(p,(j-2)*1.38,-p.side*1.6),.085,4.5);
    if(!t){front.push(null);continue;}front.push(t);
    eventPole(dst,t,.88,.055,mat.metal);eventRecord(t,.085,'tapeStake');
    const a=[t.x-.038,t.y,t.z+.69],b=[t.x+.038,t.y,t.z+.69],d=[t.x+.038,t.y,t.z+.81],e=[t.x-.038,t.y,t.z+.81];
    eventQuad(dst,a,b,d,e,mat.white,37);events.reflectors++;
   }
   for(let j=1;j<5;j++){
    const a=front[j-1],b=front[j];if(!a||!b||gap((a.x+b.x)/2,(a.y+b.y)/2)<5)continue;
    for(let k=0;k<4;k++){
     const f=t=>[lerp(a.x,b.x,t),lerp(a.y,b.y,t),lerp(a.z,b.z,t)+.76-.04*Math.sin(t*Math.PI)];
     const A=f(k/4),B=f((k+1)/4);eventQuad(dst,A,B,[B[0],B[1],B[2]+.075],[A[0],A[1],A[2]+.075],k%2?mat.white:mat.red,32);
    }events.tape++;
   }
   // Sparse service/timing canopy beyond crowd pockets. No roadway arch
   // or barrier. All corner feet individually seated and clearance-checked.
   if(type!=='hairpin'&&events.quads+40<eventLimit){
    const center=eventSafe(shifted(p,0,p.side*5.2),2.1,9);
    if(center){
     const corners=[[-1.35,-1.08],[1.35,-1.08],[1.35,1.08],[-1.35,1.08]].map(([u,v])=>eventSafe(shifted(center,u,v),.11,8.4));
     if(corners.every(Boolean)&&Math.max(...corners.map(c=>c.h))-Math.min(...corners.map(c=>c.h))<.6){
      const top=Math.max(...corners.map(c=>c.h))+2.04,apex=[center.x,center.y,top+.46],rings=corners.map(c=>[c.x,c.y,top]);
      for(let i=0;i<4;i++){const c=corners[i],a=rings[i],b=rings[(i+1)%4];eventPole(dst,c,top-c.z,.055,mat.metal);eventQuad(dst,a,b,apex,apex,type==='start'?[.74,.095,.06]:[.1,.29,.50],40);eventRecord(c,.11,'canopyFoot');}
      eventRecord(center,2.10,'canopy');events.canopies++;
     }
    }
   }
   if(dst.length&&events.marshals+events.spectators>0){events.pockets++;events[type]++;return true;}
   return false;
  }
  pocket(28,'start');pocket(N-28,'finish');
  let previous=-999;
  for(const b of c.bends){if(b.grade>2||b.at<150||b.at>N-120||b.at-previous<550||events.hairpin>=Math.min(12,Math.ceil(N/1600)))continue;
   if(pocket(b.at-8,'hairpin',b))previous=b.at;
  }
  for(const [p,v] of [...eventPages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);events.pages++;}
  events.accepted=events.accepted.map(a=>a.map(x=>typeof x==='number'?Math.round(x*10000)/10000:x));
  stats.eventKitV144=events;
