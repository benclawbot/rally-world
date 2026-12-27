import json,hashlib,statistics,sys
from pathlib import Path
from PIL import Image
import numpy as np
src=Path(__file__).resolve().parent; w=src/'work'; out=src/'verified-perf-v85.json'
def load(k):return json.loads((w/k).read_text())
def percentile(x):return {k:round(float(np.percentile(x,q)),3) for k,q in [('p50_ms',50),('p95_ms',95),('p99_ms',99)]}
report={'baseline_runtime_sha256':load('cpu-base-fixture.json')['sha'],'perf_only_sha256':load('cpu-proposed-fixture.json')['sha'],'runtime':'Production JS with mock-GL CPU timers; separately actual GLES3 draw stream executed via EGL llvmpipe. Not physical PC or browser scanout.'}
shots=[]
for scene,nums in [('static',[0,4]),('camera',[0,8,16]),('wrc',[0,3])]:
 for n in nums:
  im=[np.asarray(Image.open(w/f'{scene}-{v}-tree-{n:04d}.png')) for v in ['base','proposed']]
  assert np.array_equal(*im),(scene,n)
  shots.append({'scenario':scene,'frame':n,'rgba_sha256':hashlib.sha256(im[0].tobytes()).hexdigest(),'dimensions':list(im[0].shape[:2][::-1]),'identical':True})
 for v in ['base','proposed']: assert load(f'{scene}-{v}-native.json')['glErrors']==0
report['native_readbacks']=shots
report['camera_switch']={}
for v in ['base','proposed']:
 j=load(f'camera-{v}-native.json');report['camera_switch'][v]={'llvmpipe_ms':{i:round(j['frames'][i]['ms'],3) for i in [11,12,13]},'first_driver_frame':12,'native_errors':j['glErrors']};assert load(f'camera-{v}-fixture.json')['states'][12]['view'] is True
report['delayed_decor']={}
for name in ['gate-original','gate-candidate']:
 j=load(name+'-fixture.json');a=j['states'];report['delayed_decor'][name]={'real_removed_nearest_tile':j['evicted'],'presented':sum(bool(x['presented']) for x in a),'frames':len(a),'final':a[-1]['stats']['world']['pcDecor'],'resident_draws':a[2]['stats']['world']['draws']}
assert report['delayed_decor']['gate-original']['presented']==2
assert report['delayed_decor']['gate-candidate']['presented']==12
report['paired_150_frame_moving_drive']={}
for v in ['base','proposed']:
 j=load('cpu-'+v+'-fixture.json');a=j['states'];assert len(a)==150 and all(x['presented'] and not x['hits'] for x in a)
 report['paired_150_frame_moving_drive'][v]={'distance_m':a[-1]['worldDistance'],'hits':a[-1]['hits'],'cpu_paint':percentile([s['recordedMs'] for s in a]),'main_foliage':percentile([s['phases']['drawPlants:0'] for s in a]),'reflection_foliage_when_updated':percentile([s['phases']['drawPlants:1'] for s in a if 'drawPlants:1' in s['phases']])}
a,b=[load(f'cpu-{v}-fixture.json')['states'] for v in ['base','proposed']]
assert all(x['pose']==y['pose'] and x['speed']==y['speed'] and x['worldDistance']==y['worldDistance'] for x,y in zip(a,b));report['paired_150_frame_moving_drive']['same_physics_every_frame']=True
if len(list(w.glob('repeat-*-*-fixture.json')))==4:
 r=report['main_thread_cpu_abba']={}
 for v in ['base','proposed']:
  for num in [1,2]:
   z=load(f'repeat-{v}-{num}-fixture.json')['states'];assert len(z)==120 and all(x['presented'] for x in z)
   r[f'{v}-{num}']={'main_foliage_cpu':percentile([a['phases']['drawPlants:0__cpu'] for a in z]),'main_foliage_wall':percentile([a['phases']['drawPlants:0'] for a in z])}
out.write_text(json.dumps(report,indent=2)+'\n')
print('PASS: seven matching native readbacks; real delayed decoration 2/12 vs 12/12; 150 identical driving poses; cockpit before and after.')
if 'main_thread_cpu_abba' in report:print(json.dumps(report['main_thread_cpu_abba'],indent=1))
