/* Versioned, per-game local checkpoints; no network or personal data. */
(function(root){
'use strict';
const key=id=>'pb-progress-v1:'+id, integer=(n,d=0)=>Number.isFinite(n)?Math.min(Number.MAX_SAFE_INTEGER,Math.max(0,Math.floor(n))):d;
function encode(state){return JSON.stringify(state,(_k,v)=>v instanceof Set?{__pbSet:[...v]}:v)}
function decode(s){return JSON.parse(s,(_k,v)=>v&&typeof v==='object'&&Array.isArray(v.__pbSet)?new Set(v.__pbSet):v)}
function load(id){try{const raw=localStorage.getItem(key(id));if(!raw||raw.length>160000)return null;const a=decode(raw);if(a.v!==1||a.id!==id||!Number.isSafeInteger(a.level)||a.level<1||!a.state||typeof a.state!=='object')return null;return {...a,score:integer(a.score),entry:integer(a.entry),best:integer(a.best),highest:Math.max(a.level,integer(a.highest,1))}}catch{return null}}
function save(id,data){try{const prior=load(id);const a={v:1,id,...data,level:Math.max(1,integer(data.level,1)),highest:Math.max(integer(data.highest,1),integer(data.level,1),prior?.highest||1),best:Math.max(integer(data.best),integer(data.score),prior?.best||0),score:integer(data.score),entry:integer(data.entry)};const raw=encode(a);if(raw.length>160000)return false;localStorage.setItem(key(id),raw);return true}catch{return false}}
function label(id,data){const n=document.getElementById(id);if(n)n.textContent=data}
function difficulty(level){return Math.min(1,Math.log2(Math.max(1,level))/5)}
root.PBProgress={load,save,label,difficulty};
})(globalThis);
