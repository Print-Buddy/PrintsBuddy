import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const source=await readFile(new URL('../js/arena.js',import.meta.url),'utf8');
function game(mode){
 const elements=new Map(),element=()=>({textContent:'',focus(){},addEventListener(){},getContext(){return{}},querySelectorAll(){return[]}});
 const document={getElementById(id){if(!elements.has(id))elements.set(id,element());return elements.get(id)},querySelectorAll(){return[]},addEventListener(){}};
 const ctx=vm.createContext({document,window:{addEventListener(){}},navigator:{},location:{search:'?game='+mode},URLSearchParams,localStorage:{getItem(){return null},setItem(){}},requestAnimationFrame(){}});
 vm.runInContext(source,ctx);const run=code=>vm.runInContext(code,ctx);
 return {run,tick(n){run('for(let i=0;i<'+n+'&&!ended;i++)update(1/120)')},status(){return document.getElementById('status').textContent}};
}
let a=game('rally');a.run("down('ArrowUp')");a.tick(120);assert(a.run('state.v>100&&score>0'));a.run("up('ArrowUp');down('ArrowDown')");a.tick(120);assert.equal(a.run('state.v'),0);
a=game('lander');a.run("down('ArrowUp')");a.tick(30);assert(a.run('state.fuel<100&&state.vy<0'));a.run("up('ArrowUp');reset()");a.tick(900);assert(a.run('ended'));assert.match(a.status(),/Crash|Lost/);
// Boundary fixture verifies the soft-landing scoring contract.
a.run('reset();Object.assign(state,{x:state.pad,y:H-81,vx:0,vy:5,a:0})');a.tick(30);assert.match(a.status(),/Touchdown successful/);assert(a.run('score>=100'));
a=game('pool');a.run('shootPool(500,270)');a.tick(60);assert(a.run('state.balls[0].x>235'));a.run('reset();Object.assign(state.balls[1],{x:480,y:72,vx:0,vy:0})');a.tick(1);assert.equal(a.run('state.balls.length'),10);assert.equal(a.run('score'),100);
a=game('basket');a.run("down('Space')");a.tick(60);a.run("up('Space')");a.tick(1);assert(a.run('state.shots===1&&state.ball.vy<0'));a.run('reset();state.ball={x:800,y:204,vx:0,vy:150};state.made=false');a.tick(10);assert.equal(a.run('score'),100);a.tick(30);assert.equal(a.run('score'),100);
a=game('orbit');let v=a.run('state.vy');a.tick(30);assert(a.run('state.vy')>v);a.run('reset();Object.assign(state,{x:state.targets[0].x,y:state.targets[0].y,vx:0,vy:0})');a.tick(1);assert(a.run('state.targets[0].hit'));assert.equal(a.run('score'),200);a.run('Object.assign(state,{x:480,y:271,vx:0,vy:0})');a.tick(1);assert.match(a.status(),/Orbit lost/);
console.log('5 arena simulation contracts passed: acceleration/braking, thrust and landing boundary, pool shot/pocket, basketball shot/scoring, gravity and rescue boundary.');
