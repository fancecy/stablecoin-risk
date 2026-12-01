import json,html,shutil
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parent;m=json.loads((R/'summary.json').read_text());t=pd.read_csv(R/'results/parameter_transfer.csv')
section=f'''<section id="historical-validation"><h2>Historical calibration and cross-event checks</h2>
<p class="lead">Partial calibration from aggregate observations, followed by a retrospective external-case check. This does not establish historical path accuracy or causal intervention effectiveness.</p>
<div class="scroll"><table><thead><tr><th>Role</th><th>Event</th><th>Observed constraint</th><th>Evidence boundary</th></tr></thead><tbody>
<tr><td>Calibration</td><td>USDC / SVB, March 2023</td><td>USD 3.8bn redeemed during March 13–15; USD 0.8bn minted; backlog largely cleared by March 15.</td><td>February balance mapped to March; total processed flow is used as a conditional request cohort, not a measured arrival log.</td></tr>
<tr><td>External check</td><td>USDT / May 2022 redemption stress</td><td>Issuer reports USD 10bn of requests fulfilled within one week.</td><td>March reserve snapshot; unspecified week; issuer self-report. Group token liabilities are a proxy, not a pure-USDT balance.</td></tr></tbody></table></div>
<h3>What was calibrated</h3><p>We screened {m['parameter_sets']} shared parameter sets for daily payment capacity, asset conversion capacity, settlement delay and sale haircut. USDC must meet the endpoint under both assumed arrival schedules, with and without the disclosed minting inflow. {m['retained_usdc']} sets remain. The lowest retained payment capacity on this discrete grid is 3% of initial token liabilities per open day. This is a grid boundary, not a point estimate of Circle's actual capacity; the data do not identify an upper bound or asset-sale speed.</p>
<h3>Transfer without retuning</h3><p>The retained sets are applied unchanged to Tether. Sixteen alternative assumptions cover arrival timing, cash accessibility, money-market fund access and payment calendars. Cash &amp; Bank Deposits includes deposits that may not be immediately withdrawable; 50% and 100% accessibility are sensitivity assumptions, not measured historical fractions. Eligible assets are Treasury bills plus money-market funds when accessible; other assets remain in the balance sheet but are not sold. Unknown Tether minting inflows and commercial-paper maturities are omitted, not established to be zero.</p>
<div class="scroll"><table><thead><tr><th>External-case result</th><th>Retained parameter sets</th><th>Meaning</th></tr></thead><tbody>
<tr><td>Compatible in all tested access / timing variants</td><td>{m['external_all_compatible']}</td><td>Survives this limited aggregate check; not proven historically correct.</td></tr>
<tr><td>Compatible only in some variants</td><td>{m['external_some_only']}</td><td>Conclusion depends on unobserved timing or liquidity access.</td></tr>
<tr><td>Incompatible in every tested variant</td><td>{m['external_none']}</td><td>The model assumptions and reference balance cannot jointly reproduce the reported endpoint.</td></tr></tbody></table></div>
<img src="history/figures/history_validation.png" alt="Calibration throughput constraint and external-event sensitivity to asset conversion capacity" style="width:100%;height:auto">
<p>The right panel fixes payment capacity at 3%, settlement at one day and haircut at 0.5%. Lines show the minimum, bands the full range across the tested cash-access and timing assumptions. Bands are not confidence intervals. The dashed line marks 99% paid. Counts are scenario-grid results, not probabilities.</p>
<h3>What this changes</h3><p>A single event does not validate a universal liquidity-conversion assumption. USDC's disclosed cohort is cash-covered after reopening, while Tether's larger cohort requires additional accessible liquidity under the mapped reserve balance. Failure on the second case can indicate missing asset access, outdated balances or timing assumptions; it does not disprove the issuer's disclosure. No intervention ranking has been validated across events.</p>
<p>The screen uses a 99% endpoint tolerance for “substantially all”; repeating with 100% leaves {m['retained_usdc_100']} USDC sets and {m['external_all_100']} sets compatible across all Tether variants. Since both outcomes were known before this retrospective analysis, this is not a blind out-of-sample test. Volumes are inputs, not predicted quantities.</p>
<p><a href="history/results/parameter_transfer.csv">Parameter transfer results</a> · <a href="history/results/historical_runs.csv">All {m['simulation_runs']:,} runs</a> · <a href="history/results/daily_ledgers.csv">Daily ledgers</a> · <a href="history/protocol.json">Protocol and assumptions</a> · <a href="history/summary.json">Audit summary</a></p>
<h3>Traceable evidence</h3><p><a href="https://tether.io/news/stress-tests-resiliency-and-bank-runs/">Tether redemption statement</a> · <a href="history/evidence/tether_reserves.pdf">Archived March 2022 reserve report</a> · <a href="https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html">Federal Reserve USDC retrospective</a> · <a href="history/evidence/manifest.json">Retrieval dates and hashes</a> · <a href="history/evidence/input_mapping.csv">Field-level source mapping</a></p>
<p>The Tether report is signed May 18, while its linking news page displays May 13. This inconsistency is recorded; no claim of pre-event public availability is made. The USD 10bn endpoint is an issuer statement, not an independently audited payment ledger.</p></section>'''
section=section.replace('</section>', (R/'supplement_section.html').read_text()+'</section>')
(R/'section.html').write_text(section)
p=R.parent/'web/index.html';s=p.read_text();start=s.find('<section id="historical-validation">')
if start>=0:s=s[:start]+s[s.index('</section>',start)+10:]
s=s.replace('<section id="evidence">',section+'\n<section id="evidence">');p.write_text(s)
zh=f'''历史校准与跨事件检验（2026-12-01）

完成范围：基于公开总量和截止时间的部分参数校准，以及USDT第二案例的回溯一致性检验。尚不能完成真实逐日历史路径验证或因果干预验证。

USDC校准：使用3月13日至15日38亿美元已处理赎回、8亿美元铸币以及截至15日积压基本清除的披露。38亿美元是用于条件性检验的请求批次规模，不是已知请求日志。使用2月储备快照，明确存在跨日期映射。筛选378组参数；考虑两种请求分布和是否纳入铸币后，保留189组。测试网格中最低保留日处理能力为初始token负债的3%；这是网格边界，不是真实处理能力的精确估计或统计置信区间。可用现金足够覆盖该批次，因此变现速度没有被USDC案例识别。

USDT外部案例：Tether于2022年5月31日称一周内完成100亿美元赎回。3月31日储备表已下载核对：现金及银行存款41.0049亿美元、美国国债391.9922亿美元、货币市场基金67.9815亿美元。报告覆盖集团及多种token，不是精确事件日USDT专属资产负债表。银行存款包含非即时可提取存款，不能全部自动视为即期现金。具体赎回周未披露；无独立银行到账流水。

迁移规则：USDC保留的共享参数不因Tether结果重调。第二案例另检验16种未观测时序和可用性假设。189组参数中：9组在所有测试假设下满足终点；54组只在部分假设下满足；126组均不满足。总计7560次运行、49896行日账本，最大会计误差{m['max_accounting_error']:.8f}美元。

99%兑付容差改为100%后，USDC保留数仍189，Tether全部假设兼容数仍9。结果不是胜率，也不是对真实参数的概率估计。两个结果均已在研究前被知晓，不能称为盲法样本外验证。对Tether的终点不相容只能说明模型假设、映射资产负债表和观察约束不能同时成立，不能据此认定发行方披露虚假。

新增研究结论：一个现金足够的事件无法识别危机中的资产变现速度；另一现金需求更大的事件能排除部分参数组合。跨事件适用性依赖资产可用性与支付日历。此前的五种措施排序仍是条件性实验，本轮没有把其升级为经历史验证的因果效果。

仍缺：事件日完整储备、真实请求与支付日志、基金赎回权限和已执行融资合同。停止规则不是法律清算。Tether报告签名5月18日，但链接新闻显示5月13日，已记录日期矛盾，不据此声称事前可得。

复现：在项目根目录运行 python final/history/run.py，再运行 python final/history/build.py；需要pandas和matplotlib。
'''
zh+='\n\n'+(R/'EVIDENCE_UPDATE_ZH.txt').read_text()
(R/'RESULTS_ZH.txt').write_text(zh)
print('Historical section and Chinese explanation built')
