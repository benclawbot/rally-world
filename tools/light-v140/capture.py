from pathlib import Path
import json,os,subprocess,concurrent.futures
base=Path.cwd();root=base/'rally-v136-cloud';out=base/'rally-v140-light'/'proof'
m={s['id']:s for s in json.load(open(root/'dist/assets/full-wrc-v132/manifest.json'))['stages']}
env=dict(os.environ,QA_FULL_TEXTURES='1',RALLY_WIDTH='640',RALLY_HEIGHT='360',RALLY_SEAT='chase',RALLY_HDR_PROFILE='1',RALLY_STEER='0',LP_NUM_THREADS="1",MESA_SHADER_CACHE_DISABLE='false',MESA_SHADER_CACHE_DIR='/tmp/rally-shader-cache')
runs=[('corsica-ss08','chase'),('monte-carlo-ss14','behind'),('monte-carlo-ss01','chase'),('portugal-ss10','chase'),('germany-ss03','chase'),('sweden-ss08','chase')]
def task(args):
 id,view,variant=args;dest=out/f'{id}-{view}-{variant}';src=root/'dist/rally-v139-final.js' if variant=='old' else base/'rally-v140-light/rally-v140-light.js'
 with open(str(dest)+'.log','w') as f:
  subprocess.run(['node','tools/scenery-v136/trace-stage.cjs',str(m[id]['length']*.48),str(dest),str(src),id],env=dict(env,RALLY_SEAT=view),cwd=root,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  subprocess.run(['python','tools/audit-v124/replay-render.py',str(dest),'normal'],env=env,cwd=root,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
 for ext in ['.bin','.json']: Path(str(dest)+ext).unlink(missing_ok=True)
 print(id,view,variant,'OK',flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 list(p.map(task,[(id,view,v) for id,view in runs for v in ['old','new']]))
