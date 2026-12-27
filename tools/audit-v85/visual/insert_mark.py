from pathlib import Path
p=Path("rally-v85/visual/apply_visual.py");s=p.read_text();anchor='    # A WRC Yaris driver sitting'
i=s.index(anchor)
s=s[:i]+"""    # Extend existing centerlines into the approach only. No invented priority,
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
    rep(anchorMark,\"\"\"  const markMaterial='}else if(tag==20){';
  if(!E.includes(markMaterial))throw Error('Junction paint material missing');
  E=E.replace(markMaterial,'}else if(tag==238){float wear=texture(grit,P.xy*.68).g; c=mix(C*(.76+.26*wear)*(1.-.19*worldSky.y),vec3(.80,.85,.90),worldSnow.x*.75);'+markMaterial);
\"\"\"+anchorMark)
""" + s[i:]
p.write_text(s)
