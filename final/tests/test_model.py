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
  cfg=Config(settlement_days=0,budget=.04,repay_surplus=False,maturity_day=0,stop_on_negative_equity=False)
  for st in STRATEGIES[:-1]:
   share=.5 if st=='combined' else 1
   old_s,_=old(Balance('test','USDC',10,90,99),Scenario(.2,.6,10,0,.01,.01),st,
      {'cash_buffer_target_fraction_of_liabilities':10/99+.04*share,'credit_limit_fraction_of_initial_liabilities':.04*share})
   new,_=simulate(B,cfg,st)
   self.assertAlmostEqual(new['peak_backlog'],old_s['peak_unpaid_redemptions'])
   self.assertAlmostEqual(new['economic_cost'],old_s['total_economic_cost'])
class FundingTests(unittest.TestCase):
 def test_repayment_and_interest_conservation(self):
  s,p=simulate(B,Config(redemption=.05,freeze_fraction=1,freeze_days=5,budget=.2,haircut=0),'credit_line')
  self.assertGreater(s['principal_repaid'],0)
  self.assertAlmostEqual(sum(r['credit_drawn'] for r in p)-s['principal_repaid'],p[-1]['principal'])
  self.assertAlmostEqual(s['interest_cost']-s['interest_paid'],p[-1]['interest'])
  self.assertEqual(p[-1]['collateral'],0)
 def test_maturity_default_and_claims_preserved(self):
  s,p=simulate(B,Config(redemption=.5,freeze_fraction=1,freeze_days=30,sale_cap=0,budget=.3,maturity_day=3),'credit_line')
  self.assertEqual(s['default_reason'],'unpaid_maturity');self.assertEqual(s['default_day'],3)
  self.assertGreater(s['debt'],0)
  self.assertTrue(all(r['paid']==0 and r['credit_drawn']==0 and r['treasury_sold']==0 for r in p[3:]))
 def test_one_rollover_only(self):
  s,p=simulate(B,Config(redemption=.5,freeze_fraction=1,freeze_days=30,sale_cap=0,budget=.3,maturity_day=3,refinance_days=2,rate=0,refinance_rate=0),'credit_line')
  self.assertTrue(s['refinanced']);self.assertEqual(s['default_day'],5)
 def test_negative_equity_halts_next_day(self):
  s,p=simulate(dict(cash=0,treasury=100,stablecoin_liabilities=100),Config(redemption=.2,haircut=.1,settlement_days=0),'no_intervention')
  self.assertEqual(s['default_reason'],'negative_reserve_equity')
  self.assertTrue(all(r['paid']==0 and r['treasury_sold']==0 for r in p[1:]))
 def test_collateral_call(self):
  s,p=simulate(B,Config(redemption=.9,budget=.8,freeze_fraction=1,freeze_days=30,sale_cap=0,collateral_step_day=3,collateral_after=5),'credit_line')
  self.assertEqual(s['default_reason'],'collateral_shortfall')
 def test_no_pledge_right_no_borrowing(self):
  s,p=simulate(B,Config(redemption=.8,pledge_allowed=False),'credit_line')
  self.assertEqual(sum(r['credit_drawn'] for r in p),0)
 def test_positive_rate_rollover_and_new_rate(self):
  cfg=Config(redemption=.2,freeze_fraction=1,freeze_days=5,sale_cap=0,budget=.3,maturity_day=7,refinance_days=5,repay_surplus=False)
  s,p=simulate(B,cfg,'credit_line')
  self.assertTrue(s['refinanced']);self.assertEqual(s['default_day'],12)
  self.assertAlmostEqual(p[7]['interest_accrued'],p[6]['principal']*cfg.refinance_rate/365)
 def test_unpaid_interest_prevents_rollover(self):
  s,p=simulate(B,Config(redemption=.5,freeze_fraction=1,freeze_days=30,sale_cap=0,budget=.3,maturity_day=3,refinance_days=10),'credit_line')
  self.assertFalse(s['refinanced']);self.assertEqual(s['default_reason'],'unpaid_maturity')
if __name__=='__main__':unittest.main()
