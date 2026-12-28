"""Reproduce the V97 queue experiment/candidate from the exact V96 public runtime. Does not publish."""
from pathlib import Path
import re,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('--experiment-workers',type=int,choices=[3,4],default=3);p.add_argument('--output-js',type=Path);args=p.parse_args()
root=Path(__file__).resolve().parents[2];dist=root/'dist';baseline='rally-a685ceba9f3bcc34.js'
digest=lambda b:hashlib.sha256(b).hexdigest()
raw=(dist/baseline).read_bytes();assert digest(raw)=='a685ceba9f3bcc3459ca6a0844256f41912269c9737bf1e8120cd4ccf68fe809'
s=raw.decode()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b,1)
if args.experiment_workers==4:
 one('assets={},event=false,decorRadius=0}={}){','assets={},event=false,decorRadius=0,fullBootV97=false}={}){')
 one('const count=small?(hw>=4&&mem>=4?1:0):(hw>=4?Math.min(3,Math.max(2,hw-2)):0);',
 '''const count=small?(hw>=4&&mem>=4?1:0):(hw>=4?Math.min(fullBootV97&&hw>=8&&mem>=8?%d:3,Math.max(2,hw-2)):0);'''%args.experiment_workers)
 one('limit=Math.max(2,count*2+1);','limit=Math.min(7,Math.max(2,count*2+1));')
one('let next=0,consumed=0,failed=false,closed=false;', '''let next=0,consumed=0,failed=false,closed=false;
 // Exclusive single-consumer boot path. Both legacy ordered gets and retained live
 // requests keep their old semantics. A packet is counted only when handed to a consumer.
 let bootWaiterV97=null,bootReaderV97=false,retainedV97=false;
 function takeV97(id,value){const t=tasks[id];consumed++;return {id,ix:t.ix,iz:t.iz,detail:t.detail,value};}
 function takeBootTile(){
  if(closed||failed||retainedV97||consumed>=tasks.length||waiting.size||bootWaiterV97)return Promise.resolve(null);
  bootReaderV97=true;
  const n=result.keys().next();if(!n.done){const id=n.value,value=result.get(id);result.delete(id);const packet=takeV97(id,value);pump();return Promise.resolve(packet);}
  return new Promise(resolve=>{bootWaiterV97=resolve;pump()});
 }''')
one('waiting.clear();result.clear();}', 'waiting.clear();if(bootWaiterV97){const wake=bootWaiterV97;bootWaiterV97=null;wake(null);}result.clear();}')
one('if(resolve){waiting.delete(msg.id);consumed++;resolve(value);}else result.set(msg.id,value);pump();','''if(resolve){waiting.delete(msg.id);consumed++;resolve(value);}
  else if(bootWaiterV97){const wake=bootWaiterV97;bootWaiterV97=null;wake(takeV97(msg.id,value));}
  else result.set(msg.id,value);pump();''')
one('if(failed||closed||consumed!==tasks.length)return false;','if(failed||closed||retainedV97||consumed!==tasks.length)return false;retainedV97=true;')
one('return {count,retain,generate,get(ix,iz,detail){if(closed||failed)', 'return {count,retain,generate,takeBootTile,get(ix,iz,detail){if(closed||failed||bootReaderV97)')
one('const pool=bootWorkerV95=globalThis.WorldGeometryWorkersV64?.start(pending.slice(),{seed:world.seed,small,assets,event:Greenvale.active,decorRadius:pcActive?pcWake+32:0})||null;',
'''const freshV97=tick===1&&tiles.size===0,canonicalV97=pending.slice(),pool=bootWorkerV95=globalThis.WorldGeometryWorkersV64?.start(canonicalV97,{seed:world.seed,small,assets,event:Greenvale.active,decorRadius:pcActive?pcWake+32:0,fullBootV97:freshV97&&!leanWorld})||null;
  // Do not reorder live/relocation tile work. All jobs, including the rear and the
  // complete safety halo, still have to reside before either first-facing camera is shown.
  const anyV97=freshV97&&typeof pool?.takeBootTile==='function',measureV97=rangeQuery?.get('qa')==='1',beginV97=measureV97?streamClock():0;
  let reorderedV97=0,workerMsV97=0,installMsV97=0,workerTilesV97=0,fallTilesV97=0;''')
