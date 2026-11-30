'use strict';
window.addEventListener('message', event => {
 const frame=document.getElementById('final-frame');
 if(!frame || event.source!==frame.contentWindow || event.origin!==window.location.origin) return;
 if(event.data?.type!=='stablecoin-final-height') return;
 const height=Number(event.data.height);
 if(Number.isFinite(height) && height>=300 && height<50000) frame.style.height=Math.ceil(height)+'px';
});
