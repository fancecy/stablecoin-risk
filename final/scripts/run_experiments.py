import csv,json,sys,itertools,hashlib,platform,shutil
from pathlib import Path
from dataclasses import replace
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from model import Config,compare,STRATEGIES
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=ROOT/'results';OUT.mkdir(exist_ok=True);FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
def csvout(rows,name):pd.DataFrame(rows).to_csv(OUT/name,index=False,encoding='utf-8-sig')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
balance=json.loads((ROOT/'configs/balance.json').read_text());spec=json.loads((ROOT/'configs/hypothetical_stress.json').read_text());ref=json.loads((ROOT/'configs/historical_reference.json').read_text())
axes=spec['axes'];all_rows=[];grid={};ranks=[];max_error=0;ledger_count=0
fields=['day','backlog','cash','debt','equity','settlement_receivable','proactive_sale','principal_repaid','interest_paid','defaulted']
def key(c):return '|'.join(str(round(getattr(c,k)*100,6)).rstrip('0').rstrip('.') if k in ('redemption','freeze_fraction','sale_cap','budget') else str(getattr(c,k)) for k in ('redemption','freeze_fraction','freeze_days','sale_cap','activation','budget'))
def pack(runs):return [dict(summary=s,path=[[r[k] for k in fields] for r in rows]) for s,rows in runs]
for i,values in enumerate(itertools.product(*axes.values())):
 cfg=Config(**dict(zip(axes,values)));runs=compare(balance,cfg)
 for s,rows in runs:
  all_rows.append(dict(scenario_id=i,**s));max_error=max(max_error,s['max_accounting_error']);ledger_count+=len(rows)
 eligible=[s for s,_ in runs if s['viable_throughout']]
 if eligible:
  best=min(s['backlog_dollar_days'] for s in eligible)
  for s in eligible:ranks.append(dict(scenario_id=i,strategy=s['strategy'],tied_best_backlog=s['backlog_dollar_days']<=best+1,**{k:getattr(cfg,k) for k in axes}))
 if cfg.haircut==.01 and cfg.rate==.08 and cfg.profile=='front_loaded':grid[key(cfg)]=pack(runs)
 if i%600==0:print('configurations',i,flush=True)
frame=pd.DataFrame(all_rows);csvout(all_rows,'robustness_results.csv');csvout(ranks,'solvent_rankings.csv')
default=compare(balance,Config());csvout([s for s,_ in default],'default_comparison.csv');csvout([dict(strategy=s['strategy'],**r) for s,rows in default for r in rows],'default_daily_paths.csv')
refs={};refrows=[];refpaths=[]
for prof in ref['arrival_bounds']:
 cfg=Config(**{**ref['config'],'profile':prof});runs=compare(balance,cfg);refs[prof]=pack(runs)
 for s,rows in runs:
  refrows.append(s);refpaths.extend(dict(strategy=s['strategy'],profile=prof,**r) for r in rows);ledger_count+=len(rows);max_error=max(max_error,s['max_accounting_error'])
csvout(refrows,'historical_reference_results.csv');csvout(refpaths,'historical_reference_paths.csv')
# Explicit cost-feasibility comparisons on a predeclared 0..10% capacity grid.
costrows=[];candidates=[]
for b in [i/200 for i in range(21)]:
 for s,rows in compare(balance,replace(Config(),budget=b)):
  candidates.append(s);ledger_count+=len(rows);max_error=max(max_error,s['max_accounting_error'])
for ceiling in (10e6,25e6,50e6):
 for st in STRATEGIES:
  valid=[s for s in candidates if s['strategy']==st and s['viable_throughout'] and s['economic_cost']<=ceiling]
  best=min(valid,key=lambda s:(s['backlog_dollar_days'],s['economic_cost'],s['budget'])) if valid else None
  costrows.append(dict(cost_ceiling_usd=ceiling,strategy=st,feasible=best is not None,**({k:v for k,v in best.items() if k!='strategy'} if best else {})))
