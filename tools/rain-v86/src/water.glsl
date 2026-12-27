// Data atlas: one head, nearest retained run segment, and their metadata, per
// surface cell. Reconstruct the physical meniscus analytically at actual pixel
// resolution, rather than expanding 1–5 mm droplets to texture-sized dots.
uniform highp sampler2DArray rwRainState;
uniform highp vec3 rwRainCenter,rwRainExtent;
uniform highp vec4 rwRainMeta;
vec3 rwRainRandom(vec2 cell,float face){
 vec3 p=fract(vec3(cell.x,cell.y,cell.x+face*13.17)*vec3(.11369,.13787,.1031));
 p+=dot(p,p.yzx+19.19);return fract((p.xxy+p.yzz)*p.zyx);
}
vec3 rwCap(vec2 delta,float radius,vec2 axis,float stretch,float px,float weight){
 float inv=1./max(.00038,radius),qA=dot(delta,axis)*inv/stretch;
 vec2 side=vec2(-axis.y,axis.x);
 float qB=dot(delta,side)*inv,dist=sqrt(qA*qA+qB*qB);
 float aa=clamp(.52*px*inv,.045,1.37);
 float resolved=1.-smoothstep(1.15,3.7,px*inv);
 float cover=(1.-smoothstep(1.-aa,1.+aa,dist))*weight/(1.+.28*aa*aa);
 vec2 slope=-(axis*(qA/stretch)+side*qB)*min(1.36,.95/max(.47,sqrt(max(.0,1.-min(.99,dist*dist)))));
 return vec3(slope*cover*resolved,cover*mix(.35,1.,resolved));
}
vec4 rwLivingWater(vec3 p,vec3 Nloc,float sheen,bool windows){
 vec3 unit=(p-rwRainCenter)/max(rwRainExtent,vec3(.001)),ar=abs(unit);
 float maj=max(max(ar.x,ar.y),ar.z);int face;vec2 coords,span;
 if(ar.z>=max(ar.x,ar.y)){face=0;coords=unit.xy;span=rwRainExtent.xy;}else if(ar.x>=ar.y){face=unit.x<0.?1:2;coords=unit.yz;span=rwRainExtent.yz;}else{face=unit.y<0.?3:4;coords=unit.xz;span=rwRainExtent.xz;}
 coords=clamp(.5+.5*coords/max(.03,maj),vec2(.000001),vec2(.999999));
 vec2 metres=(coords-.5)*(2.*span),mm=vec2(48.,64.),grid=coords*mm;ivec2 cell=ivec2(floor(grid));
 vec2 sub=fract(grid),mCell=2.*span/mm;vec2 gu=dFdx(metres),gv=dFdy(metres);
 float px=max(.00015,max(length(gu),length(gv)));float top=smoothstep(-.16,.85,Nloc.z);
 float exposed=unit.z<0.&&ar.z>=max(ar.x,ar.y)?0.:1.;
 ivec2 ij=cell+ivec2(face*48,0);
 vec4 head=texelFetch(rwRainState,ivec3(ij,0),0),line=texelFetch(rwRainState,ivec3(ij,1),0),aux=texelFetch(rwRainState,ivec3(ij,2),0);
 vec2 A=(line.xy*2.3-.65-sub)*mCell,B=(line.zw*2.3-.65-sub)*mCell,AB=B-A;
 float s=clamp(-dot(A,AB)/max(1.e-10,dot(AB,AB)),0.,1.);
 vec2 lp=A+s*AB;float dist=length(lp);float width=aux.y*255./22500.;
 float aa=.54*max(.0002,px);
 float run=(1.-smoothstep(max(.0,width-aa),width+aa,dist))*step(.0002,width)*aux.z;
 float resolved=1.-smoothstep(1.15,4.,px/max(.0008,width));
 vec2 lineGrad=(lp/max(.0005,width))*.85*run*resolved;
 // Contact-line hysteresis pins the fine drop population to the panels.
 // Mobile heads sweep it up; old trails fill again as their film drains.
 float wake=aux.z*step(.0002,width)*(1.-smoothstep(width,3.*width+aa,dist));
 // Radial shell coordinates become rank-deficient at detached spoilers and
 // silhouettes. Reproject the sub-mm layer to the REAL panel's dominant tangent
 // plane; suppress foreshortened shell trajectories there instead of drawing
 // comb-like parallel scratches on an otherwise flat rear wing.
 vec3 an=abs(Nloc);vec2 beadM=an.z>=max(an.x,an.y)?p.xy:an.x>=an.y?p.yz:p.xz;
 vec2 mx=dFdx(beadM),my=dFdy(beadM);float mpx=max(.00015,max(length(mx),length(my)));
 float shellOK=smoothstep(.14,.52,dot(Nloc,normalize(p-rwRainCenter)));
 float shear=max(length(gu),length(gv))/max(.00015,max(length(dFdx(p)),length(dFdy(p))));
 shellOK*=smoothstep(.10,.37,shear);run*=shellOK;lineGrad*=shellOK;
 wake*=shellOK;vec2 beadGrid=beadM*(windows?80.:73.)+vec2(float(face)*3.75,1.83);
 vec3 rnd=rwRainRandom(floor(beadGrid),float(face)),seed=rwRainRandom(floor(beadGrid)+17.2,float(face)+1.7);
 vec2 jitter=.20+.60*rnd.xy;
 float rain=rwRainMeta.z;
 float supply=clamp(.18+.86*rwRainMeta.y+.13*rain,0.,1.);
 float smallR=mix(.00076,.0049,rnd.z*rnd.z*(.60+.40*rnd.z))*mix(.63,1.15,supply)*(windows?1.:.94);
 vec2 sm=(fract(beadGrid)-jitter)/(windows?80.:73.);
 float exist=smoothstep(.09,.22,seed.z+.23*supply-.14*(1.-top));
 vec2 fall=normalize(vec2(.20*(seed.y-.5),1.));
 vec3 mic=rwCap(sm,smallR,fall,mix(.86,1.28,seed.x),mpx,exist*(1.-wake*.93));
 float angle=head.w*6.2831853-3.14159265;vec2 axis=vec2(cos(angle),sin(angle));float speed=aux.x*.45;
 vec2 d=(sub-(head.xy*2.3-.65))*mCell-axis*speed*rwRainMeta.x;
 float radius=head.z*255./17000.;vec3 cap=rwCap(d,max(.0004,radius),axis,1.+1.45*speed+aux.w*.18,px,step(.0003,radius));
 cap*=shellOK;vec2 flowSlope=cap.xy+lineGrad;
 vec2 ss=vec2(dot(flowSlope,gu)+dot(mic.xy,mx),dot(flowSlope,gv)+dot(mic.xy,my));
 float coverage=clamp(max(run,max(mic.z,cap.z)),0.,1.)*sheen*exposed;
 return vec4(ss*sheen*exposed,coverage,clamp(.68*run*aux.z+.62*mic.z+.83*cap.z,0.,1.)*sheen*exposed);
}
