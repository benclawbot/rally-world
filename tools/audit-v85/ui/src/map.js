let padCommandsV85=false;
 function mapActionsV85(){return ['nav-from','nav-to','nav-reset','nav-snap','world-map-zoom-out','world-map-zoom-in','world-map-car','gv-start','world-map-spawn','world-map-back','world-map-home'].map(V).filter(e=>e&&!e.disabled&&!e.hidden)}
 function padFocusV85(dir=0){
  if(!padCommandsV85){canvas?.focus?.();return}
  const a=mapActionsV85();if(!a.length)return;const i=a.indexOf(document.activeElement);a[(i<0?dir<0?a.length-1:0:(i+dir+a.length)%a.length)]?.focus?.({preventScroll:true});
 }
 function pad(o,pressed,edges){
  const toggle=()=>{padCommandsV85=!padCommandsV85;padFocusV85();V('map-pad-help').textContent=padCommandsV85?'Commands: D-pad moves • A selects • B returns to map':'Map: stick moves • X places • A drives • Y commands • triggers zoom'};
  if(edges[3]){toggle();return}
  if(edges[1]||edges[9]){if(padCommandsV85&&edges[1])toggle();else close();return}
  if(edges[4]||edges[5]){cycleWorldCar(edges[4]?-1:1);return}
  if(edges[6]||edges[7]){changeZoom(edges[6]?-1:1);if(padCommandsV85)padFocusV85();return}
  if(edges[0]){if(!padCommandsV85)RallyNav.apply(spawn,close);else{const b=document.activeElement;if(b===V('world-map-car'))cycleWorldCar(1);else if(b&&!b.disabled&&mapActionsV85().includes(b)){b.click();if(b===V('nav-from')||b===V('nav-to'))toggle()}}return}
  if(edges[2]){if(padCommandsV85)toggle();RallyNav.pick(cursor);draw();return}
  const now=performance.now(),ddx=+!!pressed[15]-+!!pressed[14],ddy=+!!pressed[13]-+!!pressed[12];
  const x=ddx||(Math.abs(o.axes[0]||0)>.38?Math.sign(o.axes[0]):0),y=ddy||(Math.abs(o.axes[1]||0)>.38?Math.sign(o.axes[1]):0);
  const edge=edges[12]||edges[13]||edges[14]||edges[15];if(!x&&!y||!edge&&now-lastPad<(padCommandsV85?200:105))return;lastPad=now;
  if(padCommandsV85)padFocusV85(x||y);else move(x,y)
 }
 
