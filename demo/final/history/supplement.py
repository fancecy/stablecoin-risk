"""Additional evidence constraints; does not retune the original parameter grid.
Run after run.py. Separate cohorts are never summed or aligned to invented dates.
"""
import json,itertools,hashlib
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import run
R=Path(__file__).parent
p=json.loads((R/'protocol.json').read_text()); circle,tether=json.loads((R/'events.json').read_text())
prior=pd.read_csv(R/'results/parameter_transfer.csv')
manifest=json.loads((R/'evidence/manifest.json').read_text())
sources={x['source_id']:x for x in manifest}
for sid in ['tether_may12','tether_48h','circle_march_mix','fed_release']:
 assert sources[sid]['status']=='content_verified'
 assert hashlib.sha256((R/'evidence'/sources[sid]['file']).read_bytes()).hexdigest()==sources[sid]['sha256']
# 48h is discretized as two open payment days; no claim about actual bank-day dates.
e48=dict(tether,id='USDT_48h_supplement',requests_total=7e9,horizon=2,mint_weights=[0,0],observation='USD7bn within48h, retrospective issuer statement March10 2023')
n48=[dict(label=f'{timing}_cash{cash}_mmf{mmf}',arrivals=w,mint_include=0,cash_access=cash,mmf_access=mmf,open_days=[1,2]) for (timing,w),cash,mmf in itertools.product([('upfront',[1,0]),('uniform',[.5,.5])],[.5,1],[0,1])]
e24=dict(tether,id='USDT_24h_floor',requests_total=.3e9,horizon=1,mint_weights=[0],observation='Over USD300m in preceding24h on May12: conservative USD300m floor, not exact total')
n24=[dict(label=f'cash{cash}',arrivals=[1],mint_include=0,cash_access=cash,mmf_access=0,open_days=[1]) for cash in [.5,1]]
records=[];paths=[];summary_rows=[]
for _,row in prior.iterrows():
 pid=int(row.parameter_id);params=tuple(row[k] for k in p['axes'])
 out={}
 for event,ns in [(e48,n48),(e24,n24)]:
  fits=[]
  for n in ns:
   s,rs=run(event,params,n);fits.append(s)
   records.append(dict(parameter_id=pid,event=event['id'],variant=n['label'],**dict(zip(p['axes'],params)),**s))
   paths.extend(dict(parameter_id=pid,event=event['id'],variant=n['label'],**r) for r in rs)
  # Explicit complete-payment claim: use 100%, with floating-point tolerance only.
  out[event['id']+'_all']=all(s['compatible_100'] for s in fits)
  out[event['id']+'_any']=any(s['compatible_100'] for s in fits)
 summary_rows.append(dict(parameter_id=pid,retained_usdc=bool(row.retained_from_usdc),weekly_all=bool(row.tether_all_100),weekly_any=bool(row.tether_any_compatible),**out))
d=pd.DataFrame(records);ledger=pd.DataFrame(paths);checks=pd.DataFrame(summary_rows);sel=checks[checks.retained_usdc]
# Release timing sensitivity retains the original February balance: no fabricated March liabilities.
release=[]
for _,row in prior.iterrows():
 params=tuple(row[k] for k in p['axes'])
 for release_day in [3,4,6]:
  fits=[run(dict(circle,release_day=release_day),params,n)[0] for n in p['circle_nuisance']]
  release.append(dict(parameter_id=int(row.parameter_id),release_day=release_day,all_compatible=all(x['compatible'] for x in fits),min_paid_fraction=min(x['paid_fraction'] for x in fits)))
