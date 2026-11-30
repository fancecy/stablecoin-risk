import unittest,sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import *
B=dict(cash=10.,treasury=90.,stablecoin_liabilities=99.)
class ModelTests(unittest.TestCase):
 def test_no_shock(self):
  s,p=simulate(B,Config(redemption=0), 'no_intervention');self.assertEqual(s['economic_cost'],0);self.assertEqual(s['peak_backlog'],0)
 def test_budgets(self):
  for st in STRATEGIES:
   s,p=simulate(B,Config(redemption=.5),st)
   self.assertLessEqual(s['prepositioned']+s['credit_limit'],s['budget_usd']+1e-8)
   self.assertLessEqual(s['proactive_net'],s['budget_usd']+1e-8)
 def test_rebalance_not_free_cash(self):
  s,p=simulate(B,Config(redemption=0,budget=.05), 'reserve_rebalancing')
  self.assertEqual(s['prepositioned'],0);self.assertEqual(p[0]['cash'],4.)
  self.assertGreater(p[0]['proactive_sale'],0);self.assertGreater(p[0]['settlement_receivable'],0)
  self.assertGreater(s['economic_cost'],0)
 def test_shared_cap(self):
  for st in STRATEGIES:
   s,p=simulate(B,Config(redemption=.5,sale_cap=.01),st)
   for r in p:self.assertLessEqual(r['proactive_sale']+r['reactive_sale'],.9+1e-8)
 def test_zero_budget_equivalence(self):
  cfg=Config(budget=0);base=simulate(B,cfg,'no_intervention')[1]
  for st in STRATEGIES:self.assertEqual(base,simulate(B,cfg,st)[1])
 def test_frozen_release(self):
  s,p=simulate(B,Config(redemption=0,freeze_fraction=1,freeze_days=2),'no_intervention')
  self.assertEqual(p[1]['cash'],0);self.assertEqual(p[2]['cash'],10)
 def test_closed_payments(self):
  for st in STRATEGIES:
   s,p=simulate(B,Config(payment_open_day=3),st);self.assertEqual(p[0]['paid']+p[1]['paid'],0)
 def test_settlement_delay(self):
  s,p=simulate(B,Config(redemption=.8,settlement_days=2,freeze_fraction=1),'no_intervention')
  self.assertEqual(p[0]['paid']+p[1]['paid'],0);self.assertGreater(p[2]['paid'],0)
 def test_accounting(self):
  for st in STRATEGIES:
   s,p=simulate(B,Config(redemption=.9,freeze_fraction=1,budget=.3),st)
   for r in p:
    self.assertAlmostEqual(r['assets']-r['liabilities']-r['debt'],r['equity'])
    self.assertAlmostEqual(r['backlog'],r['cumulative_requests']-r['cumulative_paid'])
    self.assertLessEqual(r['collateral'],r['treasury']+1e-8)
 def test_invalid(self):
  for cfg in (Config(haircut=1),Config(budget=-.1),Config(settlement_days=-1),Config(collateral=.9)):
   with self.assertRaises(ValueError):simulate(B,cfg,'no_intervention')
 def test_rebalance_window(self):
  s,p=simulate(B,Config(redemption=0,rebalance_start=3,rebalance_end=4),'reserve_rebalancing')
  self.assertTrue(all(r['proactive_sale']==0 for r in p if r['day'] not in (3,4)))
 def test_day_zero_regression(self):
  # Same budget allocation, immediate settlement: original midterm model equivalence.
  sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'midterm'))
  from stablecoin_risk.stress import Balance,Scenario,simulate as old
  cfg=Config(settlement_days=0,budget=.04)
  for st in STRATEGIES[:-1]:
   share=.5 if st=='combined' else 1
   old_s,_=old(Balance('test','USDC',10,90,99),Scenario(.2,.6,10,0,.01,.01),st,
      {'cash_buffer_target_fraction_of_liabilities':10/99+.04*share,'credit_limit_fraction_of_initial_liabilities':.04*share})
   new,_=simulate(B,cfg,st)
   self.assertAlmostEqual(new['peak_backlog'],old_s['peak_unpaid_redemptions'])
   self.assertAlmostEqual(new['economic_cost'],old_s['total_economic_cost'])
if __name__=='__main__':unittest.main()
