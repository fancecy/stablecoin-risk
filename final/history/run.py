import sys,json,itertools,hashlib
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from model import run
b=json.loads((ROOT.parent/'configs/balance.json').read_text())
circle=dict(id='USDC_SVB_2023',cash=b['cash'],treasury=b['treasury'],mmf=0,total_assets=b['reserve_total'],total_liabilities=b['stablecoin_liabilities'],token_liabilities=b['stablecoin_liabilities'],restricted_cash=3.3e9,release_day=3,horizon=5,requests_total=3.8e9,mint_total=.8e9,mint_weights=[0,0,1/3,1/3,1/3],snapshot='2023-02-28',observation='March 13–15 processed redemptions and backlog broadly cleared by March 15',request_status='Processed aggregate used as conditional cohort size; actual arrivals unknown')
tether=dict(id='USDT_May_2022',cash=4100485805,treasury=39199221428,mmf=6798150552,total_assets=82424821101,total_liabilities=82262430079,token_liabilities=82188190813,restricted_cash=0,release_day=99,horizon=7,requests_total=10e9,mint_total=0,mint_weights=[0]*7,snapshot='2022-03-31',observation='Issuer reports USD 10bn requests fulfilled within one unspecified week, statement May 31',request_status='Issuer-reported cohort; no exact daily dates or independent cash-settlement log',balance_scope='Group reserve proxy; aggregate digital-token liabilities include non-USDT tokens. No exact event-day or pure-USDT balance inferred.')
(ROOT/'events.json').write_text(json.dumps([circle,tether],indent=2))
cn=[dict(label=f'{arrival}_mint{mint}',arrivals=weights,mint_include=mint,cash_access=1,mmf_access=0,open_days=[3,4,5]) for arrival,weights in [('weekend',[.5,.5,0,0,0]),('business',[0,0,1/3,1/3,1/3])] for mint in [0,1]]
tn=[dict(label=f'{arrival}_cash{cash}_mmf{mmf}_open{calendar}',arrivals=weights,mint_include=0,cash_access=cash,mmf_access=mmf,open_days=days) for (arrival,weights),cash,mmf,(calendar,days) in itertools.product([('front',[.4,.25,.15,.1,.1,0,0]),('uniform',[1/7]*7)],[.5,1],[0,1],[('seven',list(range(1,8))),('five',[1,2,5,6,7])])]
axes=dict(payment_capacity_fraction=[.005,.01,.02,.03,.05,.10],sale_capacity_fraction=[0,.001,.005,.01,.025,.05,.10],settlement_days=[0,1,2],haircut=[0,.005,.01])
protocol=dict(calibration_event=circle['id'],external_case=tether['id'],axes=axes,circle_nuisance=cn,tether_nuisance=tn,endpoint_tolerance=.99,interpretation='Set calibration with aggregate constraints. External retrospective consistency check, not blind out-of-sample validation. No parameter retuning on Tether.',limitations=['Request volumes are conditioning inputs, not predicted outputs.','No independent daily queue/settlement observations; cannot score path accuracy or infer causal intervention effects.','All distributions, processing capacities and asset access choices are assumptions.','Tether statement is issuer self-report; exact week unspecified.','Balance snapshots predate events; published/signed after stress.','99% clearance is a model tolerance; 100% sensitivity also reported.','No statistical confidence interval or probabilistic success rate.','Tether minting inflows and commercial-paper maturities are omitted, not observed to be zero.'])
# Field-level mapping distinguishes reported amounts from zero-valued exclusions.
source_rows=json.loads((ROOT/'evidence/manifest.json').read_text());source_urls={s['source_id']:s['url'] for s in source_rows}
source_urls['circle_february']=b['source_url']
source_urls['circle_restricted']='https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes'
mapping=[]
for event in [circle,tether]:
 for field in ['cash','treasury','mmf','total_assets','total_liabilities','token_liabilities','requests_total','mint_total','restricted_cash']:
  usdt=event['id']==tether['id'];sid='tether_reserves' if usdt else 'circle_february';status='reported_snapshot'
  if field in ['requests_total','mint_total']:sid='tether_redemptions' if usdt else 'fed_usdc';status='reported_aggregate_conditioning_input'
  if field=='restricted_cash':sid='assumed_no_restriction' if usdt else 'circle_restricted';status='assumption' if usdt else 'reported_amount_cross_date_mapping'
  if field=='mint_total' and usdt:sid='omitted_unknown_minting';status='assumption_not_observed_zero'
  if field=='mmf' and not usdt:sid='included_in_treasury_look_through';status='mapping_not_observed_zero'
  mapping.append(dict(event=event['id'],field=field,value=event[field],unit='USD',status=status,source_id=sid,url=source_urls.get(sid,'')))
