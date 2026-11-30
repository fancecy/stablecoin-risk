"""Conditional post-depeg cash-flow experiment. No fitted price or demand model.
Funding budgets are capacity constraints, not equal economic costs. Rebalancing
converts existing unpledged assets under the SAME daily sale cap as reactive sales.
"""
from dataclasses import dataclass, asdict
import math

STRATEGIES=('no_intervention','cash_buffer','credit_line','combined','reserve_rebalancing')

@dataclass(frozen=True)
class Config:
    redemption:float=.20
    freeze_fraction:float=.60
    freeze_days:int=10
    sale_cap:float=.01
    activation:int=1
    budget:float=.05
    haircut:float=.01
    rate:float=.08
    fee_rate:float=.005
    opportunity_spread:float=.04
    collateral:float=1.10
    settlement_days:int=1
    rebalance_start:int=1
    rebalance_end:int=5
    payment_open_day:int=1
    sale_open_day:int=1
    horizon:int=30
    profile:str='front_loaded'
    def validate(self):
        for k in ('redemption','freeze_fraction','sale_cap','budget','haircut'):
            v=getattr(self,k)
            if not math.isfinite(v) or not 0<=v<=1:raise ValueError(k)
        if self.haircut>=1:raise ValueError('haircut')
        for k in ('rate','fee_rate','opportunity_spread','collateral'):
            if not math.isfinite(getattr(self,k)) or getattr(self,k)<0:raise ValueError(k)
        if self.collateral<1:raise ValueError('collateral')
        for k in ('freeze_days','settlement_days','activation','rebalance_start','rebalance_end','payment_open_day','sale_open_day','horizon'):
            v=getattr(self,k)
            if not isinstance(v,int) or v<(0 if k in ('freeze_days','settlement_days') else 1):raise ValueError(k)
        if self.rebalance_end<self.rebalance_start:raise ValueError('rebalance window')

PROFILES={'front_loaded':(.4,.25,.15,.1,.1),'uniform':(.2,)*5,
          'weekend_requests':(.5,.5),'business_requests':(0,0,1/3,1/3,1/3)}

