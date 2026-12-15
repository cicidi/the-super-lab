---
feature: iphone-purchase
type: test-plan
state: draft
---

## Test Cases

| ID | 场景 | 步骤 | 预期 | 执行方式 | 结果 |
|---|---|---|---|---|---|
| TST-A | 预算硬上限 | 在候选表中填入含税结账总价，检查是否超过 USD 1,200。 | 所有候选总价 ≤ USD 1,200；超过的候选被拒绝或先延后 AppleCare+。 | 手工：对照官方结账页与 ARD-A。 | 未跑 |
| TST-B | lineup 真实性 | 打开 Apple 官方在线商店，核对 iPhone 17 系列 SKU 与「17 Duo」。 | 只使用官方 lineup；「17 Duo」未确认时不写参数。 | 手工：核对 Apple 官方页面与 QUES-A。 | 未跑 |
| TST-C | 存储与成色 | 检查候选是否满足 256GB 优先、Pro 超预算可 128GB + iCloud 200GB、全新优先、官翻/认证二手省 ≥25%。 | 规则逐项满足；不满足的候选被排除。 | 手工：对照上下文包与 DSGN-C、DSGN-D。 | 未跑 |
| TST-D | 渠道白名单 | 检查候选渠道是否为 Apple Store 在线、Amazon 自营、Costco（会员）、T-Mobile 分期。 | 只出现白名单渠道；Marketplace 个人卖家被拒绝。 | 手工：核对渠道页面与 ARD-B。 | 未跑 |
| TST-E | 双卡与号码保留 | 在 Apple 与 T-Mobile 支持页核对实体 SIM 加 eSIM、号码保留和 eSIM 迁移。 | 双卡与号码保留可行；未通过则不下单。 | 手工：核对官方支持页与 ARD-D。 | 未跑 |
| TST-F | 退货与到货 | 核对渠道 14 天退货政策与到货日期。 | 14 天内可退（若可能）；到货 ≤30 天且不晚于 12 月底。 | 手工：核对渠道政策与结账日期。 | 未跑 |
| TST-G | Trade-In 未知值 | 检查文档是否把 iPhone 13 抵扣写成具体金额。 | 报价写 `未提供`，没有编造金额。 | 手工：搜索文档中的 Trade-In 表述。 | 未跑 |
| TST-H | 决策记录冲突 | 检查 Decision Log 是否以 USD 1,000–1,200 为准，并记录 USD 2,000 与 1,800 的冲突。 | ARD-A 存在且最新口径为 1,000–1,200；旧预算未被采用。 | 手工：对照 decision-history 与上下文包。 | 未跑 |

## Test Execution Order

1. TST-B（先核实 lineup，避免基于错误 SKU 测试）。
2. TST-A（预算守门）。
3. TST-C（存储与成色）。
4. TST-D（渠道白名单）。
5. TST-E（双卡与号码保留）。
6. TST-F（退货与到货）。
7. TST-G（Trade-In 未知值）。
8. TST-H（决策记录冲突）。

## Expected Pass Threshold

所有 TST-A 至 TST-H 均通过才允许进入下单；任一预算、lineup、渠道、双卡或退货/到货用例失败，则停止下单并回到对应 IMPL 任务修正。TST-G 与 TST-H 失败时不得发布推荐。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始测试计划；八个手工用例，结果均为未跑。 |
