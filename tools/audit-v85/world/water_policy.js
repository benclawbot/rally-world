 // Shallow water remains driveable; drag increases continuously with depth.
 // A grounded car reaching the unsafe depth gets a single checked tow, not a
 // cross-lake shortcut. Bridges/roads and an actual airborne car stay unaffected.
 function waterContactV85(car,dt){
  const c=car.c,s=c.sample;if(!s?.water||s.onRoad||car.airborne&&car.air>.15||car.damageDNF)return false;
  const depth=Math.max(0,s.waterDepth||0),u=clamp((depth-.07)/.66,0,1);
  if(u>0){const k=Math.exp(-dt*(.2+3.2*u*u)*u);car.vel*=k;car.side*=k;}
  if(depth<.72||car.t<(c._waterTowAfterV85??-Infinity)||RallyDamagePrototype.mechanical(car).immobilized)return false;
  c._waterTowAfterV85=car.t+1.25;
  if(!recover(car))return false;
  if(typeof document!=='undefined'&&typeof st==='function')st('Deep water · recovered to a clear road');
  return true;
 }