def simulate(balance,cfg,strategy):
    cfg.validate()
    if strategy not in STRATEGIES:raise ValueError(strategy)
    weights=PROFILES[cfg.profile]
    if cfg.horizon<len(weights):raise ValueError('horizon shorter than request schedule')
    C,T,L0=(float(balance[k]) for k in ('cash','treasury','stablecoin_liabilities'))
    if not all(math.isfinite(v) and v>=0 for v in (C,T,L0)) or L0<=0:raise ValueError('balance')
    initial_equity=C+T-L0;B=cfg.budget*L0
    pre=B if strategy=='cash_buffer' else B/2 if strategy=='combined' else 0.
    pre=min(pre,T);credit_limit=B if strategy=='credit_line' else B/2 if strategy=='combined' else 0.
    # No external equity is injected. Additional buffer is outside the frozen bank.
    C+=pre;T-=pre
    fee=credit_limit*cfg.fee_rate*cfg.horizon/365
    if fee>C:raise ValueError('unfunded commitment fee')
    C-=fee;blocked=min(C,balance['cash']*cfg.freeze_fraction);C-=blocked
    opportunity=pre*cfg.opportunity_spread*30/365
    principal=interest=losses=requests=paid_total=proactive_net=0.
    pending=[];rows=[];first_negative=None;tol=max(.01,L0*1e-12)
    for day in range(1,cfg.horizon+1):
        settled=sum(v for d,v in pending if d<=day);pending=[(d,v) for d,v in pending if d>day];C+=settled
        release=blocked if day>cfg.freeze_days else 0.;C+=release;blocked-=release
        request=L0*cfg.redemption*(weights[day-1] if day<=len(weights) else 0.)
        requests+=request;due=requests-paid_total
        available_gap=max(0.,due-C)  # credit can bridge asset proceeds still in settlement
        draw=min(available_gap,max(0.,credit_limit-principal),max(0.,T/cfg.collateral-principal)) if day>=cfg.activation else 0.
        C+=draw;principal+=draw
        unpledged=max(0.,T-cfg.collateral*principal)
        cap=balance['treasury']*cfg.sale_cap if day>=cfg.sale_open_day else 0.
        reactive=min(unpledged,cap,max(0.,due-C-sum(v for d,v in pending))/(1-cfg.haircut))
        extra=0.
        if strategy=='reserve_rebalancing' and cfg.rebalance_start<=day<=cfg.rebalance_end:
            # End-of-settlement target above current requests, never uses future requests.
            target_need=max(0.,B+due-C-sum(v for d,v in pending)-reactive*(1-cfg.haircut))
            extra=min(max(0.,unpledged-reactive),max(0.,cap-reactive),
                      max(0.,B-proactive_net)/(1-cfg.haircut),target_need/(1-cfg.haircut))
        sold=reactive+extra;T-=sold;proceeds=sold*(1-cfg.haircut);loss=sold-proceeds;losses+=loss
        proactive_net+=extra*(1-cfg.haircut)
        if cfg.settlement_days==0:C+=proceeds
        elif proceeds:pending.append((day+cfg.settlement_days,proceeds))
        paid=min(C,due) if day>=cfg.payment_open_day else 0.;C-=paid;paid_total+=paid
        interest+=principal*cfg.rate/365
        # Incremental cash carry for rebalancing; total added cash may be spent.
        if strategy=='reserve_rebalancing':opportunity+=min(C,proactive_net)*cfg.opportunity_spread/365
        receivable=sum(v for d,v in pending);L=L0-paid_total;debt=principal+interest
        assets=C+blocked+T+receivable;equity=assets-L-debt;queue=requests-paid_total
        error=equity-(initial_equity-fee-losses-interest)
        assert abs(error)<=tol and min(C,blocked,T,L,queue,receivable)>=-tol
        assert principal*cfg.collateral<=T+tol and sold<=cap+tol
        assert pre+credit_limit<=B+tol and proactive_net<=B+tol
        if equity < -tol and first_negative is None:first_negative=day
        rows.append(dict(day=day,new_requests=request,cumulative_requests=requests,paid=paid,cumulative_paid=paid_total,
            backlog=queue,cash=C,frozen_cash=blocked,treasury=T,settlement_receivable=receivable,
            treasury_sold=sold,reactive_sale=reactive,proactive_sale=extra,settled=settled,credit_drawn=draw,
            principal=principal,interest=interest,debt=debt,liabilities=L,assets=assets,equity=equity,
            collateral=principal*cfg.collateral,accounting_error=error,post_negative_equity=first_negative is not None))
    last_request=max((i+1 for i,w in enumerate(weights) if w>0),default=0) if cfg.redemption else 0
    # Require backlog to stay clear through the end of the horizon.
    clear=next((r['day'] for i,r in enumerate(rows) if r['day']>=last_request and all(x['backlog']<=tol for x in rows[i:])),None)
    summary=dict(**asdict(cfg),strategy=strategy,budget_usd=B,prepositioned=pre,credit_limit=credit_limit,proactive_net=proactive_net,
        peak_backlog=max(r['backlog'] for r in rows),backlog_days=sum(r['backlog']>tol for r in rows),
        backlog_dollar_days=sum(r['backlog'] for r in rows),terminal_backlog=rows[-1]['backlog'],
        clearance_day=clear,never_backlogged=all(r['backlog']<=tol for r in rows),debt=rows[-1]['debt'],
        liquidation_loss=losses,interest_cost=interest,commitment_fee=fee,opportunity_cost=opportunity,
        economic_cost=losses+interest+fee+opportunity,ending_equity=rows[-1]['equity'],
        first_negative_equity_day=first_negative,solvent_throughout=first_negative is None,
        max_accounting_error=max(abs(r['accounting_error']) for r in rows))
    return summary,rows

def compare(balance,cfg):
    runs=[simulate(balance,cfg,s) for s in STRATEGIES];base=runs[0][0]
    for s,rows in runs:
        dc=s['economic_cost']-base['economic_cost'];benefit=base['backlog_dollar_days']-s['backlog_dollar_days']
        s.update(incremental_cost=dc,backlog_dollar_days_avoided=benefit,
                 avoided_dollar_days_per_extra_dollar=benefit/dc if dc>1e-6 else None,
                 cost_relation='lower_cost' if dc < -1e-6 else 'higher_cost' if dc>1e-6 else 'equal_cost')
    return runs
