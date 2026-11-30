"""Embed the isolated final UI in the existing page without changing midterm data."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
section='''    <section id="final-experiments" class="sources final-extension" aria-labelledby="final-heading">
      <header class="section-head"><h2 id="final-heading">Stress Testing and Intervention Analysis</h2><div><p>SVB–USDC post-depeg stress testing: parameter evidence, robustness, common budgets and post-event reserve rebalancing. The midterm experiment above is preserved for comparison.</p><p><a href="final/report.html">Read the analysis results</a> · <a href="final/evidence/parameter_register.csv" download>Download parameter evidence</a> · <a href="final/index.html">Open experiments in a full page</a></p></div></header>
      <p class="note">The final default adds one-day asset-sale settlement and a shared capacity budget. Its values are not directly interchangeable with the original midterm default. Historical-reference results remain conditional, not an exact replay.</p>
      <iframe id="final-frame" src="final/index.html?embed=1" title="Post-depeg stress testing and intervention analysis" loading="lazy" style="width:100%;height:1100px;border:0;display:block"></iframe>
    </section>

'''
for p in [ROOT.parent/'demo/index.html',ROOT.parent/'midterm/midterm_web/index.html']:
 s=p.read_text().replace('href="final/index.html">Stress Testing and Intervention Analysis','href="#final-experiments">Stress Testing and Intervention Analysis')
 if 'id="final-experiments"' not in s:s=s.replace('    <section id="data-sources"',section+'    <section id="data-sources"')
 if 'final-embed.js' not in s:s=s.replace('<script defer src="app.js"></script>','<script defer src="app.js"></script>\n  <script defer src="final-embed.js"></script>')
 source_note='<p class="note">Parameter evidence: <a href="final/evidence/parameter_register.csv">parameter-by-parameter register</a> · <a href="#final-experiments">historical reference and assumption-based stress tests</a>. The register adds restricted-cash and reopening evidence, and marks unverified request timing and financing terms.</p>'
 if 'Parameter evidence:' not in s:s=s.replace('      <ol class="source-list">','      '+source_note+'\n      <ol class="source-list">')
 p.write_text(s)
js="""'use strict';
window.addEventListener('message', event => {
 const frame=document.getElementById('final-frame');
 if(!frame || event.source!==frame.contentWindow || event.origin!==window.location.origin) return;
 if(event.data?.type!=='stablecoin-final-height') return;
 const height=Number(event.data.height);
 if(Number.isFinite(height) && height>=300 && height<50000) frame.style.height=Math.ceil(height)+'px';
});
"""
for dest in [ROOT.parent/'demo',ROOT.parent/'midterm/midterm_web']:(dest/'final-embed.js').write_text(js)
p=ROOT/'web/app.js';s=p.read_text()
if "stablecoin-final-height" not in s:
 s+="""\n// Embedded mode keeps the final module inside the original midterm page.
if(new URLSearchParams(location.search).get('embed')==='1'){
 document.body.classList.add('embedded');
 let previous=0;
 const notify=()=>{const height=document.body.scrollHeight;if(height!==previous){previous=height;parent.postMessage({type:'stablecoin-final-height',height},location.origin==='null'?'*':location.origin);}};
 new ResizeObserver(notify).observe(document.body);notify();
}
"""
p.write_text(s)
p=ROOT/'web/style.css';s=p.read_text()
if '.embedded>' not in s:s+='\n.embedded>header,.embedded>footer,.embedded main>.eyebrow,.embedded main>h1,.embedded main>.lead,.embedded main>.disclosure{display:none}.embedded main{padding:0;max-width:none}.embedded #experiment{margin-top:0;border-top:0;padding-top:10px}\n'
p.write_text(s)
p=ROOT.parent/'midterm/scripts/build_midterm.py';s=p.read_text().replace("['index.html','app.js','style.css','report-en.html']","['index.html','app.js','style.css','report-en.html','final-embed.js']");p.write_text(s)
print('Embedded final section added to existing midterm page')
