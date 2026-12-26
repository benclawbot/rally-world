/* 96 fixed near-camera dust/grit slots, same curved flow and near-road
 * terrain plane. No collision/destruction, no work outside the storm. */
globalThis.RallyExtremeTornadoV81.createParticles=function(gl,world){
 const N=96,S=12,P=new Float64Array(N*S),out=new Float32Array(N*12),flow=new Float64Array(6),stats={instances:0,draws:0,peak:0,uploadBytes:0,steps:0};
 let prev=-Infinity,lastGround=-Infinity,x0=0,z0=0,y0=0,sx=0,sz=0,serial=0;
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),hash=x=>{let y=Math.sin(x*12.9898+72.638)*43758.5453;return y-Math.floor(y);};
 const vs=`#version 300 es
 precision highp float;
 layout(location=0) in vec4 center;layout(location=1) in vec4 motion;layout(location=2) in vec4 kind;
 uniform mat4 vp,inv;out vec2 uv;flat out vec4 look;
 void main(){vec2 p=vec2(float(gl_VertexID&1),float(gl_VertexID>>1))*2.-1.;vec3 dx=normalize(inv[0].xyz),dy=normalize(inv[1].xyz);
  vec2 speed=vec2(dot(dx,motion.xyz),dot(dy,motion.xyz));float a=atan(speed.y,speed.x)+kind.w;
  vec2 axis=vec2(cos(a),sin(a)),normal=vec2(-axis.y,axis.x),v=axis*p.x*(kind.x>.5?1.35:1.12)+normal*p.y;
  gl_Position=vp*vec4(center.xyz+center.w*(dx*v.x+dy*v.y),1.);uv=p;look=vec4(kind.x,motion.w,kind.y,kind.z);}
 `;
 const fs=`#version 300 es
 precision highp float;in vec2 uv;flat in vec4 look;out vec4 pixel;
 void main(){float r=length(uv),alpha;if(look.x<.5){float a=sin(uv.x*6.1+look.z*14.)*sin(uv.y*7.4+look.z*11.);alpha=look.y*(1.-smoothstep(.13,1.,r+.11*a))*(.77+.19*a);pixel=vec4(vec3(.59,.52,.42)*look.w,alpha);}
  else{float edge=max(abs(uv.x+.17*uv.y)+.32*abs(uv.y),abs(uv.y-.24*uv.x)+.18*abs(uv.x));alpha=look.y*(1.-smoothstep(.72,1.,edge));pixel=vec4(vec3(.39,.35,.28)*look.w*(.58+.42*smoothstep(-.55,.62,uv.x)),alpha);}if(pixel.a<.008)discard;}
 `;
 let program,vao,vbo,vp,inv,ready=false;
 function compile(k,src){const sh=gl.createShader(k);gl.shaderSource(sh,src);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh;}
 try{const v=compile(gl.VERTEX_SHADER,vs),f=compile(gl.FRAGMENT_SHADER,fs);program=gl.createProgram();gl.attachShader(program,v);gl.attachShader(program,f);gl.linkProgram(program);gl.deleteShader(v);gl.deleteShader(f);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));vp=gl.getUniformLocation(program,'vp');inv=gl.getUniformLocation(program,'inv');
 vao=gl.createVertexArray();vbo=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbo);gl.bufferData(gl.ARRAY_BUFFER,out.byteLength,gl.DYNAMIC_DRAW);for(let i=0;i<3;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,48,16*i);gl.vertexAttribDivisor(i,1);}gl.bindVertexArray(null);ready=true;}catch(err){if(program)gl.deleteProgram(program);if(vao)gl.deleteVertexArray(vao);if(vbo)gl.deleteBuffer(vbo);console.warn('Tornado local particles unavailable',err);}
 function ground(x,z){return y0+clamp((x-x0)*sx+(z-z0)*sz,-15,15);}
 function terrain(frame,time){const eye=frame.eye,x=eye[0],z=eye[1],h=world?.terrainHeight;if(time-lastGround<.3&&Math.hypot(x-x0,z-z0)<12)return;x0=x;z0=z;if(h){y0=h(x,z);sx=clamp((h(x+12,z)-h(x-12,z))/24,-.6,.6);sz=clamp((h(x,z+12)-h(x,z-12))/24,-.6,.6);}else{y0=eye[2]-2;sx=sz=0;}lastGround=time;}
 function spawn(o,frame,event,time){
  const n=(++serial)*17.113+Math.floor(time*6)*7.73,a=hash(n+1)*Math.PI*2,r=8+43*hash(n+2),x=frame.eye[0]+Math.cos(a)*r,z=frame.eye[1]+Math.sin(a)*r,k=hash(n+4)>.78?1:0;
  P[o]=x;P[o+1]=z;P[o+2]=ground(x,z)+(.25+hash(n+3)*(k?.7:2.8));globalThis.RallyExtremeTornadoV81.velocity(event,x,z,event.base+P[o+2]-ground(x,z),flow);
  P[o+3]=flow[0]*.66;P[o+4]=flow[1]*.66;P[o+5]=Math.max(.6,flow[2]*.80)+hash(n+8)*1.1;P[o+6]=2.4+hash(n+5)*2.3;P[o+7]=0;P[o+8]=k;P[o+9]=k?.027+hash(n+6)*.055:.09+hash(n+6)*.22;P[o+10]=hash(n+7);P[o+11]=n;
 }
 function draw(frame,cut,width,height){
  const e=frame.weather?.extreme?.tornado,local=e?.local??0;if(!ready||!(local>.025&&e.strength>.005)||!frame.eye||!frame.world||!frame.inv){stats.instances=stats.uploadBytes=0;prev=-Infinity;return;}
  const time=frame.weather.elapsed??frame.t,delta=time-prev;
  if(!Number.isFinite(delta)||delta<0||delta>.65||frame.replayReset){P.fill(0);serial=0;lastGround=-Infinity;}
  const dt=Number.isFinite(delta)&&delta>0&&delta<.65?Math.min(.1,delta):0;prev=time;terrain(frame,time);
  const target=Math.min(N,Math.max(6,Math.round(N*local))),wet=clamp(frame.weather.wetness||0,0,1),light=clamp(frame.weather.daylight??.8,.13,1);let births=0,count=0;
  for(let i=0;i<N;i++){const o=i*S;let life=P[o+6],age=P[o+7];if(i>=target){P[o+6]=0;continue;}if(!(life>0)||age>=life){if(births>=5)continue;spawn(o,frame,e,time);births++;life=P[o+6];age=0;}
   let x=P[o],z=P[o+1],y=P[o+2],height=Math.max(0,y-ground(x,z)),k=P[o+8];
   if(dt>0){const p=P[o+10],m=1-Math.exp(-dt*(k?2.4:5.1));globalThis.RallyExtremeTornadoV81.velocity(e,x,z,e.base+height,flow);const eddy=1.4*Math.sin(time*1.1+P[o+11]*.63)*(1-p);
    P[o+3]+=(flow[0]+eddy-P[o+3])*m;P[o+4]+=(flow[1]-eddy*.54-P[o+4])*m;P[o+5]+=(flow[2]+(k?0:.8)-P[o+5])*m-(k?3.8:.43)*dt;
    x+=P[o+3]*dt;z+=P[o+4]*dt;y+=P[o+5]*dt;const g=ground(x,z);if(y<g+.035){y=g+.035;P[o+5]=k?Math.max(0,-P[o+5]*.2):.45;if(k&&age>.5)age=life;}
    P[o]=x;P[o+1]=z;P[o+2]=y;age+=dt;P[o+7]=age;stats.steps++;}
   if(age>=life)continue;
   const distance=Math.hypot(x-frame.eye[0],z-frame.eye[1],y-frame.eye[2]);if(distance<1.7||distance>83){if(distance>105)P[o+6]=0;continue;}
   const fade=clamp((distance-1.7)*.62,0,1)*clamp((83-distance)*.055,0,1)*clamp(age*7,0,1)*clamp((life-age)*2,0,1),alpha=fade*(k?.58:.21)*(1-wet*(k?.2:.65)),r=P[o+9]*(k?1:1+age*.22);if(alpha<.012)continue;
   const b=count*12;out[b]=x;out[b+1]=z;out[b+2]=y;out[b+3]=r;out[b+4]=P[o+3];out[b+5]=P[o+4];out[b+6]=P[o+5];out[b+7]=alpha;out[b+8]=k;out[b+9]=P[o+10];out[b+10]=light;out[b+11]=P[o+10]*6.283+age*3;count++;}
  stats.instances=count;stats.peak=Math.max(stats.peak,count);stats.uploadBytes=count*48;if(!count)return;
  gl.useProgram(program);gl.uniformMatrix4fv(vp,false,frame.world);gl.uniformMatrix4fv(inv,false,frame.inv);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbo);gl.bufferSubData(gl.ARRAY_BUFFER,0,out,0,count*12);
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,count);stats.draws++;gl.depthMask(true);gl.disable(gl.BLEND);
 }
 return {draw,stats};
};
