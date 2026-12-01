import json,unittest
from pathlib import Path
import pandas as pd
from model import run
R=Path(__file__).parent
class SupplementalChecks(unittest.TestCase):
 def test_two_day_capacity_bound(self):
  p=json.loads((R/'supplement_protocol.json').read_text());e=p['events'][0];n=p['variants_48h'][0]
  s,_=run(e,(.03,.1,0,0),n)
  self.assertFalse(s['compatible_100'])
  self.assertLessEqual(s['paid'],2*.03*e['token_liabilities']+.01)
 def test_no_settlement_before_window_end(self):
  p=json.loads((R/'supplement_protocol.json').read_text());e=p['events'][0];n=p['variants_48h'][0]
  s,_=run(e,(.1,.1,2,0),n)
  self.assertAlmostEqual(s['paid'],e['cash']*n['cash_access'],places=4)
 def test_same_parameter_grid_and_counts(self):
  d=pd.read_csv(R/'results/supplement_runs.csv');old=pd.read_csv(R/'results/parameter_transfer.csv');t=pd.read_csv(R/'results/supplement_transfer.csv');p=json.loads((R/'protocol.json').read_text())
  for _,row in old.iterrows():
   x=d[d.parameter_id==row.parameter_id]
   for field in p['axes']:self.assertTrue((abs(x[field]-row[field])<1e-12).all())
   a=x[x.event=='USDT_48h_supplement'];r=t[t.parameter_id==row.parameter_id].iloc[0]
   self.assertEqual(bool(r.USDT_48h_supplement_all),bool(a.compatible_100.all()))
 def test_no_double_counted_cohorts(self):
  p=json.loads((R/'supplement_protocol.json').read_text());self.assertEqual([x['requests_total'] for x in p['events']],[7e9,.3e9])
 def test_cash_headroom(self):
  m=json.loads((R/'supplement_summary.json').read_text());self.assertAlmostEqual(m['reported_circle_cash']-m['reported_restricted_cash']-m['processed_circle_cohort'],m['cash_headroom'])
if __name__=='__main__':unittest.main()
