/* RALLY_FAR_TERRAIN_V130 — world-anchored geometry from the existing authoritative
 * 64 m DEM, painted once behind opaque near geometry. No new texture unit,
 * depth target, terrain physics, or asynchronous geometry request. */
const RallyFarTerrainV130=(()=>{
 const NX=505,NZ=287,STEP=64,OX=-16128,OZ=-9152;
 // A 16-cell block is 1024 m. Tile index order is immutable in the four
 // quadrants. Every ray from the viewer advances monotonically in each grid
 // axis; sort tiles by descending Manhattan distance, then rows/cells
 // away-to-near. The actual background pass deliberately retains no depth.
 function terrain(data){
  const verts=new Float32Array(NX*NZ*7),h=new Float32Array(NX*NZ),facies=new Uint8Array(NX*NZ*4),rawFacies=globalThis.WorldRender.farFaciesV130();
  for(let i=0;i<h.length;i++)h[i]=(data[i*3]+256*data[i*3+1])*.25-256;
  for(let z=0;z<NZ;z++)for(let x=0;x<NX;x++){
   const i=z*NX+x,k=i*7,l=h[i-(x>0?1:0)],r=h[i+(x<NX-1?1:0)],a=h[i-(z>0?NX:0)],b=h[i+(z<NZ-1?NX:0)];
   const sx=(l-r)/(STEP*(x>0&&x<NX-1?2:1)),sy=(a-b)/(STEP*(z>0&&z<NZ-1?2:1));
   const n=1/Math.hypot(sx,sy,1);
   verts[k]=OX+x*STEP;verts[k+1]=OZ+z*STEP;verts[k+2]=h[i];verts[k+3]=sx*n;verts[k+4]=sy*n;verts[k+5]=n;verts[k+6]=data[i*3+2]/255;
   // Existing V65 physical watershed fields on the same 64m lattice.
   // Climate, wetness, mineral exposure and runoff feed real facies.
   facies[i*4]=data[i*3+2];facies[i*4+1]=(rawFacies[i*2]>>4)*17;facies[i*4+2]=(rawFacies[i*2+1]>>4)*17;facies[i*4+3]=(rawFacies[i*2]&15)*17;
  }
  // Static error-controlled 128 m cells on gentle terrain; all sharp
  // crests keep the true 64 m faces. No camera-dependent LOD boundaries.
  // Coarse/fine blocks share the exact same boundary midpoints.
  const X0=2,Z0=3,BX=250,BZ=140,coarse=new Uint8Array(BX*BZ),maxError=6.0;
  const blockId=(x,z)=>((z-Z0)/2)*BX+(x-X0)/2;
  let coarseCount=0;
  for(let z=3;z<283;z+=2)for(let x=2;x<502;x+=2){
   const q=z*NX+x,a=h[q],b=h[q+2],c=h[q+2*NX+2],d=h[q+2*NX];
   const err=Math.max(Math.abs(h[q+1]-(a+b)*.5),Math.abs(h[q+NX+2]-(b+c)*.5),Math.abs(h[q+2*NX+1]-(c+d)*.5),Math.abs(h[q+NX]-(d+a)*.5),Math.abs(h[q+NX+1]-(a+c)*.5));
   if(err<=maxError){coarse[blockId(x,z)]=1;coarseCount++;}
  }
  const isFine=(x,z)=>x<2||x>=502||z<3||z>=283||!coarse[blockId(x,z)];
  function appendBlock(out,x,z,orientation){
   const q=z*NX+x;
   if(!coarse[blockId(x,z)]){
    const sx=orientation&1?1:-1,sz=orientation&2?1:-1;
    for(let j=0;j<2;j++)for(let i=0;i<2;i++){
     const k=(z+(sz>0?j:1-j))*NX+x+(sx>0?i:1-i);
     out.push(k,k+1,k+NX+1,k,k+NX+1,k+NX);
    }return;
   }
   // Coarse centers retain authentic heights. Include each midpoint when
   // the neighboring block retains its fine triangles. This makes every
   // shared edge identical, including across adjacent terrain tiles.
   const poly=[q];
   if(isFine(x,z-2))poly.push(q+1);poly.push(q+2);
   if(isFine(x+2,z))poly.push(q+NX+2);poly.push(q+2*NX+2);
   if(isFine(x,z+2))poly.push(q+2*NX+1);poly.push(q+2*NX);
   if(isFine(x-2,z))poly.push(q+NX);
   const center=q+NX+1;
   for(let i=0;i<poly.length;i++)out.push(center,poly[i],poly[(i+1)%poly.length]);
  }
  const tiles=[],block=16;let count=0;
  for(let z=3;z<283;z+=block)for(let x=2;x<502;x+=block){
   const X=Math.min(x+block,502),Z=Math.min(z+block,283);let low=Infinity,high=-Infinity;
   for(let i=z;i<=Z;i++)for(let j=x;j<=X;j++){const q=h[i*NX+j];low=Math.min(low,q);high=Math.max(high,q)}
   const bounds=[OX+x*STEP,OZ+z*STEP,low,OX+X*STEP,OZ+Z*STEP,high],idx=[];
   for(let orientation=0;orientation<4;orientation++){
    const out=[],dx=orientation&1?1:-1,dz=orientation&2?1:-1;
    for(let j=0;j<(Z-z)/2;j++)for(let i=0;i<(X-x)/2;i++){
     const gx=dx>0?x+2*i:X-2-2*i,gz=dz>0?z+2*j:Z-2-2*j;appendBlock(out,gx,gz,orientation);
    }idx.push(Uint32Array.from(out));
   }
   const len=idx[0].length;
   tiles.push({x,z,X,Z,tx:(x-2)/16,tz:(z-3)/16,bounds,idx,cx:(bounds[0]+bounds[3])*.5,cz:(bounds[1]+bounds[4])*.5,n:len});count+=len;
  }
  return{verts,facies,tiles,count,coarse,coarseCount,appendBlock,maxError};
 }
 function make(gl,compile,getData,small,hdr){
  const p=compile("Far terrain V130",`#version 300 es
precision highp float;
layout(location=0)in vec3 pos;
layout(location=1)in vec3 smoothN;
layout(location=2)in vec4 climateFacies;
uniform mat4 vp;
out vec3 P,N;
out vec4 landFacies;
void main(){P=pos;N=smoothN;landFacies=climateFacies;gl_Position=vp*vec4(pos,1.);gl_Position.z=gl_Position.w;}`,
   `#version 300 es
precision highp float;
in vec3 P,N;in vec4 landFacies;
uniform vec4 eye,farSpan,worldLight,worldAmbient,worldKey,worldAir,worldSky,worldWeather,worldRad;
uniform sampler2D roadScan;
out vec4 pixel;
// Use original scanned material chart at stable world-metric coordinates.
// Older 3072 and full-resolution 6144 atlases use their original chart sizes.
vec3 farScan(vec2 uv,int tile){
 vec2 atlas=vec2(textureSize(roadScan,0)),cell=vec2(float(tile%6),float(tile/6));
 float width=atlas.x>4000.?1024.:512.,border=atlas.x>4000.?12.:8.;
 // High-resolution V119 chart retains 512px entries after the first row.
 vec2 origin=cell*width+border;float span=width-2.*border;
 // The far materials (stone and dirt) are unchanged 496px cells in V119.
 if(atlas.x>4000.){
  if(tile==8){origin=vec2(2088.,1048.);span=496.;}
  else if(tile==9){origin=vec2(2600.,1048.);span=496.;}
  else if(tile==5){origin=vec2(1560.,1048.);span=496.;}
 }
 vec2 gx=dFdx(uv),gy=dFdy(uv);float footprint=max(length(gx),length(gy));
 origin+=8.;span-=16.;vec2 q=(origin+fract(uv)*span)/atlas;
 float k=min(1.,.018/max(.001,footprint));
 vec3 scanned=textureGrad(roadScan,q,gx*span/atlas*k,gy*span/atlas*k).rgb;
 vec3 mean=tile==8?vec3(.43,.36,.27):vec3(.43,.40,.36);
 return mix(scanned,mean,smoothstep(.045,.18,footprint));
}
void main(){
 float d=length(P.xy-eye.xy);if(d<farSpan.x||d>farSpan.y)discard;
 vec3 n=normalize(N);
 // Geometric normal exposes actual stream-cut facets. Retain some vertex
 // normals so the 64m terrain topology does not look like a faceted toy.
 vec3 face=normalize(cross(dFdx(P),dFdy(P)));if(face.z<0.)face=-face;
 n=normalize(mix(n,face,.48));
 float slope=length(n.xy)/max(.10,n.z);
 float landClimate=landFacies.x,pWet=landFacies.y,pRock=landFacies.z,pFlow=landFacies.w;
 float snowClimate=1.-smoothstep(.14,.40,landClimate),dry=smoothstep(.55,.94,landClimate);
 // Snow collects on broad upper shelves, not every visible slope. Actual
 // terrain gradient exposes bare rock on cut faces and steeper shoulders.
 float bare=max(smoothstep(.10,.42,slope),.78*smoothstep(.20,.72,.80*pRock+.20*pFlow));
 float snow=snowClimate*(.28+.72*smoothstep(810.,1270.,P.z))*(1.-.87*bare);
 // Aerial photographs at 180–340 metre repeat scale. World coordinates and
 // steep slope projections avoid screen-painting or radial texture streaks.
 vec2 q=P.xy*mat2(.88,.47,-.47,.88);
 vec3 earth=farScan(q*.0031,8),stone=farScan((q+vec2(P.z*.58,-P.z*.31))*.0047,9);
 float soilLum=dot(earth,vec3(.24,.64,.12)),stoneLum=dot(stone,vec3(.24,.64,.12));
 vec3 meadow=mix(vec3(.21,.33,.11),vec3(.36,.40,.18),smoothstep(.23,.63,soilLum));
 float canopy=(1.-bare)*(1.-dry)*(1.-snow)*smoothstep(.18,.61,pWet+.24*(1.-bare));
 vec3 forest=mix(vec3(.06,.145,.057),vec3(.15,.29,.095),smoothstep(.20,.70,soilLum));
 vec3 grass=mix(meadow,forest,canopy)*mix(.83,1.16,smoothstep(.22,.66,soilLum));
 vec3 rock=mix(vec3(.15,.18,.19),vec3(.53,.42,.31),smoothstep(.18,.72,stoneLum));
 vec3 land=mix(grass,rock,max(bare,.32*snowClimate));land=mix(land,vec3(.49,.37,.22)*mix(.82,1.25,soilLum),dry*.78);
 land=mix(land,vec3(.66,.72,.75)*mix(.80,1.14,stoneLum),snow);
 float key=max(0.,dot(n,worldLight.xyz)),day=worldSky.x;
 // Actual directional irradiance, not a uniformly tinted vertical profile.
 vec3 flux=worldAmbient.rgb*.41+worldKey.rgb*.72*key;
 vec3 lit=land*sqrt(max(vec3(.003),flux));
 // Actual concave and steep face orientation exposes darker sheltered rock.
 lit*=mix(.66,1.04,smoothstep(.22,.88,n.z));
 float alt=max(0.,(P.z+eye.z)*.5),high=1./(1.+alt/1800.);
 // Clear alpine visibility keeps valleys separated. Rain/fog still force
 // the SAME strong aerosol term rather than an unrealistic clear horizon.
 float clear=1.-smoothstep(.30,.88,worldWeather.x);
 float sigma=mix(.000036,.00025,1.-clear)*(.74+.26*high)+.00215*worldWeather.y+.0026*worldWeather.z+.018*worldSky.z;
 float trans=exp(-length(P-eye.xyz)*sigma);
 // Match the display-referred remote vegetation and mountain albedo to
 // the existing actual near terrain exposure. In clear weather, use a
 // darker blue aerial component, not a white fog layer; severe fog and
 // rain retain the original full-strength airlight.
 float openSky=clear*(1.-smoothstep(.002,.10,worldWeather.y+worldWeather.z+worldSky.z));
 vec3 remoteAir=worldAir.rgb*mix(vec3(1.),vec3(.43,.58,.78),openSky);
 lit*=mix(1.,.76,openSky);
 vec3 col=sqrt(mix(remoteAir*remoteAir,lit*lit,trans));
 // This bespoke background shader returns calibrated scene-linear values.
 // HDR frameTex receives them verbatim; the RGBA8 branch feeds the shared
 // filmic lens, which decodes its display-shaped RGB with pow(2.2). Encode
 // only SDR here so both lens paths receive the same scene-linear light.
 pixel=vec4(${hdr?'col':'pow(max(col,vec3(0.)),vec3(1./2.2))'},1.);
}`);
  let mesh=null,vao=null,ib=null,uploaded=null,lastKey="",lastCount=0,plane=new Float64Array(24);
  function init(){
   mesh=terrain(getData());vao=gl.createVertexArray();ib=gl.createBuffer();const vb=gl.createBuffer();
   gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,mesh.verts,gl.STATIC_DRAW);
   for(const [i,n,off] of [[0,3,0],[1,3,12]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,28,off);}
   const fb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,fb);gl.bufferData(gl.ARRAY_BUFFER,mesh.facies,gl.STATIC_DRAW);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,4,gl.UNSIGNED_BYTE,true,4,0);
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,mesh.count*4,gl.DYNAMIC_DRAW);uploaded=new Uint32Array(mesh.count);gl.bindVertexArray(null);
  }
  function draw(frame,matrix,range){
   if(!mesh)init();const e=frame.eye,near=range-460,max=18000,sel=[],eyeCellX=Math.floor((e[0]-OX)/STEP),eyeCellZ=Math.floor((e[1]-OZ)/STEP),eyeTileX=Math.floor((eyeCellX-2)/16),eyeTileZ=Math.floor((eyeCellZ-3)/16);
   // Frustum only lateral/vertical planes. Ignore original near/far planes:
   // background geometry has its own far reveal, not the 4096m near clip.
   RallyStage.landscapePlanes(matrix,plane,120);
   for(let i=0;i<mesh.tiles.length;i++){
    const tile=mesh.tiles[i],b=tile.bounds,dx=Math.max(0,b[0]-e[0],e[0]-b[3]),dy=Math.max(0,b[1]-e[1],e[1]-b[4]);
    const far=Math.hypot(Math.max(Math.abs(b[0]-e[0]),Math.abs(b[3]-e[0])),Math.max(Math.abs(b[1]-e[1]),Math.abs(b[4]-e[1])));
    if(far<near||Math.hypot(dx,dy)>max)continue;
    let ok=true;for(const j of [0,4,12,16]){
     const a=plane[j],c=plane[j+1],z=plane[j+2],q=a*b[a<0?0:3]+c*b[c<0?1:4]+z*b[z<0?2:5]+plane[j+3];if(q<0){ok=false;break;}
    }
    if(!ok)continue;
    const orient=(tile.tx<eyeTileX?1:0)|(tile.tz<eyeTileZ?2:0);
    // Manhattan nearest-corner order preserves painter ordering along a ray
    // crossing cells monotonically away from an eye. Stable tie-break.
    sel.push({tile,i,orient,depth:Math.abs(tile.tx-eyeTileX)+Math.abs(tile.tz-eyeTileZ)});
   }
   sel.sort((a,b)=>b.depth-a.depth||a.i-b.i);
   const key=eyeCellX+':'+eyeCellZ+'|'+sel.map(q=>q.i*4+q.orient).join(',');
   gl.bindVertexArray(vao);
   if(key!==lastKey){lastKey=key;lastCount=0;
    for(const q of sel){
     const m=q.tile;
     if(m.tx!==eyeTileX&&m.tz!==eyeTileZ){const a=m.idx[q.orient];uploaded.set(a,lastCount);lastCount+=a.length;continue;}
     // A tile crossing the eye's horizontal grid axes must render each half
     // away-to-near separately, down to the eye cell. No painter inversion
     // for a ray heading across a centered tile.
     const order=(a,b,c)=>{const z=[];if(c<a){for(let i=b-2;i>=a;i-=2)z.push(i);}else if(c>=b){for(let i=a;i<b;i+=2)z.push(i);}else{const k=a+2*Math.floor((c-a)/2);for(let i=a;i<k;i+=2)z.push(i);for(let i=b-2;i>=k;i-=2)z.push(i);}return z;};
     const xs=order(m.x,m.X,eyeCellX),zs=order(m.z,m.Z,eyeCellZ);
     const scratch=[];for(const z of zs)for(const x of xs){scratch.length=0;const ori=(x+1<eyeCellX?1:0)|(z+1<eyeCellZ?2:0);mesh.appendBlock(scratch,x,z,ori);uploaded.set(scratch,lastCount);lastCount+=scratch.length;}
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);if(lastCount)gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER,0,uploaded.subarray(0,lastCount));
   }
   if(!lastCount)return;
   gl.useProgram(p.p);gl.uniformMatrix4fv(p.u.vp,false,matrix);gl.uniform4f(p.u.eye,e[0],e[1],e[2],0);gl.uniform4f(p.u.farSpan,near,max,0,0);RallyWorldWeather.uniforms(gl,p.u,frame.weather);
   gl.depthFunc(gl.LEQUAL);gl.depthMask(false);
   gl.drawElements(gl.TRIANGLES,lastCount,gl.UNSIGNED_INT,0);
   gl.depthMask(true);gl.depthFunc(gl.LESS);gl.bindVertexArray(null);
  }
  return {draw};
 }
 return {terrain,make};
})();
