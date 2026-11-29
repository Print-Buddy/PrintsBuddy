'use strict';
for(const card of document.querySelectorAll('a.game-card')){
 const u=new URL(card.href,location.href),mode=u.searchParams.get('game'),page=u.pathname.split('/').pop();
 const id=page==='play.html'?'lab-'+mode:page==='arena.html'?'arena-'+mode:({'snake.html':'classic-snake','2048.html':'classic-2048','tic-tac-toe.html':'classic-ttt'})[page];
 if(!id)continue;const p=PBProgress.load(id);if(!p)continue;
 const el=document.createElement('p');el.className='text-yellow-300 mt-3';el.textContent=(p.ended?'Retry / next stage':'Continue saved game')+' · Level '+(p.advance?p.level+1:p.level)+' · Highest '+p.highest+' · Best '+p.best;card.querySelector('.p-6')?.append(el);
}