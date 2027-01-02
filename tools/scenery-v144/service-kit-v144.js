  /* RW_STAGE_SERVICE_V144 — independent sparse endpoint/turnaround service
   * adaptation of the original V113 practice folding timing canopy. No
   * downloaded external images or collision-bearing geometry. All props
   * have source-ground, all-branch road clearance and occupancy tests.
   */
  const service={endpointFallbacks:0,startFallbacks:0,finishFallbacks:0,canopies:0,marshals:0,reflectors:0,quads:0,pages:0,accepted:[]};
  const servicePages=new Map(),scap=220;
  function spage(st){const k=Math.floor(st/stationPage);if(!servicePages.has(k))servicePages.set(k,[]);return servicePages.get(k);}
  function sq(dst,a,b,d,e,col,tag=40,tex=uv){
   if(service.quads>=scap)return;
   const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
   for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);service.quads++;
  }
  function srod(dst,a,b,width,col,tag=40){
   const d=b.map((x,i)=>x-a[i]),l=Math.hypot(...d);if(l<.001)return;
   const u=d.map(x=>x/l),ref=Math.abs(u[2])>.85?[1,0,0]:[0,0,1],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t0=cross(u,ref),t=t0.map(x=>x/Math.hypot(...t0)*width*.5),v=cross(u,t);
   const ring=p=>[p.map((x,i)=>x+t[i]+v[i]),p.map((x,i)=>x-t[i]+v[i]),p.map((x,i)=>x-t[i]-v[i]),p.map((x,i)=>x+t[i]-v[i])],A=ring(a),B=ring(b);
   for(let i=0;i<4;i++)sq(dst,A[i],A[(i+1)%4],B[(i+1)%4],B[i],col,tag);sq(dst,B[0],B[1],B[2],B[3],col,tag);
  }
  function srecord(p,r,type){service.accepted.push([type,Math.round(p.st),p.x,p.y,p.z,p.clearance,r]);addOcc(p.x,p.y,r+.04);}
  function sfolk(dst,p){const n=7,cold=kind==='swe'||kind==='alp',u0=(n+.012)/8,u1=(n+.988)/8,v0=(Number(cold)+.012)*.5,v1=(Number(cold)+.987)*.5,h=1.88,w=h*.225,corners=[[-w,0,0],[w,0,0],[w,h,0],[-w,h,0]],tex=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]];
   if(service.quads>=scap)return;
   for(let i=0;i<4;i++)dst.push(p.x,p.y,p.z,...corners[i],...tex[i],.97,.98,.96,30);service.quads++;service.marshals++;
  }
  function findEndpoint(at,fn){
   // Search only a finite localized endpoint window, not an arbitrary
   // distant scenic point. No flattening, roots removed, or track edit.
   for(const dx of [0,-8,8,-16,16,-24,24,-37,37,-51,51,-66,66]){
    const st=at+dx;if(st<9||st>N-9)continue;
    for(const off of [7,9,12,15,18,22,26,32])for(const side of [-1,1]){const p=fn(st,side,off);if(p)return p;}
   }
   return null;
  }
  function endpointMarshal(at,type){
   const p=findEndpoint(at,(st,side,off)=>safe(site(st,side,off),.45,4.5,.55));
   if(!p)return;
   const dst=spage(p.st);sfolk(dst,p);srecord(p,.45,'serviceMarshal');
   const t=safe(shifted(p,.9,-p.side*.88),.10,4.65,.60);
   if(t){srod(dst,[t.x,t.y,t.z],[t.x,t.y,t.z+.86],.065,mat.metal);const a=[t.x-.035,t.y-.039,t.z+.68],b=[t.x+.035,t.y-.039,t.z+.68],d=[b[0],b[1],b[2]+.115],e=[a[0],a[1],a[2]+.115];sq(dst,a,b,d,e,mat.white,37);srecord(t,.10,'serviceReflector');service.reflectors++;}
   service.endpointFallbacks++;service[type+'Fallbacks']++;
  }
  function timingTent(at,type){
   if(service.quads+105>scap)return;
   const A=1.03,B=.85,over=.13,R=1.57;
   const p=findEndpoint(at,(st,side,off)=>{
    if(off<15)return null;
    const q=safe(site(st,side,off),R,9,.38);if(!q)return null;
    const corners=[[-A,-B],[A,-B],[A,B],[-A,B]].map(([u,v])=>safe(shifted(q,u,v),.09,8.4,.50));
    if(!corners.every(Boolean)||Math.max(...corners.map(c=>c.h))-Math.min(...corners.map(c=>c.h))>.55)return null;
    return {...q,corners};
   });
   if(!p)return;
   const dst=spage(p.st),top=Math.max(...p.corners.map(c=>c.h))+1.88,roof=[[-A-over,-B-over],[A+over,-B-over],[A+over,B+over],[-A-over,B+over]].map(([u,v])=>{const q=shifted(p,u,v);return [q.x,q.y,top];}),apex=[p.x,p.y,top+.43];
   const cover=kind==='swe'||kind==='fin'?[.12,.33,.55]:type==='start'?[.70,.11,.07]:[.14,.28,.47];
   for(let i=0;i<4;i++){
    const c=p.corners[i],a=roof[i],b=roof[(i+1)%4],col=cover.map(x=>x*(.9+.055*i));
    srod(dst,[c.x,c.y,c.z],[c.x,c.y,top],.044,mat.metal);
    sq(dst,a,b,apex,apex,col);sq(dst,[a[0],a[1],top-.19],[b[0],b[1],top-.19],b,a,col.map(x=>x*.8));
   }
   // Original timing-shelter X braces and table/radio. Entire footprint
   // independently checked by the parent R-radius world occupancy circle.
   for(const i of [0,2]){
    const a=p.corners[i],b=p.corners[i+1];srod(dst,[a.x,a.y,top-.42],[b.x,b.y,top],.033,mat.metal);srod(dst,[b.x,b.y,top-.42],[a.x,a.y,top],.033,mat.metal);
   }
   const box=(u,v,w,d,h0,h1,col)=>{const bot=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(([x,y])=>{const q=shifted(p,u+x,v+y);return [q.x,q.y,h0];}),up=bot.map(q=>[q[0],q[1],h1]);for(let i=0;i<4;i++)sq(dst,bot[i],bot[(i+1)%4],up[(i+1)%4],up[i],col);sq(dst,...up,col);};
   const th=top-1.14;
   for(const u of [-.39,.39])for(const v of [-.21,.21]){const t=shifted(p,u,v);srod(dst,[t.x,t.y,floor(t.x,t.y)-.035],[t.x,t.y,th],.037,mat.metal);}
   box(0,0,.95,.56,th,th+.04,[.55,.57,.51]);box(.13,.04,.30,.26,th+.04,th+.24,mat.black);
   const radio=shifted(p,.16,.04);srod(dst,[radio.x,radio.y,th+.24],[radio.x,radio.y,th+.46],.015,mat.black);
   srecord(p,R,'serviceTent');
   for(const c of p.corners)srecord(c,.09,'serviceTentFoot');service.canopies++;
   const opp=eventSafe(shifted(p,0,p.side*2.1),.45,8.4);if(opp){sfolk(dst,opp);srecord(opp,.45,'serviceMarshal');}
  }
  if(!events.start)endpointMarshal(28,'start');if(!events.finish)endpointMarshal(N-28,'finish');
  timingTent(35,'start');timingTent(N-35,'finish');
  for(const [p,v] of [...servicePages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);service.pages++;}
  service.accepted=service.accepted.map(a=>a.map(x=>typeof x==='number'?Math.round(x*10000)/10000:x));
  stats.serviceKitV144=service;
