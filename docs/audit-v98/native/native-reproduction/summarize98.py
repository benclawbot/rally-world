from pathlib import Path
import math,collections,statistics,hashlib,json,sys
from PIL import Image,ImageChops,ImageStat
R=Path(__file__).parent;D=R/'evidence';O=R/'deliver';O.mkdir(exist_ok=True)
def J(n): return json.loads((D/n).read_text())
def h(o):return hashlib.sha256(json.dumps(o,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def ck(a,b):return {"equal":a==b,"count":len(a) if hasattr(a,"__len__") else None,"v97Sha":h(a),"v98Sha":h(b)}
def vv(label,mode,full,quality):
 q=('-full' if full else '')
 fn=lambda l:'candidate-'+mode+'-normal-'+l+q+'-0.json'
 if not (D/fn('B-'+label)).is_file():return
 a,b=[J(fn(k+'-'+label)) for k in ('A','B')];out={"label":label,"mode":mode,"graphics":quality,"entry":[a["sha"],b["sha"]],"browser":[a['browser'],b['browser']],"status":[a['status'],b['status']],"failures":[a['errors'],b['errors']],"source":"Actual in-engine WebGL2; no GPU or physical PC FPS claim."}
 A,B=[a['result'].get('visual'),b['result'].get('visual')]
 if not A or not B:
  (O/(label+'-comparison.json')).write_text(json.dumps(out,indent=2));return
 pa,pb=A['packet'],B['packet']
 for k in ['cellSet','cellsInDrawOrder','contactSamples','terrainSamples','start']:
  out[k]=ck(pa.get(k),pb.get(k))
 out['contactObjects']=sum(len(p[2]) for p in pa.get('contactSamples',[]))
 out['uploadMultiset']=ck(sorted(A['inputs']),sorted(B['inputs']))
 out['uploadedBytes']=sum(r[4]for r in A['inputs']);out['captureDrawSequence']=ck(A['submit'],B['submit']);out['cameraMatrixEvidence']=ck([{k:p.get(k)for k in ('view','headingApplied','pose','eye','t','drawn')}for p in A['poses']],[{k:p.get(k)for k in ('view','headingApplied','pose','eye','t','drawn')}for p in B['poses']]);out['potentiallyVisibleMissingTilesAtEveryCapture']=ck(A['missing'],B['missing'])
 out['missingAtEveryCapture']=[{"pose":x[0],"missingIn360":len(x[1]),"potentiallyInCamera":sum(int(i[1]) for i in x[1])} for x in A['missing']]; out['frameQueueGaps']={}
 for role,v in [('v97',A),('v98',B)]:
  if v.get('scripted'):
   c=v['scripted']['cells'];out['frameQueueGaps'][role]={'frames':len(c),'cellObservations':sum(x[2] for x in c),'outerMissing':sum(x[3]for x in c),'nearMissing':sum(x[4]for x in c),'underCarMissing':sum(not x[6]for x in c),'slowerThanNearLOD':sum(x[5]for x in c),'road':v['scripted']['edge'],'oneWayMetres':v['scripted']['oneWay']}
 if A.get('scripted')and B.get('scripted'):
  out['movingContacts']=ck(A['scripted']['contacts'],B['scripted']['contacts']);out['movingPaintedPoses']=ck(A['scripted']['rendered'],B['scripted']['rendered'])
 if A.get('scripted'):
  cb={f'route-{i}':(x,z)for i,_,x,z in A['scripted']['rendered']}; observations=[]
  for tag,ls in A['missing']:
   if tag not in cb: continue
   cx,cz=cb[tag]
   for xy,inside in ls:
    if inside:
     x,z=map(int,xy.split(':'));observations.append(math.hypot((x+.5)*256-cx,(z+.5)*256-cz))
  out['potentiallyInFrustumButUnresident']={'observationCount':len(observations),'centerDistanceMetres':[round(min(observations),2),round(max(observations),2)]if observations else None,'centersInsideNominal4100m':sum(d<4100 for d in observations),'note':'Full-tier renderer admits eligible cell centers within 4,100 m + 256 m conservative border; a frustum intersection in the far guard band is not by itself proof of a visible hole. Same cell identities/potential visibility at all compared captures are reported separately.'}
 out['screens']=[];keys=set(A['captures'])|set(B['captures'])
 for k in sorted(keys):
  fa,fb=A['captures'][k],B['captures'][k];x,y=[Image.open(D/f).convert('RGB')for f in (fa,fb)];diff=ImageChops.difference(x,y);width,height=x.size;ch=diff.convert('L').histogram()
  out['screens'].append({'camera':k,'size':x.size,'exactRGB':not bool(diff.getbbox()),'meanAbsoluteRGB':ImageStat.Stat(diff).mean,'percentLumaOver2':round(sum(ch[3:])*100/(width*height),5),'imageStdDev':round(ImageStat.Stat(x.convert('L')).stddev[0],3),'v97PngSHA256':hashlib.sha256((D/fa).read_bytes()).hexdigest(),'v98PngSHA256':hashlib.sha256((D/fb).read_bytes()).hexdigest(),'fileA':fa,'fileB':fb})
 out['transfers']={};out['drawsByCapture']=[]
 if pa.get('start'):
  X,Z=pa['start'][:2]
  for role,j in [('v97',a),('v98',b)]:
   allSends=j['result']['workers']['sends'];count=len(j['result']['workers']['pools'][0]['tasks'])
   d={k:collections.Counter()for k in ('near','far')};total=0
   for x in allSends[:count]:
    far=math.hypot((x['ix']+.5)*256-X,(x['iz']+.5)*256-Z)>2650;k='far' if far else 'near';f=x.get('fieldBytes',{});d[k].update(f);d[k]['jobs']+=1;d[k]['backingBytes']+=x.get('backingBytes',0);total+=sum(f.values())
   out['transfers'][role]={'allWorkerTypedBytes':total,**d}
  def perTile(j):
   w=j['result']['workers'];return {(t['ix'],t['iz']):t['backingBytes']for t in w['sends'][:len(w['pools'][0]['tasks'])]}
  am,bm=perTile(a),perTile(b)
  def quant(m):
   vals=sorted(m.values());return {key:vals[math.ceil(len(vals)*p)-1] for key,p in [('p50',.5),('p95',.95),('p99',.99),('max',1)]}
  out['individualHandoff']={'method':'nearest-rank over unique matched initial tile coordinate, typed backing-store bytes, not time or memory peak','sameCoords':am.keys()==bm.keys(),'v97Bytes':quant(am),'v98Bytes':quant(bm),'smaller':sum(am[k]>bm[k]for k in am if k in bm),'equal':sum(am[k]==bm[k]for k in am if k in bm),'larger':sum(am[k]<bm[k]for k in am if k in bm)}
  writeOnce=set()
  for g in A['submit']:
   name,passId=g['name'],g['pass']; 
   if passId!=0 or name in writeOnce: continue
   writeOnce.add(name);cellPos=(X,Z)
   if name.startswith('route-')and A.get('scripted'):
    for idx,_,cx,cz in A['scripted']['rendered']:
     if idx==int(name[6:]):cellPos=cx,cz;break
   buckets=collections.defaultdict(lambda:[0,0]);totalTri=0
   for row in g['items']:
    mesh,ty,cnt,ins=row;tri=cnt//3*ins;totalTri+=tri
    if '/'not in mesh:
     key='shared-or-other'
    else:
     pos,k=mesh.split('/');ax,az=map(int,pos.split(':'));d=math.hypot((ax+.5)*256-cellPos[0],(az+.5)*256-cellPos[1]);key=('far:'if d>2650 else 'near:')+k
    buckets[key][0]+=1;buckets[key][1]+=tri
   out['drawsByCapture'].append({'camera':name,'mode':'main world pass only, excludes separately-submitted trees, cars, etc. HUD/exposure not included','draws':len(g['items']),'allTriangles':totalTri,'drawsAndTrianglesByDistanceAndMesh':dict(buckets)})
 (O/(label+'-comparison.json')).write_text(json.dumps(out,indent=2));print(label,out['status'],out['uploadMultiset']['equal'],out['captureDrawSequence']['equal'],sum(i['exactRGB']for i in out['screens']),len(out['screens']),{k:v['allWorkerTypedBytes']for k,v in out['transfers'].items()})
def timings():
 out={}
 for f in sorted(list(D.glob('*.json'))):
  if not any(z in f.name for z in ('-A1-','-A2-','-A3-','-B1-','-B2-','-B3-','-A-warm-','-B-warm-')):continue
  j=json.loads(f.read_text());r=j['result'];w=r.get('bootStats',{}).get('world',{});m=r.get('marks',{});s=w.get('bootScheduleV97',{});cache=r.get('cached')or[];miss=r.get('miss')or[]
  group=('A'if '-A' in f.name else 'B')+('warm'if 'warm' in f.name and j['run']==1 else 'coldWarmSetup'if 'warm' in f.name else 'cold')
  out.setdefault(group,[]).append({'file':f.name,'sha256':j['sha'],'status':j['status'],'tileMs':s.get('tileWallMs'),'mainTileMs':s.get('mainTileMs'),'workerAwaitMs':s.get('workerWaitMs'),'firstControllableMs':r.get('firstUsable'),'firstFrameGPUWaitMs':m.get('gpu-frame-ready',0)-m.get('frame-submitted',0),'cacheHits':len(cache)if hasattr(cache,'__len__')else cache,'cacheMisses':len(miss)if hasattr(miss,'__len__')else miss,'assetRequests':len(j['routeCalls']),'workers':s.get('workers'),'jobs':s.get('requested'),'glError':r.get('final',{}).get('glError'),'wallTiming':'coldLike'if j['run']==0 else 'Cache Storage-return visit; local fixture, not WAN'})
 med={k:{field:statistics.median(r[field]for r in rows) for field in ('tileMs','mainTileMs','workerAwaitMs','firstControllableMs','firstFrameGPUWaitMs') if all(r.get(field)is not None for r in rows)}for k,rows in out.items()}
 strict={v:[z for z in out.get(v+'cold',[]) if any(t in z['file']for t in ('-'+v+'2-','-'+v+'3-'))]+out.get(v+'coldWarmSetup',[]) for v in ('A','B')}
 metric=('tileMs','mainTileMs','workerAwaitMs','firstControllableMs','firstFrameGPUWaitMs')
 def stats(rows):
  return {k:{'min':round(min(z[k] for z in rows),2),'median':round(statistics.median(z[k]for z in rows),2),'max':round(max(z[k]for z in rows),2)} for k in metric if rows and all(z[k]is not None for z in rows)}
 robust={'exactPairDesign':'Three cold like-for-like pairs: A2/B2, A3/B3, A-warm/B-warm initial (both enable prime-after-visit instrumentation; neither uses an asset cache hit on first visit). Omits the earlier A1 timing pilot on a different Playwright wrapper. The first pair A1/B1 is retained in raw results for transparency. Different medians show the modest tile timing difference is not stable.','exactPairs':{v:{'samples':[z['file']for z in rows],'ms':stats(rows)} for v,rows in strict.items()},'allFourColdContextsIncludingPilot':{v:stats(out.get(v+'cold',[])+out.get(v+'coldWarmSetup',[]))for v in ('A','B')},'warmIsOnePair':True}
 returns={v:(J(f'candidate-world-normal-{v}-warm-full-0.json'),J(f'candidate-world-normal-{v}-warm-full-1.json')) for v in ('A','B') if (D/f'candidate-world-normal-{v}-warm-full-1.json').exists()}
 if len(returns)==2:
  urlset=lambda q:{u.split('/assets/')[-1] for u in q['result']['urls']}
  extras=sorted(urlset(returns['B'][0])^urlset(returns['A'][0]))
  robust['cacheComparability']={'identicalReturnRequestSet':urlset(returns['A'][1])==urlset(returns['B'][1]),'prewarmManifestDifference':extras,'baselineExtraMissRequestRelativeToFirstUsableMs':{x[0]:x[2]-returns['A'][1]['result']['firstUsable'] for x in returns['A'][1]['result']['resources'] if x[0].removeprefix('/assets/')in extras},'interpretation':'Both visits served all startup fetches from native Cache Storage; the six additional V97 misses were post-ready ambient/engine WAV fetches. Top-level HTML, scripts and worker scripts still used the identical local route fixture.'}
 (O/'timings.json').write_text(json.dumps({'definitions':{'tileMs':'Total wall time for the initial Open World terrain-prewarm phase.','mainTileMs':'Accumulated elapsed time around page-side tile preparation/installation. Not a sampled JS CPU profile; includes renderer/driver work on that path.','workerAwaitMs':'Accumulated elapsed time on the page awaiting a ready worker tile; not the sum of all worker CPU usage.','firstFrameGPUWaitMs':'Elapsed interval between first frame submitted and its GPU-ready fence on the software renderer; not a per-frame GPU timer.','firstControllableMs':'Navigation to paint accepted, overlay gone and first genuine drivable control state. Actual keyboard motion was verified separately.'},'sensitivity':robust,'order':'V97 A1 before C2; then B1,A2,B2,A3,B3 then separate warm fixture A twice then B twice. Software Chromium/ANGLE, not physical PC. A1 pre-pinned Playwright 1.66.1, all other matched harness runs use 1.62.1 with same Chrome 158.0.8127.0.','raw':out,'medians':med},indent=2));print('timing',med)
if __name__=='__main__':
 for args in [('look','world',True,'high/full'),('compact','world',False,'low/compact'),('fafe','wrc',False,'low'),('settled','world',True,'high/full, drained at capture')]:vv(*args)
 timings()
