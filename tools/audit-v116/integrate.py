"""Insert one immutable signed relief bake into both authoritative geography paths."""
import base64,hashlib,json,re,sys
from pathlib import Path
a=Path(__file__).resolve().parent
grid=(a/'world.q8').read_bytes()
assert len(grid)==505*287
# Small deterministic RLE stream: zero runs (high bit), literal blocks.
packed=bytearray();i=0
while i<len(grid):
 if grid[i]==0:
  end=i+1
  while end<len(grid) and grid[end]==0 and end-i<128:end+=1
  packed.append(128+end-i-1);i=end
 else:
  end=i+1
  while end<len(grid) and grid[end]!=0 and end-i<128:end+=1
  packed.append(end-i-1);packed.extend(grid[i:end]);i=end
b64=base64.b64encode(packed).decode()
block="""// RW_OPENWORLD_EROSION_V115: deterministic offline 64m hydraulic, wind and thermal residual.
// Zero-guard cells protect the immutable road, lake, shoreline, settlement and map boundary geometry.
// Same payload in main geography and streamed worker. Decode once; interpolation is CPU-only.
// The existing WorldRender lattice/driveHeight and procedural placement share this height.
const worldErosionV115Encoded='ENCODED';
let worldErosionV115Grid=null;
function worldErosionV115Sample(x,z){
 const u=(x+16128)/64,v=(z+9152)/64;
 if(u<0||v<0||u>=504||v>=286)return 0;
 if(!worldErosionV115Grid){
  const abc='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/',bytes=[];
  let bits=0,acc=0;for(const ch of worldErosionV115Encoded){const q=abc.indexOf(ch);if(q<0)continue;acc=(acc<<6)|q;bits+=6;if(bits>=8){bits-=8;bytes.push((acc>>bits)&255)}}
  const g=new Int8Array(505*287);let j=0;
  for(let i=0;i<bytes.length&&j<g.length;){const cmd=bytes[i++],n=(cmd&127)+1;if(cmd&128)j+=n;else for(let k=0;k<n;k++)g[j++]=bytes[i++];}
  if(j!==g.length)throw Error('Open World erosion bake length mismatch');worldErosionV115Grid=g;
 }
 const b=worldErosionV115Grid,i=Math.floor(u),j=Math.floor(v),a=u-i,c=v-j,k=j*505+i,
   A=b[k],B=b[k+1],C=b[k+505],D=b[k+506];
 if(!(A||B||C||D))return 0;
 return ((A+(B-A)*a)*(1-c)+(C+(D-C)*a)*c)/16;
}
""".replace("ENCODED",b64)
def transform(s):
 def swap(old,new):
  nonlocal s
  assert s.count(old)==1,(old[:70],s.count(old));s=s.replace(old,new,1)
 swap("function create(seed=61){",block+"function create(seed=61){")
 swap(" function terrainHeight(x,z,r=undefined,h=undefined){",""" function erosionDeltaV115(x,z){return seed===61?worldErosionV115Sample(x,z):0;}
 function terrainHeight(x,z,r=undefined,h=undefined){
  return terrainHeightBaseV115(x,z,r,h)+erosionDeltaV115(x,z);
 }
 function terrainHeightBaseV115(x,z,r=undefined,h=undefined){""")
 swap("lakeBoundary,rawHeight,roadHeight,terrainHeight,sample,nearestRoad","lakeBoundary,rawHeight,roadHeight,terrainHeight,erosionDeltaV115,sample,nearestRoad")
 swap("  c=faciesCanopyV65(world,x,z,biome);meta[o]=m[0];meta[o+1]=m[1];meta[o+2]=m[2];meta[o+4]=m[3];meta[o+5]=c;meta[o+6]=2+road(x,z);",
 """  c=faciesCanopyV65(world,x,z,biome),d=world.erosionDeltaV115?.(x,z)||0;
  // Transport enriches the already-shipped hydraulic watershed material fields:
  // incision exposes mineral substrate, deposition raises sediment cover.
  meta[o]=m[0];meta[o+1]=m[1];meta[o+2]=clamp(m[2]+.22*clamp(-d/4,0,1),0,1);meta[o+4]=clamp(m[3]+.20*clamp(d/4,0,1),0,1);meta[o+5]=c;meta[o+6]=2+road(x,z);""")
 return s
if __name__=='__main__':
 main=Path(sys.argv[1]);worker=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
 w=transform(worker.read_text());h=hashlib.sha256(w.encode()).hexdigest();name='world-geometry-worker-'+h[:16]+'.js';(out/name).write_text(w)
 s=transform(main.read_text());assert s.count(worker.name)==1;s=s.replace(worker.name,name);(out/'candidate.js').write_text(s)
 print(json.dumps({'worker':name,'workerSHA256':h,'signedPayloadBytes':len(grid),'encodedRLEBytes':len(packed),'base64Bytes':len(b64),'gridSHA256':hashlib.sha256(grid).hexdigest()}))
