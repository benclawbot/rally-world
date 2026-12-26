#!/usr/bin/env python3
"""Pack verified official ProcThreeTree assets into one <=2048px adaptive atlas;
generate opt-in source copy. Re-use exact verified V81 loader and instancing."""
import argparse,base64,hashlib,json,pathlib
from io import BytesIO
import numpy as np
from PIL import Image
P=pathlib.Path(__file__).resolve().parent; G=P.parent/'assets-work'
p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('destination',type=pathlib.Path);p.add_argument('--asset-dir',type=pathlib.Path,default=P/'assets');a=p.parse_args()
assert a.source.resolve()!=a.destination.resolve();O=a.asset_dir;O.mkdir(parents=True,exist_ok=True)
official=json.load(open(G/'generated/manifest.json'))['upstream']
assert official['commit']=='1f01a078431417b9f16c0e23292354a81f133fa9' and official['license']=='MIT' and official['packageSHA256']=='13b600438135fff019bdd8504414f79c356e66e4aff1141031bb6476030f534e'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
all_assets={}
# Explicit authorization and upstream hash validation of each generated manifest.
dirs=['generated','refined','silhouette-norway-spruce-crossed','silhouette-scots-pine-crossed','birch-dense','regional','regional-compact','compact-existing','regional-final','regional-extra-shrubs','dense-grass','sprig-volume-final']
for name in dirs:
 D=G/name
 if not (D/'manifest.json').exists():continue
 m=json.load(open(D/'manifest.json'));assert m['upstream']['commit']==official['commit']
 for q in m['models']:all_assets[q['id']]=(q,D)
# Optional compact assets delivered separately, same pinned source.
for D in sorted(G.glob('compact-*'))+sorted(G.glob('shrub-compact*')):
 if not (D/'manifest.json').exists():continue
 m=json.load(open(D/'manifest.json'))
 if m.get('upstream',{}).get('commit')!=official['commit']:continue
 for q in m['models']:all_assets[q['id']]=(q,D)
for D in sorted(G.glob('fine-finished-*'))+sorted(G.glob('native-fine-final-*'))+sorted(G.glob('native-fine-finished-*'))+sorted(G.glob('fine-final-*')):
 if not (D/'manifest.json').exists():continue
 m=json.load(open(D/'manifest.json'));assert m['upstream']['commit']==official['commit']
 for q in m['models']:
  if q['lods']['near']['triangles']<=4500:all_assets[q['id']]=(q,D)
def prefer(*ids):
 return next((x for x in ids if x in all_assets),ids[-1])
for canonical,variant in [('norway-spruce','sprig-volume-spruce-fine'),('scots-pine','sprig-volume-pine-fine'),('silver-birch',prefer('silver-birch-fine','silver-birch-compact'))]:
 if variant in all_assets:
  q,D=all_assets[variant];all_assets[canonical]=({**q,'id':canonical,'sourceID':variant},D)
wanted=['norway-spruce','scots-pine','silver-birch','english-oak','european-rowan','italian-stone-pine','mediterranean-olive','winter-birch','mountain-pine','deer-fern','lady-fern','meadow-grass','woodland-grass','bilberry','common-heather','rosemary','arctic-heather','spiny-saltbush','century-plant','dry-tussock']
models=[all_assets[name] for name in wanted if name in all_assets];assert 8<=len(models)<=20
available={q['id'] for q,D in models}
def use(*ids):
 return next((i for i in ids if i in available),None)
