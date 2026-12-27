// Run the shipped V80 traffic acceptance suite against V82 as the previous
// release. V80's original negative control was V79 (unphysical reset to zero);
// V82 has already fixed that. No candidate acceptance or momentum threshold is
// removed. Require V82 and the candidate to be rolling and match to 0.5 km/h.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module'),A=require('node:assert/strict');
const [,,candidate,baseline,dist,original]=process.argv,fn=path.resolve(original);
function one(s,a,b){A.equal(s.split(a).length,2,'V80 test anchor: '+a);return s.replace(a,b);}
let s=fs.readFileSync(fn,'utf8');
s=one(s,"old=boot(path.join(dist,'rally.js'))","old=boot("+JSON.stringify(path.resolve(baseline))+")");
s=one(s,'&&a.after.speed<1','&&a.after.speed>14&&a.after.speed<28&&Math.abs(b.after.speed-a.after.speed)<.5/3.6');
process.argv=[process.argv[0],fn,path.resolve(candidate),path.resolve(dist)];
const m=new Module(fn);m.filename=fn;m.paths=Module._nodeModulePaths(path.dirname(fn));m._compile(s,fn);
