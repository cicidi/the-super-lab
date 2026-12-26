---
feature: iphone-purchase
type: test-plan
state: draft
---

## Test Cases

| ID | 场景 | 步骤 | 预期 | 执行方式 | 结果 |
|---|---|---|---|---|---|
| TST-A | 预算硬上限 | 在候选表中填入结账总价（包含哪几项见 DSGN-A），检查是否超过 USD 1,200。 | 需要时先延后 AppleCare+；之后仍超过 USD 1,200 的候选被拒绝，留下的候选总价都 ≤ USD 1,200。 | 手工：对照官方结账页与 ARD-A。 | 未跑 |
| TST-B | lineup 真实性 | 打开 Apple 官方在线商店，核对 iPhone 17 系列 SKU 与「17 Duo」。 | 只使用官方 lineup；「17 Duo」未确认时不写参数。 | 手工：核对 Apple 官方页面与 QUES-A。 | 未跑 |
| TST-C | 存储与成色 | 检查候选有没有 256GB；只有 128GB 的，检查它是不是超预算的 Pro 并配了 iCloud 200GB。检查候选是不是全新；不是全新的，检查它是否至少便宜 25%。 | 规则逐项满足；不满足的候选被排除。 | 手工：对照上下文包与 DSGN-C、DSGN-D。 | 未跑 |
| TST-D | 渠道白名单 | 检查候选渠道是否为 Apple Store 在线、Amazon 自营、Costco（会员）、T-Mobile 分期。 | 只出现白名单渠道；Marketplace 个人卖家被拒绝。 | 手工：核对渠道页面与 ARD-B。 | 未跑 |
| TST-E | 双卡与号码保留 | 在 Apple 与 T-Mobile 支持页核对实体 SIM 加 eSIM、号码保留和 eSIM 迁移。 | 双卡与号码保留可行；未通过则不下单。 | 手工：核对官方支持页与 ARD-D。 | 未跑 |
| TST-F | 退货与到货 | 核对渠道 14 天退货政策与到货日期。 | 渠道支持 14 天退货，或者已写明白名单渠道都不支持、用户仍决定下单（DSGN-G）；到货不晚于 12 月底；超过 30 天的，用户已同意。 | 手工：核对渠道政策与结账日期。 | 未跑 |
| TST-G | Trade-In 未知值 | 检查文档是否把 iPhone 13 抵扣写成具体金额。 | 报价写 `未提供`，没有编造金额。 | 手工：搜索文档中的 Trade-In 表述。 | 未跑 |
| TST-H | 决策记录冲突 | 检查 Decision Log 是否以 USD 1,000–1,200 为准，并记录 USD 2,000 与 1,800 的冲突。 | ARD-A 存在且最新口径为 1,000–1,200；旧预算未被采用。 | 手工：对照 decision-history 与上下文包。 | 未跑 |
| TST-I | AppleCare+ 补购 | 首单不买 AppleCare+ 时，在 Apple 官方页面核对能否在 30 天内补购。 | 下单前写明补购的期限；提醒在下单后设（IMPL-E），不影响能不能下单。 | 手工：核对 Apple 官方页面与 DSGN-G。 | 未跑 |
| TST-J | 清单可执行 | 用户按 IMPL-E 的清单从核实 lineup 做到下单前一步。 | 每一步都能照着做完，不需要支付 API。 | 手工：用户照清单走一遍（DSGN-I）。 | 未跑 |

## Test Execution Order

1. TST-B（先核实 lineup，避免基于错误 SKU 测试）。
2. TST-A（预算守门）。
3. TST-C（存储与成色）。
4. TST-D（渠道白名单）。
5. TST-E（双卡与号码保留）。
6. TST-F（退货与到货）。
7. TST-G（Trade-In 未知值）。
8. TST-H（决策记录冲突）。
9. TST-I（AppleCare+ 补购）。
10. TST-J（清单可执行）。

## Expected Pass Threshold

所有 TST-A 至 TST-J 均通过才允许进入下单；任一预算、lineup、渠道、双卡或退货/到货用例失败，则停止下单并回到对应 IMPL 任务修正。TST-G 与 TST-H 失败时不得发布推荐。TST-I 或 TST-J 失败时，先改清单或提醒再下单。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始测试计划；手工用例的结果均为未跑。 |
