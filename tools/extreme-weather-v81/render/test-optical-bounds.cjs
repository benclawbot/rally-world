// Test exact CPU projection function from production prototype with actual
// camera matrices captured by QA; no fake rendered image or hardware claim.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const s=fs.readFileSync('extreme-volume.js','utf8'),a=s.indexOf('function project(m,v,out)'),b=s.indexOf('function allocate(w,h)',a);
assert(a>=0&&b>a);const project=eval('('+s.slice(a,b).trim()+')');
const ctx=vm.createContext({console,location:{search:'?extremeV81=1'},URLSearchParams});
vm.runInContext(fs.readFileSync('../tornado/vortex.js','utf8')+'\n'+fs.readFileSync('../haboob/haboob-field.js','utf8'),ctx);
let seed=1234567,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const files=process.argv.slice(2);if(!files.length)for(const dir of ['../qa/candidate','../qa/candidate-3faf'])if(fs.existsSync(dir))for(const f of fs.readdirSync(dir))if(f.endsWith('-extreme-fixture.json'))files.push(path.join(dir,f));
let fixtures=0,boxes=0,points=0,onScreen=0,rejected=0;
for(const f of files){
 const data=JSON.parse(fs.readFileSync(f,'utf8'));
 for(const row of data.states.slice(0,2)){
  if(!row.weather?.extreme||!row.world)continue;
  const frame={weather:row.weather,world:row.world,eye:row.eye,t:row.state?.props?.t||0};
  // Bounds projection test uses actual event and camera, controlled terrain
  // placeholder. Independent production QA uses real geographic sampling.
  const world={bounds:{minX:-16000,maxX:16000,minZ:-9000,maxZ:9000},terrainHeight:()=>row.weather.extreme.tornado?.base||row.weather.extreme.sandstorm?.base||0};
  const module=data.storm==='tornado'?ctx.RallyExtremeTornadoV81:ctx.RallyExtremeHaboobV81,out=new Float32Array(32);
  if(!module.fill(frame,world,out)||!out[3])continue;fixtures++;
  for(const shift of [[0,0,0],[-6000,0,0],[6000,0,0],[0,-6000,0],[0,6000,0],[0,0,4000],[1000,-1000,0]]){
   let box=out.slice();for(let j=0;j<3;j++){box[j]+=shift[j];box[j+4]+=shift[j];}
   const rect=new Float64Array(4),result=project(row.world,box,rect);boxes++;if(!result)rejected++;
   for(let i=0;i<4096;i++){
    const x=box[0]+rand()*(box[4]-box[0]),y=box[1]+rand()*(box[5]-box[1]),z=box[2]+rand()*(box[6]-box[2]),m=row.world;
    const px=m[0]*x+m[4]*y+m[8]*z+m[12],py=m[1]*x+m[5]*y+m[9]*z+m[13],w=m[3]*x+m[7]*y+m[11]*z+m[15];points++;
    if(w<=.03||Math.abs(px)>w||Math.abs(py)>w)continue;onScreen++;
    const u=(px/w+1)*.5,v=(py/w+1)*.5;
    assert(result,'project false negative '+f);
    assert(u>=rect[0]-1e-8&&v>=rect[1]-1e-8&&u<=rect[2]+1e-8&&v<=rect[3]+1e-8,'scissor clipped visible point '+f);
   }
  }
 }
}
assert(fixtures>=2&&onScreen>100&&rejected>0);
console.log(JSON.stringify({result:'PASS',fixtures,boxes,points,onScreen,rejected,native:false,scope:'exact production project() with actual captured camera matrices and event bounds, controlled terrain base'},null,2));
