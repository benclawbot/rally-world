const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const q='/tmp/rally-v105-qa/';
const original=fs.readFileSync(q+'candidate.js','utf8'),guard=fs.readFileSync(q+'candidate-guard.js','utf8');
function split(s){let a=s.indexOf("const lutSize=16,colors="),b=s.indexOf('$e("grit");',a);return [s.slice(0,a),s.slice(a,b),s.slice(b)];}
let a=split(original), b=split(guard);assert.equal(a[0],b[0]);assert.equal(a[2],b[2]);
const lut=x=>Buffer.from(vm.runInNewContext(x[1]+";colors;"));
let from=lut(a),to=lut(b);
let x=(r,g,b)=>[...to.slice((b*256+g*16+r)*4,(b*256+g*16+r)*4+3)];
for(let i=0;i<16;i++){let c=x(i,i,i);assert.equal(c[0],c[1]);assert.equal(c[1],c[2]);if(i)assert(c[0]>x(i-1,i-1,i-1)[0]);}
assert(x(15,15,15)[0]>=245);assert.equal(x(0,0,0)[0],0);
assert(x(15,0,0)[0]>=242);assert(x(0,15,0)[1]>=242);assert(x(0,0,15)[2]>=242);
for(let path of process.argv.slice(2)){
 const j=JSON.parse(fs.readFileSync(q+path+'-after.json')),t=j.commands.filter(c=>c[0]==='texImage3D'&&c[4]===16&&c[5]===16&&c[6]===16&&c[10]?.n===16384);assert.equal(t.length,1);
 const w=t[0][10],raw=fs.readFileSync(q+path+'-after.bin');assert(raw.subarray(w.b,w.b+w.n).equals(from));to.copy(raw,w.b);
 fs.copyFileSync(q+path+'-after.json',q+path+'-guard.json');fs.writeFileSync(q+path+'-guard.bin',raw);console.log(path,'guard LUT',w.b,w.n,'all other bytes & draw commands unchanged',j.stats);
}
