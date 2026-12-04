# Final research deliverables

Published 4 December 2026. Research results and figures are from the verified 1 December 2026 delivery; this publication does not add new experiments.

- [Final Chinese report with English abstract](Stablecoin_Final_Report_ZH.docx)
- [English presentation with Chinese and English speaker notes](Stablecoin_Final_EN.pptx)
- [Separate bilingual speaker notes](Speaker_Notes_ZH_EN.txt)
- [Searchable report text](Report_Text_ZH.txt)
- [Complete materials ZIP, including data, evidence, code, results, figures and offline demo](https://github.com/fancecy/stablecoin-risk/releases/tag/final-delivery-2026-12-04)
- [Online demo](https://fancecy.github.io/stablecoin-risk/)

## Current result locations

| Material | Repository location |
| --- | --- |
| Main model and assumptions | [final](../../final/) |
| Intervention comparison and robustness tables | [final/results](../../final/results/) |
| Current result figures | [final/figures](../../final/figures/) |
| Historical consistency checks and extra evidence | [final/history](../../final/history/) |
| Historical result tables | [final/history/results](../../final/history/results/) |
| Public sources, archived snapshots and field mappings | [final/evidence](../../final/evidence/) and [history/evidence](../../final/history/evidence/) |
| Updated horizontal comparison chart | [evidence_update.png](../../final/history/figures/evidence_update.png) |

## Main findings and limits

The project now focuses on post-depeg payment-capacity stress testing and intervention comparisons. Earlier prediction experiments are retained as research history, not a validated forecasting system.

In the default hypothetical shock, cash, credit and the 50/50 combination reduce peak backlog from about USD3.229bn to USD1.422bn. Credit has the lowest economic cost among the five default responses, while cash has slightly lower backlog dollar-days. Rankings depend on assumptions.

Historical aggregate screening retains 189 of 378 parameter sets using USDC evidence. Nine sets pass all tested Tether weekly variants; six pass all variants of both the weekly and additional 48-hour constraints. These are retrospective feasibility checks, not causal intervention validation, an exact historical replay or a market-price recovery model.

The full archive separates current results from earlier experiments. Its original Proposal attachment was unavailable at the known temporary path; this gap is recorded in its README. Dependencies, browser binaries, virtual environments and Git internals are excluded.
