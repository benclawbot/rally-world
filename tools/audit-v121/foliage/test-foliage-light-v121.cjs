const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');const source=fs.readFileSync(__dirname+'/foliage-light-v121.js','utf8');
const ctx={};vm.createContext(ctx);vm.runInContext(source+'\nglobalThis.fn=RallyFoliageLightV121;',ctx);
const leaf='uniform sampler2D trees;uniform vec4 worldSky;vec3 leafFlux(vec3 n,vec3 ray,float visible,float blade){return vec3(0.);}\nvoid main(){ if(alpha<.31)discard;vec3 flux=incident(P,normal,direct,tag==3?.76:.30);c=sceneryDiffuse(c,flux);pixel=vec4(c,1.);}';
for(const world of [true,false]){
 const s=ctx.fn.shade('Foliage',leaf,world,'fin');
 assert.match(s,/RW_FOLIAGE_LIGHT_V121/);assert.match(s,/if\(alpha<\.31\)discard/);assert.match(s,/\.46:\.30/);assert.match(s,/through=max\(-incidence,0\.\)/);assert.match(s,/rwBounce/);assert.doesNotMatch(s,/textureGrad|textureLod/);assert.equal((s.match(/uniform sampler/g)||[]).length,1);
 if(world)assert.match(s,/clamp\(worldSky\.x,0\.,1\.\)/);
 assert.equal(ctx.fn.shade('Foliage',s,world,'fin'),s);
}
assert.equal(ctx.fn.shade('Foliage',leaf,false,'alp'),leaf);
assert.equal(ctx.fn.shade('Cockpit',leaf,true,'fin'),leaf);
const floor='void main(){float direct=sceneryVisibility(P,normal,passKind);vec3 flux=incident(P,normal,direct,.19);c=sceneryDiffuse(c,flux);}';
const f=ctx.fn.shade('Forest floor',floor,true,'fin');assert.match(f,/tag==2\|\|\(tag>=50&&tag<=58\)/);assert.match(f,/\(1\.-direct\)/);assert.match(f,/clamp\(worldSky\.x,0\.,1\.\)/);
const road='void main(){c=sceneryDiffuse(c,incident(P,micro,shadow,.16));}';assert.match(ctx.fn.shade('Asphalt',road,false,'fin'),/\(1\.-shadow\)/);
const wr='float rwOpenShade;void main(){c=sceneryDiffuse(c,rwCarGroundIncident(P,micro,shadow,.16,rwCarVis));}';assert.match(ctx.fn.shade('Asphalt',wr,true,'fin'),/rwOpenShade/);assert.match(ctx.fn.shade('Asphalt',wr,true,'fin'),/rwCarVis\)\+/);
console.log('12 focused canopy/ground tests passed; night, alpha, cockpit, no shader samplers or extra fetches preserved.');
