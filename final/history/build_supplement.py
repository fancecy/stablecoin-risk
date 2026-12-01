"""Build the evidence-update fragment and Chinese results; consumed by build.py."""
import json
from pathlib import Path
R=Path(__file__).parent
m=json.loads((R/'supplement_summary.json').read_text())
section=f'''<div id="historical-evidence-update"><h3>Additional public-evidence checks</h3>
<p>New verification adds a shorter payment window without changing the original parameter grid. The weekly and 48-hour disclosures may overlap: they are tested separately and never added together.</p>
<div class="scroll"><table><thead><tr><th>Evidence</th><th>Verified public claim</th><th>Use and boundary</th></tr></thead><tbody>
<tr><td><a href="https://tether.io/news/tether-continues-to-honour-all-redemptions-from-verified-customers-during-market-volatility-on-track-to-process-2bn-today/">Tether, May 12, 2022</a></td><td>Over USD 300m honoured in the preceding 24 hours; over USD 2bn being processed that day.</td><td>USD 300m is a conservative completed-flow floor. The USD 2bn in progress is excluded from completed-payment constraints.</td></tr>
<tr><td><a href="https://tether.io/news/more-outdated-allegations-from-the-wsj/">Tether, March 10, 2023</a></td><td>USD 7bn redeemed within 48 hours during the Terra/Luna collapse.</td><td>Retrospective issuer claim. Two open payment days are assumed; exact timestamps and bank-payment logs remain unavailable.</td></tr>
<tr><td><a href="https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes">Circle, March 12/13, 2023</a></td><td>Rounded cash USD 9.7bn, Treasury bills USD 32.4bn, SVB exposure USD 3.3bn.</td><td>Diagnostic cash headroom: 9.7 − 3.3 − 3.8 = USD 2.6bn. This assumes other cash is accessible and excludes other obligations; it is not an event-day balance reconstruction.</td></tr>
<tr><td><a href="https://www.federalreserve.gov/newsevents/pressreleases/monetary20230312b.htm">Regulators, March 12, 2023</a></td><td>SVB depositors would have access from March 13.</td><td>Supports announced access date, not Circle-specific transfer completion. Later release days are tested as assumptions.</td></tr>
</tbody></table></div>
<h3>Updated results</h3>
<p>Among the same 189 USDC-retained parameter sets, the separate 48-hour check is compatible in all eight tested variants for <strong>{m['tether_48h_all']}</strong> sets, in some variants for <strong>{m['tether_48h_some_only']}</strong>, and in none for <strong>{m['tether_48h_none']}</strong>. <strong>{m['weekly_and_48h_all']}</strong> sets satisfy both the weekly and 48-hour checks across their respective variants, compared with 9 under the weekly check alone. All 189 pass the weaker USD 300m floor.</p>
<p>The 48-hour result uses full cohort payment, not a 99% threshold. A necessary throughput bound is 7bn / (2 × 82.188bn) = <strong>4.26% of mapped initial token liabilities per open day</strong>. The existing grid first reaches this at 5%; neither number is an estimate of actual Tether capacity. Accessible assets, settlement delay and sale losses impose additional constraints.</p>
<img src="history/figures/evidence_update.png?v=horizontal-20261201" alt="Weekly check: 9 all, 54 some, 126 none; additional 48-hour check: 6 all, 12 some, 171 none" style="width:100%;height:auto">
<p>The two checks use different time horizons and nuisance variants (16 weekly, 8 two-day), so counts are not probabilities or independent sample sizes. The common parameter sets and reserve proxy are unchanged. Historical outcomes were known before these retrospective tests.</p>
<p>For USDC, moving assumed release from day 3 to day 4 or beyond the five-day window retains 189 sets in each case under the original February balance. This is a lack of identification: the conditioned cohort is already cash-covered. Rounded March cash disclosures support that limited arithmetic conclusion, but do not validate actual payments or imply that the SVB intervention was unnecessary.</p>
<h3>What is still missing</h3><ul>
<li>Gross request-arrival and bank-payment logs, with matching identifiers and timestamps. Processed totals, net supply and token burns are different quantities.</li>
<li>Complete event-day balances, other simultaneous payment obligations, Tether minting inflows and commercial-paper maturity cash flows.</li>
<li>Executed financing contracts, actual borrowing, event-date fund settlement rules and pledge rights. The model's debt and collateral rules remain explicit assumptions.</li>
<li>Circle-specific release timestamps and exact Tether 48-hour dates. The original Circle operations URL now redirects; its amounts remain corroborated through the Federal Reserve retrospective, not a newly retrieved original page.</li></ul>
<p>These checks strengthen conditional payment-capacity conclusions. They do not establish causal intervention effects, historical strategy rankings, price re-pegging or universal optimality.</p>
<p><a href="history/evidence/supplement_mapping.csv">New field-to-source mapping</a> · <a href="history/evidence/manifest.json">Archived evidence and checksums</a> · <a href="history/results/supplement_transfer.csv">Updated parameter checks</a> · <a href="history/results/supplement_runs.csv">Additional runs</a> · <a href="history/results/supplement_ledgers.csv">Daily payment ledgers</a> · <a href="history/results/release_sensitivity.csv">USDC release sensitivity</a> · <a href="history/supplement_protocol.json">Supplemental protocol</a> · <a href="history/supplement_summary.json">Summary</a></p></div>'''
(R/'supplement_section.html').write_text(section)
zh=f'''公开历史证据更新与补充检验（2026-12-01）

一、本次核验
1. Tether 2022-05-12官方公告：此前24小时已完成超过3亿美元赎回；当天超过20亿美元正在处理。只把3亿美元作为保守已完成下限，不把正在处理金额当作已经兑付。
来源：https://tether.io/news/tether-continues-to-honour-all-redemptions-from-verified-customers-during-market-volatility-on-track-to-process-2bn-today/
2. Tether 2023-03-10官方回顾：Terra/Luna冲击期间48小时完成70亿美元赎回。是发行方回溯自述，未获得独立银行流水和精确起止时刻。与此前一周100亿美元可能重叠，不相加，不算新的独立事件。
来源：https://tether.io/news/more-outdated-allegations-from-the-wsj/
3. Circle公告正文3月12日、网页标题日期3月13日，转述3月11日储备构成：现金约97亿美元，短期国债324亿美元，SVB受限资金33亿美元。相应受限比例为现金的34.02%，不是60%。
来源：https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes
4. 监管机构3月12日公告确认3月13日起存款可访问；不能据此推定Circle特定转账到账时间。
来源：https://www.federalreserve.gov/newsevents/pressreleases/monetary20230312b.htm
5. Circle原3月15日运营更新链接现在跳转产品页，已记录核验失败；38亿美元赎回、8亿美元铸币仍依据已存档的美联储回顾，不把搜索缓存当作新取得的原始文件。

二、接入方式与结果
原378组参数网格保持不变，USDC保留189组。原一周检验中：9组在所有假设下兼容、54组部分兼容、126组均不兼容。
新增48小时独立窗口检验，采用两天均可支付的假设，以及8种请求时序、现金与基金可用性组合。终点要求该70亿美元批次全部完成。189组中：{m['tether_48h_all']}组所有假设兼容，{m['tether_48h_some_only']}组部分兼容，{m['tether_48h_none']}组均不兼容。同时通过一周与48小时全部假设的剩{m['weekly_and_48h_all']}组。数字是模型筛选数量，不是成功概率，也不能证明发行方真实采取了这些参数。
48小时兑付70亿美元，按映射的821.8819亿美元token负债计，平均每天至少需要约4.26%的处理能力；原网格中最低可能满足这一必要条件的档位为5%。这是条件性算术下限，不是估计出的真实处理能力；结算延迟、可用资产和变现损失还会进一步限制兑付。
当天3亿美元下限较弱，全部189组通过，没有新增筛选力。

Circle解冻敏感性：在原2月资产负债表下，假设第3天、第4天或第6天（超过窗口）解冻，均保留189组。这并不证明解冻无关紧要，只说明当前请求批次和现金假设无法识别解冻时间。3月公告中现金97亿减受限33亿，剩64亿美元，超过所测试38亿美元批次26亿美元；该计算假设其他现金可用且无其他兑付义务，不能当作真实历史支付路径。

本次新增支付检验{m['additional_payment_runs']}次、解冻敏感性{m['release_sensitivity_runs']}次；原7560次历史检验重新运行。补充支付账本{m['additional_daily_rows']}行，最大会计恒等式误差{m['max_accounting_error']:.8f}美元。

三、更新结论
更短的支付期限明显缩小可行参数集合。压力测试需要同时考察资金规模、可用时间、处理能力和结算限制；仅看总储备或一周末能否付清，会忽略短期拥堵。USDC案例没有足够识别力来确定变现速度和实际解冻日；Tether更紧的总量期限提供额外约束，但尚未验证干预措施历史排名。
此前同预算措施比较及偿债仿真没有因这些证据自动变成真实历史因果结论，不能宣布组合措施或融资普遍最优。未新增风险预测或价格回锚模型。

四、仍缺证据
真实赎回请求日志与银行支付日志；完整事件日余额及同时期其他义务；Tether铸币流入和商业票据到期现金流；已执行融资合同、实际借款及基金事件时点赎回和抵押权限；Circle实际到账时间与Tether48小时精确起止。
公开总量能够继续强化条件检验，但不能代替上述内部记录。未找到不等于不存在。

复现顺序：final/history/run.py → final/history/supplement.py → final/history/build_supplement.py → final/history/build.py → final/scripts/build_report.py → final/scripts/package_demo.py。
证据清单：final/history/evidence/manifest.json；字段映射：supplement_mapping.csv；结果：final/history/results/supplement_*.csv；图：final/history/figures/evidence_update.png。
'''
(R/'EVIDENCE_UPDATE_ZH.txt').write_text(zh)
print('Supplemental evidence section and Chinese explanation built')
