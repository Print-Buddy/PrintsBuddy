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
  assert.equal(await page.locator('#anime-grid article').count(),14);
  assert.equal(await page.locator('#anime-grid a.anime-source').count(),14);
  assert.equal(await page.locator('#anime-grid a[download]').count(),0);
  await page.fill('#anime-search','gojo');
  assert.equal(await page.locator('#anime-grid article:not([hidden])').count(),3);
  await page.selectOption('#anime-series','Naruto');
  assert.equal(await page.locator('#anime-grid article:not([hidden])').count(),0);
  await page.fill('#anime-search','');
  assert.equal(await page.locator('#anime-grid article:not([hidden])').count(),2);
  await page.selectOption('#anime-series','');
  assert.equal(await page.locator('#anime-grid article:not([hidden])').count(),14);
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
    if(await page.locator('#pause').textContent()==='Resume')await page.locator('#pause').click();await page.locator('#pause').click();assert.equal(await page.locator('#pause').textContent(),'Resume');
    await page.locator('#restart').click();assert.equal(await page.locator('#pause').textContent(),'Pause');
  }
  await page.goto(base+'arena.html?game=rally');
  await page.evaluate(async()=>{await navigator.serviceWorker.ready});
  await page.reload();
  await page.waitForFunction(()=>navigator.serviceWorker.controller!==null);
  const cache=await page.evaluate(async()=>{let c=await caches.open('printbuddy-arcade-v7.0');return(await c.keys()).map(r=>new URL(r.url).pathname)});
  assert(cache.includes('/arena.html'));assert(!cache.some(x=>x.startsWith('/admin')));
  await page.context().setOffline(true);await page.goto(base+'arena.html?game=pool');
  await page.waitForFunction(()=>document.getElementById('title').textContent==='Physics Pool');
  await page.context().setOffline(false);
  assert(cache.includes('/play.html'));assert(!cache.includes('/contact.html'));
  const labs=[['hockey','Air Hockey'],['bricks','Brick Breaker'],['meteor','Meteor Dodge'],['golf','Gravity Golf'],['hook','Pendulum Hook'],['maze','Maze Escape'],['memory','Memory Match'],['math','Number Sprint'],['stack','Tower Stack'],['wave','Wave Rider']];
  for(const viewport of [{width:390,height:844},{width:1440,height:900}]){
    await page.setViewportSize(viewport);
    for(const [mode,title] of labs){
      await page.goto(base+'play.html?game='+mode,{waitUntil:'domcontentloaded'});
      await page.waitForFunction(t=>document.getElementById('title').textContent===t,title);
      await page.waitForFunction(()=>document.querySelector('canvas').getContext('2d').getImageData(480,200,1,1).data[3]!==0);
      if(await page.locator('#pause').textContent()==='Resume')await page.locator('#pause').click();await page.locator('#pause').click();assert.equal(await page.locator('#pause').textContent(),'Resume',mode);
      await page.locator('#restart').click();assert.equal(await page.locator('#pause').textContent(),'Pause',mode);
      await page.keyboard.press('ArrowRight');await page.keyboard.press('Space');
    }
  }
  for(const path of ['2048.html','snake.html','tic-tac-toe.html']){
    await page.goto(base+path,{waitUntil:'domcontentloaded'});await page.locator('.classic-fullscreen').waitFor();
  }
  await page.locator('#restart-btn').click();await page.locator('.cell').first().click();await page.locator('#restart-btn').click();await page.waitForTimeout(600);assert.equal(await page.locator('.cell').allTextContents().then(a=>a.filter(Boolean).length),0);
  await page.goto(base+'contact.html');
  await page.fill('#message','Please add another game.');
  await page.locator('button[type=submit]').click();
  assert((await page.locator('#draft').inputValue()).includes('Please add another game.'));
  assert((await page.locator('#whatsapp').getAttribute('href')).startsWith('https://wa.me/'));
  await page.fill('#message','Updated feedback');assert.equal(await page.locator('#whatsapp').isVisible(),false);
  await page.goto(base+'wall-of-buddy.html');
  await page.selectOption('#museum-source','aic');
  await page.route('https://api.artic.edu/api/v1/artworks/search?*',route=>route.fulfill({headers:{'access-control-allow-origin':'*'},json:{data:[{id:123,title:'Test open art',artist_title:'Test artist',image_id:'1234-abcd',is_public_domain:true},{id:124,title:'Restricted',image_id:'1234-abce',is_public_domain:false}],pagination:{total_pages:1}}}));
  await page.locator('#museum-load').click();
  await page.waitForFunction(()=>document.querySelectorAll('#museum-cards article').length===1);
  assert((await page.locator('#museum-cards a').last().getAttribute('href')).includes('/full/1686,/'));
  await page.selectOption('#museum-source','met');
  await page.route('https://collectionapi.metmuseum.org/public/collection/v1.1/search?*',route=>route.fulfill({headers:{'access-control-allow-origin':'*'},json:{total:2,objectIDs:[123,124]}}));
  await page.route('https://collectionapi.metmuseum.org/public/collection/v1/objects/*',route=>route.fulfill({headers:{'access-control-allow-origin':'*'},json:{objectID:123,title:'Met test',isPublicDomain:route.request().url().endsWith('/123'),primaryImage:'https://images.metmuseum.org/original.jpg',primaryImageSmall:'https://images.metmuseum.org/small.jpg',objectURL:'https://www.metmuseum.org/art/collection/search/123'}}));
  await page.locator('#museum-load').click();await page.waitForFunction(()=>document.querySelector('#museum-status').textContent.includes('public-domain works loaded'));
  assert.equal(await page.locator('#museum-cards article').count(),1);
  assert.equal(await page.locator('#museum-cards a').last().getAttribute('href'),'https://images.metmuseum.org/original.jpg');
  await page.unroute('https://api.artic.edu/api/v1/artworks/search?*');
  await page.route('https://api.artic.edu/api/v1/artworks/search?*',route=>route.fulfill({status:403,headers:{'access-control-allow-origin':'*'},body:'Forbidden'}));
  await page.selectOption('#museum-source','aic');await page.locator('#museum-load').click();
  await page.locator('#museum-fallback').waitFor();await page.locator('#museum-fallback').click();
  await page.waitForFunction(()=>document.querySelector('#museum-status').textContent.includes('public-domain works loaded'));
  assert.equal(await page.locator('#museum-source').inputValue(),'met');
  await page.goto(base+'play.html?game=math');await page.evaluate(async()=>{await navigator.serviceWorker.ready});await page.reload();
  await page.waitForFunction(()=>navigator.serviceWorker.controller!==null);
  await page.context().setOffline(true);await page.goto(base+'play.html?game=maze');await page.waitForFunction(()=>document.getElementById('title').textContent==='Maze Escape');await page.context().setOffline(false);
  // Cold navigations with network disabled after initial arcade cache installation.
  await page.context().setOffline(true);
  for(const path of ['games.html','2048.html','snake.html','tic-tac-toe.html']){
    await page.goto(base+path,{waitUntil:'domcontentloaded'});
    assert.equal(await page.locator('link[href="assets/css/arcade-local.css"]').count(),1,path);
    assert.equal(await page.locator('script[src*="tailwindcss.com"]').count(),0,path);
    if(path!=='games.html')await page.locator('.classic-fullscreen').waitFor();
  }
  assert.equal(await page.locator('.cell').count(),9);
  await page.locator('#restart-btn').click();await page.locator('.cell').first().click();
  await page.waitForFunction(()=>Array.from(document.querySelectorAll('.cell')).some(e=>e.textContent==='O'));
  await page.goto(base+'snake.html');await page.locator('#restart-btn').click();
  await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(300);
  await page.goto(base+'2048.html');assert.equal(await page.locator('.grid-cell').count(),16);
  for(const [mode,title] of labs){await page.goto(base+'play.html?game='+mode,{waitUntil:'domcontentloaded'});await page.waitForFunction(t=>document.getElementById('title').textContent===t,title)}
  for(const mode of ['rally','lander','pool','basket','orbit']){await page.goto(base+'arena.html?game='+mode,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>document.querySelector('canvas').getContext('2d').getImageData(480,200,1,1).data[3]!==0)}
  await page.context().setOffline(false);
  await page.goto(base+'poster-library/index.html',{waitUntil:'domcontentloaded'});
  const manifest=await page.evaluate(()=>fetch('manifest.json').then(r=>r.json()));
  assert(manifest.count>=10000);assert.equal(await page.locator('#pl-grid article').count(),48);
  assert.equal(await page.locator('#pl-grid .pl-actions a').count(),96);
  await page.fill('#pl-search','Van Gogh');await page.locator('#pl-apply').click();
  await page.waitForFunction(()=>document.getElementById('pl-status').textContent.includes('matching artworks'));
  assert((await page.locator('#pl-grid article').count())>0);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
  await page.setViewportSize({width:390,height:844});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
  await page.goto(base+'discover/index.html',{waitUntil:'domcontentloaded'});
  const discovery=await page.evaluate(()=>fetch('manifest.json').then(r=>r.json()));
  assert(discovery.count>=10000);
  assert.equal(await page.locator('#dc-grid article').count(),20);
  assert.equal(await page.locator('#dc-grid .dc-links a').count()>=40,true);
  await page.selectOption('#dc-source','National Gallery of Art');
  await page.waitForFunction(()=>document.getElementById('dc-status').textContent.includes('matching records'));
  assert.equal(await page.locator('#dc-grid article').count(),20);
  await page.locator('#dc-next').click();
  assert((await page.locator('#dc-page').textContent()).startsWith('Page 2'));
  await page.locator('#dc-spin').click();
  assert.equal(await page.locator('#dc-spin').getAttribute('aria-pressed'),'true');
  await page.locator('#dc-spin').click();
  assert.equal(await page.locator('#dc-spin').getAttribute('aria-pressed'),'false');
  for(const width of [390,844,1440]){
    await page.setViewportSize({width,height:844});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'discovery viewport '+width);
  }
  await page.goto(base+'discover/years.html');
  assert((await page.locator('a[href^="year-"]').count())>0);
  // Persistent campaign behavior through the actual browser player.
  await page.goto(base+'play.html?game=memory');
  await page.evaluate(()=>{
    PBProgress.save('lab-memory',{level:4,highest:4,entry:1200,score:1900,best:1900,ended:false,advance:false,state:{cards:[0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7],open:[],solved:new Set(Array.from({length:14},(_,i)=>i)),wait:0,cursor:14,moves:7}});
  });
  // Navigate via a neutral page so the running player cannot overwrite the fixture.
  await page.goto(base+'games.html');
  await page.evaluate(()=>PBProgress.save('lab-memory',{level:4,highest:4,entry:1200,score:1900,best:1900,ended:false,advance:false,state:{cards:[0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7],open:[],solved:new Set(Array.from({length:14},(_,i)=>i)),wait:0,cursor:14,moves:7}}));
  await page.goto(base+'play.html?game=memory');
  await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 4');
  assert.equal(await page.locator('#pause').textContent(),'Resume');
  await page.locator('#pause').click();
  await page.locator('#game').focus();
  await page.keyboard.press('Space');await page.waitForTimeout(100);await page.keyboard.press('ArrowRight');await page.waitForTimeout(100);await page.keyboard.press('Space');
  await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 5',null,{timeout:5000});
  assert.equal(await page.locator('#highest').textContent(),'Highest 5');
  await page.reload();await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 5');
  assert.equal(await page.locator('#pause').textContent(),'Resume');
  assert.equal(await page.locator('#score').textContent(),'Score 2000');
  await page.goto(base+'games.html');
  await page.waitForFunction(()=>document.body.textContent.includes('Level 5 · Highest 5 · Best 2000'));
  await page.evaluate(()=>PBProgress.save('arena-lander',{level:7,highest:7,entry:1000,score:1000,best:1000,ended:false,advance:false,state:{x:700,y:459,vx:0,vy:5,a:0,fuel:90,pad:700,landed:false}}));
  await page.goto(base+'arena.html?game=lander');
  await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 7');
  await page.locator('#pause').click();
  await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 8',null,{timeout:5000});
  await page.reload();await page.waitForFunction(()=>document.getElementById('level').textContent==='Level 8');
  assert.equal(await page.locator('#pause').textContent(),'Resume');
  await page.goto(base+'games.html');
  await page.evaluate(()=>PBProgress.save('classic-2048',{level:8,highest:8,score:900,best:950,entry:0,ended:false,state:{board:[[256,2,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]]}}));
  await page.goto(base+'2048.html');
  await page.waitForFunction(()=>document.getElementById('classic-record').textContent.includes('Level 8'));
  assert.equal(await page.locator('#score').textContent(),'900');
  await page.reload();assert.equal(await page.locator('#score').textContent(),'900');
  await page.goto(base+'games.html');
  await page.evaluate(()=>PBProgress.save('classic-snake',{level:3,highest:3,score:100,best:100,entry:0,ended:false,state:{snake:[{x:10,y:10},{x:9,y:10}],dx:1,dy:0,foodX:15,foodY:10}}));
  await page.goto(base+'snake.html');await page.waitForFunction(()=>document.getElementById('classic-record').textContent.includes('Level 3'));
  assert.equal(await page.locator('#score').textContent(),'100');
  await page.reload();assert.equal(await page.locator('#score').textContent(),'100');
  await page.goto(base+'games.html');
  await page.evaluate(()=>PBProgress.save('classic-ttt',{level:9,highest:9,score:300,best:300,entry:0,ended:false,state:{board:['X','O','','','','','','',''],aiPending:false,roundDone:false}}));
  await page.goto(base+'tic-tac-toe.html');await page.waitForFunction(()=>document.getElementById('classic-record').textContent.includes('Round 9'));
  assert.equal(await page.locator('.cell').nth(0).textContent(),'X');assert.equal(await page.locator('.cell').nth(1).textContent(),'O');
  console.log('Progress checks passed: memory and lander next-stage/reload, saved classic board, snake and tic-tac-toe round.');
  await page.goto(base+'special/index.html');
  const special=await page.evaluate(()=>fetch('manifest.json').then(r=>r.json()));
  assert.equal(special.originals,54);assert(special.art_pages>=20000);assert(special.anime>=14);
  assert.equal(await page.locator('.dc-card').count(),48);
  await page.locator('.dc-card h2 a').first().click();
  await page.locator('.detail-image img').waitFor();
  await page.waitForFunction(()=>document.querySelector('.detail-image img').naturalWidth>0);
  assert.equal(await page.locator('a[download]').count(),1);
  assert.equal(await page.locator('script[type="application/ld+json"]').count(),1);
  await page.goto(base+'special/anime.html');assert.equal(await page.locator('.dc-card').count(),special.anime);
  await page.goto(base+'special/romance.html');assert.equal(await page.locator('.dc-card').count(),6+special.romantic_museum);
  assert.deepEqual(errors,[]);
  console.log('Browser smoke passed: original routes, 5 arena modes, 10 Play Lab modes at mobile and desktop sizes, contact draft, mocked museum license gates, all 18 game modes available after offline reload.');
}finally{await browser.close()}
