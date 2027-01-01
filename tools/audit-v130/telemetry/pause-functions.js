const pauseTabsV130=["race","setup","data","controls"];
function setPauseTabV130(name){
 if(!pauseTabsV130.includes(name))name="race";
 for(const k of pauseTabsV130){const b=V("pause-tab-"+k),pane=V("pause-pane-"+k);if(b)b.setAttribute("aria-pressed",String(k===name));if(pane)pane.hidden=k!==name;}
 const status=V("pause-context-v130");if(status&&typeof T!=="undefined"&&T){const stage=T.c?.stage?.name||T.c?.stage?.title||"Rally stage";status.textContent=(T.c?.world?"OPEN WORLD":stage)+" · "+(T.demo?"Preview":Di(T.clock||0));}
 const outer=V("menu");if(outer)outer.scrollTop=0;
}
function installPauseTabsV130(){
 for(const k of pauseTabsV130){const b=V("pause-tab-"+k);if(b)b.onclick=()=>setPauseTabV130(k);}
 setPauseTabV130("race");
}