release=pd.DataFrame(release)
for name,df in [('supplement_runs',d),('supplement_ledgers',ledger),('supplement_transfer',checks),('release_sensitivity',release)]:df.to_csv(R/'results'/f'{name}.csv',index=False)
all48=sel.USDT_48h_supplement_all;any48=sel.USDT_48h_supplement_any
summary=dict(version=2,parameter_sets=len(prior),retained_usdc=len(sel),additional_payment_runs=len(d),release_sensitivity_runs=len(release)*len(p['circle_nuisance']),additional_daily_rows=len(ledger),tether_48h_all=int(all48.sum()),tether_48h_some_only=int((any48&~all48).sum()),tether_48h_none=int((~any48).sum()),weekly_and_48h_all=int((sel.weekly_all&all48).sum()),daily_floor_all=int(sel.USDT_24h_floor_all.sum()),release_retained={str(int(k)):int(g.all_compatible.sum()) for k,g in release.groupby('release_day')},reported_circle_cash=9.7e9,reported_restricted_cash=3.3e9,derived_unrestricted_cash=6.4e9,processed_circle_cohort=3.8e9,cash_headroom=2.6e9,min_48h_rate_lower_bound=7e9/(2*tether['token_liabilities']),max_accounting_error=float(ledger.accounting_error.abs().max()),interpretation='Additional retrospective issuer-reported constraint; no independent payment audit or intervention validation.',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [R/'model.py',Path(__file__),R/'events.json',R/'protocol.json',R/'evidence/manifest.json']})
(R/'supplement_summary.json').write_text(json.dumps(summary,indent=2))
protocol=dict(version=2,unchanged_grid=p['axes'],events=[e48,e24],variants_48h=n48,variants_24h=n24,endpoint='100% with USD0.01 numeric tolerance; USD300m is a conservative lower-bound cohort',scope=['48h and one-week disclosures may overlap; never add them or infer exact start dates.','Both 48h days are assumed open; no actual intraday capacity identified.','No Tether inflows, CP maturities or borrowing included; missing channels may explain incompatibility.','3% of mapped liabilities per day cannot pay USD7bn in two days even with unlimited cash; necessary bound about4.26%, not estimated historical capacity.','Circle cash headroom is a rounded arithmetic diagnostic, not an event-day balance reconstruction.','Release day3 follows announced depositor access; days4 and6 are sensitivity assumptions, not reported settlement dates.'])
(R/'supplement_protocol.json').write_text(json.dumps(protocol,indent=2))
fields=[dict(event='USDT_May_2022',field='completed_redemptions_48h',value=7e9,unit='USD',source_id='tether_48h',status='retrospective_issuer_claim',use='Separate 2-day complete-payment check; no summation with weekly flow'),dict(event='USDT_May_2022',field='completed_redemptions_24h_floor',value=.3e9,unit='USD',source_id='tether_may12',status='contemporaneous_issuer_lower_bound',use='Conservative complete-payment check'),dict(event='USDT_May_2022',field='redemptions_being_processed',value=2e9,unit='USD',source_id='tether_may12',status='in_progress_not_completed',use='Excluded from completed-payment constraints'),dict(event='USDC_SVB_2023',field='reported_cash',value=9.7e9,unit='USD',source_id='circle_march_mix',status='rounded_issuer_report',use='Cash-coverage diagnostic only'),dict(event='USDC_SVB_2023',field='restricted_cash',value=3.3e9,unit='USD',source_id='circle_march_mix',status='issuer_report',use='Cash-coverage diagnostic'),dict(event='USDC_SVB_2023',field='depositor_access_date',value='2023-03-13',unit='date',source_id='fed_release',status='regulatory_access_announcement',use='Base release day; not Circle-specific transfer timestamp')]
for f in fields:f['url']=sources[f['source_id']]['url']
pd.DataFrame(fields).to_csv(R/'evidence/supplement_mapping.csv',index=False)
fig,ax=plt.subplots(figsize=(8,4.2))
labels=['Weekly endpoint\n(original)','48-hour endpoint\n(additional)'];allv=[int(sel.weekly_all.sum()),int(all48.sum())];some=[int((sel.weekly_any&~sel.weekly_all).sum()),int((any48&~all48).sum())];none=[len(sel)-a-b for a,b in zip(allv,some)]
ax.bar(labels,allv,label='All tested variants',color='#087f8c');ax.bar(labels,some,bottom=allv,label='Some variants only',color='#e4a34a');ax.bar(labels,none,bottom=[a+b for a,b in zip(allv,some)],label='No tested variant',color='#aab5bf')
for i in range(2):
 base=0
 for v in [allv[i],some[i],none[i]]:
  if v:ax.text(i,base+v/2,str(v),ha='center',va='center')
  base+=v
ax.set(ylabel='USDC-retained parameter sets (n=189)',title='A shorter disclosed payment window is more restrictive');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.17),ncol=3,fontsize=9);fig.tight_layout();fig.savefig(R/'figures/evidence_update.png',dpi=180,bbox_inches='tight');plt.close(fig)
print(json.dumps(summary,indent=2))
