'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const create=require('../assets/downloads.js');
const mirror={geolocationEnabled:true,repository:'https://gitee.com/liao-boxuan/UTM-Archive',revision:'d'.repeat(40),files:{'downloads/example.zip':{sha256:'a'.repeat(64)}}};
const item={download:'downloads/example.zip',sha256:'a'.repeat(64)};
const response=data=>Promise.resolve({ok:true,json:async()=>data});

test('CN stays locked to verified Gitee links; no early GitHub links',async()=>{
 let resolve;const router=create({mirror,fetchImpl:()=>new Promise(r=>{resolve=r;})});
 assert.equal(router.href(item),null);assert.equal(router.checksums(),null);assert.equal(router.choose('github'),false);
 const ready=router.initialize();resolve({ok:true,json:async()=>({ip:'not retained',country:'CN'})});await ready;
 assert.deepEqual(router.state(),{status:'ready',country:'CN',source:'gitee',locked:true});
 assert.equal(router.choose('github'),false);assert.match(router.href(item),/^https:\/\/gitee\.com\/.+\/raw\/d{40}\/downloads\/example.zip$/);
 assert.match(router.checksums(),/gitee\.com.*SHA256SUMS.txt$/);
 assert.equal(JSON.stringify(router.state()).includes('not retained'),false);
});

for(const country of ['US','JP','HK','MO','TW'])test(`${country} can choose either source`,async()=>{
 const router=create({mirror,fetchImpl:()=>response({country})});await router.initialize();
 assert.equal(router.state().locked,false);assert.equal(router.href(item),item.download);
 assert.equal(router.choose('gitee'),true);assert.ok(router.href(item).startsWith('https://gitee.com/'));
 assert.equal(router.choose('github'),true);assert.equal(router.choose('malicious'),false);
});

test('fallback API reads its documented country field and sends no credentials or referrer',async()=>{
 const calls=[];const router=create({mirror,fetchImpl:(url,options)=>{
  calls.push({url,options});return url.includes('country.is')?Promise.reject(Error('unavailable')):response({location:{country_code:'CN'}});
 }});await router.initialize();assert.equal(calls.length,2);assert.equal(router.state().country,'CN');
 assert.ok(calls[1].url.startsWith('https://api.ipquery.io/'));
 for(const call of calls){assert.equal(call.options.credentials,'omit');assert.equal(call.options.referrerPolicy,'no-referrer');assert.equal(call.options.cache,'no-store');}
});

test('timeouts and invalid country codes stay on Gitee without GitHub fallback',async()=>{
 for(const fetchImpl of [()=>new Promise(()=>{}),()=>response({country:'ZZ'})]){
  const router=create({mirror,fetchImpl,timeoutMs:5});await router.initialize();
  assert.equal(router.state().country,null);assert.equal(router.state().locked,true);assert.equal(router.choose('github'),false);assert.match(router.href(item),/^https:\/\/gitee\.com/);
 }
});

test('unverified, changed and unsafe package paths never become mirrored links',async()=>{
 const router=create({mirror,fetchImpl:()=>response({country:'CN'})});await router.initialize();
 for(const bad of [{...item,sha256:'b'.repeat(64)},{...item,download:'downloads/new.zip'},{...item,download:'../secrets.zip'},{...item,download:'https://example.com/evil.zip'},{...item,status:'blocked'}])assert.equal(router.href(bad),null);
 assert.equal(create({mirror:{...mirror,repository:'https://evil.example/mirror'},fetchImpl:()=>response({country:'CN'})}).href(item),null);
});

test('initialization is idempotent and does not consult language or storage',async()=>{
 let calls=0;const router=create({mirror,fetchImpl:()=>{calls++;return response({country:'CN'});}});
 await Promise.all([router.initialize(),router.initialize()]);assert.equal(calls,1);
 const disabled=create({mirror:{...mirror,geolocationEnabled:false},fetchImpl:()=>{throw Error('must not request');}});await disabled.initialize();assert.equal(disabled.state().source,'gitee');
});

test('catalog ZIPs are either verified or explicitly blocked pending manual mirror sync',async()=>{
 const fs=require('node:fs'),vm=require('node:vm'),context={window:{}};
 vm.runInNewContext(fs.readFileSync(require.resolve('../assets/download-mirror.js'),'utf8'),context);
 const config=context.window.UTM_DOWNLOAD_MIRROR;
 for(const p of JSON.parse(fs.readFileSync(require.resolve('../catalog.json'),'utf8')).items){
  if(!p.download)continue;
  if(config.files[p.download]){assert.equal(config.files[p.download].sha256,p.sha256,p.id);continue;}
  assert.equal(config.pendingFiles[p.download]?.sha256,p.sha256,p.id);
  assert.equal(config.pendingFiles[p.download].bytes,p.bytes,p.id);
  assert.match(config.pendingRevision,/^[a-f0-9]{40}$/);
  const router=create({mirror:config,fetchImpl:()=>response({country:'CN'})});await router.initialize();
  assert.equal(router.href(p),null,'Pending mirrors must remain blocked');
  const original=create({mirror:config,fetchImpl:()=>response({country:'JP'})});await original.initialize();
  assert.equal(original.href(p),p.download,'Original source still serves the new package');
 }
 assert.match(config.revision,/^[a-f0-9]{40}$/);
});

test('verified entries retain their own immutable revision while new files use the refreshed revision',async()=>{
 const pinned={...mirror,files:{[item.download]:{sha256:item.sha256,revision:'c'.repeat(40)}}};
 const router=create({mirror:pinned,fetchImpl:()=>response({country:'CN'})});await router.initialize();
 assert.match(router.href(item),/raw\/c{40}\//);assert.match(router.checksums(),/raw\/d{40}\//);
 pinned.files[item.download].revision='invalid';assert.equal(router.href(item),null);
});


test('default country lookup budget accommodates slow proxy connections',async()=>{
 const fs=require('node:fs'),vm=require('node:vm'),budgets=[],context={module:{exports:{}},AbortController,
  setTimeout:(fn,ms)=>{budgets.push(ms);return setTimeout(fn,ms);},clearTimeout};
 vm.runInNewContext(fs.readFileSync(require.resolve('../assets/downloads.js'),'utf8'),context);
 const router=context.module.exports({mirror,fetchImpl:()=>response({country:'JP'})});await router.initialize();
 assert.deepEqual(budgets,[10000]);assert.equal(router.state().country,'JP');
});

test('a slower successful response stays on the primary service within its deadline',async()=>{
 let requests=0;
 const router=create({mirror,timeoutMs:100,fetchImpl:()=>{requests++;return new Promise(resolve=>setTimeout(()=>resolve({ok:true,json:async()=>({country:'CN'})}),25));}});
 await router.initialize();assert.equal(requests,1);assert.equal(router.state().country,'CN');assert.equal(router.state().locked,true);
});
