import unittest,json
from pathlib import Path
from model import run
R=Path(__file__).parent
class HistoryChecks(unittest.TestCase):
 def setUp(self):
  self.events=json.loads((R/'events.json').read_text());self.p=json.loads((R/'protocol.json').read_text())
 def test_usdc_capacity_bound(self):
  e=self.events[0];n=self.p['circle_nuisance'][0]
  s,_=run(e,(.02,.1,0,0),n)
  self.assertFalse(s['compatible']);self.assertAlmostEqual(s['paid'],3*.02*e['token_liabilities'],places=4)
 def test_no_sales_cash_bound(self):
  e=self.events[1];n=self.p['tether_nuisance'][0]
  s,_=run(e,(.1,0,0,0),n)
  self.assertAlmostEqual(s['paid'],e['cash']*n['cash_access'],places=4)
 def test_mints_increase_cash_and_liabilities(self):
  e=self.events[0];n=self.p['circle_nuisance'][1]
  _,rows=run(e,(.1,0,0,0),n)
  self.assertAlmostEqual(rows[-1]['minted'],.8e9,places=3)
  self.assertAlmostEqual(rows[-1]['liabilities'],e['total_liabilities']+.8e9-rows[-1]['paid'],places=3)
 def test_weekend_closure(self):
  _,rows=run(self.events[0],(.1,.1,0,0),self.p['circle_nuisance'][0])
  self.assertEqual(rows[0]['paid']+rows[1]['paid'],0)
 def test_transfer_counts_and_no_refitting(self):
  import pandas as pd
  d=pd.read_csv(R/'results/historical_runs.csv');t=pd.read_csv(R/'results/parameter_transfer.csv')
  for _,row in t.iterrows():
   a=d[(d.parameter_id==row.parameter_id)&(d.event=='USDC_SVB_2023')]
   b=d[(d.parameter_id==row.parameter_id)&(d.event=='USDT_May_2022')]
   self.assertEqual(bool(row.retained_from_usdc),bool(a.compatible.all()))
   self.assertEqual(row.tether_compatible_variants,b.compatible.sum())
   for field in self.p['axes']:self.assertEqual(d[d.parameter_id==row.parameter_id][field].nunique(),1)
if __name__=='__main__':unittest.main()
