from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
rep('for(const factor of [1,.85,.70,.54,.42]){','for(const extended of [false,true]){\n for(const factor of [1,.85,.70,.54,.42]){')
rep('  for(const side of [-1,1]){\n   const shot={kind:"low-pass",id:900000+Math.round(span*1000)*4+(side>0?1:0),start,end,progress:0,side,mode:"finish"};','  {const side=-1;\n   const shot={kind:"low-pass",id:900000+Math.round(span*1000)*4+(extended?2:0),start,end,progress:0,side,mode:"finish",finishExtendedV114:extended};')
rep('  if(plan)break;\n }\n cineFinishPlansV114.set(tape,plan);return plan;', '  if(plan)break;\n }\n if(plan)break;\n }\n cineFinishPlansV114.set(tape,plan);return plan;')
rep('shot.mode==="finish"?[.45,1.3,2.3,3.5,4.6,6.2,8.2,10.2,-.20]:low?', 'shot.mode==="finish"&&shot.finishExtendedV114?[.45,1.3,2.3,3.5,4.6,6.2,8.2,10.2,-.20]:low?')
rep('shot.mode==="finish"?[.96,1.38,1.90,2.65,3.60,4.8]:low?', 'shot.mode==="finish"&&shot.finishExtendedV114?[.96,1.38,1.90,2.65,3.60,4.8]:low?')
rep('if(!best||cost<best.cost)best={eye,side,cost,anchor,minDist,maxDist,samples,lenses:new Map()};','if(!best||cost<best.cost)best={eye,side,cost,anchor,minDist,maxDist,samples,lenses:new Map()};\n    if(shot.mode==="finish"){cache.set(shot.id,best);return best;}')
Path(sys.argv[2]).write_text(s)
