#!/usr/bin/env python3
"""Rally World V138: illustrative crop fields, Mosel vines and Les Garrigues olives."""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Expected one anchor, got {s.count(a)}: {a[:100]}')
    return s.replace(a,b,1)

AGRI = '''
 // V138 agricultural identity. WorldCover class 40 = crop cover, not crop type.
 // ADAC documents the three Mosel wine stages; only confidently agricultural
 // parcels on those routes may contain vine-like rows. Les Garrigues Altes
 // has regionally documented olive agriculture; elsewhere use generic fields.
 // Never claims surveyed parcel geometry, planted species or precise positions.
 let agricultureV138={vinePlots:0,vines:0,olivePlots:0,olives:0,postCount:0,minClearance:999,maxSeatError:0,plotStations:[]};
 const wineStage=stage.rallyId==='germany'&&['germany-ss02','germany-ss03','germany-ss17'].includes(stage.id);
 const oliveStage=stage.id==='spain-ss03'&&stage.rallyId==='spain';
 const dhrBack=stage.id==='germany-ss17',agriReach=dhrBack?10:2,agriMax=dhrBack?300:90;
 if(coverPixels&&(wineStage||oliveStage)){
  const cells=new Map(),agriUsed=new Set(),grid=4;
  function occupancy(x,y,r){const k=Math.floor(x/grid)+','+Math.floor(y/grid);let b=cells.get(k);if(!b)cells.set(k,b=[]);b.push([x,y,r]);}
  function clear(x,y,r){const X=Math.floor(x/grid),Y=Math.floor(y/grid);for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)for(const p of cells.get((X+a)+','+(Y+b))||[])if((p[0]-x)**2+(p[1]-y)**2<(r+p[2])**2)return false;return true;}
  for(let g=0;g<group.length;g++)for(let i=0;i<group[g].length;i+=12){const a=group[g],size=Math.hypot(a[i+4],a[i+5]);occupancy(a[i],a[i+1],g<10?Math.min(3.5,1.6*size):Math.min(.85,.40*size));}
  function candidate(x,y,r,angle){
   const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64)));if(!tile||tile.n<2)return null;
   const lc=landAt(x,y),q=near(x,y,agriReach);if(!lc||lc.crop<.82||lc.tree>.12||lc.water>.04||!q||q.d<q.row[5]+13+r||q.d>agriMax||!clear(x,y,r)||houseSites.some(h=>Math.hypot(x-h[0],y-h[1])<h[2]+r+2))return null;
   const k=Math.round(x*2)+','+Math.round(y*2);if(agriUsed.has(k))return null;
   const height=canopyGround({x,y,tile});if(!Number.isFinite(height))return null;
   return {x,y,height,tile,q,k,angle,r};
  }
  const plots=[];
  for(const tile of tiles.values()){
   if(tile.hint.d>(dhrBack?280:85)||tile.n<(dhrBack?2:4))continue;
   const a=tile.a,b=tile.b,x=(a+.5)*64,y=(b+.5)*64,lc=landAt(x,y);
   if(!lc||lc.crop<.84||lc.tree>.12||lc.water>.04)continue;
   const q=near(x,y,agriReach);if(!q||q.d<q.row[5]+19||q.d>(dhrBack?275:76))continue;
   const ch=terrain.height(x,y,q),slope=Math.hypot(terrain.height(x+4,y,q)-ch,terrain.height(x,y+4,q)-ch)/4;
   if(!Number.isFinite(slope)||slope>(wineStage?.77:.24))continue;
   // Each approximate field has a stable axis matching its texture furrows.
   const axis=(((a*17+b*31)%4+4)%4)*Math.PI*.25;
   plots.push({tile,x,y,axis,st:q.index-50,rand:hillHash(a+813,b-197)});
  }
  plots.sort((a,b)=>a.st-b.st||a.rand-b.rand);
  const cap=Math.min(wineStage?85:36,Math.ceil(N/(wineStage?270:430))),accepted=[];
  let previous=-99999;
  function putPlant(p,g,hscale,wscale,shade){
   group[g].push(p.x,p.y,p.height-.055,p.q.index-50,wscale*Math.cos(p.angle),wscale*Math.sin(p.angle),hscale,.83,...standTint(p.x,p.y,g,shade),1);
   occupancy(p.x,p.y,p.r);agriUsed.add(p.k);
   agricultureV138.minClearance=Math.min(agricultureV138.minClearance,p.q.d-p.q.row[5]);
   agricultureV138.maxSeatError=Math.max(agricultureV138.maxSeatError,Math.abs((p.height-.055)-canopyGround({x:p.x,y:p.y,tile:p.tile})));
  }
  for(const f of plots){
   if(accepted.length>=cap||f.st-previous<(wineStage?154:280)||accepted.some(a=>(a.x-f.x)**2+(a.y-f.y)**2<48**2))continue;
   const dx=Math.cos(f.axis),dy=Math.sin(f.axis),sx=-dy,sy=dx,ready=[];
   const rowCount=wineStage?7:4,alongCount=wineStage?10:4,spacing=wineStage?3.2:7.0,alongPitch=wineStage?2.25:7.0;
   for(let j=0;j<rowCount;j++){
    const rr=(j-Math.floor(rowCount/2))*spacing;
    for(let i=0;i<alongCount;i++){
     const off=(i-(alongCount-1)*.5)*alongPitch;
     const jitter=(hillHash(f.tile.a*41+i,f.tile.b*47+j)-.5)*(wineStage?.22:.55);
     const x=f.x+dx*(off+jitter)+sx*rr,y=f.y+dy*(off+jitter)+sy*rr;
     const angle=f.axis+(wineStage?Math.PI*.5:(hillHash(f.tile.a+i,f.tile.b+j)-.5)*.45);
     const p=candidate(x,y,wineStage?.78:2.45,angle);if(p)ready.push({p,j,i});
    }
   }
   if(ready.length<(wineStage?22:7))continue;
   previous=f.st;accepted.push(f);agricultureV138.plotStations.push(f.st);const rowPlanted=new Map();if(wineStage)agricultureV138.vinePlots++;else agricultureV138.olivePlots++;
   for(const rec of ready){const p=rec.p,j=rec.j,i=rec.i,variation=hillHash(f.tile.a*25+i,f.tile.b*29+j);
    if(!clear(p.x,p.y,p.r))continue;
    if(wineStage){putPlant(p,variation>.50?10:12,.53+.13*variation,.77+.10*variation,.94+.08*variation);agricultureV138.vines++;rowPlanted.set(j,(rowPlanted.get(j)||0)+1);}
    else{putPlant(p,variation>.45?5:6,.48+.16*variation,.58+.13*variation,.88+.15*variation);agricultureV138.olives++;}
   }
   // Sparse physical end stakes clarify the vineyard silhouette without building
   // dense trellis geometry. Existing tag-20 grain and fixed terrain ranges.
   // Six quads per post; max. fourteen posts in a plot. No physics/collider.
   if(wineStage){
    const wood=[.37,.29,.20];
    for(let j=0;j<rowCount;j++)for(const sign of [-1,1]){
     if((rowPlanted.get(j)||0)<3)continue;const rr=(j-Math.floor(rowCount/2))*spacing,off=sign*((alongCount-1)*.5*alongPitch+1.45),x=f.x+dx*off+sx*rr,y=f.y+dy*off+sy*rr;
     const p=candidate(x,y,.20,f.axis);if(!p)continue;
     const z=p.height-.06,r=.047,h=1.08,ring=[[-r,-r],[r,-r],[r,r],[-r,r]],uv=[[0,0],[1,0],[1,1],[0,1]];
     const lo=ring.map(a=>[x+a[0],y+a[1],z]),hi=ring.map(a=>[x+a[0]+dx*.065*sign,y+a[1]+dy*.065*sign,z+h]);
     for(let k=0;k<4;k++)quad(lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k],uv,wood,20);
     quad(hi[0],hi[1],hi[2],hi[3],uv,wood,20);
     occupancy(x,y,.20);agriUsed.add(p.k);agricultureV138.postCount++;
    }
    finish(f.st,0);
   }
  }
 }
 '''
