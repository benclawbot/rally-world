"""Condensed independent native proof. All inputs are real browser reports, not estimates."""
from pathlib import Path
import json, hashlib,statistics,collections,sys
D=Path(__file__).parent/'evidence';O=D.parent/'deliver'
A='579509b4ba501fdbff1dfb90d42ca8ddbb348fe95a09b442cfe638c2901886d8'
B='cfb335d48d91ed8f10e7168be262e7308c0861a33f843bba9a5eebd6403085ab'
def find(pat):
 f=next(iter(sorted(D.glob(pat))),None)
 return json.loads(f.read_text()) if f and f.stat().st_size else None
def digest(x):
 return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def compare(a,b):return {'equal':a==b,'baseline':digest(a),'candidate':digest(b)}
def save(name,v):
 (O/name).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def wk(q):
 r=q.get('result',{});return r,r.get('workers',{}),r.get('bootStats',{}).get('world',{}).get('bootScheduleV97',{})
def v96(q):
 r=q.get('result',{});b=r.get('bootFence',{});m=r.get('marks',{})
 return {'firstUsableMs':r.get('firstUsable'),'firstFrameGPUCompletedBeforeReady':m.get('gpu-frame-ready',float('inf'))<=m.get('first-frame',-1)<=m.get('ready',-1),'created':b.get('created'),'deleted':b.get('deleted'),'success':b.get('success'),'failed':b.get('failed'),'blockingWait':b.get('blockingWait'),'glError':r.get('final',{}).get('glError')}
def case(label,glob):
 q=find(glob)
 if not q:return None
 r,w,s=wk(q);b=v96(q);fault=q.get('fault')or{};common=q['sha']==B and q['status']=='PASS' and not q['errors']and b['glError']==0 and b['firstFrameGPUCompletedBeforeReady']and b['created']==1 and b['deleted']==1 and b['failed']==0 and b['blockingWait']==0
 out={'variant':q['variant'],'status':q['status'],'errors':q['errors'],'controlledResourceFailures':q.get('resourceFails',[]),'firstFrame':b,'final':r.get('final'),'passed':bool(common)}
 if label in ('malformedRoad','invalidCompactIndex','noWorker'):
  bad=w.get('corrupt');off=w.get('disabled',0);ret=w.get('retired')or[];sync=s.get('sync',0);total=s.get('requested',-1);resident=s.get('resident');worker=s.get('fromWorkers')
  out.update({'firstCorruptTileAndRequestId':bad,'workerAttemptsBlocked':off,'terminatedWorkers':len(ret),'workersWithJobsTerminated':sum(t[2]>0 for t in ret),'requested':total,'resident':resident,'synchronousOriginal':sync,'workerProvided':worker})
  out['passed']=bool(common and total==resident and total>0 and sync+worker==total and ((off>0 and sync==total)if label=='noWorker'else(bad and len(ret)>0 and sync>0)))
  if r.get('visual'):
   from PIL import Image,ImageChops,ImageStat
   base=find('*world-normal-A-compact-0.json')['result']['visual'];other=r['visual']
   a,b=base['captures'],other['captures'];screens=[]
   for tag,af in sorted(a.items()):
    x,y=[Image.open(D/f).convert('RGB')for f in(af,b[tag])];dif=ImageChops.difference(x,y);hist=dif.convert('L').histogram()
    screens.append({'camera':tag,'exactRGB':not bool(dif.getbbox()),'percentLumaOver2':round(sum(hist[3:])*100/(x.width*x.height),6)})
   out['renderedFallbackVsV97']={'cells':compare(base['packet']['cellSet'],other['packet']['cellSet']),'collision':compare(base['packet']['contactSamples'],other['packet']['contactSamples']),'roadTerrain':compare(base['packet']['terrainSamples'],other['packet']['terrainSamples']),'gpuUploads':compare(sorted(base['inputs']),sorted(other['inputs'])),'worldDrawOrder':compare(base['submit'],other['submit']),'screens':screens,'missingAtCameras':compare(base['missing'],other['missing'])}
 elif label=='contextRestore':
  out['recovery']={k:fault.get(k)for k in('sameRun','sameCourse','newRenderer','phase','view','losses','practice','glError','before')}
  out['passed']=bool(common and fault.get('sameRun')and fault.get('sameCourse')and fault.get('newRenderer')and fault.get('phase')=='ready' and r['final']['context']=='idle')
 else:
  out['interruption']={k:fault.get(k)for k in('msg','remainingPct','canRetry','game','ariaBusy','retried','workersBeforeRetry')}
  ar=fault.get('afterRetryDriveAudio')or{};ct=fault.get('cancelTest')or{};sh=fault.get('shell')
  if ct:
   out['interruption'].update({'extraDrawsAfterCancel':ct.get('additionalWebGLDraws'),'lateReadyOrGame':ct.get('liveOrReady'),'settledAudiblePeakAfterCancel':ct.get('settledPeak'),'settledMenuPlayingAfterCancel':ct.get('settledHTMLPlaying'),'afterRetryDriveAudioPeak':ar.get('maxActiveSignal'),'motion':sh.get('motion'),'reducedMotion':sh.get('reduced')})
  retry=fault.get('retried')or{}
  out['passed']=bool(common and not fault.get('game')and fault.get('canRetry')and retry and not retry.get('paused')and not retry.get('demo')and (label!='fenceCancel'or(ct and ct['additionalWebGLDraws']==0 and not ct['liveOrReady']and ct['settledPeak']<.0001 and not ct['settledHTMLPlaying']and ar.get('maxActiveSignal',0)>.0001)))
 return out
