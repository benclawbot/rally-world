/* Authentic ProcThreeTree V7 region kit. Offline assets; no generator runtime. */
var RallyProcTrees=(()=>{
'use strict';
const enabled=typeof location!=='undefined'&&new URLSearchParams(location.search).get('procTrees')==='1';
const records=new Map(PROC_META.models.map(m=>[m.id,m])),pal=PROC_META.palettes;
let data=null,worldHigh=new Map(),covers=new Map(),coverIDs=new Set(),cardSizes=new Map();
function decode(){if(data)return data;const z=decodeRallyBytes(PROC_PAYLOAD),v=new DataView(z.buffer,z.byteOffset,z.byteLength);if(z.byteLength!==PROC_META.vertices*24)throw Error('Proc flora pack length');const a=new Float32Array(PROC_META.vertices*12);for(let i=0;i<a.length;i++)a[i]=v.getInt16(i*2,true)/PROC_META.scale[i%12];return data=a;}
function dimensions(id,H,R){if(id==='mountain-pine')return[Math.min(H,6.7),Math.min(R,3.8)];if(id==='mediterranean-olive')return[Math.min(H,8.5),R];return[H,R];}
function transform(id,H,R,ground=false){
 const m=records.get(id),src=m.lods.near,box=src.bounds,h=Math.max(.001,Math.max(box[1][2],m.lods.medium.bounds[1][2])-Math.min(0,box[0][2],m.lods.medium.bounds[0][2])),r=Math.max(.001,src.radius,m.lods.medium.radius);
 const isGrass=m.kind==='grass',isFern=m.kind==='fern',heightFactor=isGrass?.82:isFern?.95:1,widthFactor=isGrass?.72:isFern?.78:ground?.80:1,sy=heightFactor*H/h,sx=widthFactor*(ground?R/r:Math.min(sy,R/r));
 return [sx,sy];
}
function cardFrame(id,H,R,ground){const m=records.get(id),f=m?.frame;if(!f)return null;const [sx,sy]=transform(id,H,R,ground);return[f.radius*sx,f.height*sy,f.center*sy];}
function fit(id,lod,H,R,ground=false,cold=false){
 const m=records.get(id),q=m?.lods[lod];if(!q)return null;const a=decode().slice(q.first*12,(q.first+q.count)*12);
 const [sx,sy]=transform(id,H,R,ground);
 for(let i=0;i<a.length;i+=12){a[i]*=sx;a[i+1]*=sx;a[i+2]*=sy;let nx=a[i+3]/sx,ny=a[i+4]/sx,nz=a[i+5]/sy,d=Math.hypot(nx,ny,nz)||1;a[i+3]=nx/d;a[i+4]=ny/d;a[i+5]=nz/d;if(cold&&a[i+11]>=80&&a[i+11]<100)a[i+11]+=40;}
 return a;
}
function build(old,typ,world){
 if(!enabled)return old;const orig=new Float32Array(old.data),parts=[],meta=[],hi=[],coverStart=world?26:20;let offset=0;worldHigh=new Map();covers=new Map();coverIDs=new Set();cardSizes=new Map();
 const set=world?pal.world:pal.stages[typ]||pal.stages.fir;
 function append(a,H,R,extra=0){const n=a.length/12,idx=meta.length;meta.push([offset,n-extra,extra,H,R,n-extra]);parts.push(a);offset+=n;return idx;}
 function blank(){meta.push([offset,0,0,1.72,1.67,0]);}
 for(let g=0;g<old.meta.length;g++){
  const row=old.meta[g],id=set[g],[H,R]=dimensions(id,row[3],row[4]),cold=(!world&&(typ==='swe'||typ==='alp')&&g<10)||(world&&(g===19||g===20));
  const ground=g>=10&&g<19;
  const mid=id&&fit(id,'medium',H,R,ground,cold),near=id&&fit(id,'near',H,R,ground,cold);
  if(!mid||!near){append(orig.subarray(row[0]*12,(row[0]+row[1]+row[2])*12),H,R,row[2]);continue;}
  const cap=ground?450:4500;if(mid.length/36>cap||near.length/36>cap)throw Error('Proc flora geometry budget exceeded '+id);
  const index=append(mid,H,R),c=cardFrame(id,H,R,ground);if(c)cardSizes.set(g,c);
  if((!world||g<10||g>=19)&&near.length>mid.length)hi.push({index,a:near,H,R});
 }
 while(meta.length<coverStart)blank();
 for(const id of new Set(pal.tufts))if(id)for(const lod of ['medium','near']){
  const key=id+':'+lod,a=fit(id,lod,1,.64,true,false);
  if(a){for(let i=11;i<a.length;i+=12)if(a[i]>=80&&a[i]<120)a[i]+=60;const idx=append(a,1,1);covers.set(key,idx);coverIDs.add(idx);}
 }
 for(const q of hi){if(world){worldHigh.set(q.index,append(q.a,q.H,q.R));}else{meta[q.index][6]=offset;meta[q.index][7]=q.a.length/12;parts.push(q.a);offset+=q.a.length/12;}}
 const full=new Float32Array(offset*12);let at=0;for(const a of parts){full.set(a,at);at+=a.length}return{data:full.buffer,meta};
}
function groundGroup(cell,height=.35,phase=.5){
 if(!enabled)return -1;const id=pal.tufts[cell|0],m=records.get(id);
 // Immovable, deterministic class per root. High detail is reserved for
 // unusually large coherent plants. No moving-camera shape swap.
 const lod=(m?.kind==='fern'&&height>.9&&phase>.72)||(m?.kind==='grass'&&height>.68&&phase>.66)?'near':'medium';
 return covers.get(id+':'+lod)??-1;
}
function isCover(g){return enabled&&g>=20&&coverIDs.has(g);}
function coverWeight(d,lean){const lo=lean?14:19,hi=lean?24:32,q=Math.min(1,Math.max(0,(hi-d)/(hi-lo)));return q*q*(3-2*q);}
function highGroup(g,p,pass,lean){if(!enabled||pass!==0||lean||!worldHigh.has(g))return g;const k=Math.sin(p.x*12.9898+p.z*78.233)*43758.5453,q=k-Math.floor(k);return p.scale>=1.07&&q<.12?worldHigh.get(g):g;}
function splitCover(src,Je,Ke){
 if(!enabled)return;const rows=new Map(),basic=[];
 for(let i=0;i<src.length;i+=12){const idx=groundGroup(src[i+11],src[i+6],src[i+7]);if(idx<0){for(let j=0;j<12;j++)basic.push(src[i+j]);continue;}if(!rows.has(idx))rows.set(idx,[]);let a=rows.get(idx);for(let j=0;j<12;j++)a.push(src[i+j]);}
 Je[19]=Float32Array.from(basic);let max=Math.max(19,...covers.values());for(let i=20;i<=max;i++){Je.push(Float32Array.from(rows.get(i)||[]));Ke.push([1,1,0]);}
}
function shader(name,L,E,world,typ){
 if(!enabled)return[L,E];
 if(name==='Forest edge'){
    const anchor='if(m.a<(tuft==1?.217:tuft==2?.245:.32))discard;';
    if(E.includes(anchor))E=E.replace(anchor,'if(m.a<(tuft==1?.15:tuft==2?.245:.32))discard;');
    return[L,E];
 }
 if(name!=='Foliage'&&name!=='Canopy depth')return[L,E];
 const table=PROC_META.rects.map(r=>'vec4('+r.map(v=>Number(v).toFixed(8)).join(',')+')').join(',');
 const functions=`
uniform sampler2D procFlora;
const vec4 procRects[40]=vec4[40](${table});
bool procLeaf(int v){return (v>=80&&v<100)||(v>=120&&v<160);}
bool procWood(int v){return (v>=100&&v<120)||(v>=160&&v<180);}
bool procFrost(int v){return v>=120&&v<140;}
bool procGround(int v){return v>=140&&v<180;}
float procStable(vec3 p){highp uvec3 u=uvec3(ivec3(floor(p*93.)));highp uint n=u.x*747796405u^u.y*1597334677u^u.z*2891336453u;n=(n^(n>>16u))*2246822519u;n^=n>>13u;return float(n&65535u)/65535.;}
vec4 procSample(vec2 q,int v){int idx=procWood(v)?(v>=160?v-160+20:v-100+20):procFrost(v)?v-120:v>=140?v-140:v-80;vec4 r=procRects[clamp(idx,0,39)];vec2 f=procWood(v)?fract(q):clamp(q,0.,1.);vec2 u=r.xy+f*r.zw;return procWood(v)?textureGrad(procFlora,u,dFdx(q)*r.zw,dFdy(q)*r.zw):texture(procFlora,u);}
`;
 const precision='precision highp float;';if(!E.includes(precision))throw Error('Proc shader precision anchor');E=E.replace(precision,precision+functions);
 if(name==='Canopy depth'){const token='void main(){';if(!E.includes(token))throw Error('Proc depth shader anchor');E=E.replace(token,token+'if(procLeaf(tag)&&procSample(uv,tag).a<.31)discard;');return[L,E];}
 const leaf='vec4 a=texture(trees,uv,-.10);',bark='}else if(tag==4||tag==44||tag==45){';if(!E.includes(leaf)||!E.includes(bark))throw Error('Proc material anchors');
 E=E.replace(leaf,'vec4 a=procLeaf(tag)?procSample(uv,tag):texture(trees,uv,-.10);');
 E=E.replaceAll('(tag==3||tag==48)','(tag==3||tag==48||procLeaf(tag))');
 if(typ==='swe')E=E.replace('c=mix(c,cap,.92*frost);','c=mix(c,cap,(procFrost(tag)?.55:.92)*frost);');
 else E=E.replaceAll('if(tag==48)','if(tag==48||procFrost(tag))').replace('f*.77);','f*(procFrost(tag)?.44:.77));');

 E=E.replace(bark,'}else if(procWood(tag)){float vc=dot(C,vec3(.26,.60,.14));c=vec3(vc)*procSample(uv,tag).rgb*1.02+vec3(.006);'+bark);
 if(L.includes('vec3 d=vec3(rot*point.xy,scaleRot.z*point.z);'))L=L.replace('vec3 d=vec3(rot*point.xy,scaleRot.z*point.z);','if(tag>=80&&tag<180)C*=vec3(.95+.12*seed,.91+.16*seed,.88+.18*seed);vec3 d=vec3(rot*point.xy,scaleRot.z*point.z);');
 if(E.includes('vec3 normal='))E=E.replace('vec3 normal=','if(procFrost(tag)){float grain=textureLod(grit,P.xy*.37+P.z*.095,1.).g;float top=smoothstep(.25,.79,max(n.z,0.)+.23*(grain-.50));float patch=smoothstep(.31,.72,grain);c=mix(c,vec3(.80,.85,.90)*(.88+.16*grain),top*patch*.58);}vec3 normal=');
 if(world){const from='if((float(4*j+k)+.5)/16.<1.-ecoCoverage)discard;';if(E.includes(from))E=E.replace(from,'if(procGround(tag)){if(procStable(P)>ecoCoverage)discard;}else{'+from+'}');}
 if(!world){
  if(!L.includes('void main(){'))throw Error('Proc coverage vertex anchor');
  L=L.replace('void main(){','flat out float procCoverage;\nvoid main(){procCoverage=tint.w;');
  const hook=E.includes('void rallyLayer(){')?'void rallyLayer(){':'void main(){';
  E=E.replace(hook,'flat in float procCoverage;\n'+hook+'if(procGround(tag)&&procCoverage<.999){if(procStable(P)>max(.02,procCoverage))discard;}');
 }
 return[L,E];
}
function cardMeta(old){if(!enabled)return old;for(let g=0;g<old.length;g++)if(cardSizes.has(g))old[g]=cardSizes.get(g);return old;}
function worldCard(g,biome,fallback){if(!enabled)return fallback;const n=RallyNaturalTrees.nearGroup(g,biome);return cardSizes.get(n)||fallback;}
return Object.freeze({enabled,build,cardMeta,worldCard,groundGroup,isCover,coverWeight,highGroup,splitCover,shader,decode,cardGroup:(typ,g)=>enabled?g:RallyNaturalTrees.cardGroup(typ,g)});
})();
globalThis.RallyProcTrees=RallyProcTrees;
