const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert');
const src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8'), old=fs.readFileSync(process.argv[3]||'dist/rally-03629d7e7d58abd2.js','utf8');
const slice=(s,a,b)=>{let pos=s.indexOf(a),end=s.indexOf(b,pos);if(pos<0||end<0)throw Error(a);return s.slice(pos,end)};
const stage=slice(src,'const RallyStageWeatherV124=','\n})();')+'\n})();';
const helpers=slice(src,'function rallyPrecipV136','function rallyAirWeatherV80');
const lamp=slice(src,'const rallyWxLampShaderV85=','function rallyWxLampV85');
const particleSrc=slice(src,'const RallyRainParticlesV115=','// RALLY_RAIN_PARTICLES_V115_END');
const renderers=['function rallyAirWeatherV80','function rallyAirWeather('].map(a=>{
 let s=src.slice(src.indexOf(a)); return s.slice(0,s.indexOf('return {draw,stats};')+'return {draw,stats};'.length)+'\n}';
})
const shader=(s,a,b)=>slice(s,a,b).slice(a.length);
const glass=shader(src,'var Bs=`','`;var zs='), oldGlass=shader(old,'var Bs=`','`;var zs=');
const world=slice(src,'globalThis.RallyWorldOptics=','\n})();')+'\n})();';
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:800,height:600}});
 let result=await p.evaluate(({stage,helpers,lamp,particleSrc,renderers,glass,oldGlass,world})=>{
  const pre=stage+'\n'+helpers+'\n'+lamp+'\n'+particleSrc.replace('const RallyRainParticlesV115=','globalThis.RallyRainParticlesV115=')+'\n';
  const precip=Function(pre+'return rallyPrecipV136;')();
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
  let cases=0;
  for(let typ of ['fir','wal','fin','por','swe','alp','ger','sar']) for(let t of [0,30,70,180,360]){
   let q=precip({t},{typ}),zero=precip({t,weather:{rain:0,snow:0}},{typ});
   assert(q.rain>=0&&q.rain<=1&&q.snow>=0&&q.snow<=1,'finite');
   assert(zero.rain===0&&zero.snow===0,'explicit dry');
   assert(precip({t,weather:{rain:.37,snow:.16}},{typ}).rain===.37,'live rain'); cases+=3;
  }
  assert(precip({weather:{rain:0}},undefined).rain===0,'dry world');
  const cvs=document.createElement('canvas');cvs.width=640;cvs.height=480;const gl=cvs.getContext('webgl2',{preserveDrawingBuffer:true});
  assert(gl,'webgl2');const compile=(kind,code)=>{let sh=gl.createShader(kind);gl.shaderSource(sh,code);gl.compileShader(sh);assert(gl.getShaderParameter(sh,gl.COMPILE_STATUS),gl.getShaderInfoLog(sh));return sh};
  const prog=(vs,fs)=>{let x=gl.createProgram();gl.attachShader(x,compile(gl.VERTEX_SHADER,vs));gl.attachShader(x,compile(gl.FRAGMENT_SHADER,fs));gl.linkProgram(x);assert(gl.getProgramParameter(x,gl.LINK_STATUS),gl.getProgramInfoLog(x));return x};
  const v=`#version 300 es
 precision highp float;out vec2 uv;void main(){uv=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));gl_Position=vec4(uv*2.-1.,0.,1.);}`;
  Function(world)();let shaded=globalThis.RallyWorldOptics.shade('Windscreen',glass);
  for(let f of [glass,shaded])for(let hdr of [false,true])prog(v,hdr?f.replace('#version 300 es','#version 300 es\n#define RALLY_HDR 1'):f);
  // Parse the actual emitted shaders and verify native linkage.
  for(let r of renderers){
    let vs=r.match(/const vs=`([\s\S]+?)`\.replace\('idToFloat','([^']+)'\)/), fs=r.match(/const fs=`([\s\S]+?)`;/);
    let lampCode=Function(lamp+'return rallyWxLampShaderV85;')();
    const code=vs[1].replace('${rallyWxLampShaderV85}',lampCode).replace('idToFloat',vs[2]);
    prog(code,fs[1]);
  }
  // Verify the real rain fragment radial support and no elongated tail visually
  // on native GL, comparing the complete vertex/fragment pair (single drop).
  let r=renderers[0];let vs=r.match(/const vs=`([\s\S]+?)`\.replace\('idToFloat','([^']+)'\)/), fs=r.match(/const fs=`([\s\S]+?)`;/);
  let lampCode=Function(lamp+'return rallyWxLampShaderV85;')();
  let pr=prog(vs[1].replace('${rallyWxLampShaderV85}',lampCode).replace('idToFloat',vs[2]),fs[1]);
  gl.useProgram(pr); const mat=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);const u=n=>gl.getUniformLocation(pr,n);
  gl.uniformMatrix4fv(u('vp'),false,mat);gl.uniformMatrix4fv(u('prevVP'),false,mat);gl.uniform4f(u('airCounts'),1,0,0,1);
  gl.uniform4f(u('viewportTime'),640,480,1/60,0);gl.uniform4f(u('rwWxLampPos'),0,0,0,0);
  let vao=gl.createVertexArray();gl.bindVertexArray(vao);let buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,0,3.2,20,-30,-9,1]),gl.STATIC_DRAW);
  for(let j=0;j<2;j++){gl.enableVertexAttribArray(j);gl.vertexAttribPointer(j,4,gl.FLOAT,false,32,j*16);gl.vertexAttribDivisor(j,1)}
  gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,1);let pixels=new Uint8Array(640*480*4);gl.readPixels(0,0,640,480,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  let xs=[],ys=[];for(let y=0;y<480;y++)for(let x=0;x<640;x++)if(pixels[(y*640+x)*4+3]>3){xs.push(x);ys.push(y)}
  assert(xs.length>0,'native rendered pixels');assert(Math.max(...xs)-Math.min(...xs)<=6&&Math.max(...ys)-Math.min(...ys)<=6,'round compact drop under wind');
  document.body.append(cvs);
  return {cases,linkedPrograms:7,dropPixels:xs.length,width:Math.max(...xs)-Math.min(...xs)+1,height:Math.max(...ys)-Math.min(...ys)+1,glError:gl.getError()};
 },{stage,helpers,lamp,particleSrc,renderers,glass,oldGlass,world});
 console.log(result);await p.screenshot({path:'shader-test.png'});await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
