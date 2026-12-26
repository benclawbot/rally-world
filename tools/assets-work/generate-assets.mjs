/* Rally World offline adapter for pinned actual ProcThreeTree v2.27.0.
 * No network, no browser/GPU, no dependency lifecycle scripts.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {rules,createTree,createMeshLOD,findSpecies} from 'threejs-tree-gen';
import {grassPresets,groundSettings} from './node_modules/threejs-tree-gen/src/ground.js';
import {grassGeometry} from './node_modules/threejs-tree-gen/src/grass.js';
const out=path.resolve('generated');fs.mkdirSync(out,{recursive:true});
const upstream={name:'ProcThreeTree / TreeGen Studio',repository:'https://github.com/SamG-Coder/ProcThreeTree',version:'2.27.0',commit:'1f01a078431417b9f16c0e23292354a81f133fa9',packageSHA256:'13b600438135fff019bdd8504414f79c356e66e4aff1141031bb6476030f534e',threeVersion:'0.187.0',threePackageSHA256:'ff540832ded0cfe919764d24a3d88f3e2a05f23303f876423e4f893841e90728',license:'MIT'};
for(const [n,sha] of [['threejs-tree-gen-2.27.0.tgz',upstream.packageSHA256],['three-0.187.0.tgz',upstream.threePackageSHA256]])assert.equal(crypto.createHash('sha256').update(fs.readFileSync(n)).digest('hex'),sha);
for(const [p,n] of [['node_modules/threejs-tree-gen/LICENSE','LICENSE-TreeGen.txt'],['node_modules/three/LICENSE','LICENSE-Three.txt']])fs.copyFileSync(p,path.join(out,n));
const manifestPath=path.join(out,'manifest.json');
const manifest=fs.existsSync(manifestPath)?JSON.parse(fs.readFileSync(manifestPath)): {version:1,upstream,coordinateSystem:'right-handed Z-up metres, transform from upstream Y-up (x,-z,y), unchanged triangle winding',textureConvention:'PNG scanline zero equals upstream GL texture v=0 / DataTexture row zero, no UNPACK_FLIP_Y. Albedo sRGB, normal/ORM linear, vertex RGB linear, ORM alpha height.',vertexStride:11,indexType:'uint32 little-endian',models:[]};
const specs=[
 {id:'norway-spruce',species:'Norway Spruce',category:'tree',seed:61,near:.25,medium:.003,recipe:{branches:28,forks:2,curveRes:.25,ringRes:.25,density:1.1,branchCards:'crossed',cardLeaves:22,resolution:512,barkResolution:256}},
 {id:'deer-fern',species:'Deer Fern',category:'fern',seed:61,near:null,medium:.12,recipe:{detail:'closeup',patchCards:'on',density:.42,resolution:512}},
 {id:'scots-pine',species:'Scots Pine',category:'tree',seed:98,near:.25,medium:.003,recipe:{branches:20,forks:2,curveRes:.25,ringRes:.25,density:1,branchCards:'crossed',cardLeaves:22,resolution:512,barkResolution:256}},
 {id:'silver-birch',species:'Silver Birch',category:'tree',seed:6132,near:.25,medium:.003,recipe:{branches:20,forks:2,curveRes:.25,ringRes:.25,density:1,branchCards:'crossed',cardLeaves:22,resolution:512,barkResolution:256}},
 {id:'lady-fern',species:'Lady Fern',category:'fern',seed:334,near:null,medium:.12,recipe:{detail:'closeup',patchCards:'on',density:.5,resolution:512}},
 {id:'bracken',species:'Bracken',category:'fern',seed:2203,near:null,medium:.12,recipe:{detail:'closeup',patchCards:'on',density:1,resolution:512}},
 {id:'bilberry',species:'Bilberry',category:'shrub',seed:61,near:[.028,.25],medium:[null,.003],recipe:{branches:3,forks:1,curveRes:.25,ringRes:.25,density:.9,branchCards:'crossed',cardLeaves:18,resolution:256,barkResolution:256}},
 {id:'common-heather',species:'Common Heather',category:'shrub',seed:31,near:[.028,.25],medium:[null,.003],recipe:{branches:3,forks:1,curveRes:.25,ringRes:.25,density:.9,branchCards:'crossed',cardLeaves:16,resolution:256,barkResolution:256}},
 ...[['woodland-grass','woodland',61],['meadow-grass','meadow',98],['alpine-grass','alpine',71],['dry-tussock','tussock',83],['wetland-sedge','sedge',88]].map(([id,preset,seed])=>({id,species:grassPresets[preset].name,category:'grass',seed,preset})),
];
const selected=new Set(process.argv.slice(2));
const crcTable=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=(n&1)?(n>>>1)^0xedb88320:n>>>1;return n>>>0;});
function crc32(b){let c=0xffffffff;for(let n of b)c=crcTable[(c^n)&255]^(c>>>8);return (c^0xffffffff)>>>0;}
function chunk(name,data){let n=Buffer.from(name),b=Buffer.alloc(data.length+12);b.writeUInt32BE(data.length,0);n.copy(b,4);data.copy(b,8);b.writeUInt32BE(crc32(b.subarray(4,data.length+8)),data.length+8);return b;}
function png(filename,w,h,rgba){
 assert.equal(rgba.length,w*h*4);
 const ih=Buffer.alloc(13);ih.writeUInt32BE(w,0);ih.writeUInt32BE(h,4);ih[8]=8;ih[9]=6;
 const scan=Buffer.alloc((w*4+1)*h);for(let y=0;y<h;y++)Buffer.from(rgba.buffer,rgba.byteOffset+y*w*4,w*4).copy(scan,y*(w*4+1)+1);
 fs.writeFileSync(path.join(out,filename),Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',ih),chunk('IDAT',zlib.deflateSync(scan,{level:9})),chunk('IEND',Buffer.alloc(0))]));
}
const min3=()=>[Infinity,Infinity,Infinity],max3=()=>[-Infinity,-Infinity,-Infinity];
function addBound(mn,mx,p){for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],p[k]);mx[k]=Math.max(mx[k],p[k]);}}
function combinedBounds(parts){const mn=min3(),mx=max3();for(const p of parts){addBound(mn,mx,p.bounds.min);addBound(mn,mx,p.bounds.max);}return {min:mn,max:mx};}
function part(model,lod,material,g,cutoff){
 if(!g?.index?.count)return null;
 const a=g.attributes,N=a.position.count,n=a.normal,u=a.uv,c=a.color;assert(n&&u&&c&&n.count===N&&u.count===N&&c.count===N);
 let v=Buffer.alloc(N*11*4),idx=Buffer.alloc(g.index.count*4),mn=min3(),mx=max3();
 let zeroNormals=0,maxNormalError=0;
 for(let i=0;i<N;i++){
  let p=[a.position.getX(i),-a.position.getZ(i),a.position.getY(i)],nor=[n.getX(i),-n.getZ(i),n.getY(i)],
   vals=[...p,...nor,u.getX(i),u.getY(i),c.getX(i),c.getY(i),c.getZ(i)];
  assert(vals.every(Number.isFinite),JSON.stringify({model,lod,material,i,vals}));
  const norm=Math.hypot(...nor);if(norm<1e-9)zeroNormals++;else maxNormalError=Math.max(maxNormalError,Math.abs(norm-1));
  addBound(mn,mx,p);vals.forEach((x,k)=>v.writeFloatLE(x,(i*11+k)*4));
 }
 for(let i=0;i<g.index.count;i++){let x=g.index.getX(i);assert(Number.isInteger(x)&&x>=0&&x<N);idx.writeUInt32LE(x,i*4);}
 const basename=model+'-'+lod+'-'+material,vertexFile=basename+'.vertices.f32',indexFile=basename+'.indices.u32';
 fs.writeFileSync(path.join(out,vertexFile),v);fs.writeFileSync(path.join(out,indexFile),idx);
 return {material,vertexFile,indexFile,stride:11,vertexCount:N,indexCount:g.index.count,triangles:g.index.count/3,bounds:{min:mn,max:mx},alphaTest:cutoff,normalError:maxNormalError,zeroNormals,vertexSHA256:crypto.createHash('sha256').update(v).digest('hex'),indexSHA256:crypto.createHash('sha256').update(idx).digest('hex')};
}
function textureMaps(model,material,maps){
 let rec={};
 for(const key of ['albedo','normal','orm']){
  const t=maps[key],img=t.image;assert(img.data&&img.width&&img.height&&t.flipY===false);
  const filename=model+'-'+material+'-'+key+'.png';png(filename,img.width,img.height,img.data);rec[key]=filename;
 }
 return rec;
}
function whiteMaps(model){
 const rec={};
 for(const [key,rgba] of [['albedo',[255,255,255,255]],['normal',[128,128,255,255]],['orm',[255,214,0,255]]]){
  const filename=model+'-foliage-'+key+'.png';png(filename,1,1,Uint8Array.from(rgba));rec[key]=filename;
 }
 return rec;
}
function persist(m){
 let i=manifest.models.findIndex(q=>q.id===m.id);if(i<0)manifest.models.push(m);else manifest.models[i]=m;
 fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2));
}
for(const spec of specs){
 if(selected.size&&!selected.has(spec.id))continue;
 const start=performance.now();
 let {id,species,category:kind,seed}=spec,model={id,species,kind,seed,lods:{},textures:{}};
 if(kind==='grass'){
  const recipe=groundSettings({preset:spec.preset,seed,quality:'balanced'});model.recipe=recipe;model.source='upstream grassGeometry(settings,true), not a card';
  model.textures.foliage=whiteMaps(id);
  for(const [lod,quality] of [['near','balanced'],['medium','mobile']]){
   const g=grassGeometry(groundSettings({...recipe,quality}),true),prt=part(id,lod,'foliage',g,0);
   model.lods[lod]={parts:[prt],triangles:prt.triangles,bounds:prt.bounds,bladeCount:g.userData.blades};g.dispose();
  }
 }else{
  const record=findSpecies({search:species}).find(o=>o.name===species);assert(record);
  model.botanicalName=record.botanicalName;model.tags=record.tags;model.source='upstream deterministic rules/createTree/createMeshLOD';
  const recipe=rules({species,seed,...spec.recipe});assert.equal(recipe.species,species);model.recipe=recipe;
  const tree=createTree(recipe);
  for(const [index,material,kind0] of [[0,'wood','bark'],[1,'foliage','leaf']])if(tree.children[index].geometry.index.count)model.textures[material]=textureMaps(id,material,tree.maps[kind0]);
  for(const [lod,config] of [['near',spec.near],['medium',spec.medium]]){
   const parts=[],created=new Map(),configArr=Array.isArray(config)?config:[config,config];
   for(const [index,material] of [[0,'wood'],[1,'foliage']]){
    let factor=configArr[index];if(Array.isArray(config)&&factor===null)continue;
    if(factor===null){const p=part(id,lod,material,tree.children[index].geometry,tree.children[index].material.alphaTest);if(p)parts.push(p);continue;}
    let geomTree=created.get(factor);if(!geomTree){geomTree=createMeshLOD(tree,factor);created.set(factor,geomTree);}
    const c=geomTree.children[index],p=part(id,lod,material,c.geometry,c.material.alphaTest);if(p)parts.push(p);
   }
   for(const l of created.values())l.dispose();
   assert(parts.length);model.lods[lod]={parts,triangles:parts.reduce((a,b)=>a+b.triangles,0),bounds:combinedBounds(parts),upstreamLOD:config};
  }
  tree.dispose();
 }
 model.bounds=model.lods.near.bounds;model.generationMs=Math.round(performance.now()-start);
 persist(model);console.log(id,model.kind,model.lods.near.triangles,model.lods.medium.triangles,model.generationMs+'ms');
}
