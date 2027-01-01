from pathlib import Path
import sys,re
p=Path(__file__).parent
s=Path(sys.argv[1]).read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
# Export already validated terrain DEM bytes. Never generate replacement
# mountains or alter the live world data; avoid another decode per pass.
rep('return {stageRain,skyline,sample,forecast,advance,updateMaterial,shade,uniforms,replaceFn,read};',
    'return {stageRain,skyline,farDataV130:()=>skylineDataV121||(skylineDataV121=unpackSkylineV128()),sample,forecast,advance,updateMaterial,shade,uniforms,replaceFn,read};')
rep('roadSupport,worldFaciesSampleV65,packWorldFaciesV65,packRoadWireV98,','roadSupport,worldFaciesSampleV65,farFaciesV130:decodeWorldFaciesV65,packWorldFaciesV65,packRoadWireV98,')
# Main scene is true world geometry. Probe/low optics keep the cheap
# original skyline, and existing complete-row V127 blending remains intact.
rep("src=src.replace('void main(){','uniform highp sampler2DArray ridgeMap;\\nvoid main(){')","src=src.replace('void main(){','uniform highp sampler2DArray ridgeMap;\\nuniform float farMeshV130;\\nvoid main(){')")
rep('if(r.z<.50){\n      int width=textureSize(ridgeMap,0).x;', 'if(r.z<.50&&farMeshV130<.5){\n      int width=textureSize(ridgeMap,0).x;')
# Add independent renderer declaration before Hs, not inside other shader.
rep('function Hs(r,e){let abandonedRendererV95=false;', (p/'far-mesh.js').read_text()+'\nfunction Hs(r,e){let abandonedRendererV95=false;')
# Allocate only after all bound world textures and renderer dependencies.
rep('const worldRender=worldMode?globalThis.WorldRender.create(t,e["course.json"].world,e,{small:l}):null;', 'const worldRender=worldMode?globalThis.WorldRender.create(t,e["course.json"].world,e,{small:l}):null;\nconst farMeshV130=worldMode?RallyFarTerrainV130.make(t,h,RallyWorldWeather.farDataV130,l,hdr):null;')
rep('trafficRender?.draw(x,L,E);t.useProgram(p.p);M(p.u.skyRay,R);if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);background(p);return;}',
    'trafficRender?.draw(x,L,E);t.useProgram(p.p);M(p.u.skyRay,R);if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);if(p.u.farMeshV130)t.uniform1f(p.u.farMeshV130,E===0?1:0);background(p);if(E===0)farMeshV130?.draw(x,L,worldRender.stats.drawRange||4100);return;}')
Path(sys.argv[2]).write_text(s)
