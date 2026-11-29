export const W=960,H=540;
export const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const rnd=(a,b)=>a+Math.random()*(b-a);
const shuffle=(a,random=Math.random)=>{for(let i=a.length-1;i>0;i--){let j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
export const catalog={
 hockey:['Air Hockey','Drag your paddle or use arrows. First to seven goals wins.'],
 bricks:['Brick Breaker','Move paddle with drag or arrows. Action launches ball; clear every brick.'],
 meteor:['Meteor Dodge','Drag or steer using arrows. Collect stars, avoid meteors; three lives.'],
 golf:['Gravity Golf','Drag from the ball toward your target, release to shoot. Arrows aim, Action shoots.'],
 hook:['Pendulum Hook','Action releases the swinging rope. Reach the green landing platform.'],
 maze:['Maze Escape','Arrows or D-pad move through the maze. Reach the green exit.'],
 memory:['Memory Match','Tap cards or move with arrows and Action to reveal matching pairs.'],
 math:['Number Sprint','Tap the correct answer, or press 1–4. Solve as many as possible in 60 seconds.'],
 stack:['Tower Stack','Action or tap to drop the moving block. Align it with the tower.'],
 wave:['Wave Rider','Right accelerates, Left brakes. Up or Action jumps. Land gently and travel far.']
};
const make=(x,y,r=14)=>({x,y,r,vx:0,vy:0});
const bounce=(b,lo,hi,axis)=>{if(b[axis]<lo||b[axis]>hi){b[axis]=clamp(b[axis],lo,hi);b['v'+axis]*=-1}};
const hit=(b,r)=>b.x+b.r>r.x&&b.x-b.r<r.x+r.w&&b.y+b.r>r.y&&b.y-b.r<r.y+r.h;
const terrain=x=>405+45*Math.sin(x/150)+24*Math.sin(x/62);
function mazeGrid(w,h,seed){let n=seed>>>0;const random=()=>{n=(Math.imul(1664525,n)+1013904223)>>>0;return n/4294967296};const a=Array.from({length:h},()=>Array(w).fill(1));const stack=[[1,1]];a[1][1]=0;while(stack.length){let [x,y]=stack.at(-1),opts=shuffle([[2,0],[-2,0],[0,2],[0,-2]],random).filter(([dx,dy])=>x+dx>0&&x+dx<w-1&&y+dy>0&&y+dy<h-1&&a[y+dy][x+dx]);if(!opts.length){stack.pop();continue}let [dx,dy]=opts[0];a[y+dy/2][x+dx/2]=0;a[y+dy][x+dx]=0;stack.push([x+dx,y+dy])}return a}
export function create(mode,seed=Math.floor(Math.random()*4294967296),level=1){
 const d=Math.min(1,Math.log2(Math.max(1,level))/5);
 switch(mode){
 case'hockey':return {p:make(480,435,30),ai:make(480,105,30),b:{...make(480,270,16),vy:180,vx:95},us:0,them:0,d};
 case'bricks':return {x:480,b:make(480,440,11),launched:false,bricks:Array.from({length:55+Math.min(22,Math.floor((level-1)/2)*11)},(_,i)=>({x:42+i%11*80,y:55+Math.floor(i/11)*34,w:73,h:26,c:(i+level-1)%5})),lives:3,d};
 case'meteor':return {p:make(480,420,19),rocks:[],stars:[],timer:0,life:3,inv:0,t:0,d};
 case'golf':return {b:make(90,447,10),cup:level===1?840:Math.round(rnd(540,870)),shots:0,angle:-.68,drag:null};
 case'hook':return {a:-1.04,w:0,x:290,y:200,vx:0,vy:0,free:false,t:0};
 case'maze':return {grid:mazeGrid(23,13,seed),x:1,y:1,wait:0,moves:0};
 case'memory':return {cards:shuffle([...Array(8).keys(),...Array(8).keys()]),open:[],solved:new Set(),wait:0,cursor:0,moves:0};
 case'math':return {...question(d),time:60,correct:0,flash:0,d};
 case'stack':return {blocks:[{x:330,w:300,y:490}],x:0,w:300,dir:1,t:0,floors:0,d};
 case'wave':return {x:0,y:terrain(0)-18,vx:0,vy:0,ground:true,t:0,d};
 }}
function question(d=0){let a=Math.floor(rnd(2,20+50*d)),b=Math.floor(rnd(2,13+15*d)),op=['+','−','×'][Math.floor(rnd(0,3))],v=op==='+'?a+b:op==='−'?a-b:a*b,opts=new Set([v]);while(opts.size<4)opts.add(v+Math.floor(rnd(-15,16)));return {prompt:a+' '+op+' '+b+' = ?',answer:v,options:shuffle([...opts])}}
function memoryPick(s,i,api){if(i<0||i>15||s.wait||s.solved.has(i)||s.open.includes(i))return;s.open.push(i);if(s.open.length===2){s.moves++;if(s.cards[s.open[0]]===s.cards[s.open[1]]){s.open.forEach(v=>s.solved.add(v));s.open=[];api.add(100);if(s.solved.size===16)api.end('All pairs found! '+s.moves+' moves')}else s.wait=.75}}
function mathPick(s,i,api){if(i<0||i>3||s.time<=0)return;let ok=s.options[i]===s.answer;if(ok){s.correct++;api.add(100)}else s.time=Math.max(0,s.time-3);Object.assign(s,question(s.d||0),{flash:ok?.24:-.24})}
function stackDrop(s,api){const top=s.blocks.at(-1),left=Math.max(top.x,s.x),right=Math.min(top.x+top.w,s.x+s.w),w=right-left;if(w<5){api.end('Tower missed!');return}let y=top.y-28;s.blocks.push({x:left,w,y});s.floors++;if(y<150)s.blocks.forEach(b=>b.y+=28);s.blocks=s.blocks.filter(b=>b.y<H+28);s.w=w;s.x=s.dir>0?0:W-w;api.add(100)}
function shootGolf(s,x,y){if(Math.hypot(s.b.vx,s.b.vy)>5)return;let dx=x-s.b.x,dy=y-s.b.y,len=Math.hypot(dx,dy);if(len<8)return;const v=clamp(len*2.6,120,680);s.b.vx=dx/len*v;s.b.vy=dy/len*v;s.shots++}
export function pointer(mode,s,p,phase,api){
 if(mode==='golf'){if(phase==='down')s.drag=p;if(phase==='move'&&s.drag)s.drag=p;if(phase==='up'&&s.drag){shootGolf(s,p.x,p.y);s.drag=null}if(phase==='cancel')s.drag=null}
 if(phase!=='down')return;
 if(mode==='memory'){let x=Math.floor((p.x-240)/120),y=Math.floor((p.y-65)/105);if(x>=0&&x<4&&y>=0&&y<4){s.cursor=y*4+x;memoryPick(s,s.cursor,api)}}
 if(mode==='math'){let x=Math.floor((p.x-240)/240),y=Math.floor((p.y-205)/120);if(x>=0&&x<2&&y>=0&&y<2)mathPick(s,y*2+x,api)}
 if(mode==='stack')stackDrop(s,api);
 if(mode==='hook'&&!s.free){s.free=true;s.vx=180*Math.cos(s.a)*s.w;s.vy=-180*Math.sin(s.a)*s.w}
}
export function step(mode,s,dt,api){const k=api.keys,press=api.press,axis=(a,b)=>Number(k.has(b))-Number(k.has(a)),p=api.pointer;
 switch(mode){
 case'hockey':{const b=s.b;let px=s.p.x,py=s.p.y,ax=s.ai.x,ay=s.ai.y;if(p){s.p.x=clamp(p.x,35,925);s.p.y=clamp(p.y,305,505)}else{s.p.x=clamp(px+axis('ArrowLeft','ArrowRight')*360*dt,35,925);s.p.y=clamp(py+axis('ArrowUp','ArrowDown')*360*dt,305,505)}s.ai.x+=clamp(b.x-s.ai.x,-(230+100*(s.d||0))*dt,(230+100*(s.d||0))*dt);s.ai.y+=clamp(clamp(b.y-32,55,230)-s.ai.y,-150*dt,150*dt);for(const [q,x,y] of [[s.p,px,py],[s.ai,ax,ay]]){let dx=b.x-q.x,dy=b.y-q.y,d=Math.hypot(dx,dy);if(d<46&&d>.01){let nx=dx/d,ny=dy/d,vx=clamp((q.x-x)/dt,-600,600),vy=clamp((q.y-y)/dt,-600,600),v=(b.vx-vx)*nx+(b.vy-vy)*ny;b.x=q.x+nx*46;b.y=q.y+ny*46;if(v<0){b.vx-=1.85*v*nx;b.vy-=1.85*v*ny}}}b.x+=b.vx*dt;b.y+=b.vy*dt;let speed=Math.hypot(b.vx,b.vy);if(speed>850){b.vx*=850/speed;b.vy*=850/speed}bounce(b,28,932,'x');if(b.y<20||b.y>520){if(Math.abs(b.x-480)<105){if(b.y<20){s.us++;api.add(100)}else s.them++;Object.assign(b,{x:480,y:270,vx:rnd(-110,110),vy:b.y<20?-180:180});if(s.us>=7||s.them>=7)api.end(s.us>=7?'You win!':'Opponent wins')}else bounce(b,20,520,'y')}break}
 case'bricks':{s.x=clamp(p?p.x:s.x+axis('ArrowLeft','ArrowRight')*530*dt,72,888);let b=s.b;if(!s.launched){b.x=s.x;b.y=450;if(press.has('Space')||p){b.vx=170;b.vy=-360-100*(s.d||0);s.launched=true}break}b.x+=b.vx*dt;b.y+=b.vy*dt;bounce(b,12,948,'x');if(b.y<12){b.y=12;b.vy=Math.abs(b.vy)}if(b.vy>0&&hit(b,{x:s.x-72,y:466,w:144,h:15})){b.y=454;b.vy=-Math.abs(b.vy);b.vx=(b.x-s.x)*5.6}for(let i=s.bricks.length-1;i>=0;i--){if(hit(b,s.bricks[i])){const brick=s.bricks[i],ox=Math.min(b.x+b.r-brick.x,brick.x+brick.w-(b.x-b.r)),oy=Math.min(b.y+b.r-brick.y,brick.y+brick.h-(b.y-b.r));if(ox<oy){b.x=b.x<brick.x+brick.w/2?brick.x-b.r:brick.x+brick.w+b.r;b.vx*=-1}else{b.y=b.y<brick.y+brick.h/2?brick.y-b.r:brick.y+brick.h+b.r;b.vy*=-1}s.bricks.splice(i,1);api.add(25);break}}if(b.y>560){s.lives--;s.launched=false;if(!s.lives)api.end('No balls left')}if(!s.bricks.length)api.end('All bricks cleared!');break}
 case'meteor':{s.t+=dt;s.inv=Math.max(0,s.inv-dt);s.p.x=clamp(p?p.x:s.p.x+axis('ArrowLeft','ArrowRight')*330*dt,20,940);s.p.y=clamp(p?p.y:s.p.y+axis('ArrowUp','ArrowDown')*330*dt,35,515);s.timer-=dt;if(s.timer<=0){s.timer=Math.max(.18,.7-.18*(s.d||0)-s.t*.007);s.rocks.push({...make(rnd(25,935),-30,rnd(12,29)),vy:rnd(120,230)+s.t*2+70*(s.d||0),vx:rnd(-50,50)});if(Math.random()<.3)s.stars.push({...make(rnd(20,940),-20,10),vy:120})}for(let a of [...s.rocks,...s.stars]){a.x+=a.vx*dt;a.y+=a.vy*dt}for(let a of s.rocks)if(!a.hit&&!s.inv&&dist(a,s.p)<a.r+s.p.r){a.hit=true;s.life--;s.inv=1.2;if(!s.life)api.end('Mission over')}for(let a of s.stars)if(!a.hit&&dist(a,s.p)<30){a.hit=true;api.add(100)}s.rocks=s.rocks.filter(a=>!a.hit&&a.y<590);s.stars=s.stars.filter(a=>!a.hit&&a.y<590);api.add(dt*10);break}
 case'golf':{s.angle=clamp(s.angle+axis('ArrowLeft','ArrowRight')*dt,-1.5,-.12);if(press.has('Space'))shootGolf(s,s.b.x+210*Math.cos(s.angle),s.b.y+210*Math.sin(s.angle));let b=s.b;if(Math.abs(b.vx)+Math.abs(b.vy)<1&&b.y>=447)break;b.vy+=420*dt;b.x+=b.vx*dt;b.y+=b.vy*dt;bounce(b,10,950,'x');if(b.y>=447){if(Math.abs(b.x-s.cup)<22&&Math.abs(b.vx)<95){api.add(Math.max(100,1000-100*s.shots));api.end('Hole in '+s.shots);break}b.y=447;b.vy=Math.abs(b.vy)>28?-b.vy*.43:0;b.vx*=Math.pow(.19,dt);if(Math.abs(b.vx)<6)b.vx=0}break}
 case'hook':{s.t+=dt;if(!s.free){s.w+=(-9.81/1.8*Math.sin(s.a)-.06*s.w)*dt;s.a+=s.w*dt;s.x=290+180*Math.sin(s.a);s.y=90+180*Math.cos(s.a);if(press.has('Space')){s.free=true;s.vx=180*Math.cos(s.a)*s.w;s.vy=-180*Math.sin(s.a)*s.w}}else{s.vy+=390*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;if(s.y>=400&&s.y<435&&s.x>=640&&s.x<=880&&s.vy>0){api.add(1000);api.end('Landing successful!')}else if(s.y>560||s.x< -30||s.x>990)api.end('Try another release angle')}break}
 case'maze':{s.wait-=dt;if(s.wait>0)break;let dx=axis('ArrowLeft','ArrowRight'),dy=axis('ArrowUp','ArrowDown');if(dx&&dy)dy=0;if(dx||dy){s.wait=.105;let x=s.x+dx,y=s.y+dy;if(s.grid[y]?.[x]===0){s.x=x;s.y=y;s.moves++;if(x===21&&y===11){api.add(Math.max(100,5000-s.moves*10));api.end('Maze solved! '+s.moves+' steps')}}}break}
 case'memory':{if(s.wait){s.wait-=dt;if(s.wait<=0){s.wait=0;s.open=[]}}for(const [key,n] of [['ArrowLeft',-1],['ArrowRight',1],['ArrowUp',-4],['ArrowDown',4]])if(press.has(key))s.cursor=(s.cursor+n+16)%16;if(press.has('Space'))memoryPick(s,s.cursor,api);break}
 case'math':{s.time=Math.max(0,s.time-dt);s.flash*=Math.pow(.01,dt);for(let i=0;i<4;i++)if(press.has('Digit'+(i+1)))mathPick(s,i,api);if(!s.time)api.end('Time up — '+s.correct+' correct');break}
 case'stack':{s.t+=dt;s.x+=s.dir*(Math.min(680,220+s.floors*22+100*(s.d||0)))*dt;if(s.x<0||s.x+s.w>W){s.x=clamp(s.x,0,W-s.w);s.dir*=-1}if(press.has('Space'))stackDrop(s,api);break}
 case'wave':{s.t+=dt;s.vx=clamp(s.vx+(k.has('ArrowRight')?250:k.has('ArrowLeft')?-340:-30)*dt,0,430);if(s.ground&&(press.has('ArrowUp')||press.has('Space'))){s.ground=false;s.vy=-255}let oldY=terrain(s.x)-18;s.x+=s.vx*dt;let floor=terrain(s.x)-18;if(s.ground){s.y=floor;if(oldY-floor>12){s.ground=false;s.vy=-80}}else{s.vy+=510*dt;s.y+=s.vy*dt;if(s.y>=floor){if(s.vy>440){api.end('Hard landing — restart');break}s.y=floor;s.ground=true;s.vy=0}}api.add(s.vx*dt*.08);break}
 }}
const palette=['#66d9ef','#ffcb6b','#ff738a','#9be17b','#b59aff','#f5a96c','#5ff0ce','#edf5ff'];
export function draw(mode,s,g){const {rect,circle,line,text,poly,bg}=g;bg('#071426','#19394c');
 switch(mode){
 case'hockey':{rect(24,18,912,504,'#174b58');line(24,270,936,270,'#8bdded',3);circle(480,270,70,'#236171');rect(375,12,210,10,'#70f7c2');rect(375,518,210,10,'#ff8b8b');for(const [b,c] of [[s.p,'#66d9ef'],[s.ai,'#ff738a'],[s.b,'#f5f8fc']]){circle(b.x+3,b.y+4,b.r,'#081d29');circle(b.x,b.y,b.r,c);circle(b.x-4,b.y-4,b.r*.28,'#ffffff55')}text(s.us+' : '+s.them,480,44,26);break}
 case'bricks':for(const b of s.bricks)rect(b.x,b.y,b.w,b.h,palette[b.c]);rect(s.x-72,466,144,15,'#66d9ef');circle(s.b.x,s.b.y,s.b.r,'#fff');text('Lives '+s.lives,90,34);break;
 case'meteor':for(let i=0;i<75;i++)circle(i*129%W,(i*79+s.t*25)%H,1.5,'#adc9e8');for(let b of s.rocks){circle(b.x,b.y,b.r,'#b97857');circle(b.x-b.r*.25,b.y-b.r*.22,b.r*.36,'#735044')}for(let b of s.stars)circle(b.x,b.y,10,'#ffe17a');if(!s.inv||Math.floor(s.inv*10)%2)poly([[s.p.x,s.p.y-22],[s.p.x-16,s.p.y+16],[s.p.x,s.p.y+9],[s.p.x+16,s.p.y+16]],'#66d9ef');text('Lives '+s.life,80,35);break;
 case'golf':rect(0,458,W,82,'#4b9860');rect(s.cup-19,451,38,14,'#091925');line(s.cup,450,s.cup,355,'#fff',3);poly([[s.cup,355],[s.cup+55,370],[s.cup,386]],'#ff738a');circle(s.b.x,s.b.y,s.b.r,'#fff');if(s.drag)line(s.b.x,s.b.y,s.drag.x,s.drag.y,'#ffcb6b',3);else if(Math.hypot(s.b.vx,s.b.vy)<5)line(s.b.x,s.b.y,s.b.x+90*Math.cos(s.angle),s.b.y+90*Math.sin(s.angle),'#ffcb6b',3);text('Shots '+s.shots,80,35);break;
 case'hook':circle(290,90,12,'#ffcb6b');if(!s.free)line(290,90,s.x,s.y,'#a6eaff',4);circle(s.x,s.y,16,'#66d9ef');rect(640,416,240,16,'#79e5ad');rect(0,520,960,20,'#9b354c');text('Release while moving right',480,35);break;
 case'maze':{let cell=34,ox=89,oy=55;for(let y=0;y<13;y++)for(let x=0;x<23;x++)rect(ox+x*cell,oy+y*cell,cell-1,cell-1,s.grid[y][x]?'#385269':'#0a2332');rect(ox+21*cell,oy+11*cell,cell-1,cell-1,'#9be17b');circle(ox+s.x*cell+17,oy+s.y*cell+17,12,'#ffcb6b');text('Moves '+s.moves,480,30);break}
 case'memory':for(let i=0;i<16;i++){let x=240+i%4*120,y=65+Math.floor(i/4)*105,open=s.solved.has(i)||s.open.includes(i);rect(x,y,108,92,open?palette[s.cards[i]]:'#365269');text(open?String(s.cards[i]+1):'?',x+54,y+49,32,open?'#071426':'#fff');if(s.cursor===i)line(x,y+94,x+108,y+94,'#ffcb6b',4)}text('Pairs '+s.solved.size/2+' / 8',480,35);break;
 case'math':text(s.prompt,480,140,56);text(Math.ceil(s.time)+' seconds · '+s.correct+' correct',480,45,22);for(let i=0;i<4;i++){let x=240+i%2*240,y=205+Math.floor(i/2)*120;rect(x,y,220,95,'#365269');text((i+1)+'. '+s.options[i],x+110,y+51,30)}if(Math.abs(s.flash)>.04)rect(20,20,920,5,s.flash>0?'#79e5ad':'#ff738a');break;
 case'stack':for(let i=0;i<s.blocks.length;i++){let b=s.blocks[i];rect(b.x,b.y,b.w,26,palette[i%8])}rect(s.x,s.blocks.at(-1).y-28,s.w,26,'#f5f8fc');text('Floors '+s.floors,480,35);break;
 case'wave':{const offset=s.x-150;let pts=[[0,H]];for(let x=0;x<=W;x+=5)pts.push([x,terrain(x+offset)]);pts.push([W,H]);poly(pts,'#387c6c');for(let x=0;x<W-5;x+=5)line(x,terrain(x+offset),x+5,terrain(x+5+offset),'#9be17b',2);circle(150,s.y,18,'#ffcb6b');circle(150,s.y,8,'#20374c');text('Distance '+Math.floor(s.x)+' · Speed '+Math.floor(s.vx),480,35);break}
 }}
