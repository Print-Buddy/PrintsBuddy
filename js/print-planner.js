'use strict';
const $ = id => document.getElementById(id);
const form = $('planner'), result = $('result'), save = $('save');
const size = $('size'), w = $('width'), h = $('height'), orientation = $('orientation');
const design = new URLSearchParams(location.search).get('design');
if (design && /^[a-z]+-\d{3}$/i.test(design)) $('design').value = design.toUpperCase();
function invalidate(){result.value='';save.disabled=true;}
function dimensions(){
  if(size.value==='custom')return;
  let [a,b]=size.value.split(',').map(Number);
  if(orientation.value==='Landscape')[a,b]=[b,a];
  w.value=a;h.value=b;
}
size.addEventListener('change',dimensions);
orientation.addEventListener('change',dimensions);
for(const el of [w,h])el.addEventListener('input',()=>{size.value='custom';});
form.addEventListener('input',invalidate);
form.addEventListener('change',invalidate);
form.addEventListener('submit',event=>{
  event.preventDefault();
  if(!form.reportValidity())return;
  const a=Number(w.value),b=Number(h.value);
  const px=n=>Math.ceil(n/25.4*300);
  const lines=['PRINTBUDDY — LOCAL PRINT SPECIFICATION',
    'Design: '+($('design').value.trim()||'Customer artwork'),
    'Dimensions: '+a+' × '+b+' mm',
    'Orientation: '+(a>b?'Landscape':a<b?'Portrait':'Square'),
    'Fit: '+$('fit').value,'Finish: '+$('finish').value,
    'Quantity: '+$('quantity').value,
    'Suggested 300 DPI raster size: '+px(a)+' × '+px(b)+' pixels',
    'Artwork permission confirmed by user.',
    'No order placed. Availability, price, bleed and final proof must be confirmed with a printer.'];
  result.value=lines.join('\n');save.disabled=false;
});
save.addEventListener('click',()=>{
  if(!result.value)return;
  const url=URL.createObjectURL(new Blob([result.value],{type:'text/plain;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download='printbuddy-specification.txt';a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