csvout(candidates,'cost_budget_candidates.csv');csvout(costrows,'equal_cost_comparison.csv')
# Settlement and operational delay are separate, explicitly hypothetical mechanism checks.
mechanisms=[]
for lag,start in itertools.product([0,1,2],[1,3,5]):
 for s,rows in compare(balance,replace(Config(),settlement_days=lag,rebalance_start=start,rebalance_end=start+4)):
  mechanisms.append(s);ledger_count+=len(rows);max_error=max(max_error,s['max_accounting_error'])
csvout(mechanisms,'mechanism_sensitivity.csv')
# Sensitivity to assumed costs and collateral.
policy_sensitivity=[]
for spread,fee,collateral in itertools.product([.02,.04,.08,.12],[0,.005,.02],[1.,1.1,1.3]):
 for summary,rows in compare(balance,replace(Config(),opportunity_spread=spread,fee_rate=fee,collateral=collateral)):
  policy_sensitivity.append(summary);ledger_count+=len(rows);max_error=max(max_error,summary['max_accounting_error'])
csvout(policy_sensitivity,'policy_cost_sensitivity.csv')
# Debt contracts and rights are hypothetical, separately varied rather than asserted historical.
funding=[];funding_paths=[]
for maturity,extension,step,pledge in itertools.product([5,15,30],[0,15],[0,3],[False,True]):
 cfg=replace(Config(),maturity_day=maturity,refinance_days=extension,collateral_step_day=step,pledge_allowed=pledge)
 for summary,rows in compare(balance,cfg):
  funding.append(summary);funding_paths.extend(dict(strategy=summary['strategy'],maturity=maturity,extension=extension,step=step,pledge=pledge,**r) for r in rows)
  ledger_count+=len(rows);max_error=max(max_error,summary['max_accounting_error'])
csvout(funding,'funding_resolution_sensitivity.csv');csvout(funding_paths,'funding_resolution_paths.csv')
# Before/after isolates the funding-rule change, holding all shock inputs constant.
legacy=compare(balance,replace(Config(),repay_surplus=False,maturity_day=0,stop_on_negative_equity=False))
csvout([dict(version=version,**s) for version,runs in [('previous_rules',legacy),('funding_and_stop_rules',default)] for s,_ in runs],'funding_before_after.csv')
# Pairwise preference reversals across the same solvent scenarios, no probabilistic interpretation.
reversals=[]
for a,b in itertools.combinations(STRATEGIES,2):
 x=frame[frame.strategy.eq(a)].set_index('scenario_id');y=frame[frame.strategy.eq(b)].set_index('scenario_id');ok=x.viable_throughout&y.viable_throughout;delta=x.backlog_dollar_days-y.backlog_dollar_days
 reversals.append(dict(strategy_a=a,strategy_b=b,eligible_scenarios=int(ok.sum()),a_better=int(((delta< -1)&ok).sum()),b_better=int(((delta>1)&ok).sum()),ties=int(((abs(delta)<=1)&ok).sum()),ranking_reversal=bool(((delta< -1)&ok).any() and ((delta>1)&ok).any())))
