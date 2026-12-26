#!/usr/bin/env python3
"""Add strictly opt-in authored storm demo entry to the frozen 1410 V81 prototype."""
import hashlib,sys
from pathlib import Path
base,out=map(Path,sys.argv[1:])
assert base.resolve()!=out.resolve()
assert hashlib.sha256(base.read_bytes()).hexdigest()=='1410bdd57dc4d30f4627bc8c28487f276c9040012675aa38b48c293ce566364a'
s=base.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:100])
 s=s.replace(a,b,1)
rep('const RallyWorld=(()=>{','''/* V81_STORM_PREVIEW_ENTRY: optional authored capture poses; normal weather
 * and world entry untouched. Real event schedule, no clock freeze or forced
 * intensity. Only an explicit valid mode+flag+scenario triple opts in. */
const RallyStormPreviewV81=(()=>{
 if(typeof location==='undefined')return null;
 const q=new URLSearchParams(location.search);
 if(q.get('mode')!=='world'||q.get('extremeV81')!=='1'||q.has('event'))return null;
 switch(q.get('storm')){
  case 'tornado':return Object.freeze({name:'Tornado',x:565.8342917539507,z:1995.6616496323347,heading:2.8797932658,elapsed:750});
  case 'haboob':return Object.freeze({name:'Sandstorm',x:-7850,z:5371,heading:-1.744227,elapsed:1290});
  default:return null;
 }
})();
const RallyWorld=(()=>{''')
rep('function locationSpawn(){if(Greenvale.active)return Greenvale.spawn(get());','''function locationSpawn(){if(RallyStormPreviewV81){const p=RallyStormPreviewV81;return {...get().spawn(p.x,p.z),heading:p.heading};}if(Greenvale.active)return Greenvale.spawn(get());''')
rep('solid:[],lights:null};c.heightAt=(x,y)=>height(c,x,y);return c;}','''solid:[],lights:null};if(RallyStormPreviewV81){c.extremePreview=RallyStormPreviewV81.name;c.weatherElapsed=RallyStormPreviewV81.elapsed;}c.heightAt=(x,y)=>height(c,x,y);return c;}''')
rep("if(Math.floor(c.weatherElapsed/3)!==Math.floor((c.weatherElapsed-dt)/3))try{sessionStorage.setItem('rallyWorld.weather.elapsed.v1',String(c.weatherElapsed))}catch{}","if(!c.extremePreview&&Math.floor(c.weatherElapsed/3)!==Math.floor((c.weatherElapsed-dt)/3))try{sessionStorage.setItem('rallyWorld.weather.elapsed.v1',String(c.weatherElapsed))}catch{}")
rep('for(const k of ["mode","stage","x","z","start","event","tx","tz"])u.searchParams.delete(k);','for(const k of ["mode","stage","x","z","start","event","tx","tz","storm","extremeV81"])u.searchParams.delete(k);')
rep('function spawn(pos,event=false,destination=null){const u=new URL(location.href);RallyNav.save(u,destination);','function spawn(pos,event=false,destination=null){const u=new URL(location.href);if(u.searchParams.has("storm")){u.searchParams.delete("storm");u.searchParams.delete("extremeV81");}RallyNav.save(u,destination);')
rep('for(const k of ["mode","x","z"])u.searchParams.delete(k);','for(const k of ["mode","x","z","storm","extremeV81"])u.searchParams.delete(k);')
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
print(hashlib.sha256(out.read_bytes()).hexdigest(),str(out))
