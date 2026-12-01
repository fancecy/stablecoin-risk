"""Archive current official pages; retrieval time is NOT original publication time."""
import urllib.request, hashlib, json, datetime, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES={
 'circle_sec_2024':('https://www.sec.gov/Archives/edgar/data/1876042/000095012324007245/filename1.htm',['redeem shares'],'2024-08-06 draft; subsequently made public'),
 'fed_accessible':('https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-accessible-20251217.htm',['net issuance'],'2025-12-17'),
 'circle_march12':('https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes',['3.3','9.7','32.4'],'2023-03-13 page header; 2023-03-12 dateline'),
 'joint_statement':('https://www.federalreserve.gov/newsevents/pressreleases/monetary20230312b.htm',['March 13','March 12, 2023'],'2023-03-12 18:15 EDT'),
 'fed_retrospective':('https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html',['3.8 billion','0.8 billion'],'2025-12-17'),
 'circle_operations':('https://www.circle.com/blog/march-15-update-on-usdc-operations',['3.8 billion','0.8 billion'],'2023-03-16 page header; operations through 2023-03-15'),
 'fund_current_prospectus':('https://www.blackrock.com/us/individual/literature/prospectus/pro-crf-us.pdf',[],'Current prospectus; NOT verified 2023 terms')}
rows=[]
for sid,(url,terms,pub) in SOURCES.items():
 row=dict(source_id=sid,url=url,displayed_publication=pub,retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  with tempfile.NamedTemporaryFile() as tmp:
   result=subprocess.run(['curl','-fLsS','--max-time','40','-A','Mozilla/5.0','-w','%{url_effective}',url,'-o',tmp.name],capture_output=True,text=True,check=True)
   data=Path(tmp.name).read_bytes();row['resolved_url']=result.stdout;row['http_status']=200
  suffix='.pdf' if data.startswith(b'%PDF') else '.html';p=ROOT/'evidence/snapshots'/(sid+suffix);p.write_bytes(data)
  text=data.decode('utf-8',errors='replace');row.update(snapshot=str(p.relative_to(ROOT)),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),expected_terms_present=all(t in text for t in terms),status='retrieved')
  if terms and not row['expected_terms_present']:row['status']='content_mismatch_not_evidence'
 except Exception as e:row.update(status='unavailable',error=str(e))
 rows.append(row);print(sid,row['status'],flush=True)
(ROOT/'evidence/source_manifest.json').write_text(json.dumps(rows,indent=2))
