import json,csv,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from model import Config
from dataclasses import asdict
balance=json.loads((ROOT.parent/'demo/evidence/balance.json').read_text())
(ROOT/'configs/balance.json').write_text(json.dumps(balance,indent=2))
manifest=json.loads((ROOT/'evidence/source_manifest.json').read_text());sources={s['source_id']:s for s in manifest}
records=[]
def add(parameter,value,unit,status,source,meaning,limitation):
 s=sources.get(source,{})
 records.append(dict(parameter=parameter,value=value,unit=unit,status=status,source_id=source,url=s.get('url',balance['source_url'] if source=='feb_attestation' else ''),publication=s.get('displayed_publication',balance['signature_date'] if source=='feb_attestation' else ''),retrieved_utc=s.get('retrieved_utc',''),sha256=s.get('sha256',balance['source_sha256'] if source=='feb_attestation' else ''),meaning=meaning,limitation=limitation))
add('SVB restricted deposit',3.3e9,'USD','official_disclosure','circle_march12','Amount reported at SVB','Not 60% of cash; rounded public disclosure')
add('Contemporaneous cash',9.7e9,'USD','official_disclosure','circle_march12','Rounded cash amount discussed in March announcement','Different date from February balance used in model')
add('Contemporaneous Treasuries',32.4e9,'USD','official_disclosure','circle_march12','Rounded short-dated Treasury exposure','Fund look-through does not establish direct sale or pledge authority')
add('Restricted fraction of contemporaneous cash',3.3/9.7,'fraction','derived','circle_march12','3.3 / 9.7 = 34.02%','Do not substitute for share of total reserves')
add('Model frozen fraction',3.3e9/balance['cash'],'fraction','cross_date_mapping','circle_march12','Restrict exactly USD 3.3bn in the February model balance','30.61% is a hybrid mapping, not observed March cash fraction')
add('Deposit availability','2023-03-13','date','official_announcement','joint_statement','Bank deposits accessible Monday','Does not establish exact intraday transfer arrival for Circle')
add('Gross processed redemptions',3.8e9,'USD','official_retrospective_corroboration','fed_retrospective','Processed March 13–15; original Circle post now redirects','Processed flow is not a request-arrival series or full crisis total')
add('Minted amount',.8e9,'USD','official_retrospective_corroboration','fed_retrospective','Minted March 13–15','Excluded from redemption-only reference; no claim of exact historical replay')
add('Net processed redemptions',3.0e9,'USD','derived','fed_retrospective','3.8bn redemptions minus 0.8bn mints','Do not confuse with gross requests')
add('February cash',balance['cash'],'USD','prior_verified_snapshot','feb_attestation','Gross cash plus settlement adjustment','Report signed after crisis; settlement assumed cleared')
add('Fund redemption timing','unresolved','days','historical_terms_unverified','fund_current_prospectus','Current prospectus archived for context only','Current terms cannot validate March 2023 timing; settlement tested at 0, 1, 2 days')
add('Credit rate / collateral / availability','8% / 110% / hypothetical','policy','assumption','','Model financing terms','No verified executed historical facility; no direct central-bank access assumed')
add('Request timing','front_loaded / uniform / reference bounds','profile','assumption','','Alternative request-arrival paths','No verified daily request log; do not calibrate arrivals from processed volumes')
add('Fund access mechanism','Fund-share redemption; not direct control of underlying securities','mechanism','later_filing_context','circle_sec_2024','2024 filing describes redeeming fund shares to replenish cash and no control of underlying fund decisions','Later disclosure does not certify March 2023 cutoffs, settlement or pledge rights. Direct archive returned HTTP 403; page text checked through web retrieval.')
add('Hourly flow availability','Chart description only; no request log','coverage','official_retrospective_corroboration','fed_accessible','Accessible page describes net issuance movements','Net issuance is not gross redemption requests; no numerical arrival series imported')
add('Debt repayment and maturity','Surplus sweep; day 30 maturity; optional one-time rollover','policy','assumption','','Interest paid before principal; collateral released as principal falls','Hypothetical contract, not an executed historical loan. Rollover requires paid interest and adequate collateral.')
add('Resolution rule','Suspend new payments, credit draws and sales following default','policy','assumption','','Retain assets, pending settlements, outstanding claims and simple interest','Reserve-pool shortfall is not a finding of issuer legal bankruptcy; no legal recovery waterfall modelled')
(ROOT/'evidence/parameter_register.json').write_text(json.dumps(records,indent=2))
with (ROOT/'evidence/parameter_register.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
hyp={'kind':'hypothetical_stress','description':'Equal liquidity-capacity budget; all shocks and funding terms assumed','default':asdict(Config()),'axes':{'redemption':[.1,.2,.4],'freeze_fraction':[0,.3,.6,.9],'freeze_days':[3,10,30],'sale_cap':[.001,.01],'activation':[1,5],'budget':[.02,.05,.10],'haircut':[.005,.01],'rate':[.04,.08],'profile':['front_loaded','uniform']}}
(ROOT/'configs/hypothetical_stress.json').write_text(json.dumps(hyp,indent=2))
ref={'kind':'evidence_informed_historical_reference','name':'SVB–USDC partial reference, not historical replay','day_1':'2023-03-11','config':asdict(Config(redemption=3.8e9/balance['stablecoin_liabilities'],freeze_fraction=3.3e9/balance['cash'],freeze_days=2,payment_open_day=3,sale_open_day=3,profile='weekend_requests')),'arrival_bounds':['weekend_requests','business_requests'],'explicit_assumptions':['February reserve snapshot combined with March restricted amount','3.8bn processed gross flow anchors a synthetic request total, not observed requests','Minting inflows excluded','Daily cash arrival, operational gate and settlement timing are approximations','All strategy and credit settings remain hypothetical','This reference retains deposit access restored by public intervention; no_intervention means no additional modelled issuer measure, not no historical government action']}
(ROOT/'configs/historical_reference.json').write_text(json.dumps(ref,indent=2))
print(f'{len(records)} parameter records; separate reference and hypothetical configurations')
