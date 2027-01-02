import json,os,subprocess,concurrent.futures,time,pathlib,sys
root=pathlib.Path.cwd();dest=root.parent/'rally-v138-work'/'gate';dest.mkdir(exist_ok=True)
manifest=json.load(open(root/'dist/assets/full-wrc-v132/manifest.json'))
env=dict(os.environ,QA_FULL_TEXTURES='1',RALLY_WIDTH='640',RALLY_HEIGHT='360',RALLY_SEAT='chase',RALLY_HDR_PROFILE='1',RALLY_STEER='0',LP_NUM_THREADS="1",MESA_SHADER_CACHE_DISABLE='false',MESA_SHADER_CACHE_DIR='/tmp/rally-shader-cache')
stages=[s for s in manifest['stages'] if s['id'] in ['monte-carlo-ss14','portugal-ss10','finland-ss02','corsica-ss01','sweden-ss08','spain-ss01','germany-ss02','germany-ss13','wales-ss02','estonia-ss02']]
priority=['monte-carlo-ss14','portugal-ss10','finland-ss02','corsica-ss01','sweden-ss02']
stages.sort(key=lambda s:priority.index(s['id']) if s['id'] in priority else 99)
def run(s):
    id=s['id'];prefix=dest/id;pic=pathlib.Path(str(prefix)+'-normal-scene.png')
    if pic.exists(): return id,'already'
    try:
        with open(str(prefix)+'.log','w') as f:
            subprocess.run(['node','tools/scenery-v136/trace-stage.cjs',str(s['length']*.48),str(prefix),'dist/rally.js',id],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
            subprocess.run(['python','tools/audit-v124/replay-render.py',str(prefix),'normal'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
        if not pic.exists():raise RuntimeError('no scene PNG')
        for ext in ('.bin','.json'): pathlib.Path(str(prefix)+ext).unlink(missing_ok=True)
        return id,'ok'
    except Exception as e:return id,str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
    for result in p.map(run,stages):
        print(*result,flush=True)
