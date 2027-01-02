#!/usr/bin/env python3
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:3]);s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:120])
 s=s.replace(a,b,1)
rep('function build(stage,data){',Path(__file__).with_name('fold-repair.js').read_text()+'\nfunction build(stage,data){')
rep(' const colourCache=new Map;\n const cover=data.landCover;', ' const foldRepair=foldRepairV141(rows,terrain,base,mountain&&kind!=="swe");\n const colourCache=new Map;\n const cover=data.landCover;')
rep('  finish(start-50+32,nr);','  if(foldRepair)for(let k=nr*12;k<geo.length;k+=12)foldRepair.edit(geo,k);\n  finish(start-50+32,nr);')
dst.write_text(s)
