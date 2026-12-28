/* ENG02: one bounded first-entry work ledger. Work weights are not a clock or a
   promise of a finish time. Only an observed event may advance a gate. */
let rallyLoadJobV96=null;
// During startup only the loader/recovery controls own input. Preview rendering
// may reset or position a car, but must never wake speakers or haptics.
function rallyInputHeldV96(){return !!rallyLoadJobV96&&rallyLoadJobV96.state!=='ready'}
function rallyBootSilentV96(){const s=rallyLoadJobV96?.state;return s==='cancelled'||s==='failed'||(typeof rallyBootFailedV89!=='undefined'&&rallyBootFailedV89)}

const RallyLoadingV96=(()=>{
 const weights={world:{bytes:5,decode:17,car:3,engine:8,near:49,lakes:7,shaders:4,cameras:6,frame:1},stage:{bytes:12,decode:42,car:7,engine:17,near:0,lakes:0,shaders:7,cameras:14,frame:1}};
 const clamp=f=>Number.isFinite(f)?Math.max(0,Math.min(1,f)):0;
 // GPU submission is not completion. One fence is allocated at boot only;
 // zero-timeout polling yields between attempts and never stalls the UI thread.
 function gpuFence(gl){
  if(!gl?.fenceSync||!gl.clientWaitSync||!gl.deleteSync||!gl.flush)return null;
  const sync=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);if(!sync)return null;let closed=false;
  const close=()=>{if(!closed){closed=true;gl.deleteSync(sync)}};
  try{gl.flush()}catch(e){close();throw e}
  return {close,poll(){const state=gl.clientWaitSync(sync,0,0);
   if(state===gl.CONDITION_SATISFIED||state===gl.ALREADY_SIGNALED)return true;
   if(state===gl.TIMEOUT_EXPIRED)return false;
   throw Error('Graphics could not confirm the starting frame. Retry the load.');
  }};
 }
 async function confirmFrame({fence,next,check,now=()=>performance.now(),limit=60000}){
  let waited=0;
  try{for(;;){check();const start=now(),foreground=await next();check();if(!foreground)continue;
   if(!fence||fence.poll())return !!fence; // Even the no-fence compatibility path has a visible animation tick.
   waited+=Math.max(0,now()-start);if(waited>=limit)throw Error('Graphics did not finish the starting frame within the foreground time limit. Retry or return to the main menu.');
  }}finally{fence?.close();}
 }
 function make({world,emit=()=>{},expected=0,model='Vehicle',variant=false,paint=false,trace=()=>{}}){
  const w=world?weights.world:weights.stage,v=Object.fromEntries(Object.keys(w).map(k=>[k,0])),needed=new Set(['model','cockpit','damage',...(paint?['paint']:[]),...(variant?['variant']:[])]),parts=new Set();
  const ctrl=typeof AbortController==='function'?new AbortController():null,clean=[];
  let phase='assets',state='working',value=0,bytes=0,done=0,total=0,note='',fallback=false;
  const stopped=()=>Object.assign(Error(state==='cancelled'?'Loading cancelled.':'Loading interrupted.'),{name:'AbortError'});
  function check(){if(state!=='working')throw stopped()}
  function push(){if(state!=='working')return;value=Math.min(99,Object.keys(w).reduce((a,k)=>a+w[k]*v[k],0));emit(value,phase,detail());}
  function detail(){if(phase==='assets')return `${model} model: ${Math.min(bytes/1048576,999).toFixed(1)}${expected?' / '+(expected/1048576).toFixed(1):''} MiB read · ${done}${total?' / '+total:''} asset jobs finished`+(parts.size===needed.size?' · vehicle ready'+(fallback?' (standard cockpit)':''):'');return note;}
  function fraction(k,f){if(!Object.hasOwn(w,k))throw Error('Unknown startup gate: '+k);v[k]=Math.max(v[k],clamp(f))}
  function stage(k,label){check();phase=k;note=label;trace(k+'-start');push();}
  function work(k,f,label){check();fraction(k,f);if(label&&phase===k)note=label;if(f>=1)trace(k+'-ready');push();}
  function decoded(n,m){check();done=Math.max(done,n);total=m;fraction('decode',n/Math.max(1,m));push();}
  function carPart(k,useFallback=false){check();if(!needed.has(k)||parts.has(k))return;parts.add(k);fallback||=useFallback;fraction('car',parts.size/needed.size);if(parts.size===needed.size)trace('vehicle-ready');push();}
  function got(n,last=false){check();bytes=Math.max(bytes,n);if(expected)fraction('bytes',bytes/expected);else if(last)fraction('bytes',1);push();}
  async function carBody(response){
   check();if(!expected||!response.body?.getReader){const a=await response.arrayBuffer();if(expected&&a.byteLength!==expected)throw Error('Incomplete vehicle model. Retry the download.');got(a.byteLength,true);return a;}
   // One final allocation. This is the compressed car pack that SHA-256 and the
   // existing decompressor already require; do not tee/re-download/mirror it.
   const reader=response.body.getReader(),out=new Uint8Array(expected);let pos=0,lastSent=0,finished=false;
   try{for(;;){check();const part=await reader.read();check();if(part.done)break;if(part.value.byteLength>expected-pos)throw Error('Vehicle model exceeds its packaged size.');out.set(part.value,pos);pos+=part.value.byteLength;if(pos-lastSent>=65536&&pos<expected){got(pos);lastSent=pos;}}
    if(pos!==expected)throw Error('Incomplete vehicle model. Retry the download.');finished=true;got(pos,true);return out.buffer;
   }finally{if(!finished){try{await reader.cancel()}catch{}}reader.releaseLock();}
  }
  function options(options){if(!ctrl)return options;const other=options?.signal;
   if(!other||other===ctrl.signal)return {...options,signal:ctrl.signal};
   if(typeof AbortSignal!=='undefined'&&typeof AbortSignal.any==='function')return {...options,signal:AbortSignal.any([ctrl.signal,other])};
   const both=new AbortController(),abort=()=>both.abort();if(ctrl.signal.aborted||other.aborted)abort();else{ctrl.signal.addEventListener('abort',abort,{once:true});other.addEventListener('abort',abort,{once:true});clean.push(()=>{ctrl.signal.removeEventListener('abort',abort);other.removeEventListener('abort',abort)});}return {...options,signal:both.signal};
  }
  function cleanup(){for(const f of clean.splice(0))f();}
  function stop(cancelled=false){if(state!=='working')return false;state=cancelled?'cancelled':'failed';ctrl?.abort();cleanup();trace(state);return true;}
  function ready(submitted,reveal){check();if(submitted!==true)throw Error('No playable frame was drawn.');for(const k of Object.keys(w))if(k!=='frame'&&w[k]&&v[k]<1)throw Error('Incomplete startup phase: '+k);
   // The driving state and chosen camera have already drawn to the game canvas.
   // Release the visible input surface before emitting the sole 100% event.
   reveal();state='ready';cleanup();v.frame=1;value=100;trace('ready');emit(value,'ready','');}
  function onClose(f){clean.push(f);return ()=>{const i=clean.indexOf(f);if(i>=0)clean.splice(i,1)}}
  return {stage,work,decoded,carPart,carBody,options,ready,stop,check,onClose,get active(){return state==='working'},get state(){return state},get value(){return value}};
 }
 return {make,gpuFence,confirmFrame};
})();
/* END ENG02 */
