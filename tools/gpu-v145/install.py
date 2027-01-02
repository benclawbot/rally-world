from pathlib import Path
import sys
src=Path(sys.argv[1]);out=Path(sys.argv[2])
s=src.read_text();code=Path(__file__).with_name('texture-policy.js').read_text()
codec=Path(__file__).with_name('codec-policy.js').read_text().replace('__RW_CODEC_MANIFEST__',Path(__file__).with_name('codec-manifest.json').read_text())
anchor='var RallyWorldAssets=(()=>{'
assert s.count(anchor)==1
s=s.replace(anchor,code+'\n'+codec+'\n'+anchor)
old='n&&["trees","asphalt","bark","soil","flock","roadScan","groundMap","shingleMap","rockMap","fibre","grit","livery"].includes(x)&&!s&&t.texParameterf(U,n.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(x==="livery"||(!o&&["asphalt","roadScan","groundMap","soil","rockMap","shingleMap"].includes(x))?8:4,t.getParameter(n.MAX_TEXTURE_MAX_ANISOTROPY_EXT))),t.generateMipmap(U)'
# Retain original V144 image/aniso/mipmap upload commands on the disabled path.
full='t.texImage2D(U,0,t.RGBA,t.RGBA,t.UNSIGNED_BYTE,E),'+old
assert s.count(full)==1
anis=old.rsplit(',t.generateMipmap(U)',1)[0]
new='RallyGPUTextureV143.setting("gpuCodec")&&RallyGPUCodecV143.upload(t,E)?('+anis+'):(t.texImage2D(U,0,t.RGBA,t.RGBA,t.UNSIGNED_BYTE,E),'+anis+',RallyGPUTextureV143.setting("coverageMips")?RallyGPUTextureV143.uploadMips(t,x,E):t.generateMipmap(U))'
s=s.replace(full,new)
# Opt-in authenticated meshopt traffic fetch. Original gzip path remains unchanged.
old="async function pack(m){const packed=await fetch('assets/'+m.file);"
new="async function pack(m){if(RallyGPUTextureV143.setting('gpuCodec')){const optimized=await RallyGPUCodecV143.mesh(m);if(optimized){rallyBootV85.seen('assets/'+m.file);return optimized;}}const packed=await fetch('assets/'+m.file);"
assert s.count(old)==1;s=s.replace(old,new)
old='return createImageBitmap(await e.blob(),opts)}function checkCockpitMesh'
new='const decoded=createImageBitmap(await e.blob(),opts);return RallyGPUTextureV143.setting("gpuCodec")?RallyGPUCodecV143.prime(await decoded,r):decoded}function checkCockpitMesh'
assert s.count(old)==1;s=s.replace(old,new)
# User-visible optional settings. Existing graphics panel preserves car/pose via its reload workflow.
old='function syncGraphicsPanel(){'
new="""function gpuPilotStateV143(){
 const keys=['gpuCodec','coverageMips'],changes=keys.filter(k=>V('gpu-v143-'+k)&&!!V('gpu-v143-'+k).checked!==RallyGPUTextureV143.setting(k));
 return {keys,changes,apply(url){for(const k of changes){const v=!!V('gpu-v143-'+k).checked;try{localStorage.setItem('firPass.'+k+'PilotV143',v?'1':'0')}catch{}if(v)url.searchParams.set(k,'1');else url.searchParams.set(k,'0');}}};
}
function syncGraphicsPanel(){"""
assert s.count(old)==1;s=s.replace(old,new)
old='graphicsSelection===active?"Done":running?'
new='graphicsSelection===active&&!gpuPilotStateV143().changes.length?"Done":running?'
assert s.count(old)==1;s=s.replace(old,new)
old='V("graphics-panel").hidden=false;syncGraphicsPanel();'
new="V(\"graphics-panel\").hidden=false;for(const k of ['gpuCodec','coverageMips']){const el=V('gpu-v143-'+k);if(el){el.checked=RallyGPUTextureV143.setting(k);el.onchange=syncGraphicsPanel;}}syncGraphicsPanel();"
assert s.count(old)==1;s=s.replace(old,new)
old='const key=GraphicsSettings.choose(graphicsSelection);if(!key||key===GraphicsSettings.requested()){graphicsClose();return;}'
new='const key=GraphicsSettings.choose(graphicsSelection),pilot=gpuPilotStateV143();if(!key||key===GraphicsSettings.requested()&&!pilot.changes.length){graphicsClose();return;}'
assert s.count(old)==1;s=s.replace(old,new)
old='const url=new URL(location.href);url.searchParams.set("graphics",key);'
new='const url=new URL(location.href);url.searchParams.set("graphics",key);pilot.apply(url);'
assert s.count(old)==1;s=s.replace(old,new)
old='a.push(V("graphics-apply"),V("graphics-cancel"));return'
new='if(V("visual124-options")?.open){const atmosphere=V("visual124-atmosphere");if(atmosphere&&!a.includes(atmosphere))a.push(atmosphere);a.push(V("gpu-v143-gpuCodec"),V("gpu-v143-coverageMips"));}a.push(V("graphics-apply"),V("graphics-cancel"));return'
assert s.count(old)==1;s=s.replace(old,new)
out.write_text(s)
