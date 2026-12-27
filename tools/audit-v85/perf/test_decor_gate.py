from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'qa/trace_cpu_pass_audit.cjs').read_text()
where="const script=src" # Locate real game eval.
target='const f=game.frame(aspect,actualView);'
assert s.count(target)==1
s=s.replace(target,"ctx.__qaDelayNearestV85=i===2;"+target)
home=s.index("const words=")
s=s[:home]+s[home:]
# Instrument (only in temporary test) the actual worker-delivery boundary. Eject the nearest
# supplemental packet after normal streaming update, delaying it by one real presentation.
pre="if(!pcActive||pcBootMode)return true;let missing=0;"
new=pre+"""if(globalThis.__qaDelayNearestV85){
 const closest=pcVisible.reduce((a,b)=>!a||Math.hypot((b.t.ix+.5)*TILE-cx,(b.t.iz+.5)*TILE-cz)<Math.hypot((a.t.ix+.5)*TILE-cx,(a.t.iz+.5)*TILE-cz)?b:a,null);
 if(!closest||!pcReady.has(closest.k))throw Error('no real cached decoration tile for latency injection');
 pcReady.delete(closest.k);closest.t.floraPatch=null;closest.t.vergeCards=null;globalThis.qaDecorEvictedV85=closest.k;
}"""
s=s.replace("const srcPath=process.argv[4]","const srcPath=process.argv[4]").replace(".replace('if(RallyWorld.enabled())",f".replace({pre!r},{new!r}).replace('if(RallyWorld.enabled())",1)
s=s.replace('count,warm,motion,bootMs,bootUpdates,bootStats,states','count,warm,motion,bootMs,bootUpdates,bootStats,evicted:ctx.qaDecorEvictedV85,states')
(p/'work/gate.cjs').write_text(s)
s=(p/'qa/trace_audit.cjs').read_text();w="renderer.prewarmDamage?.(game.frame(aspect,'chase'));";assert s.count(w)==1
s=s.replace(w,w+"""if(process.env.QA_PREWARM_V85==='1'){
 if(!renderer.prewarmCameraV85(game.frame(aspect,true),f,game.frame(aspect,false)))throw Error('hardware cockpit warm path not executed');
 }""")
(p/'work/warm.cjs').write_text(s)