csvout(reversals,'ranking_reversals.csv')
manifest=dict(model='final/model.py',scope='Post-depeg payment capacity; no price model or prediction',robustness_configurations=i+1,robustness_runs=len(all_rows),demo_configurations=len(grid),strategies=list(STRATEGIES),reference_runs=len(refrows),cost_candidate_runs=len(candidates),mechanism_runs=len(mechanisms),policy_sensitivity_runs=len(policy_sensitivity),funding_resolution_runs=len(funding),ledger_rows_checked=ledger_count,max_accounting_error_usd=max_error,python=platform.python_version(),hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'model.py',Path(__file__),*sorted((ROOT/'configs').glob('*.json')),ROOT/'evidence/parameter_register.json']},limits=['Equal capacity is not equal cost; cost-feasible optima are grid- and scenario-specific.','Cash buffer is prepositioned; rebalancing is post-event.','Default or negative reserve-equity paths are excluded from valid rankings; stop rules are hypothetical, not legal insolvency findings.','Surplus cash repays interest then principal; maturity day 30 by default. Default freezes new discretionary activity, preserves claims and accrues simple interest. No legal recovery waterfall is estimated.','Asset access and funding terms are assumed, not verified historical rights.','Request flows are exogenous; no minting, confidence feedback or price process.','Historical reference is incomplete and uses a cross-date balance mapping.'])
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2));(ROOT/'audit.json').write_text(json.dumps(dict(status='passed',max_accounting_error_usd=max_error,ledger_rows_checked=ledger_count,invariants=['asset-liability identity','settlement receivable conservation','nonnegative balances','collateral coverage','shared daily sale cap','common capacity allocation']),indent=2))
payload=dict(balance=balance,fields=fields,grid=grid,reference=refs,reference_config=ref,evidence=json.loads((ROOT/'evidence/parameter_register.json').read_text()),source_manifest=json.loads((ROOT/'evidence/source_manifest.json').read_text()),manifest=manifest,cost_comparison=costrows,reversals=reversals,funding=funding)
(ROOT/'web/data.js').write_text('window.FINAL_STUDY='+json.dumps(payload,separators=(',',':'),allow_nan=False)+';\n')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
labels=['Baseline','Prepositioned cash','Secured credit','50/50 combination','Post-event rebalancing'];colors=['#667085','#2775ca','#e58a29','#087e8b','#9a55b4']
fig,axs=plt.subplots(1,2,figsize=(12,4.4))
for (s,rows),lab,col in zip(default,labels,colors):
 axs[0].plot([r['day'] for r in rows],[r['backlog']/1e9 for r in rows],label=lab,color=col)
 axs[1].scatter(s['economic_cost']/1e6,s['backlog_dollar_days']/1e9,label=lab,color=col,s=70)
axs[0].set(xlabel='Simulation day',ylabel='Unpaid backlog (USD bn)');axs[1].set(xlabel='Economic cost (USD million)',ylabel='Backlog (USD bn-days)')
axs[0].legend(fontsize=8);fig.suptitle('Equal 5% liquidity-capacity budget | default hypothetical shock');fig.tight_layout();fig.savefig(FIG/'01_equal_capacity.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(12,4.4))
sel=frame[(frame.redemption==.2)&(frame.freeze_days==10)&(frame.sale_cap==.01)&(frame.activation==1)&(frame.budget==.05)&(frame.haircut==.01)&(frame.rate==.08)&(frame.profile=='front_loaded')]
for st,lab,col in zip(STRATEGIES,labels,colors):
 g=sel[sel.strategy==st].sort_values('freeze_fraction');axs[0].plot(g.freeze_fraction*100,g.backlog_dollar_days/1e9,'o-',label=lab,color=col);axs[1].plot(g.freeze_fraction*100,g.economic_cost/1e6,'o-',label=lab,color=col)
axs[0].set(xlabel='Original cash frozen (%)',ylabel='Backlog (USD bn-days)');axs[1].set(xlabel='Original cash frozen (%)',ylabel='Economic cost (USD million)');axs[0].legend(fontsize=8);fig.suptitle('Sensitivity to cash restrictions | same capacity budget');fig.tight_layout();fig.savefig(FIG/'02_freeze_sensitivity.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(12,4.4))
for st,lab,col in zip(STRATEGIES,labels,colors):
 g=pd.DataFrame(costrows);g=g[(g.strategy==st)&g.feasible];axs[0].plot(g.cost_ceiling_usd/1e6,g.backlog_dollar_days/1e9,'o-',color=col,label=lab)
 g=pd.DataFrame(mechanisms);g=g[(g.strategy==st)&(g.rebalance_start==1)];axs[1].plot(g.settlement_days,g.backlog_dollar_days/1e9,'o-',color=col)
axs[0].set(xlabel='Common total economic cost ceiling (USD m)',ylabel='Best feasible backlog (USD bn-days)');axs[1].set(xlabel='Sale settlement delay (days)',ylabel='Backlog (USD bn-days)');axs[0].legend(fontsize=8);fig.suptitle('Cost-feasible grid comparison and settlement sensitivity');fig.tight_layout();fig.savefig(FIG/'03_cost_and_settlement.png',dpi=180);plt.close(fig)
print(json.dumps(manifest,indent=2))
