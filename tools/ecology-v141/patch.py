"""Highland-only ecological treeline, anchored to existing shelters.
Preserves original chosen population as the absolute cap, every protected
root byte-for-byte, original meshes and all distance-dependent LOD logic.
Main and worker receive the identical module.
"""
import sys,hashlib,re,json
from pathlib import Path
ANCHOR=' for(const o of candidates)out.push(o);\n return out;\n}\nfunction plant(world,x,z,kind'
REPLACEMENT=""" // RW_TREELINE_STANDS_V141: after the established per-tile cap, never
 // alter original road, settlement or shore vegetation. The same fixed
 // root list feeds rendering, streaming and off-road collisions.
 if(world.seed===61&&ix*TILE<1536&&(ix+1)*TILE>-3200&&iz*TILE<-3008&&(iz+1)*TILE>-6784){
  const inside=(x,z)=>x>-3104&&x<1440&&z>-6688&&z<-3104;
  const safe=(x,z)=>{
   if(!inside(x,z)||nearhouses.some(q=>Math.hypot(x-q.x,z-q.z)<Math.max(32,10*q.scale+16)))return false;
   if((world.settlements||[]).some(q=>Math.hypot(x-q.x,z-q.z)<(q.radius||270)+96))return false;
   const l=world.lakeAt(x,z);if(!l||l.water||!Number.isFinite(l.signedDistance)||l.signedDistance<Math.max(128,(l.bankWidth||0)+80))return false;
   const r=world.nearestRoad(x,z,180);if(r&&r.distance-r.width*.5<144)return false;
   return true;
  };
  const slope=(x,z)=>Math.hypot(world.rawHeight(x+12,z)-world.rawHeight(x-12,z),world.rawHeight(x,z+12)-world.rawHeight(x,z-12))/24;
  const survivors=[],move=[],anchors=[];
  for(const o of candidates){
   if(o.biome!=='alpine'||o.y<780||!safe(o.x,o.z)){survivors.push(o);continue;}
   const ridge=stand(o.x,o.z),s=slope(o.x,o.z);
   // Highland fictional climate: sheltered high-country stands can reach
   // up to ~930m, exposed ridges progressively open between 820 and 930m.
   const line=845+85*smooth((ridge-.32)/.46)-40*smooth((s-.30)/.38);
   if(o.y>line){move.push(o);continue;}
   survivors.push(o);
   if(o.y<846&&s<.43&&ridge>.42)anchors.push(o);
  }
  // Reuse only removed trees, near a genuinely existing lower-elevation
  // stand. No added instances over the old population, no geometry change.
  // No cross-tile replanting or close-road collision changes.
  for(const o of move){
   if(!anchors.length)break;
   const i=Math.floor(o.x*8),j=Math.floor(o.z*8),q=anchors[Math.floor(hash(i,j,1441)*anchors.length)];
   let placed=false;
   for(let k=0;k<4&&!placed;k++){
    const angle=TAU*hash(i,j,1450+k*2),rad=10+18*hash(i,j,1451+k*2),x=q.x+rad*Math.cos(angle),z=q.z+rad*Math.sin(angle);
    if(x<x0+8||x>=x0+TILE-8||z<z0+8||z>=z0+TILE-8||!safe(x,z)||world.biomeAt(x,z)!=='alpine')continue;
    if(survivors.some(v=>Math.hypot(v.x-x,v.z-z)<7.6)||out.some(v=>v.kind!=='tree'&&Math.hypot(v.x-x,v.z-z)<(v.r||2)+3))continue;
    let y=opts.height(world,x,z);if(!(y<852&&y<o.y-20&&slope(x,z)<.48))continue;
    survivors.push({...o,x,z,y});placed=true;
   }
  }
  for(const o of survivors)out.push(o);
 }else for(const o of candidates)out.push(o);
 return out;
}
function plant(world,x,z,kind"""
def patch(s):
 assert s.count(ANCHOR)==1
 return s.replace(ANCHOR,REPLACEMENT)
def main():
 inp,dest=map(Path,sys.argv[1:]);s=inp.read_text();old=next(iter(set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',s))))
 source_dir=inp.resolve().parent;w=(source_dir/old).read_text()
 f=re.search(r"const fingerprint='([0-9a-f]{64})'",w).group(1)
 newf=hashlib.sha256((f+':RW_TREELINE_STANDS_V141:'+hashlib.sha256(REPLACEMENT.encode()).hexdigest()).encode()).hexdigest()
 pw=patch(w).replace(f,newf);name='world-geometry-worker-'+hashlib.sha256(pw.encode()).hexdigest()[:16]+'.js'
 d=dest/'dist';d.mkdir(parents=True,exist_ok=True)
 (d/'rally.js').write_text(patch(s).replace(old,name).replace(f,newf));(d/name).write_text(pw)
 if not(d/'assets').exists():(d/'assets').symlink_to(source_dir/'assets',target_is_directory=True)
 print(json.dumps(dict(runtime=str(d/'rally.js'),worker=name,fingerprint=newf)))
if __name__=='__main__':main()
