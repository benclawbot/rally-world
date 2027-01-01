 // The report only evaluates recorded observations; no interpolation through
 // missed intervals. Min/max sampling preserves short braking peaks at any
 // display width. SVG is rendered at the actual CSS size, not a stretched canvas.
 let reportGeometry=null,reportIndex=0;
 const reportFmtTime=t=>{const m=Math.floor(Math.max(0,t)/60),s=t-m*60;return m?m+":"+s.toFixed(2).padStart(5,"0"):s.toFixed(2)+" s"};
 const reportTextTime=t=>t>=60?Math.floor(t/60)+":"+String(Math.floor(t%60)).padStart(2,"0"):Math.round(t)+"s";
 function reportPath(buffer,field,max,x,y,w,h,t0,span){
   let path="",before=-Infinity,bucket=-1,group=[];
   const flush=()=>{
    if(!group.length)return;
    let lo=0,hi=0;
    for(let n=1;n<group.length;n++){if(group[n][1]<group[lo][1])lo=n;if(group[n][1]>group[hi][1])hi=n;}
    for(const n of [...new Set([0,lo,hi,group.length-1])].sort((a,b)=>a-b)){
     const [ts,value,breakBefore]=group[n],px=x+w*(ts-t0)/span,py=y+h*(1-clamp(value/max));
     path+=(path&&!breakBefore?"L":"M")+px.toFixed(2)+" "+py.toFixed(2);
    }
    group=[];
   };
   for(let i=0;i<buffer.count;i++){
    const ts=buffer.at(i,0),b=Math.floor(w*(ts-t0)/span),breakBefore=ts-before>.26;
    if(b!==bucket||breakBefore){flush();bucket=b;}
    group.push([ts,buffer.at(i,field),breakBefore]);before=ts;
   }
   flush();return path;
 }
 function reportSelect(index,resetValue=true){
   if(!telemetry.count)return;
   index=Math.round(clamp(index,0,telemetry.count-1));reportIndex=index;
   const t=telemetry.at(index,0),speed=telemetry.at(index,2),gas=telemetry.at(index,5),brake=telemetry.at(index,6),gear=telemetry.at(index,9);
   const scrub=get("rw124-analysis-scrub");if(resetValue)scrub.value=String(index);
   get("rw124-analysis-time").textContent=reportFmtTime(t);
   get("rw124-analysis-readout").innerHTML=[["Speed",speed.toFixed(1)+" km/h"],["Throttle",Math.round(gas)+"%"],["Brake",Math.round(brake)+"%"],["Gear",gear===0?"N":gear<0?"R":String(Math.round(gear))]].map(([label,value])=>'<div><span>'+label+'</span><strong>'+value+'</strong></div>').join("");
   if(reportGeometry){const {x,w,t0,span}=reportGeometry;const line=get("rw124-analysis-cursor");if(line){const px=x+w*(t-t0)/span;line.setAttribute("x1",px);line.setAttribute("x2",px);}}
 }
 function reportRender(){
   if(!dialog?.open||!telemetry.count)return;
   const chart=get("rw124-analysis-chart"),q=telemetry.summary(),W=Math.max(270,Math.round(chart.clientWidth||dialog.clientWidth||640)),short=(innerHeight||800)<660;
   const x=W<450?39:52,right=13,w=W-x-right,top=19,speedH=short?91:132,pedalH=short?48:66,gap=24;
   const H=top+speedH+gap+pedalH+gap+pedalH+29;
   const t0=telemetry.at(0,0),last=telemetry.at(telemetry.count-1,0),span=Math.max(.1,last-t0),maxSpeed=Math.max(40,Math.ceil(q.maximumSpeed/20)*20);
   const lanes=[
    {name:"SPEED",field:2,max:maxSpeed,y:top,h:speedH,col:"#ffd255",unit:"km/h",avg:q.averageSpeed.toFixed(1)+" km/h AVG"},
    {name:"THROTTLE",field:5,max:100,y:top+speedH+gap,h:pedalH,col:"#6de4b3",unit:"%",avg:Math.round(q.averageThrottle)+"% AVG"},
    {name:"BRAKE",field:6,max:100,y:top+speedH+gap+pedalH+gap,h:pedalH,col:"#ff796d",unit:"%",avg:Math.round(q.averageBrake)+"% AVG"}
   ];
   const endY=lanes[2].y+pedalH,nTicks=W<450?4:W<750?6:8;
   let svg='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Three aligned recorded traces: speed in km/h, throttle and brake in percent">';
   for(const lane of lanes){
    const {name,field,max,y,h,col,unit,avg}=lane;
    svg+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="#111e25" stroke="#263942" stroke-width=".7"/>';
    svg+='<text class="trace-title" style="--trace:'+col+'" x="'+x+'" y="'+(y-6)+'">'+name+' · '+unit+'</text><text x="'+(x+w)+'" y="'+(y-6)+'" text-anchor="end">'+avg+'</text>';
    const marks=field===2?[0,.5,1]:[0,1];
    for(const a of marks){const py=y+h*(1-a);svg+='<line x1="'+x+'" x2="'+(x+w)+'" y1="'+py+'" y2="'+py+'" stroke="#34454d" stroke-width=".7"/><text x="'+(x-6)+'" y="'+(py+3)+'" text-anchor="end">'+Math.round(max*a)+'</text>';}
    for(let i=1;i<nTicks;i++){const px=(x+w*i/nTicks).toFixed(2);svg+='<line x1="'+px+'" x2="'+px+'" y1="'+y+'" y2="'+(y+h)+'" stroke="#2b3c44" stroke-width=".7"/>';}
    const trace=reportPath(telemetry,field,max,x,y,w,h,t0,span);
    svg+='<path d="'+trace+'" fill="none" stroke="'+col+'" stroke-width="'+(field===2?1.65:1.4)+'" stroke-linecap="round" stroke-linejoin="round"/>';
    if(telemetry.count===1)svg+='<circle cx="'+x+'" cy="'+(y+h*(1-clamp(telemetry.at(0,field)/max)))+'" r="2.6" fill="'+col+'"/>';
   }
   for(let i=0;i<=nTicks;i++){const px=x+w*i/nTicks;svg+='<text x="'+px+'" y="'+(endY+16)+'" text-anchor="'+(i===0?"start":i===nTicks?"end":"middle")+'">'+reportTextTime(t0+span*i/nTicks)+'</text>';}
   svg+='<line id="rw124-analysis-cursor" x1="'+x+'" x2="'+x+'" y1="'+top+'" y2="'+endY+'" stroke="#edf5f7" stroke-opacity=".78" stroke-width="1" stroke-dasharray="3 3"/></svg>';
   chart.innerHTML=svg;reportGeometry={x,w,W,t0,span};reportSelect(reportIndex);
 }
 function installAnalysisUI(){
   const chart=get("rw124-analysis-chart"),scrub=get("rw124-analysis-scrub");if(!chart||!scrub)return;
   scrub.addEventListener("input",()=>reportSelect(Number(scrub.value),false));
   const inspect=e=>{
     if(!reportGeometry||!telemetry.count)return;
     const rect=chart.getBoundingClientRect();if(!rect.width)return;
     const {x,w,W,t0,span}=reportGeometry,target=t0+clamp(((e.clientX-rect.left)*W/rect.width-x)/w)*span;
     let lo=0,hi=telemetry.count-1;while(lo<hi){const mid=(lo+hi)>>1;if(telemetry.at(mid,0)<target)lo=mid+1;else hi=mid;}
     if(lo>0&&Math.abs(telemetry.at(lo-1,0)-target)<Math.abs(telemetry.at(lo,0)-target))lo--;reportSelect(lo);
   };
   chart.addEventListener("pointerdown",inspect);
   chart.addEventListener("pointermove",e=>{if(e.pointerType==="mouse"||e.buttons&1)inspect(e)});
   if(typeof addEventListener==="function")addEventListener("resize",()=>{if(dialog?.open)reportRender()},{passive:true});
 }
 function openAnalysis(){
   if(!dialog)return;const q=telemetry.summary(),stage=String(telemetry.car?.c?.stage?.name||telemetry.stageId||"Session").replace(/-/g," ");
   get("rw124-analysis-summary").textContent=stage+" · "+(q.completed?"STAGE COMPLETE":"CURRENT RUN");
   get("rw124-analysis-empty").hidden=!!q.samples;get("rw124-analysis-data").hidden=!q.samples;get("rw124-analysis-scrub").disabled=!q.samples;get("rw124-telemetry-download").disabled=!q.samples;
   get("rw124-analysis-note").textContent=q.truncated?"Latest 30 min":q.samples.toLocaleString("en-US")+" samples";
   const kpis=[["Time",reportFmtTime(q.time),""],["Distance",(Math.max(0,q.stageProgress)/1000).toFixed(2),"km"],["Peak speed",q.maximumSpeed.toFixed(1),"km/h"],["Avg speed",q.averageSpeed.toFixed(1),"km/h"],["Contacts",String(q.hits),""],["Recoveries",String(q.recoveries),""]];
   get("rw124-analysis-kpis").innerHTML=kpis.map(([label,value,unit])=>'<div class="rw-report-kpi"><span>'+label+'</span><strong>'+value+(unit?'<small>'+unit+'</small>':"")+'</strong></div>').join("");
   const scrub=get("rw124-analysis-scrub");scrub.max=String(Math.max(0,q.samples-1));reportIndex=Math.max(0,q.samples-1);scrub.value=String(reportIndex);
   if(!dialog.open)dialog.showModal();get("rw124-analysis-close").focus?.({preventScroll:true});
   if(q.samples)reportRender();else{reportGeometry=null;get("rw124-analysis-chart").innerHTML="";}
 }
