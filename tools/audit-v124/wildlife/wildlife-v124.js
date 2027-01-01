/* V124 ambient wildlife. Source: Mint CC0 1.0 black-tailed deer and dairy cow,
   orthographic 8-direction GLB renders; no AI-generated substitute geometry.
   Only distant, non-interactive scenery; no collision, physics or navigation. */
const RallyWildlifeV124=(()=>{
 const packed='__PACKED__',SIZE=384,CELL=96;
 const hash=(a,b,c)=>{let h=Math.imul(a|0,73856093)^Math.imul(b|0,19349663)^Math.imul(c|0,83492791);h=Math.imul(h^(h>>>16),0x45d9f3b);h=Math.imul(h^(h>>>16),0x45d9f3b);return ((h^(h>>>16))>>>0)/4294967296};
 const clamp=(v,a,b)=>Math.max(a,Math.min(v,b)),smooth=(a,b,v)=>{let t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
 function decode(){
  const bytes=decodeRallyBytes(packed),pixels=new Uint8Array(SIZE*SIZE*4);let p=768,i=0;
  while(p<bytes.length){const run=bytes[p++];if(run<128){i+=run*4;continue;}
   for(let j=0;j<run-128;j++){const colour=bytes[p++]*3,alpha=bytes[p++];pixels[i++]=bytes[colour];pixels[i++]=bytes[colour+1];pixels[i++]=bytes[colour+2];pixels[i++]=alpha;}
  }
  if(i!==pixels.length)throw Error("Ambient wildlife atlas size mismatch");return pixels;
 }
 function gridKey(x,y,size=64){return Math.floor(x/size)+','+Math.floor(y/size)}
 function stageRoots(course,earth,grove,groups){
  const k=course.stage?.typ||'fir',roots=new Map(),flags=new Map(),road=new Map(),q=new Float32Array(earth);
  const supported=['fir','fin','wal','ger'].includes(k),trees=new Map();
  if(supported&&grove&&groups){
   const t=new Float32Array(grove),end=Math.min(t.length,groups.slice(0,10).reduce((a,b)=>a+b,0)*12);
   for(let i=0;i<end;i+=12){const x=t[i],y=t[i+1],id=gridKey(x,y,16);let list=trees.get(id);if(!list)trees.set(id,list=[]);list.push([x,y]);}
  }
  function habitat(x,y){let nearest=1e6,count=0;const a=Math.floor(x/16),b=Math.floor(y/16);
   for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(const t of trees.get((a+i)+','+(b+j))||[]){const d=(x-t[0])**2+(y-t[1])**2;nearest=Math.min(nearest,d);if(d<12*12)count++;}
   return {nearest,count};
  }
  if(supported)for(let d=0;d<course.length;d+=8){let a=ie(course,d),id=gridKey(a[0],a[1],32);let list=road.get(id);if(!list)road.set(id,list=[]);list.push(a);}
  const nearest=(x,y)=>{let distance=9000;const a=Math.floor(x/32),b=Math.floor(y/32);for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++)for(const r of road.get((a+dx)+','+(b+dy))||[]){const u=r[0]-x,v=r[1]-y;distance=Math.min(distance,u*u+v*v);}return Math.sqrt(distance)};
  const occupied=new Set(),flagged=new Set();
  for(let i=0;i<q.length;i+=48){
   const tag=q[i+11],x=(q[i]+q[i+12]+q[i+24])/3,y=(q[i+1]+q[i+13]+q[i+25])/3,z=(q[i+2]+q[i+14]+q[i+26])/3;
   if(tag===30){
    const key=Math.round(q[i]*10)+','+Math.round(q[i+1]*10);if(flagged.has(key))continue;flagged.add(key);
    if(hash(Math.round(q[i]*10),Math.round(q[i+1]*10),222)>.93){const root={x:q[i],y:q[i+1],z:q[i+2],heading:hash(25,Math.round(q[i]),Math.round(q[i+1]))*6.28,seed:hash(Math.round(q[i]),Math.round(q[i+1]),22)};let id=gridKey(root.x,root.y),list=flags.get(id);if(!list)flags.set(id,list=[]);if(list.length<3)list.push(root);}
    continue;
   }
   if(!supported||tag!==2||i%192||!Number.isFinite(x+y+z))continue;
   const a=Math.floor(x/43),b=Math.floor(y/43),key=a+','+b;
   if(occupied.has(key)||hash(a,b,19)>.58)continue;
   const dx=q[i+12]-q[i],dy=q[i+13]-q[i+1],dz=q[i+14]-q[i+2],ex=q[i+24]-q[i],ey=q[i+25]-q[i+1],ez=q[i+26]-q[i+2];
   const nz=dx*ey-dy*ex,nx=dy*ez-dz*ey,ny=dz*ex-dx*ez;
   if(Math.abs(nz)<.12||Math.hypot(nx,ny)>.45*Math.abs(nz))continue;
   const distance=nearest(x,y);if(distance<21||distance>65)continue;
   const cover=habitat(x,y);if(cover.nearest<2.4*2.4)continue;
   occupied.add(key);const species=(k==='wal'||k==='ger'||k==='fin')&&cover.nearest>6*6&&cover.count<4&&hash(a,b,9)>.34?1:0;
   const item={x,y,z,heading:hash(a,b,13)*6.283,species,scale:.88+hash(a,b,12)*.18};
   let id=gridKey(x,y),list=roots.get(id);if(!list)roots.set(id,list=[]);list.push(item);
  }
  return {roots,flags};
 }
 function worldRoots(world,a,b){
  const found=[];
  for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
   const u=a+dx,v=b+dy;
   for(let j=0;j<3;j++){
    const x=u*64+8+hash(u,v,j*3+21)*48,y=v*64+8+hash(u,v,j*3+22)*48;
    if(hash(u,v,j*3+23)>.75)continue;
    const biome=world.biomeAt(x,y);if(biome!=='forest'&&biome!=='meadow')continue;
    if(world.lakeAt(x,y)?.water)continue;
    const road=world.nearestRoad(x,y,74);if(!road||road.distance<Math.max(22,(road.width||7)+12)||road.distance>68)continue;
    const z=world.terrainHeight(x,y),h0=world.terrainHeight(x+1,y),h1=world.terrainHeight(x,y+1);
    if(!Number.isFinite(z+h0+h1)||Math.abs(h0-z)+Math.abs(h1-z)>.40)continue;
    found.push({x,y,z,heading:hash(u,v,j+81)*6.283,species:biome==='meadow'?1:0,scale:.9+hash(u,v,j+51)*.18});
   }
  }
  return found;
 }
 function create(gl,compile,course,earth,grove,groups,unit,restore){
  const program=compile("Ambient wildlife V124",`#version 300 es
 precision highp float;
 layout(location=0)in vec3 p;layout(location=1)in vec3 attr;layout(location=2)in vec4 tint;
 uniform mat4 vp;out vec2 uv;out vec4 colour;flat out float kind;
 void main(){uv=attr.xy;kind=attr.z;colour=tint;gl_Position=vp*vec4(p,1.);}`,`#version 300 es
 precision highp float;
 uniform sampler2D animalAtlas;
 in vec2 uv;in vec4 colour;flat in float kind;out vec4 pixel;
 void main(){
  vec4 a=kind<1.5?texture(animalAtlas,uv):vec4(1.);
  if(a.a<.42)discard;
  if(colour.a<.999){ivec2 p=ivec2(gl_FragCoord.xy);int x=(p.x&3),y=(p.y&3);
   float t=(float(4*(2*((x^y)&1)+(y&1))+2*(((x^y)>>1)&1)+(y>>1))+.5)/16.;
   if(t>colour.a)discard;}
  pixel=vec4(a.rgb*colour.rgb,1.);
 }`);
  const tex=gl.createTexture(),vao=gl.createVertexArray(),vbo=gl.createBuffer(),values=new Float32Array(10*6*12+10*6*60),pixels=decode();
  gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,SIZE,SIZE,0,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);gl.bindTexture(gl.TEXTURE_2D,restore);
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbo);gl.bufferData(gl.ARRAY_BUFFER,values.byteLength,gl.DYNAMIC_DRAW);
  for(let i=0;i<3;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,i===2?4:3,gl.FLOAT,false,40,i*12);}
  const stage=course.world?null:stageRoots(course,earth,grove,groups),world=course.world;let last='',actors=[],fans=[],n=0;
  function put(x,y,z,u,v,kind,r,g,b,a){values[n++]=x;values[n++]=y;values[n++]=z;values[n++]=u;values[n++]=v;values[n++]=kind;values[n++]=r;values[n++]=g;values[n++]=b;values[n++]=a;}
  function quad(a,b,c,d,uv,kind,t){const v=[a,b,c,a,c,d],s=[uv[0],uv[1],uv[2],uv[0],uv[2],uv[3]];for(let j=0;j<6;j++)put(v[j][0],v[j][1],v[j][2],s[j][0],s[j][1],kind,...t);}
  const blank=[[0,0],[0,0],[0,0],[0,0]];
  function nearby(x,y){const a=Math.floor(x/64),b=Math.floor(y/64),id=a+','+b;if(last===id)return;last=id;actors=world?worldRoots(world,a,b):[];fans=[];
   if(stage)for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){let key=(a+dx)+','+(b+dy);actors.push(...(stage.roots.get(key)||[]));fans.push(...(stage.flags.get(key)||[]));}
   const sort=(a,b)=>(a.x-x)**2+(a.y-y)**2-(b.x-x)**2-(b.y-y)**2;actors.sort(sort);fans.sort(sort);actors.length=Math.min(12,actors.length);fans.length=Math.min(5,fans.length);
  }
  return x=>{
   const w=x.weather,eye=x.eye;if(!w)return;nearby(eye[0],eye[1]);n=0;
   const daylight=clamp(w.daylight||0,0,1),light=.20+.80*daylight;
   if(daylight>.26&&w.snow<.55&&w.rain<.75)for(const a of actors){
    const dx=eye[0]-a.x,dy=eye[1]-a.y,d=Math.hypot(dx,dy);if(d<24||d>88)continue;
    const fade=smooth(24,31,d)*(1-smooth(70,88,d))*smooth(.26,.43,daylight);if(fade<.035)continue;
    // Real model renders select the nearest of eight authored viewing angles.
    const view=Math.atan2(dy,dx),k=((Math.round((view-a.heading)/Math.PI*4)%8)+8)%8,col=k%4,row=a.species*2+Math.floor(k/4);
    const h=(a.species===0?1.9:2.25)*a.scale,rx=-dy/d*h*.5,ry=dx/d*h*.5,z=a.z-h*(1.-488/512)-.008,top=z+h;
    const u0=(col*CELL+.5)/SIZE,u1=((col+1)*CELL-.5)/SIZE,v0=(row*CELL+.5)/SIZE,v1=((row+1)*CELL-.5)/SIZE;
    quad([a.x-rx,a.y-ry,z],[a.x+rx,a.y+ry,z],[a.x+rx,a.y+ry,top],[a.x-rx,a.y-ry,top],[[u0,v1],[u1,v1],[u1,v0],[u0,v0]],a.species,[light,light*.99,light*.96,fade]);
   }
   // Small actual cloth triangles held next to selected crowd card. One
   // submission shared with animals; wave phase tied to the fixed anchor.
   for(const a of fans){
    const dx=eye[0]-a.x,dy=eye[1]-a.y,d=Math.hypot(dx,dy);if(d<7||d>52)continue;
    const fade=smooth(7,11,d)*(1-smooth(40,52,d)),sx=-dy/d,sy=dx/d,z=a.z+.95;
    const bx=a.x+sx*.48,by=a.y+sy*.48,ht=2.16;
    quad([bx-sx*.014,by-sy*.014,z],[bx+sx*.014,by+sy*.014,z],[bx+sx*.014,by+sy*.014,a.z+ht],[bx-sx*.014,by-sy*.014,a.z+ht],blank,2,[.45*light,.38*light,.26*light,fade]);
    const colours=a.seed<.33?[[.86,.12,.10],[.94,.92,.81],[.86,.12,.10]]:a.seed<.66?[[.14,.32,.76],[.94,.94,.91],[.86,.16,.11]]:[[.18,.50,.23],[.94,.92,.82],[.18,.50,.23]];
    for(let j=0;j<3;j++){
     const c=colours[j].map(v=>v*light),y0=j/3,y1=(j+1)/3;
     for(let strip=0;strip<4;strip++){
      function pos(u,v){const wiggle=.13*u*Math.sin(x.t*3.4+a.seed*18+u*5.);return [bx+sx*u*.67+dx/d*wiggle,by+sy*u*.67+dy/d*wiggle,a.z+ht-.42*v-.055*u*u];}
      const u=strip/4,v=(strip+1)/4;
      quad(pos(u,y0),pos(v,y0),pos(v,y1),pos(u,y1),blank,2,[...c,fade]);
     }
    }
   }
   if(!n)return;
   gl.useProgram(program.p);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbo);gl.bufferSubData(gl.ARRAY_BUFFER,0,values,0,n);
   gl.uniformMatrix4fv(program.u.vp,false,x.world);gl.uniform1i(program.u.animalAtlas,unit);
   gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,tex);gl.drawArrays(gl.TRIANGLES,0,n/10);gl.bindTexture(gl.TEXTURE_2D,restore);
  };
 }
 return {create,decode,stageRoots,worldRoots};
})();
