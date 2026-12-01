import json,subprocess,hashlib,datetime
from pathlib import Path
R=Path(__file__).resolve().parent/'evidence'; rows=json.loads((R/'manifest.json').read_text())
sources=[
('tether_may12','https://tether.io/news/tether-continues-to-honour-all-redemptions-from-verified-customers-during-market-volatility-on-track-to-process-2bn-today/','2022-05-12','300m','Contemporaneous issuer statement: over USD300m honoured in preceding 24h. Over USD2bn being processed is not a completed-payment endpoint.'),
('tether_48h','https://tether.io/news/more-outdated-allegations-from-the-wsj/','2023-03-10 retrospective on Terra/Luna','48 hours','Issuer reports USD7bn redeemed within 48h during Terra/Luna. Exact start/end timestamps and cash-payment records unavailable; not added to the USD10bn weekly cohort.'),
('circle_march_mix','https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes','Header 2023-03-13; dateline 2023-03-12; reserve detail attributed to March 11','9.7','Rounded cash USD9.7bn, Treasury bills USD32.4bn, restricted SVB USD3.3bn; anticipated access March13. Not an audited event-day balance or bank settlement confirmation.'),
('fed_release','https://www.federalreserve.gov/newsevents/pressreleases/monetary20230312b.htm','2023-03-12','March 13','Regulator confirms depositor access from March13; does not establish Circle-specific transfer timestamp or financing eligibility.'),
('circle_ops_redirect','https://www.circle.com/blog/march-15-update-on-usdc-operations','Historical title March15, search index header March16','IMPOSSIBLE_MARKER','Original page redirects; excluded as a newly verified primary source. Existing Federal Reserve retrospective remains source for processed totals.')]
for sid,url,date,needle,note in sources:
 f=R/(sid+'.html');p=subprocess.run(['curl','-L','--fail','--max-time','40','-sS',url,'-o',str(f),'-w','%{url_effective}'],capture_output=True,text=True)
 status='content_verified' if p.returncode==0 and needle.lower() in f.read_text(errors='replace').lower() else 'redirect_or_content_mismatch' if p.returncode==0 else 'retrieval_failed'
 row=dict(source_id=sid,url=url,displayed_date=date,retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=status,effective_url=p.stdout,verification_note=note)
 if f.exists():row.update(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
 rows=[r for r in rows if r['source_id']!=sid]+[row];print(sid,status)
(R/'manifest.json').write_text(json.dumps(rows,indent=2))
