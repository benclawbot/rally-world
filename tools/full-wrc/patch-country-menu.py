#!/usr/bin/env python3
"""V132 country roadbook patch. Apply to current index.html and selected runtime JS."""
from pathlib import Path
import argparse

p=argparse.ArgumentParser()
p.add_argument("html", type=Path)
p.add_argument("runtime", type=Path)
args=p.parse_args()

def rep(s,old,new):
    n=s.count(old)
    if n!=1: raise ValueError(f"Patch expected one occurrence, found {n}: {old[:120]!r}")
    return s.replace(old,new,1)

html=args.html.read_text()
js=args.runtime.read_text()
css=r'''
/* V132 COUNTRY ROADBOOK — route and elevation information comes from stage data. */
#stage-tour{--rb-yellow:#ffcf38;--rb-paper:#fff;--rb-dim:#c0cbd4;grid-template-rows:minmax(0,1fr);background:radial-gradient(ellipse at 76% -30%,#284653 0%,#111a20 48%,#0b1014 85%)}
#stage-tour .stage-box{width:min(1510px,100%);height:min(100dvh,900px);min-height:0;max-height:100dvh;grid-template-rows:auto minmax(0,1fr) auto;align-content:stretch;gap:clamp(11px,1.6vw,23px);padding-inline:max(clamp(16px,2.8vw,44px),env(safe-area-inset-left)) max(clamp(16px,2.8vw,44px),env(safe-area-inset-right))}
#stage-tour .rb-head{padding-bottom:14px}
#stage-tour .rb-heading h1{font-size:clamp(37px,4vw,60px);letter-spacing:-.065em}
#stage-tour .stage-chooser{grid-template-columns:minmax(165px,.70fr) minmax(230px,1.06fr) minmax(0,2.3fr);gap:clamp(12px,1.35vw,22px)}
#stage-tour .rb-index-head{font-size:11px;min-height:24px;align-items:start;white-space:nowrap;padding-bottom:8px}
#rally-list{display:flex;flex-direction:column;gap:5px;min-height:0;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#66747d transparent;padding:2px;scroll-padding:2px}
#rally-list button{display:grid;grid-template-columns:36px minmax(0,1fr);text-align:left;justify-content:initial;gap:10px;align-items:center;flex:0 0 auto;min-height:62px;padding:9px 10px;border:1px solid #3a4851;background:#162026;color:#eef3f6;border-radius:3px}
#rally-list button:hover{background:#233039;border-color:#78858e}
#rally-list button[aria-pressed=true]{border-color:var(--rb-yellow);background:linear-gradient(100deg,#34402f,#2a2b22);box-shadow:inset 4px 0 var(--rb-yellow)}
#rally-list .rally-flag{display:grid;place-items:center;aspect-ratio:1.3;min-width:30px;font:900 10px var(--mono);color:#fff;text-shadow:0 1px 3px #000;background:#384952;border:1px solid #ffffff30;box-shadow:inset 0 0 0 1px #0004}
#rally-list .rally-flag[data-code=MC]{background:linear-gradient(#e02735 50%,#f9faf5 50%)}
#rally-list .rally-flag[data-code=FI]{background:linear-gradient(0deg,transparent 39%,#20589d 39% 62%,transparent 62%),linear-gradient(90deg,#f6f7f7 30%,#20589d 30% 45%,#f6f7f7 45%)}
#rally-list .rally-flag[data-code=SE]{background:linear-gradient(0deg,transparent 40%,#ffd13c 40% 58%,transparent 58%),linear-gradient(90deg,#1068ad 30%,#ffd13c 30% 45%,#1068ad 45%)}
#rally-list .rally-flag[data-code=PT]{background:linear-gradient(90deg,#19834c 40%,#ef3838 40%)}
#rally-list .rally-flag[data-code=ES]{background:linear-gradient(#c92332 25%,#ffca39 25% 75%,#c92332 75%)}
#rally-list .rally-flag[data-code=FR]{background:linear-gradient(90deg,#3452a3 33.3%,#f9faf5 33.3% 66.6%,#e3303c 66.6%)}
#rally-list .rally-flag[data-code=DE]{background:linear-gradient(#18191e 33.3%,#db3138 33.3% 66.6%,#f7c52d 66.6%)}
#rally-list .rally-flag[data-code=GB]{background:linear-gradient(#fcfcfc 50%,#2b9b59 50%);color:#c62337;text-shadow:0 1px 2px #fff}
#rally-list .rally-flag[data-code=EE]{background:linear-gradient(#4099e8 33.3%,#17191e 33.3% 66.6%,#fff 66.6%)}
.rally-country-name{font:800 clamp(15px,1.1vw,19px)/1.08 Arial,sans-serif;letter-spacing:-.025em;display:block}
.rally-country-meta{font:650 10px/1.2 var(--mono);letter-spacing:.035em;display:block;margin-top:4px;color:#bfcbd4}
#stage-list{gap:5px}
#stage-tour #stage-list button{--rb-row:clamp(49px,6.1dvh,66px);grid-template-columns:33px minmax(0,1fr) 10px;gap:9px;padding:8px 9px;min-height:var(--rb-row)}
#stage-list .rally-stage-index{align-self:stretch;display:grid;place-items:center;background:#27343c;color:#e5edf3;font:800 13px var(--mono);border-left:2px solid var(--stage-accent,#f6cd4c)}
#stage-list button[aria-pressed=true] .rally-stage-index{background:#f6cd4c;color:#15150f}
#stage-tour .rb-row-copy b{font-size:clamp(14px,1.12vw,19px);white-space:normal;overflow-wrap:anywhere}
#stage-tour .rb-row-copy small{font-size:10px;margin-top:4px;white-space:normal}
#stage-tour .stage-card{border-color:#52636f;background:#151f26}
#stage-tour .rb-hero{position:relative;min-height:clamp(192px,35dvh,350px);padding:clamp(16px,2vw,28px);background-color:#25343c}
#stage-tour .rb-hero[data-full=true]{background-image:linear-gradient(120deg,#112830,#254755 60%,#37606d);overflow:hidden}
#stage-tour .rb-hero[data-full=true]::before{background:linear-gradient(0deg,#071518e8 0%,#07151833 45%,transparent 100%);z-index:0;pointer-events:none}
#stage-tour .rb-hero[data-full=true] .rb-plates,#stage-tour .rb-hero[data-full=true] .rb-caption{position:relative;z-index:2}
#stage-tour .rb-hero[data-full=true] .rb-caption{max-width:100%;padding-right:4px}
#stage-tour .rb-hero[data-full=true] h2{font-size:clamp(32px,3.7vw,59px);line-height:1.04;max-width:100%;text-wrap:balance}
#rally-hero-map{position:absolute;inset:38px 10px 66px;display:grid;place-items:center;pointer-events:none;background-image:linear-gradient(#e0f1f616 1px,transparent 1px),linear-gradient(90deg,#e0f1f616 1px,transparent 1px);background-size:28px 28px;z-index:1}
#rally-hero-map[hidden]{display:none}
#rally-hero-map svg{width:100%;height:100%;max-height:100%;filter:drop-shadow(0 3px 5px #07141899)}
#rally-data-note{color:#c7d3d9;font:650 10px/1.35 var(--mono);letter-spacing:.025em;padding:4px 16px 9px;margin:0;display:flex;gap:5px;align-items:center}
#rally-data-note::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;flex:none;background:#87e0bf}
#rally-data-note[data-estimated=true]::before{background:#ffd148}
#rally-data-note[hidden]{display:none}
#stage-tour .rb-facts dd{line-height:1.2}
#stage-tour .rb-loadbar{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:9px}
#stage-tour .rb-loadbar #competition-stage-host{min-width:0}
#stage-tour .rb-loadbar #competition-stage{white-space:normal;line-height:1.15}
#stage-tour .rb-best{min-width:0;overflow:hidden}#stage-tour .rb-best>div{min-width:0}#stage-tour .rb-best strong{font-size:clamp(11px,1vw,14px);white-space:normal;line-height:1.15;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;overflow-wrap:anywhere}
#stage-tour .rb-footer{align-items:center;gap:12px}
#stage-tour .career-stage-actions{display:flex;align-items:center;gap:8px;flex:1}
#stage-tour .career-stage-actions button{min-height:44px;padding:10px 15px;white-space:normal;border-radius:3px;line-height:1.1}
#stage-tour #rally-drive{background:var(--rb-yellow);color:#181910;border:1px solid var(--rb-yellow);font:850 15px/1.1 Arial,sans-serif;letter-spacing:.02em;text-transform:uppercase;min-width:180px;justify-content:center}
#stage-tour #rally-drive:hover{background:#ffe17c;border-color:#ffe17c}
#stage-tour #career-champ{background:#1e343e;border-color:#587b8b}
#stage-tour .rb-footer .rb-keyguide{font-size:11px;white-space:normal;text-align:right}
@media(max-width:1050px){#stage-tour .stage-chooser{grid-template-columns:minmax(132px,.70fr) minmax(182px,1.05fr) minmax(0,2fr);gap:10px}#rally-list button{grid-template-columns:27px minmax(0,1fr);gap:6px;padding:7px 6px;min-height:52px}#rally-list .rally-flag{min-width:24px;font-size:9px}#stage-tour .rb-index-head{font-size:10px}}
@media(max-width:760px) and (orientation:landscape){#stage-tour .stage-box{padding:8px;gap:6px}#stage-tour .stage-chooser{grid-template-columns:minmax(106px,.62fr) minmax(140px,.9fr) minmax(0,2fr);gap:5px}#stage-tour #stage-list button{grid-template-columns:23px minmax(0,1fr);gap:5px;padding:4px}#stage-tour #stage-list .rb-row-mark{display:none}#stage-tour .rb-row-copy b{font-size:13px}#rally-list button{grid-template-columns:22px minmax(0,1fr);padding:5px;gap:4px}#rally-list .rally-flag{width:22px;min-width:22px}#stage-tour #rally-count{display:none}#rally-list .rally-country-name{font-size:13px}#rally-list .rally-country-meta{font-size:9px}#stage-tour .rb-charts figcaption>span{font-size:9px}#stage-tour .rb-facts>div{padding:5px}}
@media(max-width:700px) and (orientation:portrait){
 #stage-tour .stage-box{width:100%;height:100%;padding:10px max(10px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left));gap:8px}
 #stage-tour .rb-head{padding-bottom:8px}#stage-tour .rb-heading h1{font-size:34px}#stage-tour .stage-chooser{grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto minmax(0,1fr);gap:8px}
 #stage-tour .rb-index-head{padding-bottom:3px;min-height:15px}#stage-tour .rb-index-head span+span:before{content:none}
 #rally-list{flex-direction:row;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x proximity;gap:5px}#rally-list button{width:140px;min-height:50px;scroll-snap-align:start;grid-template-columns:29px minmax(0,1fr);gap:7px}#rally-list .rally-country-name{font-size:15px}
 #stage-tour .rb-index #stage-list{flex-direction:row;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x proximity;gap:5px}
 #stage-tour .rb-index #stage-list button{scroll-snap-align:start;grid-template-columns:28px minmax(0,1fr);width:160px;padding:5px;min-height:49px;gap:6px}
 #stage-tour .rb-row-copy b{font-size:13px}#stage-tour .rb-row-copy small{font-size:9px;margin-top:3px}
 #stage-tour .rb-hero{min-height:clamp(135px,23dvh,210px);padding:11px}
 #stage-tour .rb-hero[data-full=true] h2{font-size:clamp(29px,8.4vw,43px)}#rally-hero-map{inset:31px 6px 58px}
 #stage-tour .rb-charts{padding-top:8px}#stage-tour .rb-facts>div{padding:7px 9px}#stage-tour .rb-loadbar{min-height:48px;padding:6px 9px}
 #stage-tour .rb-footer .career-stage-actions{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:5px}
 #stage-tour #rally-drive{grid-column:1/-1;min-width:0;min-height:42px}
 #stage-tour .career-stage-actions button{padding:7px;min-height:37px;font-size:11px}
 #stage-tour .rb-footer .rb-keyguide{display:none}
}
@media(max-height:720px) and (orientation:portrait){#stage-tour .rb-hero{min-height:125px}#stage-tour .stage-card:has(.rb-hero[data-full=true]) .rb-trace{display:none}#stage-tour .stage-card:has(.rb-hero[data-full=true]) .rb-charts{grid-template-columns:1fr}#stage-tour .rb-hero[data-full=true] h2{font-size:clamp(27px,7vw,37px)}#stage-tour .rb-facts>div{padding:5px 7px}}
@media(max-height:620px) and (orientation:landscape){#stage-tour .stage-box{gap:6px}#stage-tour .rb-head{padding-bottom:5px}#stage-tour .rb-heading h1{font-size:28px}#stage-tour .rb-hero{min-height:131px;padding:9px 12px}#stage-tour .rb-hero[data-full=true] h2{font-size:clamp(23px,3.4vw,33px)}#rally-hero-map{inset:23px 8px 45px}#stage-tour .career-stage-actions button{min-height:36px;padding:6px 9px;font-size:12px}#stage-tour #rally-drive{min-width:138px;font-size:12px}#stage-tour .rb-footer .rb-keyguide{display:none}}
/* END V132 COUNTRY ROADBOOK CSS */
'''
html=rep(html,'/* END_STAGE_TOUR_CSS */', '/* END_STAGE_TOUR_CSS */\n'+css)
html=rep(html,'aria-label="WRC Stages — time trials, recce and championships"','aria-label="World Rally — choose a rally and special stage"')
html=rep(html,'<strong>WRC Stages</strong><small>8 stages · Championship</small>','<strong>World Rally</strong><small id="world-rally-home-count">Full special stages · Championship</small>')
html=rep(html,'>Select a stage<span aria-hidden="true">.</span></h1>', '>World Rally<span aria-hidden="true">.</span></h1>')
html=rep(html,'<div class="stage-chooser">\n      <div class="rb-index">\n        <div class="rb-index-head"><span>Stage index</span><span id="stage-count">08 stages</span></div>','''<div class="stage-chooser">
      <nav class="rb-index" aria-label="Country rallies">
        <div class="rb-index-head"><span>01 / Rallies</span><span id="rally-count"></span></div>
        <div id="rally-list" role="group" aria-label="Country rally list"></div>
      </nav>
      <div class="rb-index">
        <div class="rb-index-head"><span>02 / Stages</span><span id="stage-count"></span></div>''')
