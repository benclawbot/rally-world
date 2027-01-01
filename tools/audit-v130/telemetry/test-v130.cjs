const fs=require('fs'),assert=require('assert/strict'),path=require('path'),{performance}=require('perf_hooks');
process.env.RALLY_TEST_SOURCE=path.resolve('dist/rally.js');
process.env.RALLY_TEST_HTML=path.resolve('dist/index.html');
const {context}=require('./entry-fixture.cjs');
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const sys=context('ouninpohja',{'firPass.car':'works'},true,null,{mobile:false});const init=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-init<120000)await pause(20);
assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));const g=sys.c.stageTest.run,api=sys.c.rallyInputTelemetryV124QA;
sys.connect();sys.pad.axes=[.15,0,0,0];sys.pad.buttons[7].value=1;
let last=performance.now()+30;
for(let frame=0;frame<360;frame++){if(frame===270){sys.pad.buttons[7].value=0;sys.pad.buttons[6].value=.85;}last+=1000/60;sys.c.nextFrame(last);}
assert(Number.isFinite(g.vel));const q=api.telemetry.summary();assert(q.samples>10&&q.maximumSpeed>0&&q.averageThrottle>0);assert(api.telemetry.csv().includes('speed_kmh'));
sys.keyEvent('keydown','Escape');assert(!sys.node('#menu').hidden);
assert(!sys.node('#pause-pane-race').hidden);assert(sys.node('#pause-pane-setup').hidden);assert(sys.node('#pause-pane-data').hidden);assert(sys.node('#pause-pane-controls').hidden);
for(const tab of ['setup','controls','data','race','data']){sys.node('#pause-tab-'+tab).click();for(const t of ['race','setup','controls','data'])assert.equal(sys.node('#pause-pane-'+t).hidden,t!==tab);}
sys.node('#rw124-analysis-pause').click();
const chart=sys.node('#rw124-analysis-chart'),svg=chart.innerHTML;
assert(svg.startsWith('<svg'));assert.equal((svg.match(/<path /g)||[]).length,3);assert(svg.includes('BRAKE')&&svg.includes('THROTTLE')&&svg.includes('SPEED'));assert(sys.node('#rw124-analysis').open);assert(sys.node('#rw124-analysis-readout').innerHTML.includes('km/h'));
const dst=path.resolve(process.env.RALLY_UI_TEST_OUT||'docs/audit-v130');fs.writeFileSync(dst+'/actual-telemetry.svg',svg);fs.writeFileSync(dst+'/actual-telemetry.json',JSON.stringify({summary:q,kpis:sys.node('#rw124-analysis-kpis').innerHTML,readout:sys.node('#rw124-analysis-readout').innerHTML,stage:sys.node('#rw124-analysis-summary').textContent,note:sys.node('#rw124-analysis-note').textContent,svg},null,2));
const errors=sys.log.filter(x=>x.startsWith('ERROR'));assert.equal(errors.length,0,errors.join('\n'));console.log(JSON.stringify({summary:q,svgPaths:3,tabs:20,unhandledErrors:errors,softwareFixtureOnly:true}));
})().catch(e=>{console.error(e);process.exit(1)});
