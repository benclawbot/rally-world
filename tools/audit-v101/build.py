"""Rebuild V101 only from the exact published V100 entry. No publication."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[2]
DIST=ROOT/'dist'
SHA=lambda b:hashlib.sha256(b).hexdigest()
OLD='19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06'
orig=DIST/('rally-'+OLD[:16]+'.js')
r=orig.read_text();assert SHA(r.encode())==OLD
def replace(a,b):
 global r
 assert r.count(a)==1,a
 r=r.replace(a,b,1)
a=r.index('async function garageVerified(');b=r.index('function turntable(menu){',a)
r=r[:a]+Path(__file__).with_name('garage-preview.js').read_text()+r[b:]
replace('serial=0,model,buffers,drawn;','serial=0,model,loadedPaint,buffers,drawn;')
replace('e=>{e.preventDefault();cancelAnimationFrame(frame);frame=0;model=null;buffers=null;gl=null;hint.textContent="3D preview interrupted"',
 'e=>{e.preventDefault();serial++;cancelAnimationFrame(frame);frame=0;model=null;buffers=null;gl=null;canvas.style.opacity=0;hint.textContent="3D preview interrupted"')
replace('  if(model===RallyStage.fleet[id])return;\n  angle=.83;\n  const ticket=++serial,g=RallyStage.fleet[id],identity=garageIdentity[id];model=null;canvas.style.opacity=0;hint.textContent="Loading car…";\n  try{',
 '''  const ticket=++serial,g=RallyStage.fleet[id];
  try{
   const paint=garagePaintSelectionV101(id,g);
   if(model===g&&loadedPaint===(paint?.file||null))return;
   angle=.83;model=null;canvas.style.opacity=0;hint.textContent="Loading car…";''')
replace('   if(!gl)setup();\n   const compressed=await garageVerified', '   if(!gl){try{setup()}catch(e){gl=null;throw e}}\n   const compressed=await garageVerified')
replace('   const bitmap=g.paint?await createImageBitmap(new Blob([await garageVerified(g.paint,identity?.mesh===g.sha256?identity.paint:null)],{type:"image/webp"}),{premultiplyAlpha:"none",colorSpaceConversion:"none"}):null;',
 '   const bitmap=await garageBitmapV101(paint);')
replace('buffers=data;shadows(!!g.paint);model=g;drawn=null;', 'buffers=data;shadows(!!g.paint);model=g;loadedPaint=paint?.file||null;drawn=null;')
replace('}catch(err){if(ticket===serial){hint.textContent="3D preview unavailable";gl=null;}console.warn(err);}',
 '}catch(err){if(ticket===serial){model=null;canvas.style.opacity=0;hint.textContent="3D preview unavailable";console.warn(err);}}')
new=DIST/('rally-'+SHA(r.encode())[:16]+'.js');h=(DIST/'index.html').read_text()
if new.name not in h:
 assert h.count(orig.name)==1 and h.count('<title>Rally World V100 ')==1
 h=h.replace(orig.name,new.name).replace('<title>Rally World V100 ','<title>Rally World V101 ')
else:assert h.count(new.name)==1 and h.count('<title>Rally World V101 ')==1
assert (DIST/'rally.js').read_bytes() in (orig.read_bytes(),r.encode()),'Unexpected editable runtime'
new.write_text(r);(DIST/'rally.js').write_text(r);(DIST/'index.html').write_text(h)
print(new.name,SHA(r.encode()),'shell',SHA(h.encode()))
