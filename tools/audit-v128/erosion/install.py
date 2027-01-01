import argparse,hashlib,pathlib,re
ap=argparse.ArgumentParser();ap.add_argument('runtime');ap.add_argument('worker');ap.add_argument('out');a=ap.parse_args()
P=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
s=pathlib.Path(a.runtime).read_text();w=pathlib.Path(a.worker).read_text();combined=P.joinpath('combined.b64').read_text();sky=P.joinpath('sky.b64').read_text()
def rep(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b)
def geom(s):
 s,n=re.subn("const worldErosionV115Encoded='[^']+';","const worldErosionV115Encoded='"+combined+"';",s);assert n==1
 return s
s=geom(s);w=geom(w)
wname='world-geometry-worker-'+hashlib.sha256(w.encode()).hexdigest()[:16]+'.js'
s=rep(s,pathlib.Path(a.worker).name,wname)
out.joinpath(wname).write_text(w)
# Decompress row-predictive skyline packed from exact same 64m field as tiles.
s,n=re.subn(r'const skylineDataV121=decodeRallyBytes\("[^"]+"\);',f'const skylinePackedV128="{sky}";let skylineDataV121=null;\nfunction unpackSkylineV128(){{const src=decodeRallyBytes(skylinePackedV128),out=new Uint8Array(505*287*3);let at=0,o=0;function read(){{let v=0,b,shift=0;do{{b=src[at++];v|=(b&127)<<shift;shift+=7;}}while(b&128);return (v>>>1)^-(v&1);}}for(let j=0;j<287;j++){{let h=0,d=0,c=0;for(let i=0;i<505;i++){{d+=read();h+=d;c+=read();out[o++]=h&255;out[o++]=h>>>8;out[o++]=c;}}}}if(at!==src.length)throw Error("Skyline residual decode mismatch");return out;}}',s);assert n==1
s=rep(s,'ridgeFieldV85=new Float32Array(251*142);','skylineDataV121=unpackSkylineV128();ridgeFieldV85=new Float32Array(505*287);')
s=rep(s,'ox=(eye[0]+16000)/128,oy=(eye[1]+9000)/128','ox=(eye[0]+16128)/64,oy=(eye[1]+9152)/64')
s=rep(s,'const dx=dirs[i*2]/128,dy=dirs[i*2+1]/128','const dx=dirs[i*2]/64,dy=dirs[i*2+1]/64')
s=rep(s,'if(gx<0||gx>250||gy<0||gy>140.625)break;','if(gx<2||gx>502||gy<2.375||gy>283.625)break;')
s=rep(s,'const sx=Math.min(249.999,gx),sy=Math.min(140.999,gy),ix=Math.floor(sx),iy=Math.floor(sy),at=ix+251*iy;','const sx=Math.min(503.999,gx),sy=Math.min(285.999,gy),ix=Math.floor(sx),iy=Math.floor(sy),at=ix+505*iy;')
s=rep(s,'y1=el[at+251]+fx*(el[at+252]-el[at+251])','y1=el[at+505]+fx*(el[at+506]-el[at+505])')
s=rep(s,'nx=-((1-fy)*(el[at+1]-el[at])+fy*(el[at+252]-el[at+251]))/128;','nx=-((1-fy)*(el[at+1]-el[at])+fy*(el[at+506]-el[at+505]))/64;')
s=rep(s,'ny=-(y1-y0)/128;','ny=-(y1-y0)/64;')
s=rep(s,'skylineDataV121[(at+251)*3+2]+fx*skylineDataV121[(at+252)*3+2]','skylineDataV121[(at+505)*3+2]+fx*skylineDataV121[(at+506)*3+2]')
# Retain exact radial extrema; sample the material geometry at half the old
# interval. Keep stripe work <= V127 by reducing each incremental stripe.
x=re.search(r'const ridgeStationsV121=\[(.*?)\];',s,re.S)
assert x
s=s[:x.start()]+"""const ridgeStationsV121=[[0,81,162,243,324,405,486,567,648,729,810,891,972,1053,1134,1215,1296,1377,1458,1539,1620],
 [1620,1770,1920,2070,2220,2370,2520,2670,2820,2970,3120,3270,3420,3570,3720,3870,4020,4170,4320,4470,4620,4770,4920],
 [4920,5160,5400,5640,5880,6120,6360,6600,6840,7080,7320,7560,7800,8040,8280,8520,8760,9000,9240,9480,9720,9960,10200,10440,10680,10920,11160,11400,11640,11880,12120]];"""+s[x.end():]
s=rep(s,'const next=Math.min(1024,ridgeStripeV121+256);','const next=Math.min(1024,ridgeStripeV121+128);')
s=rep(s,'const taps=[-10,-6,-3,0,3,6,10],weights=[1,2,3,4,3,2,1];','const taps=[-6,-4,-2,0,2,4,6],weights=[1,2,3,4,3,2,1];')
s=rep(s,'float shade=(.90+.08*lambert)*(.90+.10*shoulder)*(.77+.40*smoothstep(.12,.88,facies));','float shade=(.69+.31*lambert)*(.86+.14*shoulder)*(.77+.40*smoothstep(.12,.88,facies));')
# Existing WRC bakes are already real transported sediment. Raise relief
# contrast on the exact same safe, physically computed residual, not a noise layer.
s=rep(s,'v={...b,d:new Int8Array(bytes.buffer)};cache.set(k,v);','v={...b,unit:b.unit*({fir:1.43,fin:1.30,por:1.50,sar:1.50,alp:1.52,swe:1.27,ger:1.35,wal:1.50}[k]||1),d:new Int8Array(bytes.buffer)};cache.set(k,v);')
out.joinpath('candidate.js').write_text(s)
print(wname,len(s),len(w))
