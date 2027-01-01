/* Poly Haven Mountainside, Dario Barresi (Photography), Rico Cilliers (Processing), CC0.
   Real photographed rock geometry, not a scan of Monte Lerno itself. UV-preserving
   Blender decimation and ground seam fit, no invented replacement mesh or physics. */
function rallyPhotoAnchorV124(gl,compile,course,unit,restore){
 if(course.stage?.id!=='monte-lerno'||!restore||unit<0)return ()=>{};
 const vb='__VERTS__',ib='__IDX__',tb='__TEX__';
 const p=compile('CC0 photographed rock face V124',`#version 300 es
 precision highp float;layout(location=0)in vec3 pos;layout(location=1)in vec3 norm;layout(location=2)in vec2 coord;
 uniform mat4 vp;out vec3 P,n;out vec2 uv;void main(){P=pos;n=norm;uv=coord;gl_Position=vp*vec4(pos,1.);}`,`#version 300 es
 precision highp float;uniform sampler2D photo;uniform vec3 eyePos,sun,ambient,key,air;uniform float fog,wet,fade;
 in vec3 P,n;in vec2 uv;out vec4 pixel;
 void main(){vec3 normal=normalize(n),base=texture(photo,uv).rgb;
 // Keep the source colour from being lifted twice by the final scene tonemap.
 base=pow(base,vec3(1.65));
 float direct=max(0.,dot(normal,sun))/max(.57,sun.z);
 vec3 light=ambient+key*.32*min(1.35,direct);base*=sqrt(max(light,vec3(0.)))*(1.-.20*wet);
 float dist=length(P-eyePos),haze=1.-exp(-dist*(.00015+.0025*fog));
 if(fade<.999){ivec2 xy=ivec2(gl_FragCoord.xy)&ivec2(3);float thresh=float((xy.x*5+xy.y*3)&15)/16.;if(thresh>fade)discard;}
 pixel=vec4(sqrt(mix(base*base,air*air,haze*.62)),1.);}`);
 const v=decodeRallyBytes(vb),i=decodeRallyBytes(ib),tx=decodeRallyBytes(tb);const rgba=new Uint8Array(512*512*4);
 for(let j=0;j<512*512;j++){let k=tx[j+768]*3;rgba[j*4]=tx[k];rgba[j*4+1]=tx[k+1];rgba[j*4+2]=tx[k+2];rgba[j*4+3]=255;}
 const vao=gl.createVertexArray(),vertices=gl.createBuffer(),indices=gl.createBuffer(),tex=gl.createTexture();
 gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vertices);gl.bufferData(gl.ARRAY_BUFFER,v,gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,32,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.FLOAT,false,32,12);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,2,gl.FLOAT,false,32,24);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,i,gl.STATIC_DRAW);gl.bindVertexArray(null);
 gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,tex);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,512,512,0,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);gl.bindTexture(gl.TEXTURE_2D,restore);
 const frustum=new Float64Array(24);return x=>{const w=x.weather,eye=x.eye;if(!w||!eye)return;const dist=Math.hypot(eye[0]-189.94608,eye[1]-416.20643,eye[2]-18.0);if(dist>120)return;
 const planes=RallyStage.landscapePlanes(x.world,frustum,1);if(planes){for(let j=0;j<24;j+=4){if(planes[j]*189.94608+planes[j+1]*416.20643+planes[j+2]*18+planes[j+3]<-10*Math.hypot(planes[j],planes[j+1],planes[j+2]))return;}}
 const fade=Math.min(1,(120-dist)/18);
 gl.useProgram(p.p);gl.bindVertexArray(vao);gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(p.u.photo,unit);gl.uniformMatrix4fv(p.u.vp,false,x.world);gl.uniform3f(p.u.eyePos,eye[0],eye[1],eye[2]);
 gl.uniform3f(p.u.sun,...(w.lightDir||w.sun||[-.35,.22,.91]));gl.uniform3f(p.u.ambient,...(w.ambient||[.42,.46,.52]));gl.uniform3f(p.u.key,...(w.key||[.57,.52,.45]));gl.uniform3f(p.u.air,...(w.air||[.50,.58,.62]));gl.uniform1f(p.u.fog,w.fog||0);gl.uniform1f(p.u.wet,w.wetness||0);gl.uniform1f(p.u.fade,fade);gl.drawElements(gl.TRIANGLES,i.length/2,gl.UNSIGNED_SHORT,0);gl.bindTexture(gl.TEXTURE_2D,restore);};
}
