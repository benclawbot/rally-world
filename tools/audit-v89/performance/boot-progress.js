/* V89: monotonic weighted phases. Asset percentages are completed load/decode
   tasks, not fabricated bytes; known tile/lake counts are actual callbacks.
   100% is emitted only after the actual ready path commits. */
const RallyBootProgressV89=(()=>{
 function create(world,emit){
  let value=0,finished=false,level=-1;
  const ranges=world?{assets:[0,25],engine:[27,31],terrain:[32,87],lakes:[87,94],vegetation:[94,96],cockpit:[97,99]}:{assets:[0,80],engine:[82,93],vegetation:[94,96],cockpit:[97,99]};
  function update(phase,fraction,label){
   if(finished)return value;const range=ranges[phase];if(!range)throw Error('unknown boot phase: '+phase);const index=Object.keys(ranges).indexOf(phase);if(index<level)return value;
   const f=Math.max(0,Math.min(1,Number.isFinite(fraction)?fraction:0));const next=range[0]+(range[1]-range[0])*f;
   if(next<value)return value;level=index;value=next;emit(value,label,phase);return value;
  }
  function complete(){if(!finished){finished=true;value=100;emit(value,'Ready to drive','ready');}return value;}
  return {update,complete,get value(){return value},get finished(){return finished}};
 }
 return {create};
})();
