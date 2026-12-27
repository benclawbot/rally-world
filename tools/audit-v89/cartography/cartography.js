/* V89 cartography: display-resolution atlas layers, actual region and road
 * coordinates, live vector roads and exact lake shorelines. No world mutation.
 * Raster hillshade is generated from WorldGeography rawHeight and biomeMix.
 */
const atlasMapCache=new WeakMap(),atlasRasterCache=new WeakMap();
const ATLAS_STYLE={
 tarmac:{main:'#f6f3e7',local:'#d6e0d1'},
 gravel:{main:'#ff874c',local:'#f09669'},
 snow:{main:'#a5e7ee',local:'#88cbd9'},
 sand:{main:'#f5c46e',local:'#e6b56c'}
};
function mapAssetsV89(world){
 let cached=atlasMapCache.get(world);if(cached)return cached;
 const groups=new Map(),lakes=[];
 for(const e of world.edges){
  const k=(e.major?'1:':'0:')+e.surface;let q=groups.get(k);
  if(!q){q={surface:e.surface,major:e.major,edges:[],path:typeof Path2D==='function'?new Path2D():null};groups.set(k,q);}
  q.edges.push(e);
  if(q.path)e.points.forEach((v,i)=>{const a=world.worldToMap(v.x,v.z);q.path[i?'lineTo':'moveTo'](a.u*1280,a.v*720);});
 }
 for(const l of world.lakes){
  const p=typeof Path2D==='function'?new Path2D():null;
  if(p){for(let i=0;i<128;i++){const a=world.lakeBoundary(l,i/128),v=world.worldToMap(a.x,a.z);p[i?'lineTo':'moveTo'](v.u*1280,v.v*720);}p.closePath();}
  lakes.push({l,path:p});
 }
 cached={groups:[...groups.values()].sort((a,b)=>a.major-b.major),lakes};atlasMapCache.set(world,cached);return cached;
}
function mapCSSScaleV89(canvas){
 const r=canvas.getBoundingClientRect?.(),w=canvas.width;
 return Math.max(.70,Math.min(4.5,w/Math.max(1,r?.width||w)));
}
function paintMapV89(canvas,world,{terrainImage=null,selected=null,view=null}={}){
 const ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height,
  vp=view&&Number.isFinite(view.u+view.v+view.size)&&view.size>0?view:{u:0,v:0,size:1},zoom=1/vp.size,scale=mapCSSScaleV89(canvas),cssW=w/scale,cssH=h/scale;
 const p=(x,z)=>{const d=world.worldToMap(x,z);return [(d.u-vp.u)*w/vp.size,(d.v-vp.v)*h/vp.size];};
 const inside=(x,y,pad=0)=>x>=-pad&&x<=w+pad&&y>=-pad&&y<=h+pad;
 ctx.save();ctx.clearRect(0,0,w,h);ctx.fillStyle='#192e36';ctx.fillRect(0,0,w,h);
 // Draw a cropped raster directly at current view. Labels and vectors are
 // never raster-zoomed, so roads and touch target positions remain sharp.
 let img=terrainImage;
 if(!img&&typeof document!=='undefined'){
  img=atlasRasterCache.get(world);
  if(!img){const c=document.createElement('canvas');c.width=192;c.height=108;const t=c.getContext('2d');
   for(let j=0;j<c.height;j++)for(let i=0;i<c.width;i++){const q=world.mapToWorld((i+.5)/c.width,(j+.5)/c.height),v=terrainColor(world,q.x,q.z);t.fillStyle='rgb('+v.join(',')+')';t.fillRect(i,j,1,1);}
   atlasRasterCache.set(world,c);img=c;}
 }
 if(img){
  const iw=img.naturalWidth||img.width,ih=img.naturalHeight||img.height;
  if(iw>0&&ih>0){ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';ctx.drawImage(img,vp.u*iw,vp.v*ih,vp.size*iw,vp.size*ih,0,0,w,h);}
 }
 ctx.lineJoin='round';ctx.lineCap='round';
 const {groups,lakes}=mapAssetsV89(world),sx=w/(1280*vp.size),sy=h/(720*vp.size),k=scale/Math.max(.001,(sx+sy)*.5);
 // Subtle precise shoreline strokes. The pre-baked bathymetry remains
 // visible underneath; no arbitrary ellipse or polygon overlay is added.
 ctx.save();ctx.transform(sx,0,0,sy,-vp.u*w/vp.size,-vp.v*h/vp.size);
 ctx.lineWidth=.85*k;ctx.strokeStyle='#78b3be8c';
 for(const a of lakes)if(a.path)ctx.stroke(a.path);
 // Use outlined hierarchy and contrasting but subordinate surface colours.
 // At zoom, minor/gravel become more readable without overtaking route gold.
 const density=cssW<700?.87:1,classes=q=>q.major?(zoom>1?2.45:1.88)*density:(zoom>1?1.56:1.14)*density;
 function pathStroke(q){
  if(q.path){ctx.stroke(q.path);return;}
  ctx.beginPath();for(const e of q.edges)e.points.forEach((v,i)=>{const b=world.worldToMap(v.x,v.z);ctx[i?'lineTo':'moveTo'](b.u*1280,b.v*720);});ctx.stroke();
 }
 for(const major of [false,true]){
  const ordered=groups.filter(q=>q.major===major);
  for(const q of ordered){ctx.lineWidth=(classes(q)+(major?1.75:.95))*k;ctx.strokeStyle=major?'#10212be6':'#14252abd';pathStroke(q);}
  for(const q of ordered){const style=ATLAS_STYLE[q.surface]||ATLAS_STYLE.gravel;ctx.lineWidth=classes(q)*k;ctx.strokeStyle=major?style.main:style.local;ctx.globalAlpha=major?.98:.89;pathStroke(q);}
  ctx.globalAlpha=1;
 }
 ctx.restore();
 // Reserve event and position marker hit areas so important labels cannot
 // collide, even in the condensed 800×450 layout. The gameplay overlay owns
 // the actual start-pin visuals and pointer hit test.
 const blocks=[];
 const block=(x,y,hw,hh)=>blocks.push([x-hw,y-hh,x+hw,y+hh]);
 const conflict=(x,y,hw,hh)=>blocks.some(b=>!(x+hw<b[0]||x-hw>b[2]||y+hh<b[1]||y-hh>b[3]));
 for(const t of globalThis.RallyRegionalTrials?.routes?.(world)||[]){const [x,y]=p(t.start.x,t.start.z);if(inside(x,y,18*scale))block(x,y,13*scale,13*scale);}
 if(selected){const [x,y]=p(selected.x,selected.z);if(inside(x,y,18*scale))block(x,y,13*scale,13*scale);}
 // Game-like north insignia and accurate metric scale. Always fixed viewport
 // size when zoomed and never subject to hit-coordinate changes.
 const compassX=25*scale,compassY=35*scale;
 ctx.fillStyle='#112834dc';ctx.beginPath();ctx.arc(compassX,compassY,18*scale,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle='#d3eeee9b';ctx.lineWidth=scale*.7;ctx.stroke();
 ctx.fillStyle='#f4faf4';ctx.beginPath();ctx.moveTo(compassX,compassY-10*scale);ctx.lineTo(compassX+5*scale,compassY+6*scale);ctx.lineTo(compassX,compassY+3*scale);ctx.lineTo(compassX-5*scale,compassY+6*scale);ctx.closePath();ctx.fill();
 ctx.fillStyle='#e7f8f6';ctx.font='800 '+(10*scale)+'px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.strokeStyle='#132a35';ctx.lineWidth=2.2*scale;ctx.strokeText('N',compassX,compassY-23*scale);ctx.fillText('N',compassX,compassY-23*scale);block(compassX,compassY-3*scale,21*scale,28*scale);
 const metreCSS=cssW/(world.width*vp.size);let dist=[250,500,1000,2000,5000,10000].reduce((a,b)=>Math.abs(a*metreCSS-77)<Math.abs(b*metreCSS-77)?a:b);
 const bar=dist*metreCSS*scale,xx=16*scale,yy=h-14*scale;
 ctx.fillStyle='#10242ad9';ctx.fillRect(xx-7*scale,yy-24*scale,bar+14*scale,31*scale);
 ctx.strokeStyle='#f1eddb';ctx.lineWidth=1.6*scale;ctx.beginPath();ctx.moveTo(xx,yy-6*scale);ctx.lineTo(xx,yy);ctx.lineTo(xx+bar,yy);ctx.lineTo(xx+bar,yy-6*scale);ctx.stroke();ctx.beginPath();ctx.moveTo(xx+bar*.5,yy);ctx.lineTo(xx+bar*.5,yy-3.5*scale);ctx.stroke();
 ctx.font='700 '+(10*scale)+'px Arial';ctx.textAlign='center';ctx.fillStyle='#eaf3ef';ctx.fillText(dist>=1000?(dist/1000)+' km':dist+' m',xx+bar*.5,yy-12*scale);block(xx+bar*.5,yy-10*scale,bar*.5+7*scale,16*scale);
 // Region names have first priority. Candidate positions are deterministic and
 // short in screen space; the actual settlement and lake dots never move.
 function label(name,x,y,type,offsets){
  const f=(type==='region'?(cssW>900?17:cssW>600?14:11.5):type==='town'?(cssW>900?12:10):10)*scale;
  ctx.font=(type==='region'?'italic 800 ':type==='lake'?'italic 600 ':'650 ')+f+'px Arial';
  ctx.textAlign='center';ctx.textBaseline='middle';
  const display=type==='region'?name.toUpperCase():name,tw=ctx.measureText(display).width,hw=tw/2+4*scale,hh=f*.61+2*scale;
  for(const [dx,dy]of offsets){
   const X=x+dx*scale,Y=y+dy*scale;
   if(X-hw<4*scale||X+hw>w-4*scale||Y-hh<4*scale||Y+hh>h-4*scale||conflict(X,Y,hw,hh))continue;
   ctx.lineJoin='round';ctx.lineWidth=type==='region'?3.8*scale:2.9*scale;ctx.strokeStyle=type==='lake'?'#123546eb':'#142530e8';
   ctx.strokeText(display,X,Y);ctx.fillStyle=type==='lake'?'#b4edf2':type==='region'?'#fffae8':'#e8e7d2';ctx.fillText(display,X,Y);block(X,Y,hw,hh);return true;
  }return false;
 }
 for(const r of world.regions){
  const [x,y]=p(r.x,r.z);if(!inside(x,y,35*scale))continue;
  label(r.name,x,y,'region',[[0,0],[0,-19],[0,19],[-31,-8],[31,-8],[-36,15],[36,15],[0,-34],[0,36]]);
 }
 for(const t of world.settlements){
  const [x,y]=p(t.x,t.z);if(!inside(x,y,12*scale))continue;
  // Actual settlement center dot (not an invented city footprint).
  ctx.fillStyle='#182a2e';ctx.beginPath();ctx.arc(x,y,4.35*scale,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#f3e8cd';ctx.lineWidth=.72*scale;ctx.stroke();ctx.fillStyle='#ffefc9';ctx.beginPath();ctx.rect(x-1.6*scale,y-1.6*scale,3.2*scale,3.2*scale);ctx.fill();block(x,y,4*scale,4*scale);
  if(zoom===1&&world.regions.some(r=>r.name===t.name))continue;
  label(t.name,x,y,'town',[[0,11],[0,-11],[25,9],[-25,9],[0,22],[0,-22]]);
 }
 if(cssW>=760||zoom>1)for(const l of world.lakes){
  const [x,y]=p(l.x,l.z);if(!inside(x,y,12*scale))continue;
  if(zoom===1&&Math.min(l.rx,l.rz)<300)continue;
  label(l.name,x,y,'lake',[[0,0],[0,-16],[0,16],[28,0],[-28,0]]);
 }
 if(selected){const [x,y]=p(selected.x,selected.z);if(inside(x,y,10*scale)){
  ctx.beginPath();ctx.arc(x,y,7.5*scale,0,Math.PI*2);ctx.fillStyle='#11354080';ctx.fill();ctx.strokeStyle='#e5fffc';ctx.lineWidth=1.45*scale;ctx.stroke();
  ctx.beginPath();ctx.arc(x,y,3.3*scale,0,Math.PI*2);ctx.fillStyle='#ff835c';ctx.fill();
 }}
 ctx.restore();return canvas;
}
