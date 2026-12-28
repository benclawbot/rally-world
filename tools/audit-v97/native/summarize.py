from pathlib import Path
import collections,json,hashlib,statistics,math,sys,os
from PIL import Image,ImageChops,ImageStat
q=Path(__file__).parent;native=Path(os.environ.get('QA_EVIDENCE',q/'evidence'))
def sha(a):return hashlib.sha256(json.dumps(a,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def pct(a,x):return sorted(a)[min(len(a)-1,int((len(a)-1)*x))] if a else None
def summarize(f):
 j=json.loads(f.read_text());r=j['result'];s=r.get('start')or {};w=r.get('workers') or {};p=(w.get('pools')or[{}])[0];sends=[s for s in w.get('sends',[]) if s['pool']==0];d=w.get('delivers',[]); mp={s['id']:s for s in sends};arr={mp[id]['task']:t for id,t in d if id in mp};busy={s['w']:0 for s in sends};phys=dict(w.get('physical',[]))
 for s in sends:
  if s['id'] in phys:busy[s['w']]+=max(0,phys[s['id']]-s['at'])
 consumed,pairs=[],[]
 if p.get('any'):
  for i,*_,a,b in p['any']:
   if i>=0:pairs.append((i,a,b))
 elif p.get('get'):
  for i,(g,e) in enumerate(zip(p['get'],p['consumed'])):pairs.append((i,g[3],e[3]))
 present=set(arr); avoid=0;bad=0;remaining=set(present)
 for i,a,b in pairs:
  # Lower bound observed when a DIFFERENT still-unconsumed first-tier result was already posted to the pool while the awaited result was unavailable.
  other=min((arr[k] for k in remaining if k!=i),default=math.inf)
  wait=max(0,min(arr.get(i,b),b)-max(a,other));avoid+=wait
  if wait>1:bad+=1
  remaining.discard(i)
 retained=next((x for x in w.get('retentions',[]) if x[0]==0),None)
 gpu=r.get('bootFence')or {};m=r.get('marks')or {};stats=(r.get('bootStats')or {}).get('world')or {};physB=w.get('physical') or [];dl=w.get('delivers')or []
 # Native arrival sequence (not upload ordering), captures real disorder rather than synthetic only.
 last=-1;disorder=0
 for id,t in dl:
  if id not in mp:continue
  i=mp[id]['task']
  if i<last:disorder+=1
  last=max(last,i)
 return {'file':f.name,'sha256':j['sha'],'shell':j['htmlSha256'],'status':j['status'],'renderer':r.get('renderer'),'browser':j['browser'],'mode':j['mode'],'full':j['fullBranch'],'screen':(r.get('bootStats') or {}).get('render'),'hardware':[(r.get('bootStats')or{}).get('hardwareConcurrency'),(r.get('bootStats')or{}).get('mem')],'pool':p.get('count'),'jobs':len(p.get('tasks',[])),'queueSetHash':sha(sorted(p.get('tasks',[]))),'submissionCount':len(sends),'delivered':len(arr),'outOfOrderDeliveries':disorder,'aggregateWaitMs':round(sum(b-a for _,a,b in pairs),2),'otherResultAvailableWhileWaitingMs':round(avoid,2),'otherResultWaitOver1ms':bad,'nativeJobTurnaroundMedianMs':round(statistics.median(phys[s['id']]-s['at'] for s in sends if s['id'] in phys),2) if phys and sends else None,'workerActiveMs':{k:round(v,1) for k,v in busy.items()},'workerCrossThreadInitMs':[round(x['ready']-x['created'],1) for x in w.get('workers',[]) if 'ready' in x],'tileStartToRetainMs':round(retained[1]-p['start'],2) if retained else None,'tiles':stats.get('tiles'),'worldGeometryQuads':stats.get('quads'),'worldGeometryBytes':stats.get('bytes'),'retainedPCDecor':(stats.get('pcDecor')or{}).get('peakTiles'),'decorFallback':(stats.get('pcDecor')or{}).get('fallback'),'tileStageMs':m.get('lakes-start',0)-m.get('near-start',0) if 'near-start'in m else None,'firstSelectedFrameGPUObservedMs':m.get('gpu-frame-ready'),'GPUgateMs':m.get('gpu-frame-ready',0)-m.get('frame-submitted',0) if 'gpu-frame-ready'in m else None,'firstUsableRAFMs':r.get('firstUsable'),'workerSchedule':stats.get('bootScheduleV97'),'movement':r.get('final'),'jsErrors':j['errors'],'resourceFaults':j['resourceFails'],'syntheticDelayJobs':w.get('delays'),'intentionalBrokenPacket':w.get('corrupt'),'variant':j['variant']}
def compare(a,b,out):
 ja,jb=[json.load(open(f)) for f in [a,b]];va,vb=[j['result']['visual'] for j in [ja,jb]]
 if not va or not vb:raise ValueError('Not a visual pair')
 pa,pb=[v['packet'] for v in [va,vb]];res={}
 def ck(k,a,b):res[k]={'equal':a==b,'baselineSha256':sha(a),'candidateSha256':sha(b),'count':len(a) if hasattr(a,'__len__')else None}
 for k in ['cellSet','cellsInDrawOrder','contactSamples','terrainSamples','start']:
  ck(k,pa.get(k),pb.get(k))
 ck('gpuUploadMultiset',sorted(va['inputs']),sorted(vb['inputs']))
 ck('selectedWorkerMeshSamples',sorted(ja['result']['workers']['shapes']),sorted(jb['result']['workers']['shapes']))
 ck('cameraPoses',[[v['view'],v['eye'],v['pose'],v['t']] for v in va['poses']],[[v['view'],v['eye'],v['pose'],v['t']] for v in vb['poses']])
 res['collisionCount']=sum(len(p[2]) for p in pa.get('contactSamples',[]))
 res['totalGPUUploadByteCount']=sum(row[4] for row in va['inputs'])
 res['terrainCoverage']={k:{'frames':len(v['coverage']),'requiredCells':sum(c[2] for c in v['coverage']),'missing':sum(c[3] for c in v['coverage']),'nearMissing':sum(c[4] for c in v['coverage']),'nearWrongLOD':sum(c[5] for c in v['coverage']),'underCarMissing':sum(not c[6] for c in v['coverage'])}for k,v in [('V96',va),('candidate',vb)]}
 res['pixels']={}
 for role in va['files']:
  def screen(f,j):
   label=f.name.split(j['mode']+'-'+j['variant']+'-')[1].split('full-0.json')[0].removesuffix('0.json')
   return native/(j['version']+'-'+j['mode']+'-'+label+role+'.png')
  paths=[screen(f,j) for f,j in [(a,ja),(b,jb)]];im1,im2=[Image.open(p).convert('RGB') for p in paths];d=ImageChops.difference(im1,im2);l=d.convert('L').histogram();n=sum(l)
  res['pixels'][role]={'fileA':paths[0].name,'fileB':paths[1].name,'size':im1.size,'exactRGB':not d.getbbox(),'changedLumaGT2':sum(l[3:])/n,'changedLumaGT25':sum(l[26:])/n,'meanAbsoluteRGB':ImageStat.Stat(d).mean,'rmsRGB':ImageStat.Stat(d).rms}
 res['baselineRuntime']=ja['sha'];res['candidateRuntime']=jb['sha'];out.write_text(json.dumps(res,indent=2));return res
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='compare':
  r=compare(*[Path(i) for i in sys.argv[2:]]);print({k:v.get('equal') for k,v in r.items() if isinstance(v,dict) and 'equal' in v});print(r['terrainCoverage'],{k:round(v['changedLumaGT25'],4)for k,v in r['pixels'].items()})
 else:
  r=[summarize(f) for f in sorted(native.glob('*.json'))];print(json.dumps(r,indent=2))
