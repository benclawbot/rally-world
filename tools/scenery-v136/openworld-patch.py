#!/usr/bin/env python3
"""Offline-only Open World far-scenery patch; no physics or near-scene edits.

Usage: python openworld-patch.py INPUT.js OUTPUT.js
A failed ecology bake falls back to original wetness-derived woodland.
"""
import json, subprocess, sys
from pathlib import Path

START = "const RallyFarTerrainV130=(()=>{"
END = "return {terrain,make};\n})();"
TAG = "RW_FAR_ECOLOGY_V136"
N = 505*287

def bake_cover(runtime, root):
    # Evaluate exact runtime geography's pure biome/settlement definitions
    # and exact embedded WorldEcology implementation, not full world creation.
    modules=[]
    for rel in ("world/geography.js", "world/v65/ecology/world-ecology.js"):
        source=(root/"tools"/rel).read_text(encoding="utf8")
        start=runtime.find(source[:150])
        if start<0: raise ValueError(f"cannot locate {rel}")
        footer="\n".join(source.rstrip().splitlines()[-2:])
        end=runtime.find(footer,start)
        if end<0: raise ValueError(f"cannot locate footer {rel}")
        modules.append(runtime[start:end+len(footer)])
    geo=modules[0]; lines=geo.splitlines()
    anchors=("const W=32000,", "const settlementData=", "function hash(", "function noise(", "const n=(x,z,size", "function biomeMixRaw(", "const settlements=settlementData.map(")
    lite=[]
    for a in anchors:
        found=[line.strip() for line in lines if line.strip().startswith(a)]
        if len(found)!=1: raise ValueError(f"nonunique ecology geography definition {a}")
        lite.append(found[0])
    modules[0]="(()=>{const seed=61;\n"+"\n".join(lite)+"\nglobalThis.WorldGeography={create:()=>({settlements,biomeMix:biomeMixRaw})};})();"
    js=r"""
const vm=require('node:vm'), fs=require('node:fs');
const context=vm.createContext({console});
const modules=JSON.parse(fs.readFileSync(0,'utf8'));
for(const code of modules)vm.runInContext(code,context,{timeout:10000});
const world=context.WorldGeography.create(61),eco=context.WorldEcology;
const out=Buffer.alloc(505*287);let lo=255,hi=0,total=0;
for(let z=0,k=0;z<287;z++)for(let x=0;x<505;x++,k++){
 const wx=-16128+x*64,wz=-9152+z*64;
 const c=eco.cover(wx,wz,world.biomeMix(wx,wz),world);
 if(!Number.isFinite(c)||c<0||c>1)throw Error('invalid ecology sample');
 const v=Math.round(c*255);out[k]=v;lo=Math.min(lo,v);hi=Math.max(hi,v);total+=v;
}
if(hi-lo<100)throw Error('insufficient woodland variation');
process.stdout.write(JSON.stringify({cover:out.toString('base64'),lo,hi,mean:total/out.length,count:out.length}));
"""
    result=subprocess.run(["node","--max-old-space-size=256","-e",js],input=json.dumps(modules),text=True,encoding="utf8",capture_output=True,timeout=45,check=True)
    data=json.loads(result.stdout)
    if data["count"]!=N: raise ValueError("cover lattice dimension mismatch")
    print(f"Ecology bake: {N} samples, {data['lo']}..{data['hi']}, mean {data['mean']:.1f}/255, encoded {len(data['cover'])} bytes")
    return data["cover"]

