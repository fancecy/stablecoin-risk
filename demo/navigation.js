// Section navigation includes destinations within the same-origin research frame.
'use strict';
(() => {
 const nav=document.querySelector('.site-navigation');
 if(!nav)return;
 const links=[...nav.querySelectorAll('.section-links a')];
 const frame=document.getElementById('final-frame');
 const embedded={'intervention-comparison':'fairness','funding-rules':'funding-mechanics','parameter-evidence':'evidence','historical-validation':'historical-validation'};
 function position(id){
  if(embedded[id]){
   try{const el=frame?.contentDocument?.getElementById(embedded[id]);
    if(el)return frame.getBoundingClientRect().top+scrollY+el.getBoundingClientRect().top;
   }catch(_){}return null;
  }
  const el=document.getElementById(id);return el?el.getBoundingClientRect().top+scrollY:null;
 }
 function jump(){
  const id=location.hash.slice(1);const top=position(id);
  if(top!==null)window.scrollTo({top:Math.max(0,top-nav.offsetHeight-16),behavior:'instant'});
  else if(embedded[id]&&frame){
   if(location.protocol==='file:'){location.href='final/index.html#'+embedded[id];return;}
   frame.loading='eager';
  }
 }
 function highlight(){
  const line=scrollY+nav.offsetHeight+32;let active=links[0];
  for(const a of links){const top=position(a.hash.slice(1));if(top!==null&&top<=line)active=a;}
  for(const a of links){if(a===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}
 }
 let scheduled=false;
 addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(()=>{highlight();scheduled=false;});}},{passive:true});
 nav.addEventListener('click',event=>{
  const a=event.target.closest('a[href^="#"]');if(!a)return;
  event.preventDefault();if(location.hash!==a.hash)history.pushState(null,'',a.hash);jump();highlight();
 });
 addEventListener('hashchange',()=>{jump();highlight();});
 frame?.addEventListener('load',()=>{if(embedded[location.hash.slice(1)]||location.hash==='#data-sources')jump();highlight();});
 let firstFrameSize=true;
 addEventListener('message',event=>{
  if(firstFrameSize && event.source===frame?.contentWindow && event.origin===location.origin && event.data?.type==='stablecoin-final-height'){
   firstFrameSize=false;if(embedded[location.hash.slice(1)]||location.hash==='#data-sources')jump();highlight();
  }
 });
 new ResizeObserver(()=>{document.documentElement.style.scrollPaddingTop=(nav.offsetHeight+16)+'px';highlight();}).observe(nav);
 addEventListener('load',()=>{jump();highlight();});
 highlight();
})();
