/* RALLY_V103_TOUCH: independent analogue controls, never synthesize keyboard events. */
const rallyTouchV103={stick:null,hand:null,x:0,y:0};
function rallyTouchMode(){return Pn&&!ke}
function rallyEffectiveAuto(){return rallyTouchMode()||Be}
function rallyTouchAllowed(){
 return rallyTouchMode()&&!!T&&!T.demo&&!T.done&&!Se&&!rallyReplay&&!rallyContextV95.active&&!rallyInputHeldV96()&&!RegionalTrialsUI.loading()&&!padMenuScope()&&!document.hidden&&!V("hud").hidden&&!V("touch").hidden&&!cameraPanelOpen;
}
function rallyTouchAxis(value){
 const v=Math.min(1,Math.max(0,(Math.abs(value)-.09)/.91));
 return Math.sign(value)*(.42*v+.58*v*v);
}
function rallyTouchVector(dx,dy){
 // Independent axes preserve full throttle while steering sharply.
 return {x:rallyTouchAxis(dx),y:rallyTouchAxis(dy)};
}
function rallyTouchReset(){
 const stick=V("mobile-stick"),hand=V("mobile-handbrake"),a=rallyTouchV103.stick,b=rallyTouchV103.hand;
 rallyTouchV103.stick=rallyTouchV103.hand=null;rallyTouchV103.x=rallyTouchV103.y=0;
 if(stick){stick.classList.remove("down");stick.style.setProperty?.("--stick-x","0px");stick.style.setProperty?.("--stick-y","0px");if(a!==null&&stick.hasPointerCapture?.(a))stick.releasePointerCapture(a)}
 if(hand){hand.classList.remove("down");hand.setAttribute("aria-pressed","false");if(b!==null&&hand.hasPointerCapture?.(b))hand.releasePointerCapture(b)}
}
function rallyTouchRead(){
 if(!rallyTouchAllowed()){if(rallyTouchV103.stick!==null||rallyTouchV103.hand!==null)rallyTouchReset();return {turn:0,gas:0,brake:0,slide:0}}
 const {x,y,hand}=rallyTouchV103;return {turn:x,gas:Math.max(0,-y),brake:Math.max(0,y),slide:+(hand!==null)};
}
function installRallyTouchV103(){
 const stick=V("mobile-stick"),hand=V("mobile-handbrake");
 function move(e){
  if(rallyTouchV103.stick!==e.pointerId)return;
  if(!rallyTouchAllowed()){rallyTouchReset();return}
  e.preventDefault();const r=stick.getBoundingClientRect(),radius=Math.max(1,Math.min(r.width,r.height)*.34);
  const dx=(e.clientX-r.left-r.width*.5)/radius,dy=(e.clientY-r.top-r.height*.5)/radius;
  const v=rallyTouchVector(dx,dy);rallyTouchV103.x=v.x;rallyTouchV103.y=v.y;
  const norm=Math.max(1,Math.hypot(dx,dy));
  stick.style.setProperty("--stick-x",dx/norm*radius+"px");stick.style.setProperty("--stick-y",dy/norm*radius+"px");
 }
 stick.onpointerdown=e=>{
  if(!rallyTouchAllowed()||rallyTouchV103.stick!==null||e.button!==0)return;
  e.preventDefault();stick.setPointerCapture(e.pointerId);rallyTouchV103.stick=e.pointerId;stick.classList.add("down");move(e);ee.wake();
 };
 stick.onpointermove=move;
 const endStick=e=>{
  if(rallyTouchV103.stick!==e.pointerId)return;
  rallyTouchV103.stick=null;rallyTouchV103.x=rallyTouchV103.y=0;
  stick.classList.remove("down");stick.style.setProperty("--stick-x","0px");stick.style.setProperty("--stick-y","0px");
 };
 stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=endStick;
 hand.onpointerdown=e=>{
  if(!rallyTouchAllowed()||rallyTouchV103.hand!==null||e.button!==0)return;
  e.preventDefault();hand.setPointerCapture(e.pointerId);rallyTouchV103.hand=e.pointerId;hand.classList.add("down");hand.setAttribute("aria-pressed","true");ee.wake();
 };
 const endHand=e=>{
  if(rallyTouchV103.hand!==e.pointerId)return;
  rallyTouchV103.hand=null;hand.classList.remove("down");hand.setAttribute("aria-pressed","false");
 };
 hand.onpointerup=hand.onpointercancel=hand.onlostpointercapture=endHand;
 addEventListener("pagehide",rallyTouchReset);
}
/* END_RALLY_V103_TOUCH */
