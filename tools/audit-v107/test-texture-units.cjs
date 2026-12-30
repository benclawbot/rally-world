// Usage: node tools/audit-v107/test-texture-units.cjs http://127.0.0.1:8176/ [query ...]
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
async function check(browser,base,query){
 const page=await browser.newPage({viewport:{width:795,height:642},serviceWorkers:'block'});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',m=>{if(/INVALID_|out of range|Could not allocate/.test(m.text()))errors.push(m.text())});
 await page.addInitScript(()=>{
  const proto=WebGL2RenderingContext.prototype,activate=proto.activeTexture;
  window.units={peak:-1,bad:[]};
  proto.activeTexture=function(unit){
   const n=unit-this.TEXTURE0;
   if(n<0||n>=32)window.units.bad.push(n);
   window.units.peak=Math.max(window.units.peak,n);
   return activate.call(this,unit);
  };
 });
 try{
  const url=new URL(base);url.search='qa=1&'+query;
  await page.goto(url.href,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>!!window.stageTest||document.body.innerText.includes('Retry'),null,{timeout:240000});
  assert.equal(await page.evaluate(()=>!!window.stageTest),true,await page.locator('body').innerText());
  for(let i=0;i<3;i++){
   if(i)await page.keyboard.press('c');
   await page.setViewportSize({width:795+i*60,height:642});
   await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))));
   const state=await page.evaluate(()=>({view:stageTest.data.view,error:stageTest.data.error,...units}));
   console.log(query||'menu',state);
   assert.deepEqual(state.bad,[]);assert.equal(state.error,0);
   assert.ok(state.peak>=28&&state.peak<32);
  }
  assert.deepEqual(errors,[]);
 } catch(e){console.error(errors.slice(0,5),await page.locator('body').innerText({timeout:4000}).catch(()=>''));throw e}
 finally{await page.close()}
}
(async()=>{
 const [base,...queries]=process.argv.slice(2);
 const browser=await chromium.launch({channel:process.env.CHANNEL||'chrome'});
 try{for(const q of queries.length?queries:['','stage=ouninpohja','stage=fafe&procTrees=0','mode=world'])await check(browser,base,q)}
 finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
