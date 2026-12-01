"""Independent checks of generated experiment tables and packaged links."""
import csv,json,math,re,sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
m=json.loads((ROOT/'manifest.json').read_text());d=pd.read_csv(ROOT/'results/robustness_results.csv')
assert len(d)==m['robustness_runs'] and d.scenario_id.nunique()==m['robustness_configurations']
assert (d.groupby('scenario_id').size()==5).all()
assert ((d.prepositioned+d.credit_limit)<=d.budget_usd+.01).all()
assert (d.proactive_net<=d.budget_usd+.01).all()
assert (d.max_accounting_error<.0001).all()
assert (d.debt>=0).all() and (d.terminal_backlog>=0).all()
for _,g in d.groupby('scenario_id'):
 assert g.budget.nunique()==1
 c=g[g.strategy=='combined'].iloc[0]
 assert math.isclose(c.prepositioned,c.credit_limit)
base=d[d.strategy=='no_intervention'].set_index('scenario_id')
for _,r in d.iterrows():
 assert abs(r.backlog_dollar_days_avoided-(base.loc[r.scenario_id].backlog_dollar_days-r.backlog_dollar_days))<.01
cand=pd.read_csv(ROOT/'results/cost_budget_candidates.csv');co=pd.read_csv(ROOT/'results/equal_cost_comparison.csv')
for _,r in co.iterrows():
 valid=cand[(cand.strategy==r.strategy)&cand.viable_throughout&(cand.economic_cost<=r.cost_ceiling_usd)]
 assert bool(r.feasible)==(len(valid)>0)
 if len(valid):assert abs(r.backlog_dollar_days-valid.backlog_dollar_days.min())<.01
rev=pd.read_csv(ROOT/'results/ranking_reversals.csv')
assert (rev.a_better+rev.b_better+rev.ties==rev.eligible_scenarios).all()
for p in (ROOT.parent/'demo/final').glob('*.html'):
 for target in re.findall(r'(?:href|src)="([^\"]+)"',p.read_text()):
  if target.startswith(('http','#','mailto:','data:')):continue
  assert (p.parent/target.split('#')[0].split('?')[0]).exists(),(p,target)
print('PASS: capacity allocations, full grids, relative costs/benefits, feasible cost minima, rank counts and local page links')
