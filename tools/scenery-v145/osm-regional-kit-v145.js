  /* RW_MAPPED_REGIONAL_V145 — bounded source-specific visual scenery.
   * Original local physics/colliders, vegetation, old geometry and cull ranges
   * preserved. No new geometry inside the driving envelope. ODbL source layer
   * contains geographic evidence, not invented historical models.
   */
  const sourceV145=data.osmRegionalV145;
  const xyOK=p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<100000);
  if(sourceV145?.version===1&&sourceV145.stage===stage.id&&sourceV145.license==='ODbL-1.0'&&
     Array.isArray(sourceV145.origin)&&sourceV145.origin[0]===data.origin?.[0]&&sourceV145.origin[1]===data.origin?.[1]&&
     Array.isArray(sourceV145.buildings)&&sourceV145.buildings.length<=120&&Array.isArray(sourceV145.lines)&&sourceV145.lines.length<=40&&
     sourceV145.buildings.every(b=>Number.isSafeInteger(b.way)&&xyOK(b.center)&&Array.isArray(b.extent)&&b.extent.length===2&&b.extent.every(v=>Number.isFinite(v)&&v>=2.75&&v<=28)&&Number.isFinite(b.axis)&&b.axis>=0&&b.axis<=Math.PI&&Array.isArray(b.ring)&&b.ring.length>=3&&b.ring.length<=36&&b.ring.every(xyOK))&&
     sourceV145.lines.every(b=>Number.isSafeInteger(b.way)&&['wall','retaining_wall','guard_rail','fence','hedge','minor_line','line','rail'].includes(b.kind)&&Array.isArray(b.points)&&b.points.length>=2&&b.points.length<=4096&&b.points.every(xyOK)&&Array.isArray(b.supports)&&b.supports.every(v=>Number.isInteger(v)&&v>=0&&v<b.points.length))){
   const mapped={buildings:0,detailedBuildings:0,mediumBuildings:0,sourceLineWays:0,wallM:0,fenceM:0,guardrailM:0,wireM:0,poles:0,hedgeM:0,railM:0,quads:0,pages:0,accepted:[],acceptedSpans:[],fitVertexChecks:0,minGap:999};
   const pages=new Map(),mesh=data.house,vcap=Math.min(42000,Math.ceil(floats/12*.038)),qcap=Math.max(400,Math.floor(vcap/4));
   function pp(st){const k=Math.floor(st/stationPage);if(!pages.has(k))pages.set(k,[]);return pages.get(k);}
   function inside(p,poly){let inside=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;}return inside;}
   function mq(dst,a,b,d,e,col,tag=40,tex=uv){
    if(mapped.quads>=qcap)return;
    const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
    for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);mapped.quads++;
   }
   function mrod(dst,a,b,width,col,tag=40){
    const d=b.map((x,i)=>x-a[i]),l=Math.hypot(...d);if(l<.001)return;
    const u=d.map(x=>x/l),ref=Math.abs(u[2])>.85?[1,0,0]:[0,0,1],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t0=cross(u,ref),t=t0.map(x=>x/Math.hypot(...t0)*width*.5),v=cross(u,t);
    const ring=p=>[p.map((x,i)=>x+t[i]+v[i]),p.map((x,i)=>x-t[i]+v[i]),p.map((x,i)=>x-t[i]-v[i]),p.map((x,i)=>x+t[i]-v[i])],A=ring(a),B=ring(b);
    for(let i=0;i<4;i++)mq(dst,A[i],A[(i+1)%4],B[(i+1)%4],B[i],col,tag);mq(dst,B[0],B[1],B[2],B[3],col,tag);
   }
   function rec(p,r,type,way,extra={}){mapped.minGap=Math.min(mapped.minGap,p.clearance);mapped.accepted.push({type,way,st:Math.round(p.st),x:p.x,y:p.y,z:p.h,clearance:Number.isFinite(p.clearance)?p.clearance:null,r,...extra});addOcc(p.x,p.y,r+.035);}
   // V143 gap helper is intentionally a near-road index. Mapped village
   // features extend up to 245 m away, so search all 32 m bins within
   // the full validated distance. Do not use a truncated clearance for
   // source provenance or budget decisions.
   function realGap(x,y){
    const bins=terrain.sp.bins,C=32,X=Math.floor(x/C),Y=Math.floor(y/C),seen=new Set();let min=Infinity;
    for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)for(const k of bins.get((X+i)*65536+Y+j)||[])for(let t=Math.max(0,k-4);t<Math.min(rows0.length-1,k+4);t++){
     if(seen.has(t))continue;seen.add(t);const a=rows0[t],b=rows0[t+1],dx=b[0]-a[0],dy=b[1]-a[1],ll=dx*dx+dy*dy,q=clamp(((x-a[0])*dx+(y-a[1])*dy)/Math.max(ll,1e-9),0,1);
     min=Math.min(min,Math.hypot(x-a[0]-dx*q,y-a[1]-dy*q)-lerp(a[5],b[5],q));
    }return min;
   }
   function stable(x,y,r,required,slope=.62){
    const q=near(x,y,12);if(!q||q.d>245||q.d<q.row[5]+required+r)return null;
    const p=safe({x,y,st:q.index-50,heading:q.row[3],side:1},r,required,slope);
    if(!p||!Number.isFinite(p.h))return null;const g=realGap(x,y)-r;if(!Number.isFinite(g)||g<required)return null;return {...p,clearance:g};
   }
   const palettes={alp:{wall:[.80,.76,.63],roof:[.26,.25,.23],trim:[.53,.38,.25]},sar:{wall:[.82,.69,.52],roof:[.61,.27,.15],trim:[.40,.27,.19]},por:{wall:[.87,.81,.70],roof:[.66,.35,.18],trim:[.47,.29,.18]},ger:{wall:[.84,.79,.70],roof:[.32,.29,.26],trim:[.45,.30,.21]},wal:{wall:[.50,.48,.41],roof:[.23,.24,.25],trim:[.60,.54,.42]},swe:{wall:[.57,.18,.12],roof:[.30,.30,.28],trim:[.83,.83,.75]},fin:{wall:[.68,.31,.13],roof:[.31,.29,.28],trim:[.79,.77,.70]}}[kind]||{wall:[.70,.64,.53],roof:[.37,.30,.24],trim:[.48,.34,.24]};
   let meshBounds=null;
   if(mesh?.length&&mesh.length%48===0){const b=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];for(let i=0;i<mesh.length;i+=12)for(let j=0;j<3;j++){b[j]=Math.min(b[j],mesh[i+j]);b[j+3]=Math.max(b[j+3],mesh[i+j]);}if(b.every(Number.isFinite)&&b[3]>b[0]&&b[4]>b[1]&&b[2]<0&&b[5]>0)meshBounds=b;}
   // Each source footprint was geometrically fitted offline and the entire
   // mesh rectangle is checked again against its original polygon at runtime.
   // Actual orientation and location preserved; no roof/height survey implied.
   function building(b){
    if(mapped.buildings>=30||mapped.quads+220>qcap)return;
    const [cx,cy]=b.center,[W,L]=b.extent.map(v=>v*.985),co=Math.cos(b.axis),si=Math.sin(b.axis),r=Math.hypot(W,L)*.5+.12;
    const transform=(x,y)=>[cx+co*x-si*y,cy+si*x+co*y];
    const bpts=[[-W/2,-L/2],[W/2,-L/2],[W/2,L/2],[-W/2,L/2],[0,0],[W/2,0],[-W/2,0],[0,L/2],[0,-L/2]].map(p=>transform(...p));
    if(!bpts.every(p=>inside(p,b.ring)))return;
    for(let i=0;i<=10;i++)for(let j=0;j<=10;j++)if(!inside(transform(W*(i/10-.5),L*(j/10-.5)),b.ring))return;
    const p=stable(cx,cy,r,13,.64);if(!p)return;
    const z=bpts.map(q=>floor(...q));if(!z.every(Number.isFinite))return;
    const hi=Math.max(...z),lo=Math.min(...z);if(hi-lo>Math.min(2.8,.26*Math.min(W,L)))return;
    const H=hi+.025,fd=Math.max(.48,hi-lo+.38),seed0=(b.way%100000)+seed,
      estimated=clamp(4.0+.21*Math.sqrt(W*L)+random(seed0,2)*1.05,4.8,9.0),
      total=Number.isFinite(b.height)&&b.height>3.5&&b.height<20?clamp(b.height,4,14):Number.isFinite(b.levels)&&b.levels>=1&&b.levels<=5?clamp(b.levels*2.72+1.45,4,13):estimated;
    const dst=pp(p.st),start=dst.length,quadsBefore=mapped.quads,more=meshBounds&&p.clearance<85&&mapped.detailedBuildings<5&&mapped.quads+mesh.length/48+220<qcap;
    if(more){
     const [x0,y0,z0,x1,y1,z1]=meshBounds,sx=W/(x1-x0),sy=L/(y1-y0),sz=total/z1,mx=(x0+x1)/2,my=(y0+y1)/2;
     if(sx>=.4&&sx<2.6&&sy>=.4&&sy<2.6&&sz<2.7){
      const palette=.90+.16*random(seed0,87),safeTag={20:40,21:28,22:26,23:28,27:26,31:40,33:40,36:28,41:40,44:49,47:24};
      for(let i=0;i<mesh.length;i+=12){
       const a=transform((mesh[i]-mx)*sx,(mesh[i+1]-my)*sy),zz=mesh[i+2],n0=[mesh[i+3]/sx,mesh[i+4]/sy,mesh[i+5]/sz],nn=Math.hypot(...n0)||1,col=[mesh[i+8]*palette,mesh[i+9]*palette,mesh[i+10]*palette],tag=safeTag[mesh[i+11]]||mesh[i+11];
       dst.push(...a,H+(zz<0?zz*fd/(-z0):zz*sz),(co*n0[0]-si*n0[1])/nn,(si*n0[0]+co*n0[1])/nn,n0[2]/nn,mesh[i+6],mesh[i+7],...col,tag);
      }
      for(let i=start;i<dst.length;i+=12)if(!inside([dst[i],dst[i+1]],b.ring)){dst.length=start;return;}
      mapped.fitVertexChecks+=(dst.length-start)/12;mapped.quads+=mesh.length/48;mapped.buildings++;mapped.detailedBuildings++;rec(p,r,'mappedHouseDetailed',b.way,{extent:[W,L],axis:b.axis,foundationDepth:fd,roofHeight:total,footprintFit:true});return;
     }
    }
    // More distant source houses use economical facade geometry and the
    // original scanned stone/slate/tile/glass/wood shaders. Regional roof
    // silhouettes and window dimensions vary by the actual source aspect.
    const tint=.88+.23*random(seed0,55),wall=palettes.wall.map(v=>v*tint),roof=palettes.roof.map(v=>v*(.87+.23*random(seed0,76))),trim=palettes.trim,wallTag=kind==='wal'?28:kind==='swe'||kind==='fin'?26:49,
      roofRise=clamp(Math.min(W,L)*(kind==='alp'||kind==='swe'?.30:.22),.85,total*.38),eaves=H+total-roofRise,
      lower=H-fd,A=[[-W/2,-L/2],[W/2,-L/2],[W/2,L/2],[-W/2,L/2]],v=(u,z)=>[...transform(...u),z];
    for(let i=0;i<4;i++){
     const a=A[i],b0=A[(i+1)%4],dx=b0[0]-a[0],dy=b0[1]-a[1],len=Math.hypot(dx,dy),normal=[dy/len,-dx/len],ofs=(t,h,s=.035)=>v([a[0]+dx*t+normal[0]*s,a[1]+dy*t+normal[1]*s],h);
     mq(dst,v(a,lower),v(b0,lower),v(b0,eaves),v(a,eaves),wall,wallTag,[[0,0],[len,0],[len,eaves-lower],[0,eaves-lower]]);
     mq(dst,ofs(0,H-.05,.027),ofs(1,H-.05,.027),ofs(1,H+.32,.027),ofs(0,H+.32,.027),wall.map(v=>v*.65),28,[[0,0],[len,0],[len,.37],[0,.37]]);
     mq(dst,ofs(0,eaves-.11,.035),ofs(1,eaves-.11,.035),ofs(1,eaves,.035),ofs(0,eaves,.035),trim,26,[[0,0],[len,0],[len,.11],[0,.11]]);
     const floors=Math.min(3,Math.max(1,Math.floor((eaves-H)/2.35))),cols=Math.min(5,Math.max(1,Math.floor(len/2.25)));
     for(let f=0;f<floors;f++)for(let k=0;k<cols;k++){
      const t=(k+.5)/cols,h=H+.82+f*2.45,w=clamp(len/cols*.33,.65,1.20)/len,wh=.90+.25*random(seed0,i);
      if(h+wh+.25>eaves)continue;
      mq(dst,ofs(t-w*.58,h-.035,.021),ofs(t+w*.58,h-.035,.021),ofs(t+w*.58,h+wh+.035,.021),ofs(t-w*.58,h+wh+.035,.021),trim,26);
      mq(dst,ofs(t-w*.5,h,.048),ofs(t+w*.5,h,.048),ofs(t+w*.5,h+wh,.048),ofs(t-w*.5,h+wh,.048),[.085,.105,.108],25);
      mq(dst,ofs(t-w*.65,h-.10,.064),ofs(t+w*.65,h-.10,.064),ofs(t+w*.65,h-.03,.064),ofs(t-w*.65,h-.03,.064),trim,26);
     }
    }
    const ridgeW=W>L,peak=H+total;
    const p1=ridgeW?[-W/2,0]:[0,-L/2],p2=ridgeW?[W/2,0]:[0,L/2],R1=v(p1,peak),R2=v(p2,peak);
    if(ridgeW){mq(dst,v(A[0],eaves),v(A[1],eaves),R2,R1,roof,24);mq(dst,v(A[3],eaves),R1,R2,v(A[2],eaves),roof,24);mq(dst,v(A[1],eaves),v(A[2],eaves),R2,R2,wall,wallTag);mq(dst,v(A[3],eaves),v(A[0],eaves),R1,R1,wall,wallTag);}
    else{mq(dst,v(A[0],eaves),R1,R2,v(A[3],eaves),roof,24);mq(dst,v(A[1],eaves),v(A[2],eaves),R2,R1,roof,24);mq(dst,v(A[0],eaves),v(A[1],eaves),R1,R1,wall,wallTag);mq(dst,v(A[2],eaves),v(A[3],eaves),R2,R2,wall,wallTag);}
    for(let i=start;i<dst.length;i+=12)if(!inside([dst[i],dst[i+1]],b.ring)){dst.length=start;mapped.quads=quadsBefore;return;}
    mapped.fitVertexChecks+=(dst.length-start)/12;mapped.buildings++;mapped.mediumBuildings++;rec(p,r,'mappedHouseMedium',b.way,{extent:[W,L],axis:b.axis,foundationDepth:fd,roofHeight:total,footprintFit:true});
   }
   for(const b of sourceV145.buildings)building(b);
   // Exact source way centerlines. Sample each short source segment; do not
   // move mapped features closer to the road or connect across rejected runs.
   for(const line of sourceV145.lines){
    if(mapped.quads+45>qcap)break;
    let rendered=false;
    if(line.kind==='minor_line'||line.kind==='line'){
     const added=new Set(),height=7.0+random(line.way%100000,57)*.7;
     for(let j=1;j<line.supports.length;j++){
      let a=line.supports[j-1],b=line.supports[j];if(b!==a+1)continue;
      const A=line.points[a],B=line.points[b],len=Math.hypot(B[0]-A[0],B[1]-A[1]);if(len<13||len>85||mapped.quads+115>qcap)continue;
      const endpoints=[A,B].map(([x,y])=>stable(x,y,.40,18,.65));
      // Already emitted poles are legitimate occupancy; a span may reuse them.
      const p0=endpoints[0],p1=endpoints[1];if(!p0||!p1)continue;
      const nx=(B[1]-A[1])/len,ny=-(B[0]-A[0])/len,pieces=Math.ceil(len/5);let valid=true;
      for(let k=0;k<=pieces;k++){const t=k/pieces,x=lerp(A[0],B[0],t),y=lerp(A[1],B[1],t),h=lerp(p0.h,p1.h,t)+height-.53*Math.sin(Math.PI*t),f=floor(x,y);if(realGap(x,y)<18.8||!Number.isFinite(f)||h-f<5.5){valid=false;break;}}
      if(!valid)continue;const dst=pp((p0.st+p1.st)*.5);
      for(const [idx,p]of [[a,p0],[b,p1]])if(!added.has(idx)){mrod(dst,[p.x,p.y,p.z],[p.x,p.y,p.h+height],.18,mat.wood);mrod(dst,[p.x-nx*.65,p.y-ny*.65,p.h+height-.12],[p.x+nx*.65,p.y+ny*.65,p.h+height-.12],.08,mat.metal);rec(p,.40,'mappedPowerPole',line.way);added.add(idx);mapped.poles++;}
      for(const d0 of [-.45,.45])for(let k=0;k<5;k++){const f=t=>[lerp(A[0],B[0],t)+nx*d0,lerp(A[1],B[1],t)+ny*d0,lerp(p0.h,p1.h,t)+height-.53*Math.sin(Math.PI*t)];mrod(dst,f(k/5),f((k+1)/5),.018,mat.black);}
      mapped.acceptedSpans.push({way:line.way,pointA:A,pointB:B,required:18.8,samples:pieces+1});mapped.wireM+=len;rendered=true;
     }
    }else if(['wall','retaining_wall','guard_rail','fence'].includes(line.kind)){
     const width=line.kind==='guard_rail'?.12:line.kind==='fence'?.09:.34,required=line.kind==='guard_rail'?8.4:9.0,
      height=Number.isFinite(line.height)&&line.height>.3&&line.height<2.5?line.height:line.kind==='guard_rail'?.73:line.kind==='fence'?.86:.83;
     for(let j=1;j<line.points.length;j++){
      const A=line.points[j-1],B=line.points[j],len=Math.hypot(B[0]-A[0],B[1]-A[1]);if(len<.45)continue;
      const pieces=Math.ceil(len/3.0),nx=(B[1]-A[1])/len,ny=-(B[0]-A[0])/len;
      for(let k=0;k<pieces&&mapped.quads+40<qcap;k++){
       const a=[lerp(A[0],B[0],k/pieces),lerp(A[1],B[1],k/pieces)],b=[lerp(A[0],B[0],(k+1)/pieces),lerp(A[1],B[1],(k+1)/pieces)],C=[(a[0]+b[0])*.5,(a[1]+b[1])*.5],r=len/pieces*.5+width*.56,
         p=stable(C[0],C[1],r,required,.76);if(!p)continue;
       const zz=[floor(...a),floor(...b)];if(!zz.every(Number.isFinite)||Math.abs(zz[0]-zz[1])>1.9)continue;
       const dst=pp(p.st),pt=(v,z,s)=>[v[0]+nx*s,v[1]+ny*s,z];
       if(line.kind==='wall'||line.kind==='retaining_wall'){
        const h=height*(.93+.13*random(line.way%100000,j)),s=width*.5,c0=[.49,.46,.39],A0=pt(a,zz[0]-.06,-s),B0=pt(b,zz[1]-.06,-s),D0=pt(b,zz[1]+h,-s),E0=pt(a,zz[0]+h,-s),A1=pt(a,zz[0]-.06,s),B1=pt(b,zz[1]-.06,s),D1=pt(b,zz[1]+h,s),E1=pt(a,zz[0]+h,s);
        mq(dst,A0,B0,D0,E0,c0,28);mq(dst,B1,A1,E1,D1,c0,28);mq(dst,E0,D0,D1,E1,c0.map(v=>v*1.09),28);mq(dst,A1,A0,E0,E1,c0,28);mq(dst,B0,B1,D1,D0,c0,28);mapped.wallM+=len/pieces;
       }else if(line.kind==='guard_rail'){
        mrod(dst,pt(a,zz[0]+height,0),pt(b,zz[1]+height,0),.18,mat.metal);mrod(dst,pt(a,zz[0]-.04,0),pt(a,zz[0]+height+.1,0),.07,mat.metal);mapped.guardrailM+=len/pieces;
       }else{
        mrod(dst,pt(a,zz[0]-.04,0),pt(a,zz[0]+height+.1,0),.108,mat.wood);
        // Long field wires are subpixel cylinders at gameplay distance.
        // Two independent crossed slim ribbons preserve round silhouette
        // from either chase angle at 60% fewer wire vertices.
        for(const h of [.30,.59,.82]){
         const w=.0145,A0=pt(a,zz[0]+h-w,0),B0=pt(b,zz[1]+h-w,0),D0=pt(b,zz[1]+h+w,0),E0=pt(a,zz[0]+h+w,0);
         mq(dst,A0,B0,D0,E0,[.26,.245,.20],40);
         mq(dst,pt(a,zz[0]+h,-w),pt(b,zz[1]+h,-w),pt(b,zz[1]+h,w),pt(a,zz[0]+h,w),[.31,.29,.25],40);
        }mapped.fenceM+=len/pieces;
       }
       // No future independent segment may overlap the physical region, but
       // adjoining source-line pieces intentionally touch (not duplicates).
       mapped.minGap=Math.min(mapped.minGap,p.clearance);mapped.accepted.push({type:'mappedLine',kind:line.kind,way:line.way,st:Math.round(p.st),x:p.x,y:p.y,z:p.h,clearance:Number.isFinite(p.clearance)?p.clearance:null,r,segment:[a,b],required});rendered=true;
      }
     }
    }
    // Hedge/rail sources need a properly authored vegetation/rail material
    // pack; absent safe geometry is not faked with arbitrary boxes.
    if(rendered)mapped.sourceLineWays++;
   }
   for(const [p,v]of [...pages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);mapped.pages++;}
   stats.osmRegionalV145=mapped;
  }
