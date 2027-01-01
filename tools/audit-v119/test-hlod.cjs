'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),{performance}=require('perf_hooks');
const c={};vm.createContext(c);vm.runInContext(fs.readFileSync(__dirname+'/forest-hlod.js','utf8'),c);const H=c.RallyForestHLOD;
function rows(n=9){const a=[];for(let i=0;i<n;i++)for(let j=0;j<n;j++){const x=(i+.5)*6,y=(j+.5)*6,z=.21*i+.15*j;const p=H.record(x,y,z,4.5,15+Math.sin(i*1.8+j)*.9,7.4,i%5,[.88,.87,.85]);a.push(p);}return a;}
let r=rows(),h=H.build(r,()=>true,64,128);assert(h.candidates>0);const nodes=h.parents.flatMap(p=>[p,...p.children]).filter(p=>p.proxy);
for(const p of nodes){const v=p.proxy;assert(v.n*2>=H.TRIS*2);assert(v.data.every(Number.isFinite));assert(v.mask>0&&v.mask<=65535);assert(v.occupied>0&&v.occupied<=1);for(const key of [5,12,13,14])assert(v.data[key]===Math.round(v.data[key])||key===5);const mask=(v.data[12]>>>20)|((v.data[13]>>>20)<<4)|((v.data[14]>>>20)<<8)|((v.data[7]>>>20)<<12);assert.equal(mask,v.mask);}
let counts=[];
function view(d,ramp=1,limit=Infinity,guard=()=>true){const eye=[26,-d,12],m=[1,0,0,0,0,0,1,1,0,1.2,0,0,0,0,0,d],proxyRows=[];const s=H.select(h,{matrix:m,eye,height:720,limit,ramp,canUse:guard,draw:a=>proxyRows.push(Array.from(a))});
 for(const a of proxyRows){const band=Math.round(a[3])%1024,lo=band>>5,hi=band&31;assert(lo>=0&&hi<=16&&hi>lo);assert(a.every(Number.isFinite));}
 for(const p of r){const q=H.threshold(h,p);assert(q>=0&&q<=16);}
 counts.push({d,...s});return s;
}
assert.equal(view(60).proxies,0);assert.equal(view(220).proxies,0);view(500);view(800);const far=view(1800);assert(far.proxies>0&&far.fullRoots>0);assert.equal(view(1800,0).proxies,0);assert.equal(view(1800,1,Infinity,()=>false).proxies,0);assert.equal(view(1800,1,500).proxies,0);
const rejected=H.build(rows(),()=>false,64,128);assert.equal(rejected.candidates,0,'road/lake guard must forbid patch');const sparse=H.build(rows(3),()=>true,64,128);assert.equal(sparse.candidates,0);
const rt=rows();let it=H.buildSteps(rt,()=>true,64,128),n=0,q,times=[];do{let t=performance.now();q=it.next();times.push(performance.now()-t);n++;}while(!q.done);assert.equal(q.value.candidates,h.candidates);assert(n>=3);
const m=[1,0,0,0,0,0,1,1,0,1.2,0,0,0,0,0,300];assert.equal(H.modelWeight(10,0,4,4,15,m,720,55),1);assert(H.modelWeight(10,0,4,4,15,m,720,160)<=H.modelWeight(10,0,4,4,15,m,1440,160));
let seed=9,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/2**32),checked=0,full=0;
for(let i=0;i<20000;i++){const x=(rand()-.5)*400,y=(rand()-.5)*400,z=(rand()-.5)*50,box=[0,30,x,y,z,x+rand()*50,y+rand()*50,z+rand()*20],q=[];
 for(let j=0;j<6;j++){q.push(rand()-.5,rand()-.5,rand()-.5,(rand()-.5)*150);}
 const actual=H.pageClass(box,q);let old=true;
 for(let j=0;j<24;j+=4)if(q[j]*box[q[j]<0?2:5]+q[j+1]*box[q[j+1]<0?3:6]+q[j+2]*box[q[j+2]<0?4:7]+q[j+3]<-.01)old=false;
 assert.equal(actual>0,old);
 if(actual===2){full++;for(let k=0;k<16;k++){const a=box[2]+(box[5]-box[2])*rand(),b=box[3]+(box[6]-box[3])*rand(),c=box[4]+(box[7]-box[4])*rand();for(let j=0;j<24;j+=4){assert(q[j]*a+q[j+1]*b+q[j+2]*c+q[j+3]>=0);checked++;}}}
}
const v='precision highp float;\nvoid main(){}',f='precision highp float;\nvoid rallyLayer(){if(tuft==2){}}\nvoid main(){rallyLayer();}',[V,F]=H.shader('Forest edge',v,f);
assert(V.indexOf('flat out vec2 hlodBand')<V.indexOf('void main'));
assert(F.indexOf('flat in vec2 hlodBand')<F.indexOf('void rallyLayer'));assert(F.includes('hlodQ'));assert(F.indexOf('hlodBand.x>0.')<F.indexOf('if(tuft==3)'));
console.log(JSON.stringify({selection:counts,realProxyNodes:nodes.length,incrementalSteps:n,maxTestSliceMs:Math.max(...times),exactPageChecks:20000,fullPages:full,insidePlanePoints:checked,passed:true},null,2));
