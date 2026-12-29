// V101 garage only. The immutable manifest describes the actual bytes the
// showroom selected. Never accept a different car or the other tier's hash.
const garagePaintV101=Object.freeze({
 works:{file:'subaru22b-v52-paint-3ed993d370b199e3.webp',bytes:2215104,size:4096,low:{file:'low-v69/subaru22b-v52-paint-3ed993d370b199e3-05d451b11baa71fd.webp',sha:'05d451b11baa71fd2bb83737e8d757dad66d1a7eed54dc3a218b115c3dbe85f6',bytes:340278,size:1024}},
 a3:{file:'a3-paint.webp',bytes:118044,size:2048,low:{file:'low-v69/a3-paint-15832bdc3e8f9e65.webp',sha:'15832bdc3e8f9e6515d7a32e7c62d8b565a4eef23f152bcae13ba1a0a1814e6d',bytes:112928,size:1024}},
 gr:{file:'gr-paint.webp',bytes:625022,size:2048,low:{file:'low-v69/gr-paint-fdcbd42f0b86c3da.webp',sha:'fdcbd42f0b86c3daa72d497cfaf7386cba845f64b9a07387d968496a7940f02b',bytes:696278,size:1024}},
 i20:{file:'i20-paint.webp',bytes:188214,size:1024},
 bmw:{file:'world-traffic/bmw-source-livery-a08dead1f4a2.png',bytes:411765,size:2048,mesh:'487b9c0fb95ac2529e755ee4892e41d3f2f263d07855c77b621fe7386ae3be94',paint:'a08dead1f4a2fc9f27572ebc44625191523842ec1e80709a942c1d7bbe88ec62'}
});
function garagePaintSelectionV101(id,g){
 const row=garagePaintV101[id];
 if(id==='ferrari'&&!row&&!g.paint&&g.sha256==='72a1c2bc0a5a28b02a085fbad4c00c533f29dc107403800221281a8eb381cad8')return null; // vertex-colour mesh, no livery atlas
 const identity=garageIdentity[id]||row;
 if(!row||g.paint!==row.file||identity.mesh!==g.sha256)throw Error('Car preview paint identity mismatch');
 const selected=lowTextureEntryV69(g.paint),small=row.low;
 if((globalThis.GraphicsSettings?.level?.()===0&&small&&!selected)||selected&&(!small||selected.file!==small.file||selected.size[0]!==small.size||selected.size[1]!==small.size))throw Error('Unknown car preview paint tier');
 // Legacy inline packages may supply the original rather than the small atlas.
 // Select that identity only when it is actually present, never on network errors.
 const pack=globalThis.BUNDLE;
 if(selected&&!(pack&&pack[small.file]==null&&pack[row.file]!=null))return small;
 return {file:row.file,sha:identity.paint,bytes:row.bytes,size:row.size};
}
async function garageVerified(file,expected,texture=null){
 if(!expected||!globalThis.crypto?.subtle)throw Error('Car preview integrity verification unavailable');
 let response;
 if(!texture)response=await ks(file); // identical mesh transport, checked below
 else{
  const pack=globalThis.BUNDLE;
  if(pack&&pack[file]!=null){
   const bytes=Uint8Array.from(atob(pack[file]),v=>v.charCodeAt(0));delete pack[file];response=new Response(bytes);
  }else{
   // Already resolved and tied to its validation metadata for this request.
   response=await fetch('assets/'+file+(file.startsWith('low-v69/')?'':'?b=5'));
   if(!response.ok)throw Error('Car preview texture could not load');
  }
 }
 const raw=await response.arrayBuffer();
 if(texture&&raw.byteLength!==texture.bytes)throw Error('Car preview texture byte length mismatch');
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),x=>x.toString(16).padStart(2,'0')).join('');
 if(digest!==expected)throw Error('Car preview failed its asset integrity check');
 return raw;
}
async function garageBitmapV101(texture){
 if(!texture)return null;
 const bytes=await garageVerified(texture.file,texture.sha,texture);
 const bitmap=await createImageBitmap(new Blob([bytes],{type:texture.file.endsWith('.png')?'image/png':'image/webp'}),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
 if(bitmap.width!==texture.size||bitmap.height!==texture.size){bitmap.close();throw Error('Car preview texture dimensions mismatch');}
 return bitmap;
}
