import {W,H,catalog,create,step,draw,pointer,clamp} from './playlab-games.js';
const $=id=>document.getElementById(id),canvas=$('game'),ctx=canvas.getContext('2d'),keys=new Set(),press=new Set();
let mode=new URLSearchParams(location.search).get('game'),state,score,best,stored,paused,ended,last=0,acc=0,activePointer=null;
if(!Object.hasOwn(catalog,mode))mode='hockey';
function loadBest(){try{return Number(localStorage.getItem('pb-lab-'+mode))||0}catch{return 0}}
function save(){const n=Math.floor(best);if(n>stored){try{localStorage.setItem('pb-lab-'+mode,String(n));stored=n}catch{}}}
const api={keys,press,get pointer(){return activePointer},add(n){score+=n;best=Math.max(best,score)},end(msg){ended=true;$('status').textContent=msg;save()}};
function reset(){state=create(mode);score=0;best=stored=loadBest();paused=ended=false;acc=0;keys.clear();press.clear();activePointer=null;$('title').textContent=catalog[mode][0];$('instructions').textContent=catalog[mode][1];$('pause').textContent='Pause';$('status').textContent='Ready';hud();canvas.focus({preventScroll:true})}
function hud(){$('score').textContent='Score '+Math.floor(score);$('best').textContent='Best '+Math.floor(best);save()}
for(const [id,[title]] of Object.entries(catalog)){const o=document.createElement('option');o.value=id;o.textContent=title;$('game-picker').append(o)}
$('game-picker').value=mode;$('game-picker').onchange=()=>{save();mode=$('game-picker').value;const u=new URL(location.href);u.searchParams.set('game',mode);history.replaceState(null,'',u);reset()};
const valid=k=>['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Space','Digit1','Digit2','Digit3','Digit4'].includes(k);
function down(k){if(!keys.has(k))press.add(k);keys.add(k)}function up(k){keys.delete(k)}
window.addEventListener('keydown',e=>{if(valid(e.code)&&!e.target.closest('button,select,a,input')){e.preventDefault();down(e.code)}});window.addEventListener('keyup',e=>up(e.code));
function stop(){keys.clear();press.clear();activePointer=null;if(!ended){paused=true;$('pause').textContent='Resume';$('status').textContent='Paused'}save()}
window.addEventListener('blur',stop);document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});window.addEventListener('pagehide',save);
for(const b of document.querySelectorAll('[data-key]')){b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);down(b.dataset.key)});b.addEventListener('pointerup',()=>up(b.dataset.key));b.addEventListener('pointercancel',()=>up(b.dataset.key));b.addEventListener('lostpointercapture',()=>up(b.dataset.key));b.addEventListener('keydown',e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();down(b.dataset.key)}});b.addEventListener('keyup',e=>{if(e.code==='Space'||e.code==='Enter')up(b.dataset.key)})}
function pos(e){let r=canvas.getBoundingClientRect(),scale=Math.min(r.width/W,r.height/H);return{x:clamp((e.clientX-r.left-(r.width-W*scale)/2)/scale,0,W),y:clamp((e.clientY-r.top-(r.height-H*scale)/2)/scale,0,H)}}
for(const [event,phase] of [['pointerdown','down'],['pointermove','move'],['pointerup','up'],['pointercancel','cancel']])canvas.addEventListener(event,e=>{if(paused||ended)return;if(phase==='down'){activePointer=pos(e);canvas.setPointerCapture(e.pointerId)}else if(!activePointer)return;else activePointer=pos(e);pointer(mode,state,activePointer,phase,api);if(phase==='up'||phase==='cancel')activePointer=null});
$('pause').onclick=()=>{if(ended)return;paused=!paused;keys.clear();press.clear();activePointer=null;$('pause').textContent=paused?'Resume':'Pause';$('status').textContent=paused?'Paused':'Playing';if(!paused)canvas.focus()};$('restart').onclick=reset;
$('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if($('arena').requestFullscreen)await $('arena').requestFullscreen();else $('status').textContent='Fullscreen unsupported'}catch{$('status').textContent='Fullscreen unsupported'}};
document.addEventListener('fullscreenchange',()=>{$('fullscreen').textContent=document.fullscreenElement?'Exit fullscreen':'Fullscreen'});
const g={rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)},circle(x,y,r,c){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=c;ctx.fill()},line(x,y,x2,y2,c,w=2){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x2,y2);ctx.stroke()},text(t,x,y,size=20,c='#edf6ff'){ctx.font='bold '+size+'px system-ui';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=c;ctx.fillText(t,x,y)},poly(points,c){ctx.fillStyle=c;ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill()},bg(a,b){const z=ctx.createLinearGradient(0,0,0,H);z.addColorStop(0,a);z.addColorStop(1,b);this.rect(0,0,W,H,z)}};
// Bind drawing functions because games destructure the renderer.
for(const k of Object.keys(g))g[k]=g[k].bind(g);
let hudAt=0;
function frame(now){if(!last)last=now;let dt=Math.min(.1,(now-last)/1000);last=now;if(!paused&&!ended){acc+=dt;while(acc>=1/120){step(mode,state,1/120,api);press.clear();acc-=1/120;if(ended){acc=0;break}}}else acc=0;draw(mode,state,g);if(paused||ended){g.rect(0,0,W,H,'#07101eaa');g.text(paused?'PAUSED':$('status').textContent,W/2,H/2,32);g.text(paused?'Resume to continue':'Restart to play again',W/2,H/2+42,20)}if(now-hudAt>150){hud();hudAt=now}requestAnimationFrame(frame)}
reset();requestAnimationFrame(frame);
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
