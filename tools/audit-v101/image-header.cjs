'use strict';
// Mock only the browser decoder in exercising the in-game upload code in Node;
// extract dimensions from the actual image, not the texture manifest.
module.exports=function imageHeader(b){
 if(b.length>=24&&b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))&&b.toString('ascii',12,16)==='IHDR')return [b.readUInt32BE(16),b.readUInt32BE(20)];
 if(b.toString('ascii',0,4)!=='RIFF'||b.toString('ascii',8,12)!=='WEBP')throw Error('unrecognized image header');
 const t=b.toString('ascii',12,16);
 if(t==='VP8X')return [1+b.readUIntLE(24,3),1+b.readUIntLE(27,3)];
 if(t==='VP8 ')return [b.readUInt16LE(26)&16383,b.readUInt16LE(28)&16383];
 if(t==='VP8L'&&b[20]===47){const d=b.readUInt32LE(21);return [1+(d&16383),1+((d>>>14)&16383)]}
 throw Error('unrecognized WebP');
};