S=use('norway-spruce');N=use('scots-pine',S);B=use('silver-birch');Oa=use('english-oak',B);R=use('european-rowan',B);I=use('italian-stone-pine',N);Ol=use('mediterranean-olive',Oa);W=use('winter-birch',B);M=use('mountain-pine',S);Sp=use('alpine-spruce',S)
D=use('deer-fern');L=use('lady-fern',D);Mg=use('meadow-grass');Wg=use('woodland-grass',Mg);Bi=use('bilberry',L);H=use('common-heather',Bi);Ro=use('rosemary',H);Ah=use('arctic-heather',H);Sa=use('spiny-saltbush',Ro);C=use('century-plant',Ro);Dt=use('dry-tussock',Mg)
assert all([S,N,B,D,L,Mg,Wg,Bi,H])
# World and warm-stage far atlas source shape maps are generated from the
# identical per-slot species chosen by the runtime. Old terrain/root IDs remain.
warm=[S,N,Sp,S,N,B,Oa,R,B,Oa,Bi,H,Bi,Ah,H,D,L,Wg,Mg]
cold=[S,N,S,Sp,S,S,Sp,W,M,W,Ah,H,Ah,Ah,H,Ah,Ah,Dt,Dt]
dry=[I,I,N,I,I,Ol,Ol,Oa,Ol,Oa,Ro,Sa,Ro,Sa,Ro,Ro,Sa,Dt,Dt]
world=warm+[S,N,I,I,Ol,Ol,Ol]
tufts=[Mg,D,Wg,Bi,Dt,H,L,Dt,H,Mg,Ro,Sa,Dt,Ah,Wg,C]
palettes={'world':world,'stages':{k:(cold if k in ('swe','alp') else dry if k in ('por','sar') else warm) for k in ['fir','fin','por','sar','alp','swe','ger','wal']},'tufts':tufts}
frames={}
for folder in ['impostors','birch-dense-impostors','silhouette-norway-spruce-crossed-impostors','silhouette-scots-pine-crossed-impostors','tuft-impostors','regional-impostors','regional-tuft-impostors','extra-tuft-impostors','shrub-compact-impostors','regional-extra-shrub-impostors','fine-birch-impostors','native-fine-impostors','fine-conifer-impostors','fine-needle-impostors','fine-grass-impostors','dense-grass-impostors','sprig-volume-impostors']:
 D=G/folder
 if (D/'manifest.json').exists():
  for z in json.load(open(D/'manifest.json'))['models']:frames[z['id']]={**z,'folder':folder}
for D in sorted(G.glob('*fine*-impostors')):
 if (D/'manifest.json').exists():
  m=json.load(open(D/'manifest.json'))
  if 'models' in m and 'coordinateConvention' in m:
   for z in m['models']:frames[z['id']]={**z,'folder':D.name}
atlas=Image.new('RGBA',(2048,2048),(65,75,40,0));occ=np.zeros((8,8),dtype=bool);meta=[];data=[];offset=0
rects=[[0.,0.,.0005,.0005] for _ in range(40)]
large={'norway-spruce','scots-pine','silver-birch','english-oak','italian-stone-pine','mediterranean-olive'}
# Natural, independently selected botanical colour families. This is not
# a fit to historical atlas colours; source texture alpha/detail remains intact.
colors={'norway-spruce':[49,73,37],'scots-pine':[55,80,40],'silver-birch':[75,100,49],'english-oak':[64,88,43],'european-rowan':[73,101,49],'italian-stone-pine':[59,84,40],'mediterranean-olive':[86,102,69],'winter-birch':[82,91,68],'mountain-pine':[45,68,34],'alpine-spruce':[47,70,34],'deer-fern':[70,103,43],'lady-fern':[71,105,46],'meadow-grass':[85,111,48],'woodland-grass':[74,101,43],'bilberry':[65,93,42],'common-heather':[86,91,57],'rosemary':[82,100,62],'arctic-heather':[79,87,55],'spiny-saltbush':[95,107,77],'century-plant':[65,103,74],'dry-tussock':[121,110,70]}
def place(size):
 slots=size//256
 for y in range(9-slots):
  for x in range(9-slots):
   if not occ[y:y+slots,x:x+slots].any():occ[y:y+slots,x:x+slots]=True;return x*256,y*256
 raise RuntimeError('Packed atlas budget exceeded')
def calibrate(im,target,lo=.55,hi=1.24):
 ar=np.asarray(im).copy();mask=ar[:,:,3]>128
 if target and mask.any():
  raw=np.median(ar[mask,:3],axis=0);gain=np.clip(np.power(np.asarray(target)/np.maximum(raw,1),.78),lo,hi)
  ar[:,:,:3]=np.uint8(np.clip(ar[:,:,:3].astype(float)*gain[None,None],0,255))
 return Image.fromarray(ar)
# Allocate 512px large tree foliage first, then compact tiles to avoid
# fragmentation. 2048px max, one sampler; unused cells remain transparent.
jobs=[];gains={}
for slot,(q,D) in enumerate(models):
 for mat,tx in q['textures'].items():
  assert mat in ('wood','foliage')
  size=512 if mat=='foliage' and q['id'] in large else 256
  jobs.append((size,slot,q,D,mat,tx))
