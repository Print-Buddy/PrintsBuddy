/* Cache only public arcade assets, never admin pages or external images. */
const CACHE='printbuddy-arcade-v7.0';
const scope=new URL(self.registration.scope);
const assets=['arena.html','games.html','2048.html','snake.html','tic-tac-toe.html','js/progress.js','js/classic-controls.js','js/progress-hub.js','js/arcade-offline.js','assets/css/arcade-local.css','play.html','js/playlab.js','js/playlab-games.js','js/arena.js','assets/css/arena.css','assets/css/printbuddy.css'].map(x=>new URL(x,scope).href);
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(assets)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const name of await caches.keys())if(name.startsWith('printbuddy-arcade-')&&name!==CACHE)await caches.delete(name);await self.clients.claim()})()));
self.addEventListener('fetch',event=>{
 const req=event.request,u=new URL(req.url);
 if(req.method!=='GET'||u.origin!==scope.origin)return;
 const key=u.origin+u.pathname;
 if(!assets.includes(key))return;
 event.respondWith((async()=>{const cache=await caches.open(CACHE);try{const response=await fetch(req);if(response.ok)await cache.put(key,response.clone());return response}catch{const hit=await cache.match(key);return hit||new Response('Arcade offline; reconnect to load this game.',{status:503})}})());
});
