#!/usr/bin/env python3
"""Smooth only visual normals of existing full-WRC Sweden shoulder ribbon.
No vertex positions, triangle counts, colors, UV, colliders or heightAt changes."""
from pathlib import Path
import sys
src,dst,base,out=map(Path,sys.argv[1:5]);s=src.read_text();old=base.read_text();b=old
def rep(s,x,y):
 assert s.count(x)==1,(x[:100],s.count(x));return s.replace(x,y)
b=rep(b,'smoothNormals?normalAt(p,norm):norm,t[0],t[1]',"typeof smoothNormals==='function'?smoothNormals(p,norm,t):smoothNormals?normalAt(p,norm):norm,t[0],t[1]")
anchor='  for(let i=start;i<end;i+=2){\n   const j=Math.min(i+2,end),w=rows[i][5],W=rows[j][5],st=i-50,ss=j-50;'
b=rep(b,anchor,'''  const snowShoulderNormals=new Map;
  const bankPoint=(k,o,sign)=>{const q=pos(k,sign*(rows[k][5]+o));q[2]=lerp(q[2],terrain.height(q[0],q[1]),smooth(o/8))-.14*smooth(o/11);return q;};
  const snowNormal=(k,o,sign)=>{
   const key=k+','+o+','+sign;if(snowShoulderNormals.has(key))return snowShoulderNormals.get(key);
   const lo=Math.max(10,k-2),hi=Math.min(rows.length-53,k+2),a=bankPoint(lo,o,sign),b=bankPoint(hi,o,sign);
   const v=[0,1.3,5,11],idx=v.indexOf(o),cl=v[Math.max(0,idx-1)],ch=v[Math.min(3,idx+1)],c=bankPoint(k,cl,sign),d=bankPoint(k,ch,sign);
   const tx=b[0]-a[0],ty=b[1]-a[1],tz=b[2]-a[2],sx=d[0]-c[0],sy=d[1]-c[1],sz=d[2]-c[2];
   let nx=ty*sz-tz*sy,ny=tz*sx-tx*sz,nz=tx*sy-ty*sx;if(nz<0){nx=-nx;ny=-ny;nz=-nz;}
   const l=Math.hypot(nx,ny,nz)||1,q=[nx/l,ny/l,nz/l];snowShoulderNormals.set(key,q);return q;
  };
  for(let i=start;i<end;i+=2){
   const j=Math.min(i+2,end),w=rows[i][5],W=rows[j][5],st=i-50,ss=j-50;''')
b=rep(b,'''if(sign>0)quad(v0,v1,v2,v3,uv,cc,2);else quad(v1,v0,v3,v2,[uv[1],uv[0],uv[3],uv[2]],cc,2);''','''const nsm=kind==='swe'?((p,n,t)=>snowNormal(Math.round(t[1])+50,t[0],sign)):false;
     if(sign>0)quad(v0,v1,v2,v3,uv,cc,2,nsm);else quad(v1,v0,v3,v2,[uv[1],uv[0],uv[3],uv[2]],cc,2,nsm);''')
s=rep(s,old,b);dst.write_text(s);out.write_text(b)
