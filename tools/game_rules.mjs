import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const code=await readFile(new URL('../js/playlab-games.js',import.meta.url),'utf8');
const {create,step,pointer,catalog}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
let score,end;const api={keys:new Set(),press:new Set(),pointer:null,add(n){score+=n},end(msg){end=msg}};
const reset=()=>{score=0;end='';api.keys.clear();api.press.clear();api.pointer=null};
const tick=(mode,s,n=1)=>{for(let i=0;i<n&&!end;i++){step(mode,s,1/120,api);api.press.clear()}};
assert.equal(Object.keys(catalog).length,10);
for(const mode of Object.keys(catalog)){reset();const s=create(mode,42);tick(mode,s,120);assert(Number.isFinite(score),mode)}
reset();let s=create('hockey');Object.assign(s.b,{x:480,y:19,vx:0,vy:-180});tick('hockey',s);assert.equal(s.us,1);assert.equal(score,100);
reset();s=create('bricks');api.press.add('Space');tick('bricks',s);assert(s.launched&&s.b.vy<0);
reset();s=create('meteor');s.rocks.push({...s.p,vx:0,vy:0});tick('meteor',s);assert.equal(s.life,2);
reset();s=create('golf');Object.assign(s.b,{x:s.cup,y:446,vx:1,vy:40});tick('golf',s,5);assert(end.includes('Hole'));
reset();s=create('hook');api.press.add('Space');tick('hook',s);assert(s.free);const vy=s.vy;tick('hook',s,2);assert(s.vy>vy);
reset();s=create('maze',42);assert.deepEqual(s.grid,create('maze',42).grid);const q=[[1,1]],visited=new Set(['1,1']);while(q.length){const [x,y]=q.shift();for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=x+dx,b=y+dy,k=a+','+b;if(s.grid[b]?.[a]===0&&!visited.has(k)){visited.add(k);q.push([a,b])}}}assert(visited.has('21,11'));assert.equal(visited.size,s.grid.flat().filter(x=>x===0).length);
reset();s=create('memory');for(let n=0;n<8;n++)for(let i=0;i<16;i++)if(s.cards[i]===n)pointer('memory',s,{x:250+i%4*120,y:75+Math.floor(i/4)*105},'down',api);assert.equal(s.solved.size,16);assert.equal(score,800);assert(end.includes('All pairs'));
reset();s=create('math');api.press.add('Digit'+(s.options.indexOf(s.answer)+1));tick('math',s);assert.equal(s.correct,1);assert.equal(score,100);
reset();s=create('stack');s.x=340;api.press.add('Space');tick('stack',s);assert.equal(s.blocks.length,2);assert(s.w<300&&s.w>280);
reset();s=create('wave');api.keys.add('ArrowRight');tick('wave',s,40);assert(s.x>0&&s.vx>0);api.press.add('Space');tick('wave',s);assert(!s.ground&&s.vy<0);
console.log('10 game rule checks passed (initialization, scores, collisions, maze reachability, matching, timer input, jump).');

// Reachability: actually release at candidate ticks, not merely inject a winning state.
let reachable=false;
for(let releaseTick=1;releaseTick<=360&&!reachable;releaseTick+=4){
 reset();let p=create('hook');tick('hook',p,releaseTick);api.press.add('Space');tick('hook',p,360);
 if(end==='Landing successful!')reachable=true;
}
assert(reachable,'Pendulum Hook must have a reachable landing from initial state');
for(let seed=0;seed<100;seed++){
 let m=create('maze',seed),queue=[[1,1]],visited=new Set(['1,1']);
 while(queue.length){let [x,y]=queue.shift();for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let a=x+dx,b=y+dy,k=a+','+b;if(m.grid[b]?.[a]===0&&!visited.has(k)){visited.add(k);queue.push([a,b])}}}
 assert(visited.has('21,11'),'Maze seed '+seed);
 assert.equal(visited.size,m.grid.flat().filter(x=>x===0).length);
}
reset();s=create('bricks');s.launched=true;s.bricks=[{x:400,y:200,w:73,h:26}];Object.assign(s.b,{x:388,y:213,vx:360,vy:0});tick('bricks',s,2);assert(s.b.vx<0&&score===25&&end==='All bricks cleared!');
reset();s=create('stack');for(let i=0;i<100;i++){s.x=s.blocks.at(-1).x;pointer('stack',s,{x:0,y:0},'down',api);assert(!end)}assert.equal(s.floors,100);assert(s.blocks.length<25,'Offscreen blocks must be bounded');assert.equal(score,10000);
reset();s=create('math');s.time=.02;tick('math',s,5);assert(end.includes('Time up'));
reset();s=create('memory');const a=0,b=s.cards.findIndex(v=>v!==s.cards[a]);for(const i of [a,b])pointer('memory',s,{x:250+i%4*120,y:75+Math.floor(i/4)*105},'down',api);assert.equal(s.open.length,2);tick('memory',s,100);assert.equal(s.open.length,0);assert.equal(score,0);
console.log('Extended rule checks passed: reachable pendulum landing, 100 maze seeds, brick side impact, 100-floor bounded stack, timer expiry, mismatch recovery.');
