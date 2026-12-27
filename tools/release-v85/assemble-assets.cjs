/* Restore lossless source-archive assets before serving a GitHub checkout.
 * The deployed Site already carries the exact assembled atlas. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),A=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),dir=path.join(__dirname,'atlas-parts');
const m=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'),'utf8'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const file=path.join(root,m.target),good=b=>b.length===m.bytes&&sha(b)===m.sha256;
if(fs.existsSync(file)&&good(fs.readFileSync(file))){console.log('PASS verified existing texture atlas',m.sha256);process.exit(0)}
const chunks=m.parts.map(p=>{const b=fs.readFileSync(path.join(dir,p.file));A.equal(b.length,p.bytes,p.file);A.equal(sha(b),p.sha256,p.file);return b});
const b=Buffer.concat(chunks);A(good(b),'assembled atlas digest mismatch');
fs.mkdirSync(path.dirname(file),{recursive:true});
const tx=file+'.tmp-'+process.pid;fs.writeFileSync(tx,b,{flag:'wx'});fs.renameSync(tx,file);
console.log('PASS restored exact texture atlas',m.sha256,b.length);
