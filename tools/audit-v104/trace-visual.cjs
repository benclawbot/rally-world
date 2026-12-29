// Adapter-only: restore a recorded, physical regional camera pose on the
// existing game course. The actual renderer/shaders/geometry are untouched.
const fs=require('fs'),path=require('path'),Module=require('module');
const file=path.join(__dirname,'../lamps-v79/trace_world_lamps.cjs');
let src=fs.readFileSync(file,'utf8');const p=JSON.parse(process.env.QA_POSE);
if(process.env.QA_GRAPHICS){const marker='matchMedia:()=>({matches:touch})';if(src.split(marker).length!==2)throw Error('graphics adapter anchor');src=src.replace(marker,'matchMedia:()=>({matches:touch})');const m='vm.createContext(ctx);';src=src.replace(m,'ctx.location.search+="&graphics='+process.env.QA_GRAPHICS+'";'+m);}
const anchor="const canvas={getContext:()=>gl},renderer=ctx.qa.Hs(canvas,assets);";
if(src.split(anchor).length!==2)throw Error("trace adapter anchor");
const setup=`game.c.pose={x:${p.x},y:${p.z},heading:${p.heading}};game.c.weatherElapsed=${p.weatherElapsed||0};game.c.weather=ctx.qa.RallyWorldWeather.sample(game.c.weatherElapsed,{x:game.c.pose.x,z:game.c.pose.y,world:game.c.world});game.vel=${p.kmh/3.6};game.yaw=0;game.t=1;`;
const mod=new Module(file,module);mod.filename=file;mod.paths=module.paths;mod._compile(src.replace(anchor,setup+anchor),file)