html=rep(html,'<div id="stage-hero" class="rb-hero">','<div id="stage-hero" class="rb-hero"><div id="rally-hero-map" hidden></div>')
html=rep(html,'<p id="stage-summary" hidden></p>','<p id="rally-data-note" hidden></p><p id="stage-summary" hidden></p>')
html=rep(html,'<div class="career-stage-actions"><button class="secondary" id="career-recce">Recce selected stage</button><button class="secondary" id="career-champ">Start 8-stage championship</button></div>','<div class="career-stage-actions"><button type="button" id="rally-drive">Drive stage</button><button class="secondary" id="career-recce">Recce</button><button class="secondary" id="career-champ">Start rally</button></div>')
html=rep(html,'Arrows: browse · Enter: select · Esc: back','Arrows: browse · Enter: drive · Esc: back')
html=rep(html,'D-pad: browse · A / ✕: select · B / ○: back','D-pad: browse · A / ✕: select / drive · B / ○: back')

js=rep(js,'if(scope==="tour")a.push(...V("stage-list").querySelectorAll("button"),V("competition-stage")','if(scope==="tour")a.push(...V("rally-list").querySelectorAll("button"),...V("stage-list").querySelectorAll("button"),V("rally-drive"),V("competition-stage")')
# Source function remains fully local and routes through existing RallyCareer V124.
js=rep(js,"if(pb&&stage)pb.textContent=RallyWRCRecordsV88.describe({stage},RallyDamagePrototype.getMode(),RallyStage.sedan.id,q.enabled);","if(pb&&stage)rallyStageCompactPB(pb,RallyWRCRecordsV88.describe({stage},RallyDamagePrototype.getMode(),RallyStage.sedan.id,q.enabled));")
a=js.index('function stageUI(){')
b=js.index('/* END_TOUR_UI */',a)
old=js[a:b]
artwork=old[old.index(' const artwork='):old.index(' const seq=')]
new=r'''function rallyStageCompactPB(el,raw){
 const text=String(raw??"");el.title=text;
 const clean=text.match(/\bclean\s+([^·•]+)/i),recovered=text.match(/\brecovered\s+([^·•]+)/i);
 const value=m=>m?.[1]?.trim()||"Not set";
 if((text.match(/Not set/gi)||[]).length>=2&&!/\d{1,2}:\d{2}/.test(text)){el.textContent="No time yet";return;}
 if(clean||recovered){el.textContent=(clean?"Clean "+(value(clean)==="Not set"?"—":value(clean)):"")+(recovered&&value(recovered)!=="Not set"?" · Recovered "+value(recovered):"");return;}
 el.textContent=text;
}
function stageUI(){
 const current=RallyStage.active(),catalog=RallyStage.all,menu=V("stage-tour"),list=V("stage-list"),rallyList=V("rally-list");
 if(!catalog.length)return;
 let picked=current,wasPaused=false,returnTo=null,listed=false,launching=false,selectedGroup=null;
''' + artwork + r'''
 const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 const isFull=it=>!!it.rallyId||Number(it.length)>=5000;
 const realCount=catalog.filter(isFull).length,hasFull=realCount>0;
 const countryKey=it=>String(it.rallyId||((hasFull&&!isFull(it))?"original-practice":it.event||it.country||"Other"));
 const flagFor=(it,key)=>{
  const t=(key+" "+it.country+" "+it.event).toLowerCase();
  if(key==="original-practice")return "RW";
  if(t.includes("monte carlo")||t.includes("montecarlo")||t.includes("monte-carlo"))return "MC";
  if(t.includes("finland")||t.includes("fin_"))return "FI";
  if(t.includes("sweden"))return "SE";
  if(t.includes("portugal"))return "PT";
  if(t.includes("spain")||t.includes("catalu")||t.includes("españa"))return "ES";
  if(t.includes("corsica")||t.includes("corse")||t.includes("france"))return "FR";
  if(t.includes("germany")||t.includes("deutschland"))return "DE";
  if(t.includes("wales")||t.includes("rally gb")||t.includes("united kingdom")||t.includes("britain"))return "GB";
  if(t.includes("estonia"))return "EE";
  return "RW";
 };
 const groupMap=new Map();
 for(const it of catalog){
  const key=countryKey(it),code=flagFor(it,key);
  if(!groupMap.has(key)){
   const labels={MC:"Monte Carlo",FI:"Finland",SE:"Sweden",PT:"Portugal",ES:"Spain",FR:"France · Corsica",DE:"Germany",GB:"Wales",EE:"Estonia",RW:"Practice"};
   groupMap.set(key,{key,code,name: key==="original-practice"?"Practice stages":(labels[code]||it.country||it.rallyName||it.event),event:it.rallyName||it.event||"",year:it.rallyYear||it.year||"",items:[]});
  }
  groupMap.get(key).items.push(it);
 }
 const order=["MC","FI","SE","PT","ES","FR","DE","GB","EE","RW"],groups=[...groupMap.values()].sort((a,b)=>order.indexOf(a.code)-order.indexOf(b.code));
 const groupFor=it=>groupMap.get(countryKey(it));
 const seq=it=>String(Math.max(0,groupFor(it)?.items.indexOf(it)??0)+1).padStart(2,"0"),stageNumber=it=>it.ss?"SS "+String(it.ss).replace(/^SS\s*/i,""):"Stage "+seq(it),distance=it=>Number(it.length)||Number(it.lengthKm)*1000||0,dist=it=>(distance(it)/1000).toFixed(2)+" km";
 const photo=(it,size)=>artwork[it.id]?"assets/stage-tour/roadbook/"+it.id+"-"+size+"-"+artwork[it.id][size==="scene"?0:1]+".webp":"";
 const urlFor=it=>RallyCareerV124.stageURL(it);
 const groupKm=g=>g.items.reduce((sum,it)=>sum+distance(it),0)/1000;
 const activeCountry=()=>groups.find(g=>g.key===selectedGroup)||groups[0];
 const surfaceColor=it=>/snow|ice/i.test(it.surface)?"#87dfff":/tarmac|asphalt/i.test(it.surface)?"#f4f8fb":"#e6ad54";
 const sample=(p,limit=400)=>p.length<=limit?p:Array.from({length:limit},(_,i)=>p[Math.round(i*(p.length-1)/(limit-1))]);
 function routePoints(it){
  if(Array.isArray(it.points))return sample(it.points).map(a=>[+a[0],-a[1]]).filter(a=>a.every(Number.isFinite));
  if(typeof it.path==="string")return sample(it.path.trim().split(/\s+/).map(v=>v.split(",").map(Number)).filter(a=>a.length===2&&a.every(Number.isFinite)));
  if(Array.isArray(it.map))return sample(it.map).map(a=>[+a[0],-a[1]]).filter(a=>a.every(Number.isFinite));
  return [];
 }
 function routeTrace(it,large=false){
  const p=routePoints(it);if(p.length<2)return '<svg viewBox="0 0 320 76" role="img" aria-label="Route unavailable"></svg>';
  const first=p[0],end=p[p.length-1],dx=end[0]-first[0],dy=end[1]-first[1],mag=Math.hypot(dx,dy)||1,c=dx/mag,s=dy/mag;
  // Rotate without changing aspect ratios or handedness. For long-tall routes
  // this lets us preserve the complete shape rather than cropping it.
  const local=p.map(([x,y])=>[(x-first[0])*c+(y-first[1])*s,-(x-first[0])*s+(y-first[1])*c]);
  const xx=local.map(pt=>pt[0]),yy=local.map(pt=>pt[1]),a=Math.min(...xx),b=Math.max(...xx),t=Math.min(...yy),u=Math.max(...yy);
  const w=large?580:320,h=large?160:76,pad=large?25:9,z=Math.min((w-pad*2)/Math.max(.01,b-a),(h-pad*2)/Math.max(.01,u-t));
  const pts=local.map(([x,y])=>[(w/2+(x-(a+b)/2)*z).toFixed(2),(h/2+(y-(t+u)/2)*z).toFixed(2)]);
  const q=pts[0],r=pts[pts.length-1],line=pts.map(n=>n.join(",")).join(" ");
  const shadow=large?9:6,stroke=large?4.2:2.7,tip=large?5.5:4.2;
  return '<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(it.name)+', complete route from start to finish"><polyline points="'+line+'" fill="none" stroke="#0b1014" stroke-width="'+shadow+'" stroke-linecap="round" stroke-linejoin="round"/><polyline points="'+line+'" fill="none" stroke="#ffd148" stroke-width="'+stroke+'" stroke-linecap="round" stroke-linejoin="round"/><circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+tip+'" fill="#89edbb" stroke="#12171c" stroke-width="1.5"/><rect x="'+(+r[0]-tip)+'" y="'+(+r[1]-tip)+'" width="'+(2*tip)+'" height="'+(2*tip)+'" fill="#f9faf5" stroke="#12171c" stroke-width="1.4"/></svg>';
 }
 function elevationData(it){
  const profile=Array.isArray(it.profile)?it.profile:Array.isArray(it.points)?sample(it.points,100).map(a=>a[2]):null;
  const valid=profile?.slice(0,200).map(v=>Array.isArray(v)?+v[v.length-1]:+v);
  if(valid?.length>1&&valid.every(Number.isFinite)){
   const lo=Math.min(...valid),hi=Math.max(...valid);
   return {values:valid,low:lo,high:hi,relief:Math.round(hi-lo)};
  }
  const info=artwork[it.id];if(!info)return null;
  return {values:Array.from(info[3],s=>parseInt(s,36)),low:0,high:35,relief:info[2]};
 }
 function elevation(it){
  const info=elevationData(it);if(!info)return '<svg viewBox="0 0 200 61" role="img" aria-label="Elevation profile unavailable"><text x="100" y="36" text-anchor="middle" fill="#c9d6d9" font-size="12">Not available</text></svg>';
  const range=Math.max(1,info.high-info.low),p=info.values.map((n,i)=>(3+194*i/(info.values.length-1)).toFixed(1)+","+(56-49*(n-info.low)/range).toFixed(1)).join(" ");
  return '<svg viewBox="0 0 200 61" preserveAspectRatio="none" role="img" aria-label="Elevation along '+esc(it.name)+': '+info.relief+' metres of relief"><polygon points="3,60 '+p+' 197,60" fill="#204441" stroke="none"/><polyline points="'+p+'" fill="none" stroke="#8bdec7" stroke-width="2.3" vector-effect="non-scaling-stroke" stroke-linejoin="round" stroke-linecap="round"/></svg>';
 }
 function showGroup(g,it=null){
  if(!g)return;
  const rebuild=selectedGroup!==g.key||!list.children.length;
  selectedGroup=g.key;
  for(const b of rallyList.querySelectorAll("button")){const match=b.dataset.rally===g.key;b.setAttribute("aria-pressed",String(match));b.tabIndex=match?0:-1;}
  V("stage-count").textContent=g.items.length+" stages";
  V("career-champ").textContent="Start rally · "+g.items.length+" stages";
  if(rebuild){
   list.innerHTML=g.items.map(it=>'<button type="button" data-id="'+esc(it.id)+'" aria-pressed="false" tabindex="-1" aria-label="'+esc(stageNumber(it)+", "+it.name+", "+dist(it)+", "+it.surface)+'"><span class="rally-stage-index" style="--stage-accent:'+surfaceColor(it)+'">'+seq(it)+'</span><span class="rb-row-copy"><b>'+esc(it.name)+'</b><small>'+esc(dist(it))+' <span>·</span> '+esc(it.surface||"Mixed")+'</small></span><i class="rb-row-mark" aria-hidden="true"></i></button>').join("");
   list.scrollTop=0;list.scrollLeft=0;
  }
  select(it&&g.items.includes(it)?it:(g.items.includes(picked)?picked:g.items[0]),true);
 }
 function buildIndex(){
  if(listed)return;listed=true;
  V("rally-count").textContent=groups.filter(g=>g.key!=="original-practice").length+" rallies";
  rallyList.innerHTML=groups.map(g=>'<button type="button" data-rally="'+esc(g.key)+'" tabindex="-1" aria-pressed="false" aria-label="'+esc(g.name+", "+g.items.length+" stages, "+groupKm(g).toFixed(1)+" kilometres")+'"><span class="rally-flag" data-code="'+g.code+'" aria-hidden="true">'+g.code+'</span><span><b class="rally-country-name">'+esc(g.name)+'</b><small class="rally-country-meta">'+esc(g.items.length+" SS · "+groupKm(g).toFixed(0)+" km")+'</small></span></button>').join("");
 }
 function select(it,fromGroup=false){
  if(!it)return;
  const g=groupFor(it);if(!fromGroup&&g&&g.key!==selectedGroup){showGroup(g,it);return;}
  picked=it;
  for(const b of list.querySelectorAll("button")){const match=b.dataset.id===it.id;b.setAttribute("aria-pressed",String(match));b.tabIndex=match?0:-1;}
  const staged=it.id===current?.id,hero=V("stage-hero"),full=isFull(it),map=V("rally-hero-map"),profile=elevationData(it),note=V("rally-data-note");
  if(hero.dataset.stage!==it.id){
   hero.dataset.stage=it.id;hero.dataset.full=String(full);
   // Never substitute an unrelated old scene photograph for a new full route.
   hero.style.backgroundImage=!full&&artwork[it.id]?'url("'+photo(it,"scene")+'"),url("'+photo(it,"index")+'")':"";
   map.hidden=!full;if(full)map.innerHTML=routeTrace(it,true);
  }
  V("stage-map").innerHTML=routeTrace(it);V("stage-profile").innerHTML=elevation(it);
  V("stage-relief").textContent=profile?profile.relief+" m range":"";
  V("stage-ranking").textContent=stageNumber(it)+(it.ss?"  ·  "+seq(it):"")+" / "+String(g?.items.length||catalog.length).padStart(2,"0");
  V("stage-status").textContent=staged?"Current stage":full?"Full route":"Practice route";V("stage-status").dataset.loaded=String(staged);
  V("stage-region").textContent=[it.rallyName||it.event||g?.name,it.rallyYear||it.year].filter(Boolean).join(" · ");
  V("stage-title").textContent=it.name;V("stage-distance").textContent=dist(it);V("stage-surface").textContent=it.surface||"Mixed";V("stage-conditions").textContent=it.condition||"Variable";V("stage-summary").textContent=it.summary||"";
  const source=typeof it.elevationSource==="string"?it.elevationSource:it.elevationSource?.name||it.elevationSource?.source||"";
  note.hidden=!full;note.dataset.estimated=String(!source||/estimate|procedural|synthetic|approx|missing|not lidar verified/i.test(source));
  const terrainLabel=/mapzen|terrain tiles|DEM mosaic/i.test(source)?"DEM mosaic · LiDAR unverified":source;
  const routeLabel=Number(it.maxGapM)>150?" · Reconstructed trace":"";
  note.textContent=(terrainLabel?"Terrain: "+terrainLabel:"Terrain profile: "+(profile?"estimated":"not documented"))+routeLabel;
  note.title=[source,it.reconstruction].filter(Boolean).join(" · ");
  V("rally-drive").setAttribute("aria-label","Drive "+it.name+", "+dist(it));
  rallyStageCompactPB(V("stage-pb"),RallyWRCRecordsV88.describe({stage:it},RallyDamagePrototype.getMode(),RallyStage.sedan.id,RallyCompetitionV124.enabled()));RallyCareerV124.forecastUI(it);
 }
 function close(){menu.hidden=true;if(!wasPaused&&Se&&!T.done)rt(false);returnTo?.focus?.()}
 function open(e){
  launching=false;returnTo=e?.currentTarget;wasPaused=Se;if(!T.done&&!Se)rt(true);
  buildIndex();menu.hidden=false;
  let candidate=picked;if(!selectedGroup&&hasFull&&!isFull(candidate))candidate=groups.find(g=>g.items.some(isFull))?.items[0]||candidate;
  showGroup(groupFor(candidate)||groups[0],candidate);V("stage-briefing").scrollTop=0;
  const active=Array.from(list.querySelectorAll("button")).find(b=>b.dataset.id===picked.id);
  active?.focus?.({preventScroll:true});active?.scrollIntoView?.({block:"nearest",inline:"nearest"});
  rallyList.querySelector('button[aria-pressed="true"]')?.scrollIntoView?.({block:"nearest",inline:"nearest"});
 }
 function launch(it){
  if(launching||!it)return;
  launching=true;select(it);
  if(it.id===current?.id&&!T.c.world&&!new URLSearchParams(location.search).has("recce")&&!new URLSearchParams(location.search).has("champ")){menu.hidden=true;clearPadFocus();bt();return}
  rallyNavigateV117(urlFor(it));
 }
 rallyList.onclick=e=>{const b=e.target.closest("button");if(b?.dataset.rally)showGroup(groupMap.get(b.dataset.rally));};
 list.onclick=e=>{const b=e.target.closest("button");if(!b?.dataset.id)return;const it=RallyStage.find(b.dataset.id);if(e.detail===0)launch(it);else select(it)};
 list.ondblclick=e=>{const b=e.target.closest("button");if(b?.dataset.id)launch(RallyStage.find(b.dataset.id));};
 V("rally-drive").onclick=()=>launch(picked);
 list.addEventListener("pointerover",e=>{const b=e.target.closest("button");if(!launching&&e.pointerType==="mouse"&&b?.dataset.id&&picked.id!==b.dataset.id)select(RallyStage.find(b.dataset.id));});
 menu.addEventListener("focusin",e=>{
  const b=e.target?.closest?.("button");if(!b)return;
  if(typeof padMenu!=="undefined"&&padMenu.scope==="tour"&&padMenu.focus!==b){padMenu.focus?.removeAttribute?.("data-pad-focus");padMenu.focus=b;}
  if(b.dataset.rally&&b.dataset.rally!==selectedGroup)showGroup(groupMap.get(b.dataset.rally));
  if(b.dataset.id&&b.dataset.id!==picked.id)select(RallyStage.find(b.dataset.id));
 });
 for(const name of ["stage-open","stage-pause","stage-finish"])V(name).onclick=open;
 V("stage-back").onclick=close;
 V("career-recce").onclick=()=>rallyNavigateV117(RallyCareerV124.stageURL(picked,{recce:true}));
 V("career-champ").onclick=()=>{const group=activeCountry(),url=RallyCareerV124.startChamp(group.items);if(url)rallyNavigateV117(url)};
 V("career-forecast-tier").onclick=()=>RallyCareerV124.cycleForecast(picked);
 menu.addEventListener("keydown",e=>{
  if(e.key==="Escape"){e.preventDefault();e.stopPropagation();close();return;}
  const here=document.activeElement;
  if(here?.dataset?.id||here?.dataset?.rally){
   const portrait=matchMedia("(max-width:700px) and (orientation:portrait)").matches,inRallies=!!here.dataset.rally,buttons=Array.from((inRallies?rallyList:list).querySelectorAll("button")),at=buttons.indexOf(here);
   if(inRallies&&e.key===(portrait?"ArrowDown":"ArrowRight")){e.preventDefault();list.querySelector('button[aria-pressed="true"]')?.focus();}
   else if(!inRallies&&e.key===(portrait?"ArrowUp":"ArrowLeft")){e.preventDefault();rallyList.querySelector('button[aria-pressed="true"]')?.focus();}
   else if(!inRallies&&e.key===(portrait?"ArrowDown":"ArrowRight")){e.preventDefault();V("rally-drive").focus();}
   else {
    const inc=(portrait?{ArrowRight:1,ArrowLeft:-1}:{ArrowDown:1,ArrowUp:-1})[e.key];
    if(inc||e.key==="Home"||e.key==="End"){
     e.preventDefault();const n=e.key==="Home"?0:e.key==="End"?buttons.length-1:(at+inc+buttons.length)%buttons.length,b=buttons[n];
     b.focus({preventScroll:true});b.scrollIntoView?.({block:"nearest",inline:"nearest"});
    }else if(e.key==="Enter"||e.key===" "){e.preventDefault();if(!e.repeat){if(inRallies)list.querySelector('button[aria-pressed="true"]')?.focus();else launch(RallyStage.find(here.dataset.id));}}
   }
  }
  if(e.key==="Tab"){const first=V("stage-back"),last=V("career-champ");if(e.shiftKey&&here===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&here===last){e.preventDefault();first.focus();}}
  e.stopPropagation();
 });
 const home=V("world-rally-home-count");if(home&&hasFull)home.textContent=groups.filter(g=>g.key!=="original-practice").length+" rallies · "+realCount+" full stages";
 if(current&&current.id!=="fir-pass"&&!T.c.world){document.title=current.name+" • Rally World";Ui(".brand b").textContent="Rally World";Ui(".brand .mono").textContent=stageNumber(current)+"  /  "+current.name.toUpperCase()+"  /  "+dist(current).toUpperCase();Ui("#menu .stamp").textContent=stageNumber(current)+"  /  "+current.name;Ui("#finish .stamp").textContent=current.name+"  /  FINISH";V("road").setAttribute("aria-label",current.name+" 3D rally stage")}
}
'''
# Reuse artwork for legacy stages exactly. JS regex literals from raw source require
# a single escaped whitespace sequence.
new=new.replace(r'/\\s+/g',r'/\s+/g').replace(r'/\\s+/',r'/\s+/').replace(r'/^SS\\s*/i',r'/^SS\s*/i')
js=js[:a]+new+js[b:]
args.html.write_text(html)
args.runtime.write_text(js)
