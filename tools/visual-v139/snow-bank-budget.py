#!/usr/bin/env python3
"""Reduce V138 snowbank tessellation on straight, smooth spans only.
Never changes road ribbon or terrain query, no runtime camera LOD/popping."""
from pathlib import Path
import sys
src,dst,base,out=map(Path,sys.argv[1:5]);s=src.read_text();old=base.read_text();b=old
def rep(s,a,z):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,z)
a='''for(let i=start;i<end;i+=2){
   const j=Math.min(i+2,end),w=rows[i][5],W=rows[j][5],st=i-50,ss=j-50;'''
z='''for(let i=start;i<end;){
   // RW_SNOW_BUDGET_V139: exact 4m spans only where road centerline and
   // elevation are almost linear. Curves/crests retain the original 2m
   // snowbank tessellation. Original terrain/physical berm is untouched.
   let step=2;
   if(kind==='swe'&&i+4<=end){
    const a=rows[i],m=rows[i+2],b=rows[i+4];
    const bend=Math.abs(Math.atan2(Math.sin(b[3]-a[3]),Math.cos(b[3]-a[3])));
    const lateral=Math.hypot(m[0]-(a[0]+b[0])*.5,m[1]-(a[1]+b[1])*.5);
    const vertical=Math.abs(m[2]-(a[2]+b[2])*.5);
    const bank=Math.abs(m[4]-(a[4]+b[4])*.5);
    if(bend<.105&&lateral<.105&&vertical<.065&&bank<.018)step=4;
   }
   const j=Math.min(i+step,end),w=rows[i][5],W=rows[j][5],st=i-50,ss=j-50;'''
b=rep(b,a,z)
a='''   }
  }
  finish(start-50+32,nr);
 }'''
z='''   }
   i=j;
  }
  finish(start-50+32,nr);
 }'''
b=rep(b,a,z)
s=rep(s,old,b);dst.write_text(s);out.write_text(b)
