# Final post-depeg stress experiments

The midterm model is preserved. The final extension is in `model.py`; all responses are conditional simulations, not price forecasts or causal estimates.

## Reproduce

From the repository root, with Python 3.10+:

```sh
python -m pip install -r final/requirements.txt
python -m unittest discover -s final/tests -v
python final/scripts/run_experiments.py
python final/scripts/build_report.py
python final/scripts/package_demo.py
```

`configs/` and `evidence/` are frozen inputs for reproducibility. `prepare_configs.py` recreates them from the checked balance and source manifest. `fetch_evidence.py` is optional and performs new network retrievals; it changes retrieval hashes and must not be mistaken for reproducing an original historical vintage.

Open `demo/final/index.html` or serve the repository's `demo` folder. The final page is entirely English. `RESULTS_ZH.txt` explains the results and caveats in Chinese.

## Model changes

- Uniform capacity budget B; combination uses half for prepositioned cash and half for committed credit.
- An additional strategy rebalances reserves after the shock, with a finite activation window, limited total proactive conversion, the same sale cap as reactive liquidation, haircut, and settlement receivables.
- Sale proceeds are unavailable until settlement. Credit can bridge unsettled proceeds. Receivables remain assets but cannot be pledged in this simplified model.
- Costs include asset-sale losses, financing, commitment fees, a 30-day prepositioning opportunity charge, and a retained-cash carry proxy for rebalancing. This is a declared accounting convention, not an estimated return model.
- Surplus cash pays accrued interest then principal. Credit is revolving before maturity; principal repayment releases collateral. Default maturity is day 30. One optional rollover at 12% is permitted only with paid interest and adequate collateral.
- Negative reserve equity, unpaid maturity or unmet collateral calls stop new payments, credit draws and sales. Pending proceeds, deposit releases, debt and interest survive. This is a conservative model convention, not a legal bankruptcy or recovery waterfall. Rankings exclude all such paths.
- The 120 funding checks vary maturity, rollover permission, collateral tightening and pledge permission. See results/funding_resolution_sensitivity.csv and funding_before_after.csv.

## Evidence limits

The historical reference uses February reserve amounts and March restricted deposits (cross-date mapping), with two assumed arrival profiles. USD 3.8bn is a reported processed gross redemption amount, not a request log; USD 0.8bn minting is excluded. Weekend gates and one-day fund settlement are approximations. Baseline retains the historically announced deposit release; it is not a counterfactual without government intervention. Current prospectus terms do not certify 2023 permissions. All proposed credit facilities are hypothetical.

## Results

- `results/robustness_results.csv`: all joint parameter combinations and five strategies.
- `results/solvent_rankings.csv` and `ranking_reversals.csv`: descriptive rankings on jointly solvent paths; not probabilities.
- `results/equal_cost_comparison.csv`: feasible budgets under common total-cost ceilings, default shock only.
- `results/cost_budget_candidates.csv`: full predefined capacity search, including infeasible alternatives.
- `results/mechanism_sensitivity.csv`: settlement delay and rebalancing activation checks.
- `results/default_daily_paths.csv`, `historical_reference_paths.csv`: complete saved case ledgers. Other ledgers are reproducible from configs/model; aggregate audit counts are not independent historical observations.
- `manifest.json`, `audit.json`: hashes, experimental dimensions and accounting checks.

The original midterm default has instantaneous settlement and unequal resource allocations. It must not be compared directly with this final default without acknowledging those changes.

Historical aggregate calibration and external checks (2026-12-01)

Run `python final/history/run.py`, then `python final/history/build.py`, followed by the report and packaging scripts. The separate historical validator includes minting and a payment throughput ceiling; it does not refit the intervention engine or validate its policy rankings. USDC filters shared parameter sets; Tether is a retrospective external case, not a blind test. Full evidence, protocol, failed cases and daily ledgers live in final/history.

Chart refresh: after `python final/history/supplement.py`, run `python final/history/plot_evidence_update.py` to regenerate the presentation-quality comparison (PNG, SVG and PDF). Counts are unchanged.
