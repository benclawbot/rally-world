'use strict';
// Local native-integration fixture. The shipped code, worker script and assets are unmodified.
// No pixel reads, synchronous GL queries or hashing are performed during timing.
module.exports=function workerObserver(opt){
  const n=()=>Math.round(performance.now()*100)/100;
  const rec=window.__q97={workers:[],pools:[],sends:[],physical:[],delivers:[],retired:[],delays:[],errors:[],captured:null,shapes:[],retentions:[]};
  const W=window.Worker;
  let poolN=0,workerN=0,seq=0,ptr=null;
  function Wrapped(url,...args){
    if(!String(url).includes('world-geometry-worker'))return new W(url,...args);
    const workerId=workerN++;
    if(opt.fault==='disabled'){rec.disabled=(rec.disabled||0)+1;throw new Error('test-only disabled geometry Worker');}
    const w=new W(url,...args),post=w.postMessage,term=w.terminate;
    const pool=ptr, row={workerId,pool:pool?.n,created:n(),url:String(url).split('/').pop()};rec.workers.push(row);let fn=null,dead=false;
    const active=new Map();
    Object.defineProperty(w,'onmessage',{configurable:true,get:()=>fn,set:v=>fn=v});
    w.postMessage=function(m,...z){if(m.type==='tile'){
      const id=++seq,t={id,task:m.id,w:workerId,pool:pool?.n,ix:m.ix,iz:m.iz,detail:m.detail,bits:[m.opts.small,m.opts.full,m.opts.fine,m.opts.flora,!!m.opts.decor,!!m.opts.decorOnly,m.opts.needTerrain,m.opts.needRoad].map(x=>x?1:0).join(''),at:n()};
      active.set(m.id,t);rec.sends.push(t);
    }return post.call(w,m,...z);};
    w.terminate=function(){dead=true;rec.retired.push([workerId,n(),active.size]);return term.call(w);};
    w.addEventListener('error',()=>rec.errors.push([workerId,'error',n()]));
    w.addEventListener('message',e=>{
      const m=e.data;if(m.type==='ready'){row.ready=n();return fn?.call(w,e);}
      if(m.type!=='result')return fn?.call(w,e);
      const t=active.get(m.id);if(!t){rec.errors.push([workerId,'unmatched',m.id]);return fn?.call(w,e);}
      const idx=t.id,when=n();rec.physical.push([idx,when]);
      t.typedBytes=(m.terrain?.byteLength||0)+(m.facies?.byteLength||0)+(m.road?.byteLength||0)+(m.transition?.byteLength||0)+(m.objectPack?.verts?.byteLength||0)+(m.objectPack?.indices?.byteLength||0)+(m.decor?.rows?.byteLength||0)+(m.decor?.verge?.byteLength||0);
      if(opt.collectShapes && (t.task<12||t.task%67===23)){
        const arrs=[m.terrain,m.facies,m.road,m.transition,m.objectPack?.verts,m.objectPack?.indices,m.decor?.rows,m.decor?.verge];let h=2166136261,len=0;
        for(const a of arrs){if(!a?.byteLength)continue;const b=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);len+=b.length;for(let i=0;i<b.length;i+=Math.max(1,Math.floor(b.length/257)))h=Math.imul(h^b[i],16777619)>>>0;}
        rec.shapes.push([t.ix,t.iz,t.detail,t.bits,len,h]);
      }
      let delay=0;if(opt.fault==='reorder'&&pool?.n===0&&[0,14,54,104].includes(t.task)){delay=650;rec.delays.push([idx,delay]);}
      const corrupted=opt.fault==='malformed'&&!rec.corrupt&&pool?.n===0&&t.task===29;
      const deliver=()=>{if(dead){rec.lateAfterClose=(rec.lateAfterClose||0)+1;return;}active.delete(m.id);rec.delivers.push([idx,n()]);if(corrupted){rec.corrupt=[t.ix,t.iz,t.id];return fn?.call(w,new MessageEvent('message',{data:{...m,gridN:-2}}));}return fn?.call(w,e);};
      if(delay)setTimeout(deliver,delay);else deliver();
    });
    return w;
  }
  Wrapped.prototype=W.prototype;Object.setPrototypeOf(Wrapped,W);window.Worker=Wrapped;
  let api;
  Object.defineProperty(globalThis,'WorldGeometryWorkersV64',{configurable:true,get:()=>api,set(v){
    api=v;const old=v.start;
    v.start=function(req,opts){
      const o={n:poolN++,start:n(),small:opts?.small,seed:opts?.seed,tasks:req.map(q=>[q[1],q[2],q[3]]),get:[],consumed:[],methods:[]};rec.pools.push(o);
      ptr=o;let p;try{p=old.apply(v,arguments);}finally{ptr=null;}o.count=p?.count||0;if(!p)return p;
      o.methods=Object.keys(p);const get=p.get;
      if(typeof get==='function')p.get=function(a,b,d){const t=n(),q=get.apply(this,arguments);o.get.push([a,b,d,t]);q?.then?.(v=>o.consumed.push([a,b,d,n(),!!v]));return q;};
      if(typeof p.takeBootTile==='function'){const take=p.takeBootTile;o.any=[];p.takeBootTile=function(){const t=n(),q=take.apply(this,arguments);q?.then?.(v=>o.any.push([v?.id??-1,v?.ix??null,v?.iz??null,v?.detail??null,t,n()]));return q;};}
      if(typeof p.retain==='function'){const retain=p.retain;p.retain=function(){const t=retain.apply(this,arguments);rec.retentions.push([o.n,n(),t]);return t;};}
      return p;};
  }});
};