cases=[('malformedRoad','*world-normal-B-malformed-0.json'),('invalidCompactIndex','*world-normal-B-index-0.json'),('noWorker','*world-normal-B-nowork-0.json'),('contextRestore','*world-recovery-B-loss-0.json'),('nearBuildCancel','*world-cancelnear-B-cancel-0.json'),('fenceCancel','*wrc-fencecancel-B-fence-0.json')]
cs={k:c for k,p in cases if (c:=case(k,p))is not None};ordn={}
for typ in ('world','wrc'):
 od=find('ordinary-'+typ+'.json')
 if od:ordn[typ]={'passed':od.get('pass',False)and od['sha']==B,'entry':od['entry'],'debugHooksEnabled':od['drive']['debug'],'measureMarks':od['drive']['marks'],'views':od['views'],'drivenHUDSpeedKphAtCheck':od['drive']['speed'],'errors':od['errors'],'missingResponses':od['bad']}
def getVisual(pair):
 ret={}
 for tag in pair:
  j=find('*world-normal-'+tag+'-full-0.json');ret[tag]=j
 return ret
def reduce(a,b):
 if not a or not b:return None
 va=a['result']['visual'];vb=b['result']['visual'];subs={}
 for v in (va,vb):
  series=collections.defaultdict(list)
  for g in v['submit']:series[g['name']].append([g['pass'],g['items']])
  subs['A' if v is va else 'B']=series
 diff={}
 for k in sorted(subs['A']):
  av,bv=subs['A'][k],subs['B'][k];ordered=compare(av,bv)
  # If inter-tile insertion differs, still check actual mesh, draw operation, incidence, and counts, separately per shadow/main pass.
  normalized=lambda gs:sorted([(p,sorted(x))for p,x in gs])
  sortedMatch=compare(normalized(av),normalized(bv))
  diff[k]={'orderedMatch':ordered['equal'],'sameDrawMultisetPerPass':sortedMatch['equal'],'baselineDrawsPerPass':[(p,len(x))for p,x in av],'candidateDrawsPerPass':[(p,len(x))for p,x in bv],'baselineSubmissionSHA':ordered['baseline'],'candidateSubmissionSHA':ordered['candidate']}
 sr={};sa=va.get('settled')or[];sb=vb.get('settled')or[]
 for xa,xb in zip(sa,sb):
  ia,na,sta,pa,da=xa[:5];ib,nb,stb,pb,db=xb[:5];ar,br=xa[5]if len(xa)>5 else None,xb[5]if len(xb)>5 else None
  sr[str(ia)]={'sameStep':ia==ib,'queuePending':[pa,pb],'stableTicks':[sta,stb],'ticksToSettle':[na,nb],'observedDeferredEvictions':[da,db],'v97ResidentGpu':ar,'v98ResidentGpu':br,'sameResidentGpuSignatures':ar and br and ar==br}
 return {'pinnedWorldPasses':diff,'drainedState':sr,'extension_EXT_disjoint_timer_query_webgl2':[va['packet'].get('gpuTimerExtension'),vb['packet'].get('gpuTimerExtension')]}
pt=getVisual(('A-look','B-look'));stable=getVisual(('A-settled','B-settled'))
lif={'candidate':B,'note':'Independent native Chromium WebGL2 on synthetic fault fixtures, real browser workers, DOM/controller input, audio nodes, and WebGL loss/restore extension. A browser without acceleration reaching the unsupported-WebGL working recovery shell is a separate access condition, not a graphics run.','expectedCases':len(cases),'completedCases':len(cs),'ordinary':ordn,'cases':cs,'completeAndPassed':len(cs)==len(cases)and all(v['passed']for v in cs.values())and len(ordn)==2 and all(v['passed']for v in ordn.values())}
save('lifecycle.json',lif)
meta={'baseline':A,'candidate':B,'worker':'dc08d8df6ab9e47f6775c2bacdcf410e90713c2de6c09792b2e90731981752a4','browser':'Chromium 158.0.8127.0 / ANGLE SwiftShader; clean browser contexts on frozen locally fulfilled byte-for-byte distributions. Full branch masks the GPU identification extension to avoid the software low-quality downgrade. Not physical-PC FPS or WAN.','visualComparison':{k+'.json':k for k in ('look-comparison','compact-comparison','fafe-comparison')},'bootAndFaults':'lifecycle.json','timings':'timings.json','capturedRenderPasses':reduce(*pt.values()),'captureAtSettledRouteSteps':reduce(*stable.values()),'claims':['Measured typed-array transfers only, not download size, process memory, or raw GPU time.','Camera fixture is 300 m outward and back on the actual road 369 plus four cardinal/roof headings, deliberately no culling outside the initial forward view. It is not a physics driving benchmark.','Exact original mesh and index GPU inputs at boot, positions, collision samples and bounds are compared separately from time-sensitive moving pixels. Existing far-ring queue and LOD arrival variance are reported; this is not a general zero-pop or FPS claim.','Boot shielding requires the real first-frame GPU fence before first-ready/100%. End-to-end timing is not tile-only work. No GPU timer number is claimed even if a software extension is exposed.'],'lifecycleComplete':lif['completeAndPassed']}
if meta['captureAtSettledRouteSteps']:meta['visualComparison']['settled-comparison.json']='Camera/horizon proof with the queue drained per capture; not normal driving.'
save('independent-native-receipt.json',meta)
print(json.dumps({'cases':{k:v['passed']for k,v in cs.items()},'ordinary':{k:v['passed']for k,v in ordn.items()},'all':lif['completeAndPassed'],'settled':bool(meta['captureAtSettledRouteSteps'])}))
