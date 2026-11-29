import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,channel:'chrome',args:['--no-sandbox']});
const page=await browser.newPage({viewport:{width:390,height:844}});
const base='http://127.0.0.1:8080/';
const errors=[];
page.on('pageerror',e=>errors.push(e.message));
try{
  for(const path of ['index.html','wall-of-buddy.html','custom-poster.html','games.html','2048.html','snake.html','tic-tac-toe.html','catalog/index.html']){
    const res=await page.goto(base+path,{waitUntil:'domcontentloaded'});
    assert.equal(res.status(),200,path);
  }
  await page.goto(base+'index.html',{waitUntil:'domcontentloaded'});
  for(const id of ['hero','about','services','pricing','discounts','testimonials','faq','team','order','feedback']) assert.equal(await page.locator('#'+id).count(),1,id);
  await page.goto(base+'wall-of-buddy.html',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelectorAll('#cards article, #wall-collages-grid article').length===43);
  await page.selectOption('#filter','Collage kits');
  assert.equal(await page.locator('#wall-collages-grid article').count(),4);
  await page.locator('#wall-collages-grid button').first().click();
  assert.equal(await page.locator('#preview').evaluate(e=>e.open),true);
  await page.locator('#preview-images img').first().scrollIntoViewIfNeeded();
  await page.waitForFunction(()=>Array.from(document.querySelectorAll('#preview-images img')).some(i=>i.complete&&i.naturalWidth>0));
  await page.locator('#preview-close').click();
  await page.selectOption('#filter','');await page.fill('#search','Gojo');
  assert.equal(await page.locator('#cards article').count(),1);
  for(const [mode,title] of [['rally','Neon Rally'],['lander','Lunar Lander'],['pool','Physics Pool'],['basket','Sky Court'],['orbit','Orbital Rescue']]){
    const res=await page.goto(base+'arena.html?game='+mode,{waitUntil:'domcontentloaded'});
    assert.equal(res.status(),200);
    await page.waitForFunction(t=>document.getElementById('title').textContent===t,title);
    await page.waitForFunction(()=>document.querySelector('canvas').getContext('2d').getImageData(480,200,1,1).data[3]!==0);
    await page.locator('#pause').click();assert.equal(await page.locator('#pause').textContent(),'Resume');
    await page.locator('#restart').click();assert.equal(await page.locator('#pause').textContent(),'Pause');
  }
  await page.goto(base+'arena.html?game=rally');
  await page.evaluate(async()=>{await navigator.serviceWorker.ready});
  await page.reload();
  await page.waitForFunction(()=>navigator.serviceWorker.controller!==null);
  const cache=await page.evaluate(async()=>{let c=await caches.open('printbuddy-arcade-v3.2');return(await c.keys()).map(r=>new URL(r.url).pathname)});
  assert(cache.includes('/arena.html'));assert(!cache.some(x=>x.startsWith('/admin')));
  await page.context().setOffline(true);await page.goto(base+'arena.html?game=pool');
  await page.waitForFunction(()=>document.getElementById('title').textContent==='Physics Pool');
  await page.context().setOffline(false);
  assert.deepEqual(errors,[]);
  console.log('Browser smoke passed: 8 existing routes, archive search and collage previews, 5 arena modes, offline arena cache.');
}finally{await browser.close()}
