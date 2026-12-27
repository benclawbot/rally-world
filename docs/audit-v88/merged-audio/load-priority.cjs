'use strict';// Isolate real V88 queue with deterministic instrumented fetch/decode lifecycle.
const assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'../../v88-merged/dist/rally.js'),'utf8'),start=src.indexOf('/* RALLY_V88_AUDIO_LOADS'),end=src.indexOf('class RallyRecordedEngine',start);
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{let peak=0,active=0,decodeCalls=[],fetchCalls=[],old=true;const fetch=async url=>{fetchCalls.push(url);active++;peak=Math.max(peak,active);await wait(5);return{ok:true,arrayBuffer:async()=>{await wait(2);return url;}}};const ctx={state:'running',async decodeAudioData(url){decodeCalls.push(url);await wait(6);active--;return {url,length:65536,numberOfChannels:1};}};
 const {load,queues}=new Function('fetch',src.slice(start,end)+';return {load:rallyAudioAssetV88,queues:rallyAudioQueuesV88}')(fetch);
 const jobs=[];for(let i=0;i<17;i++)jobs.push(load(ctx,'ambient'+i,3));for(let i=0;i<9;i++)jobs.push(load(ctx,'retired'+i,2,()=>old,true));jobs.push(load(ctx,'core',0,()=>true,true));for(let i=0;i<8;i++)jobs.push(load(ctx,'bank'+i,1,()=>true,true));old=false;await Promise.all(jobs);
 assert.equal(fetchCalls[0],'core');assert(fetchCalls.slice(1,4).every(x=>x.startsWith('bank')));assert(!fetchCalls.some(x=>x.startsWith('retired')));assert.equal(fetchCalls.length,26);assert.equal(decodeCalls.length,26);assert.equal(peak,4);assert.equal(queues.get(ctx).active,0);assert.equal(queues.get(ctx).waiting.length,0);
 const before=fetchCalls.length;assert.equal((await load(ctx,'core',0,()=>true,true)).url,'core');assert.equal(fetchCalls.length,before);
 // Repeated visits remain bounded. Touch recent cache item before loading.
 for(let i=0;i<60;i++)await load(ctx,'session'+i,2,()=>true,true);const q=queues.get(ctx);assert(q.bytes<=12*1024*1024);assert(q.cache.size<=48);assert(q.cache.has('session59'));assert(!q.cache.has('bank0'));
 assert.equal(await load(ctx,'do-not-load',1,()=>false,true),null);assert(!fetchCalls.includes('do-not-load'));
 console.log(JSON.stringify({peakConcurrentFetchDecode:peak,firstFour:fetchCalls.slice(0,4),retiredFetches:0,initialFetched:26,warmCoreFetches:0,cacheBytes:q.bytes,cacheEntries:q.cache.size}));
})().catch(e=>{console.error(e);process.exit(1)});