def builder(s):
    old="c=lc?[clamp(lc.tree+.25*lc.shrub-lc.water,-1,1),2+clamp(wet+.16*lc.tree-.16*lc.bare,0,1),2+clamp(rock*.50+.70*lc.bare+.22*lc.shrub,0,1)]"
    new="c=lc?[clamp(lc.tree+.25*lc.shrub-lc.water+(['germany','spain','portugal'].includes(rallyRegion)?3.20*lc.crop:0),-1,3.2),2+clamp(wet+.16*lc.tree-.16*lc.bare,0,1),2+clamp(rock*.50+.70*lc.bare+.22*lc.shrub,0,1)]"
    s=once(s,old,new)
    s=once(s,"const groves=group.map(g=>g.length/12),grove=",AGRI+"const groves=group.map(g=>g.length/12),grove=")
    s=once(s,"dem:terrain.dem}};","dem:terrain.dem,agricultureV138}};")
    return s

def runtime(s):
    s=builder(s)
    # The original ground atlas and scan samples are reused. Analytic furrows
    # are derivative filtered and dissolve at cell boundaries and far distance.
    # C.r negative is mapped water; crop is positive and explicitly excluded
    # from mapped canopy weighting. Outside C.r > 1 all prior math is exact.
    body='''  ${mappedCover&&["germany","spain","portugal"].includes(region)?`
   float croppedV138=smoothstep(1.28,2.65,C.r);
   float dwV138=max(length(dFdx(P.xy)),length(dFdy(P.xy)));
   if(croppedV138>.001){
    vec2 tileV138=floor(P.xy/64.),localV138=P.xy-tileV138*64.;
    float axisV138=mod(tileV138.x*17.+tileV138.y*31.,4.)*.7853981634;
    vec2 sideV138=vec2(-sin(axisV138),cos(axisV138));
    float rowV138=dot(localV138-32.,sideV138)/3.2;
    float edgeV138=smoothstep(1.,5.,min(min(localV138.x,localV138.y),min(64.-localV138.x,64.-localV138.y)));
    float stripeV138=1.-smoothstep(.16,.34,abs(fract(rowV138+.5)-.5));
    float crispV138=1.-smoothstep(.17,.93,dwV138);
    float ridgeV138=(mix(.51,stripeV138,crispV138*edgeV138));
    vec3 fieldEarthV138=mix(vec3(.29,.235,.15),vec3(.58,.49,.33),soilLum)*(.76+.34*detailLum);
    vec3 fieldGrowthV138=mix(vec3(.22,.31,.10),vec3(.48,.49,.22),coarse)*(.78+.32*detailLum);
    vec3 fieldV138=mix(fieldEarthV138,fieldGrowthV138,ridgeV138*.72);
    c=mix(c,fieldV138,croppedV138*(.55+.20*edgeV138)*(1.-.58*steep));
   }
  `:""}
'''
    i=s.index("function terrainMaterial(");j=s.index("function foliageColour(",i)
    block=s[i:j]
    block=block.replace("clamp(C.r,0.,1.)","(clamp(C.r,0.,1.)*(1.-smoothstep(1.,1.24,C.r)))")
    tail=block.rindex("\n `;\n}")
    block=block[:tail]+body+block[tail:]
    return s[:i]+block+s[j:]

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("builder","runtime"));p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();a.output.write_text((builder if a.mode=='builder' else runtime)(a.input.read_text()),encoding="utf-8")