one('if(pool&&!pool.failed&&pending.length){const [d,a,b,detail]=pending[0];let generated=null;try{generated=await pool.get(a,b,detail);}catch{}if(abandonedV95)throw Error("Renderer superseded");p=prepare(f,"worker",generated);}else p=prepare(f,true);',
'''if(pool&&!pool.failed&&pending.length){const at=measureV97?streamClock():0;let generated=null;
    if(anyV97){
     const packet=await pool.takeBootTile();if(abandonedV95)throw Error("Renderer superseded");
     if(packet){const q=canonicalV97[packet.id],idx=pending.indexOf(q);
      if(!q||idx<0||packet.ix!==q[1]||packet.iz!==q[2]||packet.detail!==q[3])throw Error("Tile scheduler returned a mismatched bootstrap packet");
      if(idx){pending.splice(idx,1);pending.unshift(q);reorderedV97++;}generated=packet.value;
     }else if(!pool.failed)throw Error("Tile worker stopped during startup");
    }else{const [,a,b,detail]=pending[0];try{generated=await pool.get(a,b,detail);}catch{}}
    if(abandonedV95)throw Error("Renderer superseded");
    const ready=measureV97?streamClock():0;if(measureV97)workerMsV97+=ready-at;
    p=prepare(f,"worker",generated);if(generated)workerTilesV97++;else fallTilesV97++;
    if(measureV97)installMsV97+=streamClock()-ready;
   }else{const before=pending.length,at=measureV97?streamClock():0;p=prepare(f,true);fallTilesV97+=before-pending.length;if(measureV97)installMsV97+=streamClock()-at;}''')
one('if(pool?.retain?.())tileWorker=pool;', '''if(anyV97&&reorderedV97){
     // Transparent foliage, near-equal depth ties and instance buckets depend on
     // Map insertion order. Restore the exact V96 order before any draw/PC plan.
     for(const q of canonicalV97){const k=tileKey(q[1],q[2]),t=tiles.get(k);tiles.delete(k);tiles.set(k,t);}
     updateDrawBuckets();
    }
    if(measureV97){const planes=f.world&&typeof RallyStage!=='undefined'?RallyStage.landscapePlanes(f.world,new Float64Array(24),5):null;
     const pass=drawBuckets[0];let visible=0;if(planes)for(const t of pass){if([t.terrain,t.road,t.objects].some(m=>m&&RallyStage.insideLandscape(m.bounds,planes)))visible++;}
     stats.bootScheduleV97={policy:anyV97?"ready-first":"ordered-or-sync",requested:canonicalV97.length,resident:tiles.size,fromWorkers:workerTilesV97,sync:fallTilesV97,reordered:reorderedV97,workers:pool?.count||0,workerWaitMs:workerMsV97,mainTileMs:installMsV97,tileWallMs:streamClock()-beginV97,radialMain:pass.length,initialFrustum:planes?visible:null,drawRadius:farRadius,residentRadius:baseResident+370,guardBeyondBucket:(baseResident+370)-(farRadius+TILE+9)};
    }
    if(pool?.retain?.())tileWorker=pool;''')
if args.experiment_workers==3:
 one(',fullBootV97:freshV97&&!leanWorld','')
if args.output_js:
 args.output_js.write_bytes(s.encode());print(digest(s.encode()));raise SystemExit()
assert args.experiment_workers==3,'Experimental worker count is not approved.'
name='rally-'+digest(s.encode())[:16]+'.js';html=dist/'index.html';old=html.read_text();old=re.sub(r'<title>Rally World V97 ','<title>Rally World V96 ',old,count=1);old=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{baseline}">',old,count=1)
assert digest(old.encode())=='2a6511b4162d4299b8fc3b6473b1a5327d870a7e14e4ccda28fcff566265caea'
(dist/name).write_text(s);(dist/'rally.js').write_text(s);html.write_text(old.replace('<title>Rally World V96 ','<title>Rally World V97 ',1).replace('src="'+baseline+'"','src="'+name+'"',1))
print(name,digest(s.encode()))
