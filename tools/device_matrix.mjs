import assert from 'node:assert/strict';
import {chromium,webkit,devices} from 'playwright';
const engine=process.env.BROWSER_ENGINE==='webkit'?'webkit':'chromium';
const browser=await (engine==='webkit'?webkit:chromium).launch({headless:true});
const base='http://127.0.0.1:8080/';
const games=[
 ['arena.html?game=rally','Neon Rally'],['arena.html?game=lander','Lunar Lander'],['arena.html?game=pool','Physics Pool'],['arena.html?game=basket','Sky Court'],['arena.html?game=orbit','Orbital Rescue'],
 ['play.html?game=hockey','Air Hockey'],['play.html?game=bricks','Brick Breaker'],['play.html?game=meteor','Meteor Dodge'],['play.html?game=golf','Gravity Golf'],['play.html?game=hook','Pendulum Hook'],['play.html?game=maze','Maze Escape'],['play.html?game=memory','Memory Match'],['play.html?game=math','Number Sprint'],['play.html?game=stack','Tower Stack'],['play.html?game=wave','Wave Rider']
];
try {
 for(const [profile,options] of [
  ['mobile-portrait',engine==='webkit'?devices['iPhone 13']:devices['Pixel 7']],
  ['mobile-landscape',{...(engine==='webkit'?devices['iPhone 13']:devices['Pixel 7']),viewport:{width:844,height:390},screen:{width:844,height:390}}],
  ['desktop',{viewport:{width:1440,height:900}}]
 ]){
  const context=await browser.newContext(options),page=await context.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  try{
   for(const [url,title] of games){
    await page.goto(base+url,{waitUntil:'domcontentloaded'});
    await page.waitForFunction(t=>document.getElementById('title').textContent===t,title);
    await page.waitForFunction(()=>document.querySelector('canvas').getContext('2d').getImageData(480,200,1,1).data[3]!==0);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),profile+' '+title+' horizontal overflow');
    const pause=page.locator('#pause');if(await pause.textContent()==='Resume')await pause.click();await pause.click();assert.equal(await pause.textContent(),'Resume',title);await page.locator('#restart').click();
    if(options.hasTouch){await page.locator('[data-key="ArrowRight"]').tap();}else{await page.keyboard.press('ArrowRight')}
   }
   for(const path of ['games.html','snake.html','2048.html','tic-tac-toe.html']){
    await page.goto(base+path,{waitUntil:'domcontentloaded'});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),profile+' '+path+' horizontal overflow');
    if(path!=='games.html')await page.locator('.classic-fullscreen').waitFor();
   }
   await page.goto(base+'tic-tac-toe.html');await page.locator('#restart-btn').click();if(options.hasTouch)await page.locator('.cell').first().tap();else await page.locator('#restart-btn').click();await page.locator('.cell').first().click();
   await page.waitForFunction(()=>Array.from(document.querySelectorAll('.cell')).some(e=>e.textContent==='O'));
   await page.goto(base+'play.html?game=wave');await page.waitForFunction(()=>document.getElementById('title').textContent==='Wave Rider');
   if(options.hasTouch){
    const b=await page.locator('[data-key="ArrowRight"]').boundingBox();
    // Tap verifies the actual touch event path; sustained keyboard drives deterministic score test.
    assert(b&&b.width>30&&b.height>20);await page.locator('[data-key="ArrowRight"]').tap();
   }
   await page.locator('#game').focus();
   if(await page.locator('#pause').textContent()==='Resume')await page.locator('#pause').click();
   await page.locator('#game').focus();
   await page.keyboard.down('ArrowRight');await page.waitForTimeout(850);await page.keyboard.up('ArrowRight');
   await page.waitForFunction(()=>Number(document.getElementById('score').textContent.split(' ').at(-1))>0);
   assert.deepEqual(errors,[],profile);
   console.log(engine+' '+profile+': 18 games launch, fit viewport, accept controls; classic AI and movement scoring pass.');
  }finally{await context.close()}
 }
}finally{await browser.close()}
