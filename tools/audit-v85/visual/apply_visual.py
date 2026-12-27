#!/usr/bin/env python3
"""Rally World V85 visual-only source transform for the V82 runtime on compatible independent patches.
Run: python3 apply_visual.py input.js output.js. No source assets, handling or baked course files are rewritten."""
import argparse, pathlib, hashlib
def apply(src):
    if 'V85_PACKED_SKYLINE' in src: raise ValueError('Visual pass already applied')
    def rep(a,b,n=1):
        nonlocal src
        if src.count(a)!=n: raise ValueError(f'guard count {src.count(a)} vs {n}: {a[:130]}')
        src=src.replace(a,b)
    start='function skyline(eye,row,start){'
    end='\n\n const schedule=[[0,.12,0,0]'
    i=src.index(start); j=src.index(end,i)
    if not all(s in src[i:j] for s in ('i<512','k<26','field(x,z,3)*6-256','row[i*2+1]')): raise ValueError('unexpected original horizon')
    src=src[:i]+'''// V85_PACKED_SKYLINE. Same 26 terrain stations, bilinear 128 m source field,
 // 36 m invalidation and near/far split. Cached decoded elevations and unit
 // directions avoid adding trig and material-probe lookups to every update.
let ridgeFieldV85=null,ridgeDirsV85=null;
function skyline(eye,row,start){
 const size=row.length/4;
 if(!Number.isInteger(size)||size<2)throw Error('Packed skyline dimensions invalid');
 if(!ridgeFieldV85){
  ridgeFieldV85=new Float32Array(251*142);
  for(let p=0;p<ridgeFieldV85.length;p++)ridgeFieldV85[p]=terrainLight[p*4+3]*6-256;
 }
 if(!ridgeDirsV85||ridgeDirsV85.length!==size*2){
  ridgeDirsV85=new Float64Array(size*2);
  for(let i=0;i<size;i++){const angle=(i+.5)*2*Math.PI/size;ridgeDirsV85[2*i]=Math.cos(angle);ridgeDirsV85[2*i+1]=Math.sin(angle);}
 }
 const el=ridgeFieldV85,dirs=ridgeDirsV85,ox=(eye[0]+16000)/128,oy=(eye[1]+9000)/128,ez=eye[2];
 for(let i=0;i<size;i++){
  const dx=dirs[i*2]/128,dy=dirs[i*2+1]/128;
  let near=-.25,far=-.25;
  for(let k=0;k<26;k++){
   const d=start+k*212,gx=ox+dx*d,gy=oy+dy*d;
   if(gx<0||gx>250||gy<0||gy>140.625)break;
   const sx=Math.min(249.999,gx),sy=Math.min(140.999,gy),ix=Math.floor(sx),iy=Math.floor(sy),at=ix+251*iy;
   const fx=sx-ix,fy=sy-iy,y0=el[at]+fx*(el[at+1]-el[at]),y1=el[at+251]+fx*(el[at+252]-el[at+251]);
   const slope=(y0+fy*(y1-y0)-ez)/d;
   if(k<10)near=Math.max(near,slope);else far=Math.max(far,slope);
  }
  const a=Math.round(clamp(near+.25)*65535),b=Math.round(clamp(far+.25)*65535),at=i*4;
  row[at]=a>>>8;row[at+1]=a&255;row[at+2]=b>>>8;row[at+3]=b&255;
 }
}'''+src[j:]
    rep('const ridgeRow=new Uint8Array(1024);','const ridgeRow=new Uint8Array(worldMode?1024*4:0);')
    rep('t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RG8,512,1,1,0,t.RG,t.UNSIGNED_BYTE,ridgeRow);','t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RGBA8,ridgeRow.length/4,1,1,0,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);')
    rep('vec2 ridge=texture(ridgeMap,vec3(atan(r.y,r.x)*.159154943,.5,0.)).rg-.25;', '''// Decode each sample *before* periodic interpolation: linear filtering an RG8/byte pair can quantize at the byte carry.
      int width=textureSize(ridgeMap,0).x;
      float arc=fract(atan(r.y,r.x)*.15915494309)*float(width)-.5;
      int ia=(int(floor(arc))+width)%width,ib=(ia+1)%width;
      vec4 ra=texelFetch(ridgeMap,ivec3(ia,0,0),0),rb=texelFetch(ridgeMap,ivec3(ib,0,0),0);
      vec4 packedRidge=mix(ra,rb,fract(arc));vec2 decodeRidge=vec2(256.,1.)/257.;
      vec2 ridge=vec2(dot(packedRidge.rg,decodeRidge),dot(packedRidge.ba,decodeRidge))-.25;''')
    rep('vec2 fill=1.-smoothstep(ridge-.002,ridge+.002,vec2(height));','vec2 aa=clamp(.65*fwidth(vec2(height)-ridge),vec2(.00045),vec2(.006)); vec2 fill=1.-smoothstep(ridge-aa,ridge+aa,vec2(height));')
    srcPart='E=E.slice(0,start)+`// Road and land share world-space UVs across tile and LOD boundaries.\nif(tag==2){'
    rep(srcPart,'''E=E.slice(0,start)+`// Road and land share world-space UVs across tile and LOD boundaries.
${!o&&GraphicsSettings.level()>=2?'#define RW_NEAR_SCANS_V85 1':''}
float rwMatCoverV85=0.;float rwRoughV85=.82;
if(tag==2){''')
    rep(' if(worldRoadA.w<.5)c=mix(c,dry*.85,clamp(worldRoadA.y,0.,1.));',''' if(worldRoadA.w<.5)c=mix(c,dry*.85,clamp(worldRoadA.y,0.,1.));
#ifdef RW_NEAR_SCANS_V85
 // Diffuse RGB+AO and the co-registered normal-R/B, roughness-G scan. A regional
 // macro colour remains visible outside the near corridor, including long canyon slopes.
 float arid=clamp(C.g,0.,1.),slope=length(n.xy)/max(abs(n.z),.30);
 float drySlope=arid*smoothstep(.13,.59,slope)*(1.-snow);
 if(drySlope>.002){
  float deposit=texture(grit,vec2(dot(q,vec2(.00072,.00042))+.017*P.z,mottling*.24+q.x*.00047)).g;
  float shelf=smoothstep(.32,.75,.73*deposit+.27*mask);
  vec3 exposed=mix(vec3(.535,.344,.209),vec3(.740,.555,.362),shelf)*(.90+.21*mottling);
  c=mix(c,exposed,drySlope*.67);
 }
 rwMatCoverV85=(1.-smoothstep(48.,88.,d))*float(passKind==0);
 if(rwMatCoverV85>.001){
  float wood=clamp(C.b,0.,1.),rockMix=clamp(stone*1.08,0.,1.);
  // Pick a real scanned near facies. Cross-boundaries return softly to the
  // continuous macro base, rather than hard-switching a grass/sand photograph.
  float ar=arid*(1.-snow)*(1.-rockMix), sn=snow*(1.-rockMix), st=rockMix;
  float lo=(1.-arid)*(1.-snow)*(1.-rockMix);
  float a=lo*(1.-wood),b=lo*wood,best=a,other=0.;int tile=24;
  if(b>best){other=best;best=b;tile=26;}else other=max(other,b);
  if(ar>best){other=best;best=ar;tile=20;}else other=max(other,ar);
  if(sn>best){other=best;best=sn;tile=22;}else other=max(other,sn);
  if(st>best){other=best;best=st;tile=arid>.5?16:18;}else other=max(other,st);
  float certainty=smoothstep(.015,.24,best-other);
  vec2 scanPos=landCross*q*(tile==16||tile==18?.153:tile==26?.296:.427)+vec2(.15*mottling,.16*mask);
  if(tile==16||tile==18)scanPos+=P.z*vec2(.068,-.047);
  vec4 ph=worldScan4(scanPos,tile),nm=worldScan4(scanPos,tile+1);
  vec3 tint=tile==24?vec3(.73,.81,.62):tile==26?vec3(.69,.68,.63):tile==20?vec3(1.03,.96,.80):tile==22?vec3(1.18,1.29,1.32):vec3(1.12,1.07,.93);
  float f=rwMatCoverV85*certainty;
  c=mix(c,ph.rgb*tint*(.86+.14*ph.a),f*(tile==26?.65:.60));
  n=landNormal(n,transpose(landCross)*landTangentSlope(nm.rgb),.45*f);
  rwRoughV85=mix(.87,nm.g,f);
 }
#endif''')
    rep(" float wander=.095*sin(uv.y*.078)+.11*(chip-.5); float tyre=abs(abs(across+wander)-.49*scale); c*=1.-(1.-smoothstep(.04,.18+aa,tyre))*.086*step(0.,C.r); if(tag>=57){",'''#ifdef RW_NEAR_SCANS_V85
 // Existing genuine WRC scan triplets encode diffuse*AO in G, tangent normal
 // XY in R/B, never a blue normal map falsely used as RGB. Mineral loose
 // material draws its colour from actual scanned shingle/sand/snow.
 rwMatCoverV85=(1.-smoothstep(40.,78.,d))*float(passKind==0);
 if(rwMatCoverV85>.001){
  float dryFrac=clamp(worldRoadA.z+worldRoadA.w+worldRoadB.x,0.,1.);
  int tile=asphalt>.5?0:(snow>.5?4:(worldRoadB.x>.5?2:(worldRoadA.w>.5?10:1)));
  vec2 coords=landTurn*q*(asphalt>.5?.52:.41)+vec2(.095*wearMask,-.063*chip);
  vec3 pack=worldScan(coords,tile);
  vec3 source=worldScan(landCross*q*(snow>.5?.45:.276),snow>.5?22:worldRoadB.x>.5?20:12);
  vec3 eco=source*(snow>.5?vec3(1.20,1.27,1.30):worldRoadB.x>.5?vec3(1.05,1.01,.88):vec3(1.17,1.11,.98));
  c=mix(c,eco,rwMatCoverV85*(.43*dryFrac+.42*snow)*(1.-asphalt));
  c*=1.+rwMatCoverV85*(pack.g-.5)*(asphalt*.62+.48);
  n=landNormal(n,transpose(landTurn)*landTangentSlope(pack),rwMatCoverV85*mix(.61,.28,asphalt));
  rwRoughV85=mix(.87,.74-.12*(wearMask-.5),asphalt);
 }
#endif
 // Soft wheel compaction blends into the original surface, never a set
 // of identical dashed longitudinal stripes. Junction aprons stay untracked.
 float wander=.19*(mottlingV85_PLACEHOLDER-.5)+.055*(chip-.5); float tyre=abs(abs(across+wander)-.49*scale); c*=1.-(1.-smoothstep(.18,.60+aa,tyre))*.035*step(0.,C.r); if(tag>=57){'''.replace('mottlingV85_PLACEHOLDER','wearMask'))
    rep(' c*=sqrt(max(vec3(.0),light));\n if(tag>=50)', ''' c*=sqrt(max(vec3(.0),light));
#ifdef RW_NEAR_SCANS_V85
 if(rwMatCoverV85>.001){landRoughness=rwRoughV85;landWetness=worldSky.y;landSeal=tag==2?.35:clamp(worldRoadA.x+worldRoadA.y+.14,0.,1.);landCavity=1.;
  c=mix(c,landResponse(c,n,-normalize(ray),lit*car),rwMatCoverV85*.66);}
#endif
 if(tag>=50)''')
    rep(' float skid=1.-smoothstep(.052,.144+fwidth(crossRoad),abs(track-.79));\n float brakeZone=smoothstep(.53,.68,texture(grit,vec2(uv.y*.012,step(0.,crossRoad)*.37)).r);\n base*=1.-.25*skid*brakeZone*asphaltMix;',''' // No preprinted brake stripes at fixed wheel spacing on every paved road.
 // Dry driving rubber is already handled by the blended road material; this pass is liquid only.''')
    # Keep the true road probe path in Auto/High and Ultra. Use the actual sampled film surface:
    # #ifdef RALLY_HDR occurs in baseline so do not change its working encoded/linear policy.
    rep(' vec2 slope=texture(grit,point*.82).rg-.5;\n float varied=texture(grit,point*.058).r;', ''' if(film<.003||asphaltMix<.02||dist>210.)return base;
 vec2 slope=texture(grit,point*.82).rg-.5;
 float varied=texture(grit,point*.058).r;''')
    rep('this pass is liquid only.\n if(film<.003||asphaltMix<.02||dist>210.)return base;', 'this pass is liquid only.')
    # The old wet film awarded every wheel-track ring an identical 0.14 mask bias:
    # the reflection brought back the same barcode in rain, even after the dry fix.
    rep(' float crossRoad=uv.x*width;\n float track=abs(abs(crossRoad)-width*.5+.16*sin(uv.y*.11));',
        ' float crossRoad=uv.x*width; // fixed-width wheel streaks do not define puddle locations')
    rep(' float mask=.59*varied+.41*pooling+.14*(1.-smoothstep(.08,.23,abs(track-.8)));',
        ' float bank=abs(crossRoad)/max(1.,width);float drainage=.027*smoothstep(.28,.92,bank);float mask=.52*varied+.48*pooling+drainage;')
    # Scope variations to existing vegetation contracts. Keep occupancy and never increase root budgets.
    rep('n=(small?2:3)+(wood&&phase>.29?1:0),bias=', '''n=(small?2:3)+(wood&&phase>.59?1:0)-(phase<.18?1:0),bias=''')
    rep('rad=k===0?0:w*(.32+.48*V(1))','rad=k===0?0:w*(.22+.76*V(1))')
    rep('hs=h*(k===0?1.08:.63+.44*V(4)),ws=w*(1.31+.55*V(5))','hs=h*(k===0?.91:.53+.48*V(4)),ws=w*(.99+.45*V(5))')
    rep('w*1.61,h*.86,rot,shade,tone,phase','w*1.30,h*.84,rot,shade,tone,phase')
    # Do not mutate the V82 search literals for its card shader hooks; inject after its lookups.
    rep("if(E.includes(anchor))E=E.replace(anchor,'if(m.a<(tuft==1?.15:tuft==2?.245:.32))discard;');",'''if(E.includes(anchor))E=E.replace(anchor,'if(m.a<(tuft==1?.162:tuft==2?.245:.32))discard;');
    E=E.replace('m=tuft==1?texture(vergeMap,uv,-.48):','m=tuft==1?texture(vergeMap,uv,-.12):');
    E=E.replace('if(tuft!=1)flux+=leafFlux(n,ray/d,shadow,blade);','if(tuft!=1)flux+=leafFlux(n,ray/d,shadow,blade);else{float lam=.11+.085*max(0.,n.z);flux+=ambientLight*lam*blade;c*=mix(vec3(1.),vec3(1.09,1.085,1.015),blade);}');''')
    rep("const lightAnchor='c=sceneryDiffuse(c,flux);';", """const nearCoverAnchor='c=sceneryDiffuse(c,flux);';
 if(E.includes(nearCoverAnchor))E=E.replace(nearCoverAnchor,'if(procGround(tag)&&procLeaf(tag)){flux+=ambientLight*(.11+.085*max(0.,normal.z));c*=vec3(1.08,1.07,1.015);}'+nearCoverAnchor);
 const lightAnchor='c=sceneryDiffuse(c,flux);';""")
    # Only the German range stage assigns tag 21 exclusively to Hinkelstein blocks; no collision or shape change.
    rep('  c=C*(.32+1.25*albedo+.41*pores);\n  c*=.82+.19*max(n.z,.0);','''  ${k==="ger"?`
  // Native range block: pale cement with coarse aggregate, weather-dark sides
  // and lichen on the level crown. Preserve individual survey marks/geometry.
  float chip=dot(pores,vec3(.25,.55,.20));float face=clamp(abs(n.z),0.,1.);
  float variation=dot(albedo,vec3(.26,.58,.16));float stain=texture(grit,P.xy*.12+P.z*.039).g;
  float lum=clamp(.72*dot(C,vec3(.26,.58,.16))+.244+.31*(chip-.39)+.16*(variation-.40),.25,.79);
  c=vec3(lum)*vec3(1.014,1.008,.968)*(.82+.19*face);
  c=mix(c,c*vec3(.88,.91,.82),smoothstep(.50,.76,stain)*(.31+.29*face));
  `:`
  c=C*(.32+1.25*albedo+.41*pores);
  c*=.82+.19*max(n.z,.0);`}''')
    # Extend existing centerlines into the approach only. No invented priority,
    # no paints crossing another arm, no marking in the shared conflict zone.
    rep('const fade=p=>{let f=1;for(const j of junctions){const d=Math.hypot(p.x-j.x,p.z-j.z),t=clamp((d-j.radius-1)/9,0,1);',
        'const fade=p=>{let f=1;for(const j of junctions){const d=Math.hypot(p.x-j.x,p.z-j.z),t=clamp((d-j.radius+.50)/4.5,0,1);')
    mark='  const ringTag=tag===55||tag===56?58:57;'
    rep(mark,'''  // V85_APPROACH_PAINT: only short tapered centreline fragments, rooted
  // on the actual tangent of each paved approach. This does not assign right
  // of way to an arm, or put markings straight across crossing traffic.
  if(tag===50||tag===51)for(const a of j.arms||[]){
   if(a.surface!=='tarmac'&&a.surface!=='wet')continue;
   const ly=-a.dz,lz=a.dx;
   if((j.arms||[]).some(b=>b!==a&&(Math.abs((a.dx*b.dz-a.dz*b.dx))*R<2.5&&a.dx*b.dx+a.dz*b.dz>0)))continue;
   for(let slot=0;slot<2;slot++){
    const r0=R-.45-slot*2.70,r1=r0-1.18;
    if(r1<R*.58)continue;
    const v=(r,d)=>{const x=j.x+a.dx*r+ly*d,z=j.z+a.dz*r+lz*d;return [x,z,apronHeight(world,j,x,z)+.084];};
    const u=slot===0?.057:.049,pts=[v(r1,-u),v(r0,-u),v(r0,u),v(r1,u)];
    quad(out,pts,[.82,.81,.73],[[0,0],[0,1],[1,1],[1,0]],238,pts.map(p=>lattice(world,p[0],p[1],COARSE)+.30-p[2]));out.transition.push(...wm,...wm,...wm,...wm);
   }
  }
'''+mark)
    anchorMark="  const coord=Os.slice(Os.indexOf('vec2 probeCoord('),Os.indexOf('// Probe alpha'));"
    rep(anchorMark,"""  const markMaterial='}else if(tag==20){';
  if(!E.includes(markMaterial))throw Error('Junction paint material missing');
  E=E.replace(markMaterial,'}else if(tag==238){float wear=texture(grit,P.xy*.68).g; c=mix(C*(.76+.26*wear)*(1.-.19*worldSky.y),vec3(.80,.85,.90),worldSnow.x*.75);'+markMaterial);
"""+anchorMark)
    # An optical-centre lift alone still left the Yaris wheel hub on the gear digit.
    # Preserve the real telescope/optical camera eye, car body and animated wheel/hands.
    # Move only the existing synthetic data logger and its closed housing together,
    # on the same 3D dash centre; other cars keep their exact original cockpit.
    rep(' const target=[driver,1.177,-.295];',' const target=profile==="gr"?[driver,1.130,-.233]:[driver,1.177,-.295];')
    return src
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);args=p.parse_args()
 if args.input.resolve()==args.output.resolve():raise SystemExit('Use a separate output file')
 out=apply(args.input.read_text());args.output.write_text(out);print(len(out.encode()),hashlib.sha256(out.encode()).hexdigest())
