import os,sys,json,subprocess,pathlib,time
root=pathlib.Path.cwd(); dest=root.parent/'rally-v140-root-gate';dest.mkdir(exist_ok=True)
manifest=json.load(open('dist/assets/full-wrc-v132/manifest.json'))
ids=sys.argv[1:] or ['corsica-ss01','corsica-ss08','monte-carlo-ss14','monte-carlo-ss01','portugal-ss02','portugal-ss03','portugal-ss08','portugal-ss10','spain-ss14','spain-ss15','germany-ss02','germany-ss16','wales-ss12','sweden-ss08']
env=dict(os.environ,QA_FULL_TEXTURES='1',RALLY_WIDTH='640',RALLY_HEIGHT='360',RALLY_SEAT='chase',RALLY_HDR_PROFILE='1',RALLY_STEER='0',LP_NUM_THREADS='1',MESA_SHADER_CACHE_DISABLE='false',MESA_SHADER_CACHE_DIR='/tmp/rally-shader-cache')
stages={s['id']:s for s in manifest['stages']}
for id in ids:
 p=dest/id; screenshot=pathlib.Path(str(p)+'-normal-scene.png')
 try:
  with open(str(p)+'.log','w') as f:
   subprocess.run(['node','tools/scenery-v136/trace-stage.cjs',str(stages[id]['length']*.48),str(p),os.environ.get('RALLY_AUDIT_RUNTIME','dist/rally.js'),id],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=200)
   subprocess.run(['python','tools/audit-v124/replay-render.py',str(p),'normal'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=200)
  assert screenshot.exists()
  text=pathlib.Path(str(p)+'.log').read_text();assert 'without GL errors' in text
  for ext in ('.bin','.json'):pathlib.Path(str(p)+ext).unlink(missing_ok=True)
  print(id,'PASS',flush=True)
 except Exception as e:print(id,'FAIL',str(e),flush=True)
