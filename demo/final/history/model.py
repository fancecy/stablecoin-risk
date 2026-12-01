"""Aggregate historical payment-feasibility validator, not a price model.
Separate from the intervention engine: includes minting and a payment throughput
ceiling. No actual historical intervention or request path is inferred.
"""
def run(event, parameters, nuisance):
    rate,sale_fraction,lag,haircut=parameters
    H=event['horizon'];L0=event['token_liabilities'];total_L=event['total_liabilities']
    cash=event['cash']*nuisance['cash_access']
    restricted=event['restricted_cash'];cash-=restricted
    inaccessible=event['cash']*(1-nuisance['cash_access'])
    liquid=event['treasury']+event.get('mmf',0)*nuisance['mmf_access']
    fixed=event['total_assets']-event['cash']-liquid
    initial_liquid=liquid;initial_equity=event['total_assets']-total_L
    paid=requested=minted=losses=0.;pending=[];rows=[];stopped=False
    weights=nuisance['arrivals'];mint_weights=event['mint_weights']
    assert len(weights)==H and abs(sum(weights)-1)<1e-10
    for day in range(1,H+1):
        cash+=sum(v for d,v in pending if d<=day);pending=[(d,v) for d,v in pending if d>day]
        if day==event['release_day']:cash+=restricted;restricted=0
        mint=event['mint_total']*nuisance['mint_include']*mint_weights[day-1]
        cash+=mint;minted+=mint;total_L+=mint
        requested+=event['requests_total']*weights[day-1]
        due=requested-paid;is_open=day in nuisance['open_days']
        sold=0.
        if not stopped and is_open:
            # Current requests only; pending settlements are not sold a second time.
            sold=min(liquid,initial_liquid*sale_fraction,max(0.,due-cash-sum(v for _,v in pending))/(1-haircut))
            liquid-=sold;losses+=sold*haircut;proceeds=sold*(1-haircut)
            if lag==0:cash+=proceeds
            elif proceeds:pending.append((day+lag,proceeds))
        payment=min(cash,due,L0*rate) if is_open and not stopped else 0.
        cash-=payment;paid+=payment;total_L-=payment
        assets=cash+restricted+inaccessible+liquid+fixed+sum(v for _,v in pending)
        equity=assets-total_L;error=equity-(initial_equity-losses)
        assert min(cash,liquid,total_L,requested-paid)>=-.001
        assert abs(error)<.001
        stopped=stopped or equity < -.001
        rows.append(dict(day=day,requested=requested,paid=paid,daily_paid=payment,minted=minted,backlog=requested-paid,cash=cash,liquid=liquid,restricted=restricted,inaccessible=inaccessible,fixed_assets=fixed,receivable=sum(v for _,v in pending),liabilities=total_L,equity=equity,accounting_error=error,stopped=stopped))
    # 99% represents 'substantially all', an explicitly chosen tolerance.
    return dict(paid=paid,paid_fraction=paid/event['requests_total'],endpoint_gap=event['requests_total']-paid,peak_backlog=max(x['backlog'] for x in rows),backlog_dollar_days=sum(x['backlog'] for x in rows),compatible=paid>=.99*event['requests_total'] and not stopped,compatible_100=paid>=event['requests_total']-.01 and not stopped,stopped=stopped,max_accounting_error=max(abs(x['accounting_error']) for x in rows)),rows
