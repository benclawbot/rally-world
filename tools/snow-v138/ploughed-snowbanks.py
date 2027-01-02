#!/usr/bin/env python3
"""Rounded full-WRC Swedish shoulder snowbanks, matched rendered/physical height.
Original road ribbon, route, handling and colliders remain bit-identical.
Only the off-road ploughed verge gets a small common heightfield addition.
"""
from pathlib import Path
import sys
src,dst,base,out=map(Path,sys.argv[1:5]);s=src.read_text();old=base.read_text();b=old
def rep(s,x,y):
 assert s.count(x)==1,(x[:120],s.count(x));return s.replace(x,y)
b=rep(b,' function height(x,y,hint=null,known=false){',''' // RW_PLOUGH_SNOW_V138: a rounded ploughed bank rises beyond the actual
 // road edge, not inside the driven lane. Both render and contact query it.
 // Shape varies gradually over real-world distance rather than hard slabs.
 function snowBerm(x,y,q=null){
  if(kind!=='swe'||!q)return 0;
  const off=Math.max(0,q.d-q.row[5]);
  if(off<=.42||off>=5.8)return 0;
  const profile=smooth((off-.42)/1.12)*(1-smooth((off-2.35)/3.45));
  const variation=.53+.34*hillNoise(x/21+4,y/21-9)+.13*hillNoise(x/7+2,y/7+5);
  return profile*(.17+.35*variation);
 }
 function height(x,y,hint=null,known=false){''')
b=rep(b,'return lerp(rt, target,blend);','return lerp(rt, target,blend)+snowBerm(x,y,q);')
b=rep(b,'return {height,renderHeight,detailHeight,nearest:sp.nearest,sp,dem:!!dem};','return {height,renderHeight,detailHeight,snowBerm,nearest:sp.nearest,sp,dem:!!dem};')
# Keep original road strip and other biomes unchanged. Snow shoulder gets
# more lateral stations so there is a round shape at realistic width.
b=rep(b,'for(const [a,b] of [[0,1.3],[1.3,5],[5,11]]){','for(const [a,b] of (kind==="swe"?[[0,.42],[.42,1.3],[1.3,2.35],[2.35,3.7],[3.7,5.8],[5.8,11]]:[[0,1.3],[1.3,5],[5,11]])){')
b=rep(b,'const p=(k,o)=>{const q=pos(k,sign*(rows[k][5]+o));q[2]=lerp(q[2],terrain.height(q[0],q[1]),smooth(o/8))-.14*smooth(o/11);return q;};','''const p=(k,o)=>{const q=pos(k,sign*(rows[k][5]+o));if(kind==="swe"){
      const near=terrain.nearest(q[0],q[1],2),bank=terrain.snowBerm(q[0],q[1],near);
      const h=terrain.height(q[0],q[1],near,true);
      q[2]=lerp(q[2],h-bank,smooth(o/8))+bank-.14*smooth(o/11);
     }else q[2]=lerp(q[2],terrain.height(q[0],q[1]),smooth(o/8))-.14*smooth(o/11);
     return q;};''')
s=rep(s,old,b);dst.write_text(s);out.write_text(b)
