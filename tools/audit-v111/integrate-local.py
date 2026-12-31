from pathlib import Path
import json
base=Path('scene/dist/base.js');s=base.read_text();orig=s
maps=json.loads(Path('wrc-probes.json').read_text());wp=Path('world-probes.json');hasworld=False  # World bake rejected after matched native sheltered-road gate;
if hasworld:maps['world']=json.loads(wp.read_text())
fields={k:{n:v[n] for n in ['origin','NX','NZ','step','bytes','data']} for k,v in maps.items()}
# Compact nibble/RLE field, lazy decoded for the active mode only. No textures.
probe='''// RW_LOCAL_NEUTRAL_LIGHT_V111: precomputed direction-independent skyline
// visibility from actual placed crowns and solid building footprint proxies.
// 2m WRC probes, 8m world road corridors. No added textures/mesh attributes.
const rwLocalProbeV111=(()=>{
 const baked=BAKED, cache=new Map;
 function decode(k){let a=cache.get(k);if(a)return a;const m=baked[k];if(!m)return null;
  const src=decodeRallyBytes(m.data),d=new Uint8Array(m.bytes);let i=0,o=0;
  while(i<src.length){const n=src[i++];if(n>=128){const count=(n&127)+3;d.fill(src[i++],o,o+count);o+=count;}else{const count=n+1;d.set(src.subarray(i,i+count),o);i+=count;o+=count;}}
  if(o!==d.length)throw Error('Local sky visibility bake byte mismatch');a={...m,d};cache.set(k,a);return a;
 }
 function sample(k,x,z){const a=decode(k);if(!a)return 0;const u=(x-a.origin[0])/a.step,v=(z-a.origin[1])/a.step;if(u<0||v<0||u>=a.NX-1||v>=a.NZ-1)return 0;
  const i=Math.floor(u),j=Math.floor(v),o=i+j*a.NX,s=u-i,t=v-j,d=a.d,at=n=>(d[n>>1]>>((n&1)*4))&15;
  const x0=at(o),x1=at(o+1),y0=at(o+a.NX),y1=at(o+a.NX+1);
  return ((x0+(x1-x0)*s)*(1-t)+(y0+(y1-y0)*s)*t)/15;
 }
 return {sample};
})();
'''.replace('BAKED',json.dumps(fields,separators=(',',':')))
def change(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:120]);s=s.replace(a,b,1)
change('function wrcSurfaceBufferV65(raw,stage){',probe+'\nfunction wrcSurfaceBufferV65(raw,stage){')
change('v[i+9]=2+at(o,u,t)/255;v[i+10]=2+at(o+1,u,t)/255;',"v[i+9]=2+at(o,u,t)/255;v[i+10]=2+at(o+1,u,t)/255;v[i+11]=2+.42*rwLocalProbeV111.sample(k,v[i],v[i+1]);")
# late shader injection on real WRC geometry and actual World lean/full shader
# Use local canopy visibility to reduce excess contrast in sheltered ground:
# a neutral ambient re-distribution term, calibrated to existing weather
# irradiance; no modification to direct sun or vehicle lighting.
anchor=' [L,E]=RallyProcTrees.shader(x,L,E,worldMode,e["course.json"]?.stage?.typ);'
late=''' // RW_LOCAL_NEUTRAL_LIGHT_V111: only terrain indirect irradiance. The
 // coarse 128m ambient field and all direct sunlight/lighting stay authoritative.
 if(x==='Forest floor'){
  if(!worldMode){
   const tag='tag=int(surface+.5);';if(!L.includes(tag)||!E.includes('in vec2 uv;'))throw Error('WRC local light vertex anchor');
   L=L.replace('out vec2 uv;','out vec2 uv;\\nout float rwLocalGroundV111;').replace(tag,tag+'rwLocalGroundV111=clamp((surface-float(tag))/.42,0.,1.);');
   E=E.replace('in vec2 uv;','in vec2 uv;\\nin float rwLocalGroundV111;');
   const flux=/vec3 flux=incident\\(P,normal,direct,[^;]+\\);/;
   if(!flux.test(E))throw Error('WRC local light ambient anchor');
   E=E.replace(flux,'$&\\n if(tag==2){float localV111=rwLocalGroundV111;flux+=ambientLight*(localV111*(.29*(1.-direct)-.045*direct));}');
  }
 }
'''
change(anchor,late+anchor)
Path('scene/dist/candidate-wrc.js').write_text(s)
# Record exact patch + probe bake metrics; don't print actual data arrays.
import difflib
Path('local-light-wrc.patch').write_text(''.join(difflib.unified_diff(orig.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/dist/rally.js',tofile='b/dist/rally.js',n=2)))
report={k:{n:v[n] for n in v if n!='data'} for k,v in maps.items()};Path('probe-report.json').write_text(json.dumps(report,indent=2));print('world included',hasworld,'patch bytes',Path('local-light-wrc.patch').stat().st_size,'probe bytes',sum(v['packedBytes'] for v in maps.values()))