def patch(runtime,cover):
    if TAG in runtime: raise ValueError("already patched")
    begin=runtime.index(START)
    finish=runtime.index(END,begin)+len(END)
    code=runtime[begin:finish]
    def rep(old,new):
        nonlocal code
        count=code.count(old)
        if count!=1: raise ValueError(f"nonunique/missing anchor ({count}): {old[:130]}")
        code=code.replace(old,new,1)
    rep("const NX=505,NZ=287,STEP=64,OX=-16128,OZ=-9152;",
        "const NX=505,NZ=287,STEP=64,OX=-16128,OZ=-9152;\n // "+TAG+
        "\n const coverB64="+json.dumps(cover)+";\n"+
        " function decodeCover(){if(!coverB64)return null;try{const bytes=atob(coverB64);if(bytes.length!==NX*NZ)return null;return bytes}catch(e){return null}}")
    rep("rawFacies=globalThis.WorldRender.farFaciesV130();",
        "rawFacies=globalThis.WorldRender.farFaciesV130(),bakedCover=decodeCover();")
    rep("verts[k+6]=data[i*3+2]/255;",
        "verts[k+6]=bakedCover?bakedCover.charCodeAt(i)/255:-1;")
    rep("let coarseCount=0;","let coarseCount=0;const ridgeCandidates=[];")
    rep("if(err<=maxError){coarse[blockId(x,z)]=1;coarseCount++;}",
        """if(err<=maxError){coarse[blockId(x,z)]=1;coarseCount++;
    const relief=Math.max(a,b,c,d)-Math.min(a,b,c,d);
    if(err>3.0&&relief>75)ridgeCandidates.push([blockId(x,z),err*relief]);}
""".rstrip())
    rep("const isFine=(x,z)=>",
        """// Promote only high-benefit ridges, keeping a hard geometry budget.
  ridgeCandidates.sort((a,b)=>b[1]-a[1]||a[0]-b[0]);
  for(let i=0;i<Math.min(350,ridgeCandidates.length);i++){coarse[ridgeCandidates[i][0]]=0;coarseCount--;}
  const isFine=(x,z)=>""")
    rep("layout(location=2)in vec4 climateFacies;","layout(location=2)in vec4 climateFacies;\nlayout(location=3)in float cover;")
    rep("out vec4 landFacies;","out vec4 landFacies;\nout float forestCover;")
    rep("landFacies=climateFacies;gl_Position","landFacies=climateFacies;forestCover=cover;gl_Position")
    rep("in vec3 P,N;in vec4 landFacies;","in vec3 P,N;in vec4 landFacies;in float forestCover;")
    rep("out vec4 pixel;","""out vec4 pixel;
 float farHash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 float farNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(farHash(i),farHash(i+vec2(1.,0.)),f.x),mix(farHash(i+vec2(0.,1.)),farHash(i+vec2(1.,1.)),f.x),f.y);}
""".rstrip())
    # Keep wider mip inset to avoid adjacent atlas cell bleed.
    rep("origin+=8.;span-=16.;","origin+=16.;span-=32.;")
    rep("float k=min(1.,.018/max(.001,footprint));","float k=min(1.,.035/max(.001,footprint));")
    rep("return mix(scanned,mean,smoothstep(.045,.18,footprint));","return mix(scanned,mean,smoothstep(.045,.13,footprint));")
    rep("vec2 q=P.xy*mat2(.88,.47,-.47,.88);",
        """float standNoise=farNoise(P.xy*.0037);
 float metricFootprint=max(length(dFdx(P.xy)),length(dFdy(P.xy)));
 float crown=(farNoise(P.xy*.0714+vec2(31.7,72.4))-.5)*(1.-smoothstep(4.,20.,metricFootprint));
 vec2 q=P.xy*mat2(.88,.47,-.47,.88)+vec2(81.,-57.)*(standNoise-.5);""")
    rep("float canopy=(1.-bare)*(1.-dry)*(1.-snow)*smoothstep(.18,.61,pWet+.24*(1.-bare));",
        """float fallback=smoothstep(.18,.61,pWet+.24*(1.-bare));
 float occupancy=forestCover>=0.?smoothstep(.13,.78,clamp(forestCover,0.,1.)):fallback;
 float canopy=(1.-.82*bare)*(1.-dry)*(1.-.88*snow)*occupancy;
 if(forestCover<0.)canopy=(1.-bare)*(1.-dry)*(1.-snow)*fallback;""")
    rep("vec3 grass=mix(meadow,forest,canopy)*mix(.83,1.16,smoothstep(.22,.66,soilLum));",
        """meadow*=mix(.91,1.10,standNoise);
 forest*=mix(.76,1.17,standNoise)+.18*crown;
 vec3 grass=mix(meadow,forest,canopy)*mix(.88,1.13,smoothstep(.22,.66,soilLum));""")
    rep("vec3 rock=mix(vec3(.15,.18,.19),vec3(.53,.42,.31),smoothstep(.18,.72,stoneLum));",
        "vec3 rock=mix(vec3(.15,.18,.19),vec3(.53,.42,.31),smoothstep(.18,.72,stoneLum))*mix(.88,1.14,standNoise);")
    rep("[[0,3,0],[1,3,12]]","[[0,3,0],[1,3,12],[3,1,24]]")
    assert code.count("gl.drawElements(")==1 and code.count("uniform sampler2D")==1
    assert "NX*NZ*7" in code and "gl.FLOAT,false,28,off" in code
    return runtime[:begin]+code+runtime[finish:]

def main():
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    inp,out=map(Path,sys.argv[1:])
    if inp.resolve()==out.resolve(): raise SystemExit("Input and output must be distinct")
    runtime=inp.read_text(encoding="utf8")
    roots=[inp.resolve().parent.parent,Path.cwd(),Path(__file__).resolve().parent/"rally-v136-cloud",Path(__file__).resolve().parents[2]]
    root=next((x for x in roots if (x/"tools/world/geography.js").is_file()),None)
    try:
        if root is None: raise ValueError("cannot locate repo tools")
        cover=bake_cover(runtime,root)
    except (OSError,subprocess.SubprocessError,ValueError,KeyError) as exc:
        print("Ecology bake unavailable; preserve fallback canopy:",exc,file=sys.stderr);cover=""
    result=patch(runtime,cover)
    out.write_text(result,encoding="utf8",newline="\n")
    print(f"Wrote {out}; original layout, immutable physics and one draw/one sampler retained.")
if __name__=="__main__": main()
