/* Stage story V113. Existing immutable course packs, road/grip, collisions,
 * face IDs, crowd atlas and terrain cells remain intact. Add only small,
 * terrain-anchored soft event equipment after the collision snapshot. */
const storyPreparedV113=new WeakSet();
function stageStoryV113(a){
 const c=a["course.json"],buf=a["earth.raw"],ranges=a["ranges.json"];
 if(!c||c.world||!c.heightAt||!buf||!Array.isArray(ranges)||storyPreparedV113.has(c))return;
 const type=c.stage?.typ||"fir";
 const profiles={
  fir:{nodes:[[132,1],[502,-1],[1090,1],[1600,-1]],cover:[.18,.27,.23],posts:[.85,.22,.13],tape:[.84,.15,.12],style:"wood",cold:false},
  fin:{nodes:[[188,-1],[544,1],[1191,-1],[1690,1]],cover:[.16,.29,.48],posts:[.91,.20,.10],tape:[.83,.15,.12],style:"wood",cold:false},
  por:{nodes:[[214,1],[750,-1],[1675,1],[1781,-1]],cover:[.79,.24,.10],posts:[.94,.63,.13],tape:[.86,.20,.10],style:"net",cold:false},
  sar:{nodes:[[249,-1],[804,1],[1490,-1],[1795,1]],cover:[.57,.32,.17],posts:[.86,.23,.08],tape:[.88,.19,.11],style:"wood",cold:false},
  alp:{nodes:[[275,1],[718,-1],[990,1],[1536,-1]],cover:[.20,.28,.42],posts:[.93,.27,.13],tape:[.83,.15,.12],style:"poles",cold:true},
  swe:{nodes:[[356,1],[966,-1],[1230,1],[1817,-1]],cover:[.14,.34,.61],posts:[.95,.31,.07],tape:[.91,.30,.08],style:"snow",cold:true},
  ger:{nodes:[[277,1],[348,-1],[804,1],[1364,-1]],cover:[.28,.37,.22],posts:[.89,.29,.12],tape:[.89,.20,.11],style:"net",cold:false},
  wal:{nodes:[[430,-1],[604,1],[804,-1],[1243,1]],cover:[.24,.37,.27],posts:[.88,.25,.12],tape:[.91,.26,.12],style:"wood",cold:true}
 };
 const p=profiles[type];if(!p)return;
 const pos=(s,t)=>{const r=c.road[Math.max(0,Math.min(c.road.length-1,Math.round(s+50)))],h=r[3],x=r[0]+Math.cos(h)*t,y=r[1]-Math.sin(h)*t;return [x,y,c.heightAt(x,y),h,r[5]];};
 // Spatial checks across every stacked/switchback branch. Use the existing
 // roadside index and trees' actual root positions; no clearing or moving trees.
 const treeLimit=(a["grove.json"]||[]).slice(0,10).reduce((n,x)=>n+x,0)*12,treeData=new Float32Array(a["grove.raw"]||new ArrayBuffer(0));
 const road=c.road.filter((_,i)=>i%2===0),used=[],clusters=[],metadata=[],fans=[];
 const earth=new Float32Array(buf);
 for(let i=0;i<earth.length;i+=48)if(earth[i+11]===30)fans.push([earth[i],earth[i+1]]);
 function safe(x,y,radius,clearance=1.8){
  if(!Number.isFinite(c.heightAt(x,y)))return false;
  for(const q of road){const w=q[5]+clearance+radius+1.;if((q[0]-x)**2+(q[1]-y)**2<w*w)return false;}
  for(let j=0;j<Math.min(treeLimit,treeData.length);j+=12){const r=radius+Math.hypot(treeData[j+4],treeData[j+5])*.55+.45;if((treeData[j]-x)**2+(treeData[j+1]-y)**2<r*r)return false;}
  const key=(u,v)=>u*1048576+v;
  for(let u=Math.floor((x-radius)/10);u<=Math.floor((x+radius)/10);u++)for(let v=Math.floor((y-radius)/10);v<=Math.floor((y+radius)/10);v++){
   for(const o of c.roadside?.cells?.get(key(u,v))||[]){const b=o.b,dx=Math.max(0,b[0]-x,x-b[1]),dy=Math.max(0,b[2]-y,y-b[3]);if(dx*dx+dy*dy<(radius+.12)**2)return false;}
  }
  for(const q of fans)if(Math.hypot(q[0]-x,q[1]-y)<radius+.5)return false;
  for(const q of used)if(Math.hypot(q[0]-x,q[1]-y)<q[2]+radius)return false;
  return true;
 }
 function frame(site){const [x,y,z,h]=site,co=Math.cos(h),si=Math.sin(h);return (u,v,w)=>[x+co*u+si*v,y-si*u+co*v,z+w];}
 const white=[.86,.88,.84],steel=[.44,.48,.48],dark=[.10,.13,.13],wood=[.36,.29,.20];
 const U=[[0,0],[1,0],[1,1],[0,1]],norm=(a,b,d)=>{const x=b.map((v,i)=>v-a[i]),y=d.map((v,i)=>v-a[i]),n=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],l=Math.hypot(...n)||1;return n.map(v=>v/l);};
 function kit(site,station,sign,ordinal,shelter,compact=false){
  const at=frame(site),geo=[],z=(u,v)=>{const q=at(u,v,0);return (c.heightAt(q[0],q[1])??site[2])-site[2];};
  const quad=(pts,col,tag=20,uv=U,N=null)=>{const n=N||norm(pts[0],pts[1],pts[3]);for(let i=0;i<4;i++)geo.push(...pts[i],...(Array.isArray(n[0])?n[i]:n),...uv[i],...col,tag);};
  const q=(v,col,tag=20)=>quad(v.map(t=>at(...t)),col,tag);
  const rect=(u,v,dx,dy,z0,h,color)=>{
   const X=dx*.5,Y=dy*.5,b=[[u-X,v-Y,z0],[u+X,v-Y,z0],[u+X,v+Y,z0],[u-X,v+Y,z0]],t=b.map(s=>[s[0],s[1],s[2]+h]);
   for(let j=0;j<4;j++)q([b[j],b[(j+1)%4],t[(j+1)%4],t[j]],color.map(k=>k*(.83+j*.04)));
   q(t,color);
  };
  const rod=(a,b,w,col)=>{const delta=b.map((x,i)=>x-a[i]),l=Math.hypot(...delta);if(l<.01)return;
   const d=delta.map(x=>x/l),cross=(x,y)=>[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];
   const n0=cross(d,Math.abs(d[2])>.9?[1,0,0]:[0,0,1]),n=n0.map(x=>x/Math.hypot(...n0)*w/2),m=cross(d,n);
   const ring=p=>[p.map((x,i)=>x+n[i]+m[i]),p.map((x,i)=>x-n[i]+m[i]),p.map((x,i)=>x-n[i]-m[i]),p.map((x,i)=>x+n[i]-m[i])];
   const A=ring(a),B=ring(b);for(let i=0;i<4;i++)q([A[i],A[(i+1)%4],B[(i+1)%4],B[i]],col);};
  const pole=(u,v,base,top,width,col)=>rod([u,v,base],[u,v,top],width,col);
  const face=(u,v,w,h,bottom,col,tag=20)=>q([[u-w/2,v,bottom],[u+w/2,v,bottom],[u+w/2,v,bottom+h],[u-w/2,v,bottom+h]],col,tag);
  function volunteer(u,v,number,size=1){
   const q=at(u,v,z(u,v)-.055),n=number%8,u0=(n+.012)/8,u1=(n+.988)/8,v0=(+p.cold+.012)*.5,v1=(+p.cold+.987)*.5,h=size*1.905,w=h*.225;
   quad([q,q,q,q],[.97,.98,.96],30,[[u0,v1],[u1,v1],[u1,v0],[u0,v0]],[[-w,0,0],[w,0,0],[w,h,0],[-w,h,0]]);
  }
  // A real-size numbered marshal checkpoint board: panel, powder-coated frame,
  // leg, diagonal high visibility paint and black-over-white stencil digits.
  const boardU=sign*(compact?-.2:-1.5),boardV=compact?-.68:-2.8,bottom=z(boardU,boardV)+(p.style==="snow"?.89:.64);
  pole(boardU,boardV+.03,z(boardU,boardV)-.07,bottom+.72,.055,steel);
  rect(boardU,boardV+.025,.68,.045,.0+bottom,.63,dark);
  face(boardU,boardV-.003,.64,.59,bottom+.02,white);
  face(boardU,boardV-.013,.64,.12,bottom+.49,p.posts,40);
  const bits=[63,6,91,79,102,109,125,7,127,111],seg=[[0,1,1,1],[1,1,1,.5],[1,.5,1,0],[0,0,1,0],[0,.5,0,0],[0,1,0,.5],[0,.5,1,.5]];
  function digit(v,off){for(let j=0;j<7;j++)if(bits[v]&(1<<j)){const [x,y,X,Y]=seg[j],u=boardU+off+(x-.5)*.15,vv=boardU+off+(X-.5)*.15,h=bottom+.09+y*.29,H=bottom+.09+Y*.29;
    face((u+vv)/2,boardV-.018,Math.abs(vv-u)+.022,Math.abs(H-h)+.022,Math.min(h,H)-.011,dark);
  }}
  digit(Math.floor((ordinal+1)/10),-.11);digit((ordinal+1)%10,.11);
  // Barrier ribbon stretched along the event pocket only, safely outside all
  // road corridors. The tape visually ties the marshals and fans to a viewing zone.
  for(const v of compact?[-.7,.8]:[-1.8,.2,2.2]){
   const u=sign*(compact?-.8:-1.65),base=z(u,v);
   pole(u,v,base-.06,base+.98,.048,p.style==="wood"?wood:steel);
   if(v===(compact?.8:2.2))continue;
   const n=v+(compact?1.5:2),h0=base+.85,h1=z(u,n)+.85;
   q([[u,v,h0],[u,n,h1],[u,n,h1+.055],[u,v,h0+.055]],p.tape,32);
   if(p.style==="net")q([[u,v,base+.05],[u,n,z(u,n)+.05],[u,n,h1],[u,v,h0]],p.tape,33);
  }
  if(shelter){
   // Small folding timing/safety canopy. Slim aluminum legs and X-braces,
   // sloped sewn fabric, real overhang, tabletop, radio case, and operator.
   const A=1.03,B=.85,top=1.88;
   for(const u of [-A,A])for(const v of [-B,B])pole(u,v,z(u,v)-.05,top,.044,steel);
   for(const v of [-B,B]){rod([-A,v,top-.42],[A,v,top],.033,steel);rod([A,v,top-.42],[-A,v,top],.033,steel);}
   const ring=[[-A-.13,-B-.13,top],[A+.13,-B-.13,top],[A+.13,B+.13,top],[-A-.13,B+.13,top]];
   for(let i=0;i<4;i++){const j=(i+1)%4,m0=ring[i],m1=ring[j],color=p.cover.map(v=>v*(.9+.055*i));q([m0,m1,[0,0,top+.43],[0,0,top+.43]],color);
    q([[m0[0],m0[1],top-.19],[m1[0],m1[1],top-.19],m1,m0],color.map(v=>v*.80));
   }
   // Weather-dark metal edge and canvas bag on a portable table.
   for(const u of [-.39,.39])for(const v of [-.21,.21])pole(u,v,z(u,v),.76,.037,steel);
   rect(0,0,.95,.56,.76,.04,[.55,.57,.51]);rect(.13,.04,.30,.26,.80,.20,dark);pole(.16,.04,1.,1.25,.015,dark);
   volunteer(sign*.69,.30,7,.99);
  }else volunteer(sign*(compact?.55:.15),compact?.38:.2,7,.98);
  // Position one or two spectators behind tape with varied pose/stature rather
  // than a cloned wall of cards. Never populate spectator zones on the road.
  if(!compact&&type!=="ger"){volunteer(sign*.9,1.6,(ordinal*3+2)%7,.92+.04*(ordinal%3));if(type==="por"||type==="fin"||type==="swe")volunteer(sign*.72,-1.1,(ordinal*5+1)%7,1.03);}
  clusters.push({station,data:geo});metadata.push({station,x:site[0],y:site[1],z:site[2],side:sign,shelter,compact,vertices:geo.length/12});
 }
 for(let k=0;k<p.nodes.length;k++){
  const [target,preferred]=p.nodes[k];let placed=false;
  // Try only neighbouring authored locations rather than scattering at uniform intervals.
  for(const shift of [0,-5,5,-10,10,-16,16]){
   const s=target+shift;if(s<30||s>c.length-25)continue;
   const width=pos(s,0)[4];
   for(const side of [preferred,-preferred]){
    for(const margin of [4.2,5.4,6.8,8.2,10]){
     const site=pos(s,side*(width+margin));
     const [x,y,h]=site,level=[[-1.5,-2.9],[1.5,-2.9],[-1.5,2.4],[1.5,2.4]].map(([u,v])=>{const q=frame(site)(u,v,0);return c.heightAt(q[0],q[1]);});
     if(!safe(x,y,2.7,1.4)||level.some(z=>!Number.isFinite(z))||Math.max(...level)-Math.min(...level)>.9)continue;
     // The board and taped pocket fit a 6×4 m clearing; no root needs moving.
     const corners=[[-1.65,-2.8],[1.65,-2.8],[-1.65,2.3],[1.65,2.3]].map(([u,v])=>frame(site)(u,v,0));
     if(corners.some(q=>!safe(q[0],q[1],.3,1.5)))continue;
     kit(site,s,side,k,k===1||k===3);used.push([x,y,4]);placed=true;break;
    }if(placed)break;
   }if(placed)break;
  }
  // Alpine snow cuts, Scottish banks and original forest often cannot fit
  // a canopy. A narrow marked marshal checkpoint on a stable roadside shelf
  // carries the story without excavating the hill or adding unsafe solid props.
  if(!placed)for(const shift of [0,-5,5,-10,10,-16,16,-24,24,-35,35]){
   const s=target+shift;if(s<30||s>c.length-25)continue;
   const width=pos(s,0)[4];for(const side of [preferred,-preferred]){
    for(const margin of [3.3,4.2,5.2,6.7,8,9.8]){
     const site=pos(s,side*(width+margin)),[x,y]=site;
     const check=[[-.8,-.7],[.6,.4],[-.8,.8]].map(([u,v])=>frame(site)(u,v,0));
     const levels=check.map(q=>c.heightAt(q[0],q[1]));
     if(!safe(x,y,1.04,.65)||levels.some(z=>!Number.isFinite(z))||Math.max(...levels)-Math.min(...levels)>1.15||check.some(q=>!safe(q[0],q[1],.28,.62)))continue;
     kit(site,s,side,k,false,true);used.push([x,y,2.0]);placed=true;break;
    }if(placed)break;
   }if(placed)break;
  }
 }
 if(!clusters.length){storyPreparedV113.add(c);return;}
 const extra=clusters.reduce((n,x)=>n+x.data.length,0),old=new Float32Array(buf),out=new Float32Array(old.length+extra);out.set(old);
 let offset=old.length;
 for(const g of clusters){
  out.set(g.data,offset);let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity;
  for(let i=0;i<g.data.length;i+=12){minX=Math.min(minX,g.data[i]);maxX=Math.max(maxX,g.data[i]);minY=Math.min(minY,g.data[i+1]);maxY=Math.max(maxY,g.data[i+1]);}
  ranges.push([g.station,offset/12,0,g.data.length/12,Math.floor(minX),Math.floor(minY),Math.ceil(maxX),Math.ceil(maxY)]);offset+=g.data.length;
 }
 // Old byte offsets and terrain closures stay valid; a new range per cluster
 // joins the existing frustum-culling and merged draw system without textures.
 a["earth.raw"]=out.buffer;preparedBackdrops.add(out.buffer);
 storyPreparedV113.add(c);Object.defineProperty(c,"storyV113",{value:Object.freeze(metadata),configurable:true});
}
