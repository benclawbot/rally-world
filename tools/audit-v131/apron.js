// V131: close the authored WRC stage terrain horizon. No road/physics change.
// Authoritative 4m stage terrain stays intact. Render a deterministic adaptive
// perimeter continuation, stitching exact edge vertices to its coarse cells.
function stageTerrainApronV131(assets){
 const c=assets["course.json"],raw=assets["earth.raw"];if(!c||c.world||!raw||c.apronV131)return;
 const p=new Float32Array(raw),FIR=(c.stage?.typ||"fir")==="fir",S=4;
 const cells=new Set(),nodes=new Map(),key=(x,y)=>x*65536+y;
 let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity,low=Infinity,high=-Infinity;
 const xy=i=>[Math.round(p[i]/S),Math.round(p[i+1]/S)];
 function add(i){const [x,y]=xy(i),h=p[i+2];minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y);low=Math.min(low,h);high=Math.max(high,h);const k=key(x,y),old=nodes.get(k);if(!old||h<old[0])nodes.set(k,[h,p[i+8],p[i+9],p[i+10]]);}
 for(let i=0;i<p.length;i+=48){
  if(p[i+11]!==2&&p[i+11]!==1)continue;
  if(FIR){for(let j=i;j<i+48;j+=12)add(j);continue;}
  if(p[i+11]!==2||p[i+6]<8||p[i+18]<8||p[i+30]<8||p[i+42]<8)continue;
  const [x,y]=xy(i);if(Math.abs(p[i+12]-p[i]-S)>.001||Math.abs(p[i+13]-p[i+1])>.001||Math.abs(p[i+24]-p[i]-S)>.001||Math.abs(p[i+25]-p[i+1]-S)>.001||Math.abs(p[i+36]-p[i])>.001||Math.abs(p[i+37]-p[i+1]-S)>.001)continue;
  cells.add(key(x,y));for(let j=i;j<i+48;j+=12)add(j);
 }
 if(!nodes.size)return;
 // Coarse field of source samples, propagated outward then smoothed. Height
 // interpolation at every actual edge vertex is overridden to exact source z.
 // The continuation is only extrapolated: no claim it is surveyed landscape.
 const stride=4,ox=Math.floor(minX/stride)-8,oy=Math.floor(minY/stride)-8,N=Math.ceil(maxX/stride)-ox+9,M=Math.ceil(maxY/stride)-oy+9,K=N*M;
 const coarse=new Float32Array(K).fill(NaN),sum=new Float32Array(K),count=new Uint16Array(K),queue=new Int32Array(K);let head=0,tail=0;
 for(const [k,v] of nodes){ // key signed safe: y in small range; decode via rounded
  const x=Math.round(k/65536),y=k-x*65536,i=Math.round(x/stride)-ox,j=Math.round(y/stride)-oy;if(i<0||j<0||i>=N||j>=M)continue;const a=j*N+i;sum[a]+=v[0];count[a]++;
 }
 for(let i=0;i<K;i++)if(count[i]){coarse[i]=sum[i]/count[i];queue[tail++]=i;}
 while(head<tail){const i=queue[head++],x=i%N;for(const j of [x?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<K&&!Number.isFinite(coarse[j])){coarse[j]=coarse[i];queue[tail++]=j;}}
 let field=coarse,next=new Float32Array(K);for(let it=0;it<7;it++){for(let j=0;j<M;j++)for(let i=0;i<N;i++){const k=j*N+i,m=field[k];next[k]=(m*4+field[k-(i>0?1:0)]+field[k+(i<N-1?1:0)]+field[k-(j>0?N:0)]+field[k+(j<M-1?N:0)])/8;}const old=field;field=next;next=old;}
 const clamp=(a,l,h)=>Math.max(l,Math.min(h,a)),smooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t);};
 const base=low-5,typ=c.stage?.typ||"fir";
 function h(x,y){const exact=!FIR&&nodes.get(key(x,y));if(exact)return exact[0];const u=clamp(x/stride-ox,0,N-1.0001),v=clamp(y/stride-oy,0,M-1.0001),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,o=j*N+i;let z=(field[o]*(1-a)+field[o+1]*a)*(1-b)+(field[o+N]*(1-a)+field[o+N+1]*a)*b;
  const distance=Math.hypot(Math.max(minX-x,0,x-maxX),Math.max(minY-y,0,y-maxY))*S;
  const f=smooth((distance-100)/900);z=z*(1-f)+base*f;
  // Very broad natural continuation, below skyline. No invented sharp peaks.
  z+=(Math.sin(x*.028+y*.013)+.35*Math.sin(x*.075-y*.031))*Math.min(distance*.018,4)*(1-f);
  if(FIR)z=Math.min(z,low-5);
  return z;
 }
 // Flood only exterior grid cells, never fill the intentionally cut road
 // ribbon interior. Fine 4m tiles at the actual irregular boundary, 32m
 // elsewhere nearby, 128m farther. Adjacent resolution edges are stitched.
 const EX0=minX-16,EY0=minY-16,EX1=maxX+16,EY1=maxY+16,NX=EX1-EX0+1,NY=EY1-EY0+1,num=NX*NY,exterior=new Uint8Array(num),walk=new Int32Array(num);head=tail=0;
 const mark=(x,y)=>{if(x<EX0||y<EY0||x>EX1||y>EY1||cells.has(key(x,y)))return;const k=(y-EY0)*NX+x-EX0;if(exterior[k])return;exterior[k]=1;walk[tail++]=k;};
 mark(EX0,EY0);while(head<tail){const k=walk[head++],x=k%NX+EX0,y=Math.floor(k/NX)+EY0;mark(x+1,y);mark(x-1,y);mark(x,y+1);mark(x,y-1);}
 const outside=(x,y)=>x<EX0||y<EY0||x>EX1||y>EY1||!!exterior[(y-EY0)*NX+x-EX0];
 const fine=new Set(),block=8,bkey=(x,y)=>key(Math.floor(x/block),Math.floor(y/block));
 if(!FIR)for(const [k] of nodes){const x=Math.round(k/65536),y=k-x*65536;if([[0,0],[-1,0],[0,-1],[-1,-1]].some(([a,b])=>outside(x+a,y+b)))for(const [a,b] of [[0,0],[-1,0],[0,-1],[-1,-1]])fine.add(blockkey(x+a,y+b));}
 function blockkey(x,y){return bkey(x,y);}
 const insideNear=(x,y,n)=>x+n>=minX-32&&x<=maxX+32&&y+n>=minY-32&&y<=maxY+32;
 const leaves=[],leafMap=new Map(),FAR=64,margin=1024;
 const x0=Math.floor((minX-margin)/FAR)*FAR,y0=Math.floor((minY-margin)/FAR)*FAR,x1=Math.ceil((maxX+margin)/FAR)*FAR,y1=Math.ceil((maxY+margin)/FAR)*FAR;
 function tile(x,y,n){if(n===FAR&&insideNear(x,y,n)){for(let j=0;j<n;j+=block)for(let i=0;i<n;i+=block)tile(x+i,y+j,block);return;}
  if(n===block&&(!FIR&&fine.has(blockkey(x,y)))){for(let j=0;j<n;j++)for(let i=0;i<n;i++)tile(x+i,y+j,1);return;}
  if(!FIR&&(!outside(x,y)))return;leaves.push([x,y,n]);leafMap.set(key(x,y),n);
 }
 for(let y=y0;y<y1;y+=FAR)for(let x=x0;x<x1;x+=FAR)tile(x,y,FAR);
 function sizeAt(x,y){for(const n of [1,block,FAR])if(leafMap.has(key(Math.floor(x/n)*n,Math.floor(y/n)*n))&&leafMap.get(key(Math.floor(x/n)*n,Math.floor(y/n)*n))===n)return n;return outside(x,y)?FAR:1;}
 const extra=[],rows=assets["ranges.json"],start=p.length/12,vtxCache=new Map();let first=0;
 const palette={fir:[.20,.29,.13],fin:[.24,.34,.17],por:[.43,.36,.20],sar:[.43,.37,.23],alp:[.31,.33,.29],swe:[.71,.77,.80],ger:[.27,.32,.15],wal:[.28,.35,.18]}[typ]||[.24,.33,.16];
 function vtx(x,y){const k=key(x*2,y*2);let q=vtxCache.get(k);if(q)return q;const z=h(x,y),nx=(h(x-1,y)-h(x+1,y))/(2*S),ny=(h(x,y-1)-h(x,y+1))/(2*S),r=1/Math.hypot(nx,ny,1);q=[x*S,y*S,z,nx*r,ny*r,r,110,0,...palette,2];vtxCache.set(k,q);return q;}
 function tri(a,b,d){extra.push(...a,...b,...d,...d);}
 function flush(){if(extra.length===first)return;let lx=Infinity,ly=Infinity,hx=-Infinity,hy=-Infinity;for(let i=first;i<extra.length;i+=12){lx=Math.min(lx,extra[i]);ly=Math.min(ly,extra[i+1]);hx=Math.max(hx,extra[i]);hy=Math.max(hy,extra[i+1]);}rows.push([0,start+first/12,0,(extra.length-first)/12,lx,ly,hx,hy,131]);first=extra.length;}
 leaves.sort((a,b)=>Math.floor(a[1]/64)-Math.floor(b[1]/64)||Math.floor(a[0]/64)-Math.floor(b[0]/64)||a[1]-b[1]||a[0]-b[0]);
 for(const [x,y,n] of leaves){
  const ring=[],edges=[[x,y,1,0,0,-1],[x+n,y,0,1,0,0],[x+n,y+n,-1,0,0,0],[x,y+n,0,-1,-1,0]];
  for(let side=0;side<4;side++){const [a,b,dx,dy]=edges[side];let t=0;while(t<n){const xx=a+dx*t,yy=b+dy*t;ring.push(vtx(xx,yy));const sx=side===0?xx:side===1?xx:side===2?xx-1:xx-1,sy=side===0?yy-1:side===1?yy:side===2?yy:yy-1;const step=Math.min(n,sizeAt(sx,sy));t+=step;}}
  if(ring.length===4){extra.push(...ring[0],...ring[1],...ring[2],...ring[3]);}else{const center=vtx(x+n/2,y+n/2);for(let j=0;j<ring.length;j++)tri(center,ring[j],ring[(j+1)%ring.length]);}
  if((extra.length-first)/12>=4096)flush();
 }
 flush();const out=new Float32Array(p.length+extra.length);out.set(p);out.set(extra,p.length);assets["earth.raw"]=out.buffer;preparedBackdrops.add(out.buffer);
 Object.defineProperty(c,"apronV131",{value:Object.freeze({tiles:leaves.length,vertices:extra.length/12,originalVertices:p.length/12,gridCells:cells.size,sourceNodes:nodes.size}),configurable:true});
}
