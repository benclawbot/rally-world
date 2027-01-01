from pathlib import Path
import base64, re, hashlib, sys, json
here=Path(__file__).parent
grid=(here/'world-v121.i16').read_bytes()
# RLE zero runs, int16 literals in signed little-endian.
packed=bytearray();i=0;n=len(grid)//2
while i<n:
 zero=grid[2*i:2*i+2]==b'\0\0';k=i+1
 while k<n and k-i<128 and (grid[2*k:2*k+2]==b'\0\0')==zero:k+=1
 packed.append(k-i-1+(128 if zero else 0))
 if not zero:packed.extend(grid[2*i:2*k])
 i=k
payload=base64.b64encode(packed).decode()
sky=base64.b64encode((here/'sky-v121.rgb').read_bytes()).decode()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError((a[:120],s.count(a)))
 return s.replace(a,b,1)
def terrain(s):
 s,n=re.subn(r"const worldErosionV115Encoded='[A-Za-z0-9+/=]+';", "const worldErosionV115Encoded='"+payload+"';",s)
 assert n==1
 s=once(s,'const g=new Int8Array(505*287);let j=0;', 'const g=new Int16Array(505*287);let j=0;')
 s=once(s,'else for(let k=0;k<n;k++)g[j++]=bytes[i++];','else for(let k=0;k<n;k++){g[j++]=bytes[i]|(bytes[i+1]<<8);i+=2;}')
 return s