pd.DataFrame(mapping).to_csv(ROOT/'evidence/input_mapping.csv',index=False)
(ROOT/'protocol.json').write_text(json.dumps(protocol,indent=2))
records=[];paths=[];transfer=[]
for pid,params in enumerate(itertools.product(*axes.values())):
 fits=[]
 for n in cn:
  s,r=run(circle,params,n);fits.append(s);records.append(dict(parameter_id=pid,event=circle['id'],nuisance=n['label'],**dict(zip(axes,params)),**s))
  paths.extend(dict(parameter_id=pid,event=circle['id'],nuisance=n['label'],**row) for row in r)
 retained=all(x['compatible'] for x in fits)
 tests=[]
 for n in tn:
  s,r=run(tether,params,n);tests.append(s);records.append(dict(parameter_id=pid,event=tether['id'],nuisance=n['label'],**dict(zip(axes,params)),**s))
  paths.extend(dict(parameter_id=pid,event=tether['id'],nuisance=n['label'],**row) for row in r)
 transfer.append(dict(parameter_id=pid,**dict(zip(axes,params)),retained_from_usdc=retained,retained_usdc_100=all(x['compatible_100'] for x in fits),usdc_min_fraction=min(x['paid_fraction'] for x in fits),tether_min_fraction=min(x['paid_fraction'] for x in tests),tether_max_fraction=max(x['paid_fraction'] for x in tests),tether_compatible_variants=sum(x['compatible'] for x in tests),tether_variants=len(tests),tether_all_compatible=all(x['compatible'] for x in tests),tether_any_compatible=any(x['compatible'] for x in tests),tether_all_100=all(x['compatible_100'] for x in tests)))
d=pd.DataFrame(records);t=pd.DataFrame(transfer);p=pd.DataFrame(paths)
for name,df in [('historical_runs',d),('parameter_transfer',t),('daily_ledgers',p)]:df.to_csv(ROOT/'results'/f'{name}.csv',index=False)
selected=t[t.retained_from_usdc]
summary=dict(parameter_sets=len(t),simulation_runs=len(d),daily_rows=len(p),retained_usdc=len(selected),retained_usdc_100=int(t.retained_usdc_100.sum()),external_all_compatible=int(selected.tether_all_compatible.sum()),external_some_only=int((selected.tether_any_compatible&~selected.tether_all_compatible).sum()),external_none=int((~selected.tether_any_compatible).sum()),external_all_100=int(selected.tether_all_100.sum()),min_retained_processing_fraction=float(selected.payment_capacity_fraction.min()),max_accounting_error=float(p.accounting_error.abs().max()),interpretation=protocol['interpretation'],hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in [ROOT/'model.py',Path(__file__),ROOT/'events.json',ROOT/'protocol.json',ROOT/'evidence/manifest.json',ROOT.parent/'configs/balance.json']})
(ROOT/'summary.json').write_text(json.dumps(summary,indent=2))
# Single common shock-free benchmark showcases feasibility, not fitted historical paths.
fig,axs=plt.subplots(1,2,figsize=(11,4.2))
for rate,g in t.groupby('payment_capacity_fraction'):
 axs[0].scatter([rate*100],[g.usdc_min_fraction.min()*100],color='#2775ca')
axs[0].axhline(99,color='#9a3412',linestyle='--');axs[0].set(xlabel='Daily processing capacity (% initial token liabilities)',ylabel='USDC cohort paid by day 5 (%)',title='Calibration constrains throughput')
for access,g in d[(d.event==tether['id'])&(d.payment_capacity_fraction==.03)&(d.settlement_days==1)&(d.haircut==.005)].groupby(d.nuisance.str.contains('mmf1')):
 v=g.groupby('sale_capacity_fraction').paid_fraction.agg(['min','max']);axs[1].plot(v.index*100,v['min']*100,'o-',label='MMF accessible' if access else 'MMF inaccessible');axs[1].fill_between(v.index*100,v['min']*100,v['max']*100,alpha=.12)
axs[1].axhline(99,color='#9a3412',linestyle='--');axs[1].set(xlabel='Daily conversion cap (% initial eligible assets)',ylabel='USDT cohort paid within week (%)',title='External case exposes asset-access uncertainty');axs[1].legend(fontsize=8)
fig.tight_layout();fig.savefig(ROOT/'figures/history_validation.png',dpi=180);plt.close(fig)
print(json.dumps(summary,indent=2))
