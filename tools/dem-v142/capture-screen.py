from pathlib import Path
import json,subprocess,os,sys,concurrent.futures
p=Path(__file__).resolve().parent; root=p.parent/'rally-v136-cloud'; d=p/'full-v142'/'native';d.mkdir(exist_ok=True)
stages={s['id']:s for s in json.load(open(root/'dist/assets/full-wrc-v132/manifest.json'))['stages']}
ranks={s['id']:s for s in json.load(open(p/'ranked-v142-pose.json'))['ranked']}
ids=sys.argv[1:] or ['portugal-ss01','spain-ss09','spain-ss03','wales-ss11','portugal-ss17','germany-ss03','portugal-ss18']
def run(id):
 m=int(stages[id]['length']*.48); best=ranks[id]['pilotStations'][0]['m']
 # If best pose is too close to chosen central pose, select next independent one.
 if abs(best-m)<500:
  best=next((q['m'] for q in ranks[id]['pilotStations'] if abs(q['m']-m)>500),best)
 poses=[[m,'roof','central-roof'],[best,'roof','relief-roof'],[m,'chase','central-chase']]
 env=dict(os.environ,QA_FULL_TEXTURES='1',RALLY_WIDTH='640',RALLY_HEIGHT='360',RALLY_SEAT='roof',RALLY_HDR_PROFILE='1',RALLY_STEER='0',LP_NUM_THREADS='1',MESA_SHADER_CACHE_DIR='/tmp/rally-wrc142-cache',QA_V142_POSES=json.dumps(poses))
 for release in ['baseline','candidate']:
  stem=d/f'{id}-{release}';log=Path(str(stem)+'.log')
  if all(Path(str(stem)+'-'+label+'.png').exists() for _,_,label in poses):continue
  try:
   with log.open('w') as f:
    subprocess.run(['node','--max-old-space-size=1536',str(p/'trace-v142-multi.cjs'),str(m),str(stem),str(p/(release+'.js')),id],cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
    subprocess.run(['python',str(root/'tools/audit-v124/replay-render.py'),str(stem),'normal'],cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
   assert 'without GL errors' in log.read_text()
   assert all(Path(str(stem)+'-'+label+'.png').exists() for _,_,label in poses)
   for suffix in ['.bin','.json']:Path(str(stem)+suffix).unlink(missing_ok=True)
  except Exception as e:print('FAIL',id,release,repr(e),flush=True);return
 (d/f'{id}-poses.json').write_text(json.dumps(poses))
 print(id,'complete',poses,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:list(pool.map(run,ids))