for size,slot,q,D,mat,tx in sorted(jobs,key=lambda z:-z[0]):
 x,y=place(size);gutter=6 if size==256 else 8;span=size-2*gutter
 im=Image.open(D/tx['albedo']).convert('RGBA').resize((span,span),Image.Resampling.LANCZOS)
 if mat=='foliage':
  raw=np.asarray(im);mask=raw[:,:,3]>128
  before=np.median(raw[mask,:3],axis=0) if mask.any() else np.array([128.,128.,128.])
  im=calibrate(im,colors[q['id']]);ar=np.asarray(im);after=np.median(ar[mask,:3],axis=0) if mask.any() else before
  gains[q['id']]=(after/np.maximum(1,before)).tolist()
 padded=np.pad(np.asarray(im),((gutter,gutter),(gutter,gutter),(0,0)),mode='edge');atlas.paste(Image.fromarray(padded),(x,y))
 idx=slot+(20 if mat=='wood' else 0);rects[idx]=[(x+gutter)/2048,(y+gutter)/2048,span/2048,span/2048]
for slot,(q,D) in enumerate(models):
 o={'id':q['id'],'kind':q['kind'],'seed':q['seed'],'sourceID':q.get('sourceID',q['id']),'sourceFolder':D.name,'lods':{},'colorTarget':colors.get(q['id']),'frame':frames.get(q.get('sourceID',q['id'])),'albedoGain':gains.get(q['id'],[1,1,1])}
 for ln in ['near','medium']:
  d=q['lods'][ln];chunks=[]
  for part in d['parts']:
   vf=D/part['vertexFile']; ix=D/part['indexFile'];assert sha(vf)==part['vertexSHA256'] and sha(ix)==part['indexSHA256']
   n=part['vertexCount'];ix=np.fromfile(ix,dtype='<u4');v=np.fromfile(vf,dtype='<f4').reshape(n,11)
   assert len(ix)==part['indexCount'] and len(ix)%3==0 and max(ix)<n and np.isfinite(v).all()
   x=np.empty((len(ix),12),dtype=np.float32);x[:,:11]=v[ix];norm=np.linalg.norm(x[:,3:6],axis=1)
   assert np.min(norm)>.8 and np.max(norm)<1.2
   x[:,3:6]/=norm[:,None];x[:,8:11]=np.sqrt(np.maximum(0,x[:,8:11]));x[:,11]=slot+(100 if part['material']=='wood' else 80);chunks.append(x)
  arr=np.concatenate(chunks);assert arr.shape[0]//3==d['triangles']
  cap=4500 if q['kind']=='tree' else 450;assert arr.shape[0]//3<=cap,(q['id'],ln,arr.shape[0]//3)
  bounds=[arr[:,:3].min(0).tolist(),arr[:,:3].max(0).tolist()]
  o['lods'][ln]={'first':offset,'count':len(arr),'bounds':bounds,'radius':float(np.max(np.linalg.norm(arr[:,:2],axis=1)))}
  offset+=len(arr);data.append(arr)
 meta.append(o)
arr=np.concatenate(data);maximum=np.maximum(np.abs(arr).max(0),.001);scale=np.minimum(30000,np.floor(32750/maximum));scale[11]=1
quant=np.round(arr*scale).astype('<i2');assert np.max(np.abs(quant.astype(float)/scale-arr))<.003
raw=quant.tobytes();buf=BytesIO();atlas.save(buf,format='WEBP',lossless=True,method=4,exact=True);atlasBytes=buf.getvalue()
name='proc-flora-v83-'+hashlib.sha256(atlasBytes).hexdigest()[:16]+'.webp';(O/name).write_bytes(atlasBytes)
pack={'schema':2,'vertices':len(arr),'scale':scale.tolist(),'models':meta,'upstream':official,'atlas':name,'atlasSHA256':hashlib.sha256(atlasBytes).hexdigest(),'packedSHA256':hashlib.sha256(raw).hexdigest(),'rects':rects,'palettes':palettes,'atlasOccupancy':int(occ.sum()),'frames':frames}
for f in (G/'generated').glob('*LICENSE*'):
 if f.is_file():(O/f.name).write_bytes(f.read_bytes())
