'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),{chromium}=require('playwright')
const [dist,mode,out]=process.argv.slice(2)
const root=path.resolve(dist),origin='http://127.0.0.1:21196',errors=[],bad=[],consoleErrors=[],types={'.html':'text/html','.js':'application/javascript','.css':'text/css','.json':'application/json','.webmanifest':'application/manifest+json','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.mp3':'audio/mpeg','.svg':'image/svg+xml','.wasm':'application/wasm','.ogg':'audio/ogg'};
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.RALLY_CHROMIUM||undefined,args:['--enable-gpu','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--mute-audio','--disable-dev-shm-usage','--no-sandbox']});
 try{
 const c=await browser.newContext({viewport:{width:960,height:680},serviceWorkers:'block'});
 await c.route(origin+'/**',async route=>{
  const u=new URL(route.request().url()),rel=decodeURIComponent(u.pathname).slice(1)||'index.html',f=path.resolve(root,rel);
  if(!f.startsWith(root+path.sep))return route.abort();
  try{const b=await fs.promises.readFile(f);await route.fulfill({status:200,body:b,contentType:types[path.extname(f)]||'application/octet-stream'});}
  catch(e){if(!fs.existsSync(f)){bad.push(rel);await route.fulfill({status:404,body:''}).catch(()=>{});}}
 });
 const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')consoleErrors.push(m.text())});
 const entry=fs.readFileSync(path.join(root,'index.html'),'utf8').match(/<script src="(rally-[a-f0-9]{16}\.js)">/)[1],sha=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,entry))).digest('hex')
 if(!entry.includes(sha.slice(0,16)))throw Error('entry digest mismatch');
 const start=Date.now(),query='?qa=1&start=1&view=chase&graphics=low&'+(mode==='world'?'mode=world&x=-11246&z=-2602&car=works':'stage=sweet-lamb&car=a3')
 await p.goto(origin+'/'+query,{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.stageTest&&document.querySelector('#boot')?.hidden&&document.querySelector('#road')?.width>0,{},{timeout:220000});
 const state=()=>p.evaluate(()=>({data:window.stageTest.data,stats:window.stageTest.game.stats,weather:window.stageTest.run.weather,heading:document.querySelector('.brand')?.innerText,clock:document.querySelector('#clock')?.textContent}));
 const initial=await state();await p.screenshot({path:out+'-start.png'});
 await p.evaluate(()=>{window.__fTimes=[];let prev=performance.now();function loop(t){window.__fTimes.push(t-prev);prev=t;if(window.__fTimes.length<1000)requestAnimationFrame(loop)}requestAnimationFrame(loop)})
 await p.keyboard.down('w');await p.waitForTimeout(6500);await p.keyboard.up('w');const drive=await state();await p.screenshot({path:out+'-drive.png'});
 const frames=await p.evaluate(()=>window.__fTimes.slice(1));frames.sort((a,b)=>a-b);
 const percentile=q=>frames[Math.min(frames.length-1,Math.floor(frames.length*q))]??null
 const report={entry,sha,browser:browser.version(),mode,bootMs:Date.now()-start-6500,initial,drive,errors,bad,consoleErrors,frameSample:{n:frames.length,median:percentile(.5),p95:percentile(.95),p99:percentile(.99)},software:true};
 fs.writeFileSync(out+'.json',JSON.stringify(report,null,2));console.log(JSON.stringify({mode,sha,errors,bad,consoleErrors:consoleErrors.slice(0,5),speed:drive.data.speed,gl:drive.data.error,frameSample:report.frameSample}));if(errors.length||bad.length||drive.data.error!==0||drive.data.speed<=0)throw Error('native smoke failure')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
