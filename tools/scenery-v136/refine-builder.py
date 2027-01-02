from pathlib import Path
p=Path("builder-prior.js");s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
replace("const offset=12+lane*27+rnd()*26;","const offset=7.4+lane*25+rnd()*18;")
replace("const h=terrain.renderHeight(p[0],p[1],q,q),radius=1.6+rnd()*2.9,height=(mountain?1.8:.8)+rnd()*(mountain?3.0:1.6),a=rnd()*6.283;","""const lc=landAt(p[0],p[1]);if(lc&&lc.tree>.70)continue;
   const h=terrain.renderHeight(p[0],p[1],q,q),radius=2.1+rnd()*3.2,gradient=Math.max(Math.abs(terrain.height(p[0]+5,p[1])-h),Math.abs(terrain.height(p[0],p[1]+5)-h))/5;
   if(gradient<.19)continue;
   const height=radius*(.28+rnd()*.32),a=rnd()*6.283;""")
replace("if(field<.22+(1-forestDensity)*.55)continue;","const tileCover=landAt((a+.5)*64,(b+.5)*64);if(tileCover?tileCover.tree+.20*tileCover.shrub<.30:field<.22+(1-forestDensity)*.55)continue;")
replace("for(let j=0;j<5;j++){","for(let j=0;j<(tileCover?9:5);j++){")
replace("Math.ceil(N*.19)","Math.ceil(N*(coverPixels?.25:.19))")
replace("clamp(lc.tree+.25*lc.shrub,0,1)","clamp(lc.tree+.25*lc.shrub-lc.water,-1,1)")
Path("builder.js").write_text(s,newline="\n")