(P/'proc-pack-v8.json').write_text(json.dumps(pack,indent=2))
s=a.source.read_text()
def rw(old,new):
 global s
 n=s.count(old);assert n==1,f'Expected exactly one anchor, got {n}: {old[:110]}'
 s=s.replace(old,new,1)
runtime=(P/'proc-runtime-v8c.js').read_text()
# Two species only or complete manifest supported; all other species stay unmodified.
rw('var RallyNaturalTrees=(()=>{', 'const PROC_META='+json.dumps(pack,separators=(',',':'))+';const PROC_PAYLOAD='+json.dumps(base64.b64encode(raw).decode())+';\n'+runtime+'\nvar RallyNaturalTrees=(()=>{')
rw('leather:"leather.jpg"},Ri=', 'leather:"leather.jpg",...(typeof location!=="undefined"&&new URLSearchParams(location.search).get("procTrees")==="1"?{procFlora:'+json.dumps(name)+'}:{})},Ri=')
rw('[L,E]=rallyCentroid(x,L,E);','[L,E]=RallyProcTrees.shader(x,L,E,worldMode,e["course.json"]?.stage?.typ);[L,E]=rallyCentroid(x,L,E);')
rw('compactPlants=RallyNaturalTrees.build(RallyStage.compactTreeMeshes(e["plants.raw"],e["plants.json"]),e["course.json"]?.stage?.typ,worldMode)', 'compactPlants=RallyProcTrees.build(RallyNaturalTrees.build(RallyStage.compactTreeMeshes(e["plants.raw"],e["plants.json"]),e["course.json"]?.stage?.typ,worldMode),e["course.json"]?.stage?.typ,worldMode)')
rw('Je.push(cover);be.push([0,0,0,1.72,1.67]);Ke.push([1,1,0]);','Je.push(cover);if(!RallyProcTrees.enabled||worldMode)be.push([0,0,0,1.72,1.67]);Ke.push([1,1,0]);if(RallyProcTrees.enabled&&!worldMode)RallyProcTrees.splitCover(cover,Je,Ke);')
# World instanced streams dynamically accommodate only new offline groups.
rw('const groups=plantStreams.groups,cards=plantStreams.crowns,shrubs=plantStreams.brush,vergeCards=plantStreams.blades;for(const g of groups)g.length=0;', 'const groups=plantStreams.groups,cards=plantStreams.crowns,shrubs=plantStreams.brush,vergeCards=plantStreams.blades;while(groups.length<cfg.plantMeta.length)groups.push(stream(12));for(const g of groups)g.length=0;')
rw('const ng=globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g;groups[cfg.plantMeta[ng]?ng:g].push', 'const ng=RallyProcTrees.highGroup(globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g,p,pass,leanWorld);groups[cfg.plantMeta[ng]?ng:g].push')
# WRC ground cover group and OW brush/card paths keep their original card for far distances.
rw('const model=stable&&(!lowOptics||Gn<115*115)?fixedTrees[A][K/12]:0;', '''const model=stable&&(!lowOptics||Gn<115*115)?fixedTrees[A][K/12]:0;
    if(RallyProcTrees.isCover(A)){
     if(E===1||Gn>=far*far||!RallyStage.insidePlant(visible,jt,ut,nr,sizes[K/4],sizes[K/4+2],sizes[K/4+1]))continue;
     const wgt=stable?RallyProcTrees.coverWeight(Math.sqrt(Gn),lowOptics):0,ca=RallyStage.coverage(Math.sqrt(Gn),fadeStart,far)*(1-wgt);
     if(ca>.025){for(let j=0;j<12;j++)Pe[P++]=W[K+j];Pe[P++]=1;Pe[P++]=1;Pe[P++]=0;Pe[P++]=19+.25*ca;}
     if(wgt>.025){for(let j=0;j<11;j++)we[R++]=W[K+j];we[R++]=wgt;}continue;
    }''')
