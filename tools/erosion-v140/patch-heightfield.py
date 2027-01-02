#!/usr/bin/env python3
"""V140 local actual terrain pilot. Patches main and worker together,
updates original far DEM lattice at exact protected coordinates, creates
an isolated candidate dist layout with copied worker and linked assets."""
import sys,json,hashlib,re,base64,os
from pathlib import Path
def patch_code(s,bake,main=False):
    marker='RW_HIGHLAND_ACTUAL_EROSION_V140'
    if marker in s:raise ValueError('already patched')
    m=bake['meta'];ox,oz,step,nx,nz,N=[m[k] for k in ('ox','oz','step','nx','nz','N')]
    encoded=bake['deltaB64']
    def rep(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError(f"missing or ambiguous anchor {a[:100]} count={s.count(a)}")
        s=s.replace(a,b,1)
    rep('function worldErosionV115Sample(x,z){',f"""// {marker}: exact local 16m actual-height residual from
// coherent terrain prominence, routed hydraulic sediment, thermal and wind.
// Protected road/shore/settlement nodes and the entire boundary stay zero.
const reliefV140B64={json.dumps(encoded)};
let reliefV140Grid=null;
function worldReliefV140Sample(x,z){{
 const u=(x-({ox}))/{step},v=(z-({oz}))/{step};
 if(u<0||v<0||u>={nx-1}||v>={nz-1})return 0;
 if(!reliefV140Grid){{
  const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",bytes=[];
  let bits=0,acc=0;
  for(const ch of reliefV140B64){{const q=abc.indexOf(ch);if(q<0)continue;acc=(acc<<6)|q;bits+=6;if(bits>=8){{bits-=8;bytes.push((acc>>bits)&255)}}}}
  const g=new Int16Array({N});let j=0;
  for(let i=0;i<bytes.length&&j<g.length;){{const cmd=bytes[i++],n=(cmd&127)+1;if(cmd&128)j+=n;else for(let k=0;k<n;k++){{g[j++]=bytes[i]|(bytes[i+1]<<8);i+=2;}}}}
  if(j!==g.length)throw Error("Highland erosion pilot data length mismatch");reliefV140Grid=g;
 }}
 const g=reliefV140Grid,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*{nx}+i;
 const A=g[k],B=g[k+1],C=g[k+{nx}],D=g[k+{nx+1}];
 if(!(A||B||C||D))return 0;
 return ((A+(B-A)*a)*(1-b)+(C+(D-C)*a)*b)/16;
}}
function worldErosionV115Sample(x,z){{""")
    rep('function erosionDeltaV115(x,z){return seed===61?worldErosionV115Sample(x,z):0;}',
        'function erosionDeltaV115(x,z){return seed===61?worldErosionV115Sample(x,z)+worldReliefV140Sample(x,z):0;}')
    # Physics and facade terrainHeight both consume the same additive field,
    # preserving roads/footprint excluded by the offline guard.
    if main:
        raw=base64.b64decode(bake['farB64'],validate=True)
        if len(raw)!=bake['farUpdatedNodes']*6:raise ValueError('bad far patch')
        rep('if(at!==src.length)throw Error("Skyline residual decode mismatch");return out;}',
          'if(at!==src.length)throw Error("Skyline residual decode mismatch");\n'
          ' // Same exact new 64m heights rounded once; original outside pilot unchanged.\n const relief=decodeRallyBytes('+json.dumps(bake['farB64'])+');for(let i=0;i<relief.length;i+=6){const k=(relief[i]|relief[i+1]<<8|relief[i+2]<<16|relief[i+3]<<24)*3;out[k]=relief[i+4];out[k+1]=relief[i+5];}return out;}')
    return s

def main():
    if len(sys.argv)!=4:raise SystemExit('usage: python patch-heightfield.py BASE_RUNTIME.js BAKE.json DEST_DIRECTORY')
    input,bake_path,dest=map(Path,sys.argv[1:]);s=input.read_text(encoding='utf8');bake=json.loads(bake_path.read_text())
    workers=set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',s));assert len(workers)==1
    old=next(iter(workers));source_dir=input.resolve().parent
    w=(source_dir/old).read_text(encoding='utf8')
    fingerprint=re.search(r"const fingerprint='([0-9a-f]{64})'",w).group(1)
    if s.count(fingerprint)!=1 or w.count(fingerprint)!=1:raise ValueError('worker fingerprint anchor not unique')
    next_fingerprint=hashlib.sha256((fingerprint+':'+bake['sha256']).encode()).hexdigest()
    patched_worker=patch_code(w,bake).replace(fingerprint,next_fingerprint)
    worker_name='world-geometry-worker-'+hashlib.sha256(patched_worker.encode()).hexdigest()[:16]+'.js'
    patched_main=patch_code(s,bake,True).replace(old,worker_name).replace(fingerprint,next_fingerprint)
    dest.mkdir(parents=True,exist_ok=True);dist=dest/'dist';dist.mkdir(exist_ok=True)
    (dist/'rally.js').write_text(patched_main,encoding='utf8',newline='\n')
    (dist/worker_name).write_text(patched_worker,encoding='utf8',newline='\n')
    if not(dist/'assets').exists():(dist/'assets').symlink_to(source_dir/'assets',target_is_directory=True)
    print(json.dumps({'runtime':str(dist/'rally.js'),'worker':worker_name,'baseWorker':old,'farNodes':bake['farUpdatedNodes'],'heightfield':bake['meta'],'hash':bake['sha256']},indent=2))
if __name__=='__main__':main()
