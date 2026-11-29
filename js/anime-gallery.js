'use strict';
const animeSearch=document.getElementById('anime-search'),animeSeries=document.getElementById('anime-series'),animeCards=[...document.querySelectorAll('[data-anime-series]')];
function filterAnime(){const q=animeSearch.value.trim().toLowerCase(),s=animeSeries.value;let n=0;for(const card of animeCards){card.hidden=Boolean((s&&card.dataset.animeSeries!==s)||(q&&!card.dataset.animeSearch.toLowerCase().includes(q)));if(!card.hidden)n++}document.getElementById('anime-count').textContent=n+' poster references';}
animeSearch.addEventListener('input',filterAnime);animeSeries.addEventListener('change',filterAnime);
for(const img of document.querySelectorAll('#anime-grid img')){function fallback(){const el=document.createElement('span');el.className='anime-no-image';el.textContent='Preview unavailable — view original source';img.replaceWith(el)}img.addEventListener('error',fallback,{once:true});if(img.complete&&!img.naturalWidth)fallback()}
