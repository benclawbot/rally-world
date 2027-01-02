from pathlib import Path
import json
a=json.load(open(Path(__file__).with_name('base-relocation.json')))
b=json.load(open(Path(__file__).with_name('trial-relocation.json')))
assert a['requested']==b['requested']==96
assert a['gl']==b['gl'];assert a['final']==b['final']
assert a['worker']['requested']==b['worker']['requested']==a['worker']['fromWorkers']==b['worker']['fromWorkers']==96
assert a['worker']['sync']==b['worker']['sync']==0
for k in ['resident','radialMain','initialFrustum','drawRadius','residentRadius','guardBeyondBucket']:assert a['worker'][k]==b['worker'][k],k
A,B=sum(a['bytes'].values()),sum(b['bytes'].values())
result={'workerPayloadBaselineBytes':A,'workerPayloadCandidateBytes':B,'workerPayloadReductionPct':100*(1-B/A),'relocationMsBaseline':a['relocationMs'],'relocationMsCandidate':b['relocationMs'],'relocationReductionPct':100*(1-b['relocationMs']/a['relocationMs']),'reused':b['worker']['reusedV143'],'geometryUploadExact':a['gl'],'residentGeometryExact':a['final'],'allWorkerJobsComplete':96,'syncFallbacks':0,'bootMsBaseline':a['bootMs'],'bootMsCandidate':b['bootMs'],'proof':'Actual hashed entry; mock DOM/GL records; actual worker thread transfers and actual upload byte hashes. Single cloud matched pair, not physical GPU timing.'}
print(json.dumps(result,indent=2))