rw('t.drawArraysInstanced(t.TRIANGLES,N,z,W),ht&&Z&&t.drawArraysInstanced(t.TRIANGLES,N+z,Z,ht)', '''(()=>{const meta=be[A],extra=meta[7]||0;
 if(RallyProcTrees.enabled&&extra){if(ht)t.drawArraysInstanced(t.TRIANGLES,meta[6],extra,ht);if(W>ht){for(let j=0;j<3;j++)t.vertexAttribPointer(5+j,4,t.FLOAT,false,48,de+ht*48+16*j);t.drawArraysInstanced(t.TRIANGLES,N,z,W-ht);}}
 else{t.drawArraysInstanced(t.TRIANGLES,N,z,W);if(ht&&Z)t.drawArraysInstanced(t.TRIANGLES,N+z,Z,ht);}})()''')
rw('vergeCards.push(ar[j+0],ar[j+1],ar[j+2],0,ar[j+8],ar[j+9],ar[j+6],ar[j+13],ar[j+10],ar[j+11],ar[j+12],ar[j+4]-19,1,1,0,19+.25*cov);continue;', '''const pg=RallyProcTrees.groundGroup(ar[j+4]-19,ar[j+6],ar[j+13]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;
     if(pc>.025)groups[pg].push(ar[j+0],ar[j+1],ar[j+2],0,ar[j+8],ar[j+9],ar[j+6],ar[j+13],ar[j+10],ar[j+11],ar[j+12],pc*cov);
     if((1-pc)*cov>.025)vergeCards.push(ar[j+0],ar[j+1],ar[j+2],0,ar[j+8],ar[j+9],ar[j+6],ar[j+13],ar[j+10],ar[j+11],ar[j+12],ar[j+4]-19,1,1,0,19+.25*cov*(1-pc));continue;''')
rw('vergeCards.push(o.x,o.z,o.y,0,o.cs,o.sn,o.h,o.phase,o.r,o.v,o.b,o.g-19,1,1,0,19+.25*cov);continue;', '''const pg=RallyProcTrees.groundGroup(o.g-19,o.h,o.phase),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;
     if(pc>.025)groups[pg].push(o.x,o.z,o.y,0,o.cs,o.sn,o.h,o.phase,o.r,o.v,o.b,pc*cov);
     if((1-pc)*cov>.025)vergeCards.push(o.x,o.z,o.y,0,o.cs,o.sn,o.h,o.phase,o.r,o.v,o.b,o.g-19,1,1,0,19+.25*cov*(1-pc));continue;''')
rw('vergeCards.push(x,z,y,source[i+3],source[i+4],source[i+5],source[i+6],source[i+7],source[i+8],source[i+9],source[i+10],source[i+11],1,1,0,19+.25*fade);', '''const pg=RallyProcTrees.groundGroup(source[i+11],source[i+6],source[i+7]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;
    if(pc>.025)groups[pg].push(x,z,y,source[i+3],source[i+4],source[i+5],source[i+6],source[i+7],source[i+8],source[i+9],source[i+10],pc*fade);
    if((1-pc)*fade>.025)vergeCards.push(x,z,y,source[i+3],source[i+4],source[i+5],source[i+6],source[i+7],source[i+8],source[i+9],source[i+10],source[i+11],1,1,0,19+.25*fade*(1-pc));''')
rw('RallyNaturalTrees.cardGroup(e["course.json"]?.stage?.typ,A)','RallyProcTrees.cardGroup(e["course.json"]?.stage?.typ,A)')
rw('if(A<10)Pe[P-1]=RallyFoliageV66.profile(A,null,e["course.json"]?.stage?.typ);','if(A<10)Pe[P-1]=RallyProcTrees.enabled?(["swe","alp"].includes(e["course.json"]?.stage?.typ)?2:1):RallyFoliageV66.profile(A,null,e["course.json"]?.stage?.typ);')
rw('let Ke=e["forest.json"].slice(),Zt=', 'let Ke=RallyProcTrees.cardMeta(e["forest.json"].slice()),Zt=')
rw('if(card&&model<.98){const c=cfg.cardMeta[g];','if(card&&model<.98){const c=RallyProcTrees.worldCard(g,p.biome,cfg.cardMeta[g]);')
a.destination.write_text(s)
print(json.dumps({'meshVertices':len(arr),'packedBytes':len(raw),'atlasBytes':len(atlasBytes),'asset':str(O/name),'models':[x['id'] for x in meta],'candidate':str(a.destination),'sourceSHA':sha(a.source),'candidateSHA':sha(a.destination)},indent=2))
