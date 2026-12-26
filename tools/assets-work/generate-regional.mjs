/* Rally World offline adapter for pinned actual ProcThreeTree v2.27.0.
 * No network, no browser/GPU, no dependency lifecycle scripts.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {rules,createTree,createMeshLOD,findSpecies} from 'threejs-tree-gen';
import * as T from 'three';
import {grassPresets,groundSettings} from './node_modules/threejs-tree-gen/src/ground.js';
import {grassGeometry} from './node_modules/threejs-tree-gen/src/grass.js';
const out=path.resolve('regional');fs.mkdirSync(out,{recursive:true});
const upstream={name:'ProcThreeTree / TreeGen Studio',repository:'https://github.com/SamG-Coder/ProcThreeTree',version:'2.27.0',commit:'1f01a078431417b9f16c0e23292354a81f133fa9',packageSHA256:'13b600438135fff019bdd8504414f79c356e66e4aff1141031bb6476030f534e',threeVersion:'0.187.0',threePackageSHA256:'ff540832ded0cfe919764d24a3d88f3e2a05f23303f876423e4f893841e90728',license:'MIT'};
for(const [n,sha] of [['threejs-tree-gen-2.27.0.tgz',upstream.packageSHA256],['three-0.187.0.tgz',upstream.threePackageSHA256]])assert.equal(crypto.createHash('sha256').update(fs.readFileSync(n)).digest('hex'),sha);
for(const [p,n] of [['node_modules/threejs-tree-gen/LICENSE','LICENSE-TreeGen.txt'],['node_modules/three/LICENSE','LICENSE-Three.txt']])fs.copyFileSync(p,path.join(out,n));
const manifestPath=path.join(out,'manifest.json');
const manifest=fs.existsSync(manifestPath)?JSON.parse(fs.readFileSync(manifestPath)): {version:1,upstream,coordinateSystem:'right-handed Z-up metres, transform from upstream Y-up (x,-z,y), unchanged triangle winding',textureConvention:'PNG scanline zero equals upstream GL texture v=0 / DataTexture row zero, no UNPACK_FLIP_Y. Albedo sRGB, normal/ORM linear, vertex RGB linear, ORM alpha height.',vertexStride:11,indexType:'uint32 little-endian',models:[]};
const baseTree={curveRes:.25,ringRes:.25,branchCards:'crossed',cardLeaves:32,cardThickness:1.4,resolution:512,barkResolution:256,organ:'none'};
const tree=(id,species,seed,branches,forks,near,extra={})=>({id,species,category:'tree',seed,near,medium:.0007,coarseWood:true,recipe:{...baseTree,branches,forks,...extra}});
const shrub=(id,species,seed,branches,near,extra={})=>({id,species,category:'shrub',seed,near,medium:.0007,smallWood:true,recipe:{...baseTree,branches,forks:2,cardLeaves:24,resolution:256,...extra}});
const specs=[
 tree('english-oak','English Oak',141,16,4,.012),
 tree('european-rowan','European Rowan',73,14,4,.022,{cardLeaves:29,cardThickness:1.3}),
 tree('italian-stone-pine','Italian Stone Pine',53,14,6,.013,{cardLeaves:40,cardThickness:1.5}),
 tree('mediterranean-olive','Mediterranean Olive',81,12,5,.024,{cardLeaves:30,cardThickness:1.35}),
 tree('winter-birch','Silver Birch',119,20,5,.025,{branchCards:'off',density:0}),
 tree('mountain-pine','Mountain Pine',173,17,4,.016,{cardLeaves:30,cardThickness:1.4}),
 tree('alpine-spruce','Norway Spruce',142,22,4,.008,{cardLeaves:30,cardThickness:1.4}),
 tree('norway-spruce-compact','Norway Spruce',61,23,4,.009,{cardLeaves:32,cardThickness:1.45}),
 tree('scots-pine-compact','Scots Pine',98,16,4,.014,{cardLeaves:30,cardThickness:1.45}),
 tree('silver-birch-compact','Silver Birch',6132,15,4,.010,{branchCards:'off',cardLeaves:27}),
 shrub('rosemary','Rosemary',135,6,.001,{cardLeaves:22}),
 shrub('big-sagebrush','Big Sagebrush',73,6,.008,{cardLeaves:22}),
 shrub('arctic-heather','White Arctic Heather',22,7,.001,{cardLeaves:20,leaf:'#617047',tips:'#a7bd7c'}),
 shrub('spiny-saltbush','Spiny Saltbush',77,7,.002,{cardLeaves:22}),
 shrub('dwarf-birch','Dwarf Birch',138,8,.002,{cardLeaves:22}),
 {id:'century-plant',species:'Century Plant',category:'succulent',seed:33,near:.003,medium:'agaveCurves',recipe:{detail:'balanced',resolution:512}},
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
// Reuse exact upstream vertices. Simplify only topology and preserve original
// root/tip positions, folded cross sections, UVs, color and source normals.
function geometrySubset(source,selected,indices){
 const g=new T.BufferGeometry();
 for(const [key,size] of [['position',3],['normal',3],['color',3],['uv',2]]){
  let a=source.attributes[key],v=new Float32Array(selected.length*size);
  for(let j=0;j<selected.length;j++)for(let k=0;k<size;k++)v[j*size+k]=a.array[selected[j]*size+k];
  g.setAttribute(key,new T.BufferAttribute(v,size));
 }
 g.setIndex(new T.BufferAttribute(Uint32Array.from(indices),1));return g;
}
function curvedFernMedium(source){
 const uv=source.attributes.uv,selected=[],indices=[],starts=[],rows=[0,2,4,7];
 for(let i=0;i+23<uv.count;i++){
  let ok=true;
  for(let r=0;r<8&&ok;r++)for(let c=0;c<3;c++){
   const x=(c-1)*(r?1:.3);
   if(Math.abs(uv.getX(i+r*3+c)-(.75+.247*x))>.0002||Math.abs(uv.getY(i+r*3+c)-(.503+.494*r/7))>.0002)ok=false;
  }
  if(!ok)continue;starts.push(i);
  let base=selected.length;
  for(const r of rows)for(let c=0;c<3;c++)selected.push(i+r*3+c);
  for(let r=1;r<rows.length;r++)for(let c=0;c<2;c++){
   let a=base+3*(r-1)+c,b=a+1,d=a+3,e=d+1;indices.push(a,b,e,a,e,d);
  }
  i+=23;
 }
 assert(starts.length>=3,'Upstream strip topology changed');const g=geometrySubset(source,selected,indices);
 g.userData.fronds=starts.length;return g;
}
// At range, use the existing basal trunk and primary branch source rings.
// The finer twig network is already hidden by upstream foliage LOD. Sample
// the root/tip of primary rings at three sides and retain trunk curve.
function coarseTreeWood(source){
 const grids=source.lodGrids;assert(grids?.length);
 const selected=[],indices=[];let offset=0;
 for(let i=0;i<grids.length;i+=3){
  const rows=grids[i],cols=grids[i+1],level=grids[i+2];
  if(level===0||level===1){
   const h=Math.min(rows,level===0?8:1),w=Math.min(cols,level===0?5:3),base=selected.length;
   for(let r=0;r<=h;r++)for(let c=0;c<=w;c++)selected.push(offset+Math.round(r*rows/h)*(cols+1)+Math.round(c*cols/w));
   for(let r=1;r<=h;r++)for(let c=0;c<w;c++){let a=base+(r-1)*(w+1)+c,b=a+1,d=a+w+1,e=d+1;indices.push(a,b,e,a,e,d);}
  }
  offset+=(rows+1)*(cols+1);
 }
 assert(selected.length>0&&selected.every(i=>i<source.attributes.position.count));return geometrySubset(source,selected,indices);
}
function smallStemWood(source,near){
 const grid=source.lodGrids,sel=[],idx=[];let offset=0,n=0;
 for(let i=0;i<grid.length;i+=3){const rows=grid[i],cols=grid[i+1],level=grid[i+2];
   if(level===0||(near&&level===1&&n++<4)){
    const h=level===0?(near?2:1):1,w=Math.min(cols,3),base=sel.length;
    for(let r=0;r<=h;r++)for(let c=0;c<=w;c++)sel.push(offset+Math.round(r*rows/h)*(cols+1)+Math.round(c*cols/w));
    for(let r=1;r<=h;r++)for(let c=0;c<w;c++){let a=base+(r-1)*(w+1)+c,b=a+1,d=a+w+1,e=d+1;idx.push(a,b,e,a,e,d);}
   }offset+=(rows+1)*(cols+1);
 }
 return geometrySubset(source,sel,idx);
}
function leaflessWood(source){
 const grid=source.lodGrids,sel=[],idx=[],branches=[];let offset=0;
 for(let i=0;i<grid.length;i+=3){let rows=grid[i],cols=grid[i+1],level=grid[i+2];if(level<=2)branches.push({rows,cols,level,offset});offset+=(rows+1)*(cols+1)}
 for(const {rows,cols,level,offset} of branches.sort((a,b)=>a.level-b.level)){
  const h=Math.min(rows,level===0?6:level===1?2:1),w=Math.min(cols,level===0?5:3),base=sel.length;
  if(idx.length/3+2*h*w>600)continue;
  for(let r=0;r<=h;r++)for(let c=0;c<=w;c++)sel.push(offset+Math.round(r*rows/h)*(cols+1)+Math.round(c*cols/w));
  for(let r=1;r<=h;r++)for(let c=0;c<w;c++){let a=base+(r-1)*(w+1)+c,b=a+1,d=a+w+1,e=d+1;idx.push(a,b,e,a,e,d)}
 }
 return geometrySubset(source,sel,idx);
}
function agaveCurves(source){
 const grid=source.lodGrids,sel=[],idx=[];let offset=0,n=0;
 for(let i=0;i<grid.length;i+=3){let rows=grid[i],cols=grid[i+1];
  if(rows>2&&cols>=6){let base=sel.length,mid=Math.floor(rows/2),stride=cols+1;let root=offset+Math.floor(cols/4),left=offset+mid*stride,right=left+Math.floor(cols/2),tip=offset+rows*stride+Math.floor(cols/4);
   sel.push(root,left,right,tip);
   if(n++<10){sel.push(left+Math.floor(cols/4));idx.push(base,base+1,base+4,base,base+4,base+2,base+1,base+3,base+4,base+4,base+3,base+2)}
   else idx.push(base,base+1,base+2,base+1,base+3,base+2);
  }offset+=(rows+1)*(cols+1)
 }
 assert(n===31);return geometrySubset(source,sel,idx)
}
function grassClump(spec,lod){
 const geoms=[],indices=[],pos=[],normal=[],color=[],uv=[];
 const near=lod==='near',pick=near?[0,1,2,3,4,5]:[0,2,4];let verts=0,bladeCount=0;
 const base=spec.preset==='alpine'?.11:spec.preset==='tussock'?.17:spec.preset==='sedge'?.18:.145;
 for(let k of pick){
  const seed=spec.seed+1597*k,quality=near&&k===0?'balanced':'mobile',angle=k*2.399963+spec.seed*.012,
   radius=k?(.055+.018*(k%3)):0;
  const height=base*(k===0?1.18:(.76+(k%4)*.11)),width=spec.preset==='sedge'?.0042:.0035;
  const recipe=groundSettings({preset:spec.preset,seed,quality,height,width,bend:spec.preset==='sedge'?.58:.73,variation:.72});
  const g=grassGeometry(recipe,true),a=g.attributes;bladeCount+=g.userData.blades;
  const ox=Math.cos(angle)*radius,oz=Math.sin(angle)*radius;
  for(let i=0;i<a.position.count;i++){
   pos.push(a.position.getX(i)+ox,a.position.getY(i),a.position.getZ(i)+oz);
   normal.push(a.normal.getX(i),a.normal.getY(i),a.normal.getZ(i));
   color.push(a.color.getX(i),a.color.getY(i),a.color.getZ(i));
   uv.push(a.uv.getX(i),a.uv.getY(i));
  }
  for(let i=0;i<g.index.count;i++)indices.push(verts+g.index.getX(i));
  verts+=a.position.count;g.dispose();
 }
 const g=new T.BufferGeometry();for(const [k,n,arr] of [['position',3,pos],['normal',3,normal],['color',3,color],['uv',2,uv]])g.setAttribute(k,new T.BufferAttribute(Float32Array.from(arr),n));
 g.setIndex(new T.BufferAttribute(Uint32Array.from(indices),1));g.userData.blades=bladeCount;return g;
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
  const recipe=groundSettings({preset:spec.preset,seed,quality:'balanced'});model.recipe={upstream:recipe,clump:{nearSeeds:[0,1,2,3,4,5],mediumSeeds:[0,2,4],seedStride:1597,widthMetres:spec.preset==='sedge'?.0042:.0035}};
  model.source='actual upstream grassGeometry(settings,true), multiple rooted blade tufts placed in a real-width clump';
  model.textures.foliage=whiteMaps(id);
  for(const lod of ['near','medium']){
   const g=grassClump(spec,lod),prt=part(id,lod,'foliage',g,0);
   model.lods[lod]={parts:[prt],triangles:prt.triangles,bounds:prt.bounds,bladeCount:g.userData.blades};g.dispose();
  }
 }else{
  const record=findSpecies({search:species}).find(o=>o.name===species);assert(record);
  model.botanicalName=record.botanicalName;model.tags=record.tags;model.source='upstream deterministic rules/createTree/createMeshLOD; medium topology samples original roots/tips/curves when requested';
  const recipe=rules({species,seed,...spec.recipe});assert.equal(recipe.species,species);model.recipe=recipe;
  const tree=createTree(recipe);
  for(const [index,material,kind0] of [[0,'wood','bark'],[1,'foliage','leaf']])if(tree.children[index].geometry.index.count)model.textures[material]=textureMaps(id,material,tree.maps[kind0]);
  for(const [lod,config] of [['near',spec.near],['medium',spec.medium]]){
   const parts=[],created=new Map(),configArr=Array.isArray(config)?config:[config,config];
   for(const [index,material] of [[0,'wood'],[1,'foliage']]){
    let factor=configArr[index];
    if(spec.smallWood&&index===0){const g=smallStemWood(tree.children[index].geometry,lod==='near'),p=part(id,lod,material,g,tree.children[index].material.alphaTest);g.dispose();if(p)parts.push(p);continue;}
    if(lod==='medium'&&id==='winter-birch'&&index===0){const g=leaflessWood(tree.children[0].geometry),p=part(id,lod,material,g,tree.children[0].material.alphaTest);g.dispose();if(p)parts.push(p);continue;}
    if(lod==='medium'&&factor==='agaveCurves'){if(index===0)continue;const g=agaveCurves(tree.children[1].geometry),p=part(id,lod,material,g,tree.children[1].material.alphaTest);g.dispose();if(p)parts.push(p);continue;}
    if(lod==='medium'&&spec.coarseWood&&index===0){
     const g=coarseTreeWood(tree.children[index].geometry),p=part(id,lod,material,g,tree.children[index].material.alphaTest);g.dispose();if(p)parts.push(p);continue;
    }
    if(lod==='medium'&&factor==='curvedRows'){
     if(index===0)continue;
     const g=curvedFernMedium(tree.children[index].geometry),p=part(id,lod,material,g,tree.children[index].material.alphaTest);model.mediumCurvedFrondCount=g.userData.fronds;g.dispose();if(p)parts.push(p);continue;
    }
    if(Array.isArray(config)&&factor===null)continue;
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