def main(s,oldname,newname):
 s=terrain(s)
 s=once(s,oldname,newname)
 start=s.index('// Two cylindrical mountain cards.')
 end=s.index('\n const schedule=',start)
 skyline="""// RW_SKY_RELIEF_V121: actual V121 height and climate baked at 128m.
// Three independently sampled distance horizons replace the two uniform cards.
// Same existing sky pass and ridge sampler; per-band crest direction, distance,
// climate and face normal are shaded by the moving sun and actual atmosphere.
const skylineDataV121=decodeRallyBytes("SKY_PAYLOAD");
let ridgeFieldV85=null,ridgeDirsV85=null;
// Near, middle, remote bands. Radius ranges overlap at their endpoints, so
// the same silhouette cannot jump between bands at a hard seam.
const ridgeStationsV121=[
 [0,162,324,486,648,810,972,1134,1296,1458,1620],
 [1620,1920,2220,2520,2820,3120,3420,3720,4020,4320,4620,4920],
 [4920,5400,5880,6360,6840,7320,7800,8280,8760,9240,9720,10200,10680,11160,11640,12120]
];
function skyline(eye,row,start){
 const size=row.length/24;
 if(!Number.isInteger(size)||size<2)throw Error('Packed relief skyline dimensions invalid');
 if(!ridgeFieldV85){
  ridgeFieldV85=new Float32Array(251*142);
  for(let p=0;p<ridgeFieldV85.length;p++)ridgeFieldV85[p]=(skylineDataV121[p*3]+256*skylineDataV121[p*3+1])*.25-256;
 }
 if(!ridgeDirsV85||ridgeDirsV85.length!==size*2){
  ridgeDirsV85=new Float64Array(size*2);
  for(let i=0;i<size;i++){const angle=(i+.5)*2*Math.PI/size;ridgeDirsV85[2*i]=Math.cos(angle);ridgeDirsV85[2*i+1]=Math.sin(angle);}
 }
 const el=ridgeFieldV85,dirs=ridgeDirsV85,ox=(eye[0]+16000)/128,oy=(eye[1]+9000)/128,ez=eye[2];
 for(let i=0;i<size;i++){
  const dx=dirs[i*2]/128,dy=dirs[i*2+1]/128;
  for(let layer=0;layer<3;layer++){
   let slopeBest=-.5,distance=0,nx=0,ny=0,colour=.5;
   for(const dd of ridgeStationsV121[layer]){
    const d=start+dd,gx=ox+dx*d,gy=oy+dy*d;
    if(gx<0||gx>250||gy<0||gy>140.625)break;
    const sx=Math.min(249.999,gx),sy=Math.min(140.999,gy),ix=Math.floor(sx),iy=Math.floor(sy),at=ix+251*iy;
    const fx=sx-ix,fy=sy-iy,y0=el[at]+fx*(el[at+1]-el[at]),y1=el[at+251]+fx*(el[at+252]-el[at+251]);
    const slope=(y0+fy*(y1-y0)-ez)/d;
    if(slope<=slopeBest)continue;
    slopeBest=slope;distance=d;
    nx=-((1-fy)*(el[at+1]-el[at])+fy*(el[at+252]-el[at+251]))/128;
    ny=-(y1-y0)/128;
    colour=((1-fy)*((1-fx)*skylineDataV121[at*3+2]+fx*skylineDataV121[(at+1)*3+2])+fy*((1-fx)*skylineDataV121[(at+251)*3+2]+fx*skylineDataV121[(at+252)*3+2]))/255;
   }
   const a=Math.round(clamp(slopeBest+.5)*65535),at=4*(i+layer*size),normal=4*(i+(layer+3)*size);
   row[at]=a>>>8;row[at+1]=a&255;row[at+2]=Math.round(clamp(distance/18000)*255);row[at+3]=Math.round(clamp(colour)*255);
   row[normal]=Math.round(clamp(nx*.5+.5)*255);row[normal+1]=Math.round(clamp(ny*.5+.5)*255);
   row[normal+2]=0;row[normal+3]=255;
  }
 }
}
""".replace('SKY_PAYLOAD',sky)
 s=s[:start]+skyline+s[end:]
 a=s.index('     if(r.z<.34){',s.index("if(kind==='Clouds'){",s.index('const RallyWorldWeather=')))
 b=s.index('     pixel=vec4(colour,1.);',a)
 frag="""     if(r.z<.50){
      int width=textureSize(ridgeMap,0).x;
      float arc=fract(atan(r.y,r.x)*.15915494309)*float(width)-.5;
      int ia=(int(floor(arc))+width)%width,ib=(ia+1)%width;
      float t=fract(arc),height=r.z/max(.01,length(r.xy));
      vec2 decodeRidge=vec2(256.,1.)/257.;
      // Far-to-near compositing. Unlike the former universal dark-blue
      // silhouettes, each crest has measured geography, local orientation,
      // distinct landcover and distance/wetness-dependent aerial perspective.
      for(int layer=2;layer>=0;layer--){
       vec4 ra=texelFetch(ridgeMap,ivec3(ia,layer,0),0),rb=texelFetch(ridgeMap,ivec3(ib,layer,0),0);
       vec4 q=mix(ra,rb,t);
       float ridge=dot(q.rg,decodeRidge)-.5;
       float aa=clamp(.65*fwidth(height-ridge),.00045,.006);
       float cover=(1.-smoothstep(ridge-aa,ridge+aa,height))*step(.001,q.b);
       if(cover>.0001){
        vec2 g=mix(texelFetch(ridgeMap,ivec3(ia,layer+3,0),0).rg,texelFetch(ridgeMap,ivec3(ib,layer+3,0),0).rg,t)*2.-1.;
        vec3 n=normalize(vec3(g,1.));
        float d=q.b*18000.,altitude=height*d;
        float rock=smoothstep(.43,.13,q.a);
        vec3 grass=mix(vec3(.27,.34,.22),vec3(.39,.43,.32),smoothstep(.08,.34,length(g)));
        vec3 land=mix(mix(grass,vec3(.60,.49,.34),smoothstep(.57,.94,q.a)),vec3(.67,.71,.72),rock);
        // Rocky/forested crest normal, then fade into shadowed runout toward
        // the actual streamed terrain's horizon. No screen-space noise.
        float lambert=max(0.,dot(n,worldLight.xyz));
        float depthBelow=max(0.,(ridge-height)*d);
        float shade=.72+.27*lambert+.12*smoothstep(0.,180.,depthBelow);
        vec3 lit=land*shade*mix(.11,1.,worldSky.x);
        float meanAerosol=1./(1.+max(0.,altitude*.5)/310.);
        float sigma=mix(.00014,.00031,worldRad.x)*(.64+.36*meanAerosol)+.00215*worldWeather.y+.0026*worldWeather.z+.018*worldSky.z;
        float trans=exp(-sigma*d);
        vec3 terrainColour=sqrt(mix(worldAir.rgb*worldAir.rgb,lit*lit,trans));
        colour=mix(colour,terrainColour,cover);
       }
      }
     }
"""
 # GLSL smoothstep reverse undefined, correct.
 frag=frag.replace('smoothstep(.43,.13,q.a)','1.-smoothstep(.13,.43,q.a)')
 s=s[:a]+frag+s[b:]
 s=once(s,'const ridgeRow=new Uint8Array(worldMode?1024*4:0);','const ridgeRow=new Uint8Array(worldMode?1024*24:0);')
 s=once(s,'t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RGBA8,ridgeRow.length/4,1,1,0,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);','t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RGBA8,ridgeRow.length/24,6,1,0,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);')
 return s
if __name__=='__main__':
 source,worker,dest=map(Path,sys.argv[1:4]);dest.mkdir(exist_ok=True,parents=True)
 w=terrain(worker.read_text());h=hashlib.sha256(w.encode()).hexdigest();name='world-geometry-worker-'+h[:16]+'.js'
 (dest/name).write_text(w)
 s=main(source.read_text(),worker.name,name);(dest/'candidate.js').write_text(s)
 print(json.dumps({'worker':name,'gridRLE':len(packed),'skyBytes':len(sky),'candidate':str(dest/'candidate.js')}))
