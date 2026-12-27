---
feature: iphone-purchase
type: test-plan
state: draft
---

## Test Cases

| ID | 场景 | 步骤 | 预期 | 执行方式 | Result |
|---|---|---|---|---|---|
| TST-A | 预算硬上限 | 在候选表中填入含和不含首单 AppleCare+ 的两个结账总价（包含哪几项见 DSGN-A），检查是否超过硬上限（PRD-A）。 | 需要时先延后 AppleCare+；之后仍超过硬上限的候选被拒绝，留下的候选都不超过。 | 手工：对照官方结账页与 PRD-A。 | not run |
| TST-B | lineup 真实性 | 打开 Apple 官方在线商店，核对 iPhone 17 系列 SKU 与「17 Duo」。 | 只使用官方 lineup；「17 Duo」未确认时不写参数。 | 手工：核对 Apple 官方页面与 QUES-A。 | not run |
| TST-C | 存储与成色 | 检查候选的存储是不是至少 256GB；只有 128GB 的，检查它是不是超预算的 Pro 并配了 iCloud 200GB。检查候选是不是全新；不是全新的，检查它是不是 Apple 官翻或运营商认证二手，并且至少便宜 25%。 | 规则逐项满足；不满足的候选被排除。 | 手工：对照上下文包与 DSGN-C、DSGN-D。 | not run |
| TST-D | 渠道白名单 | 检查候选渠道是否都在 PRD-E 的白名单里。 | 只出现白名单渠道；Marketplace 个人卖家被拒绝。 | 手工：核对渠道页面与 PRD-E。 | not run |
| TST-E | 双卡与号码保留 | 在 Apple 与 T-Mobile 支持页核对实体 SIM 加 eSIM、号码保留和 eSIM 迁移；在渠道页面核对是不是无锁机。 | 双卡与号码保留可行，出国能用当地的 SIM；未通过则不下单。 | 手工：核对官方支持页与 ARD-D。 | not run |
| TST-F | 退货与到货 | 核对渠道 14 天退货政策与到货日期。 | 渠道支持 14 天退货，或者候选标了「无 14 天退货」而用户仍决定下单（DSGN-G）；到货不晚于 12 月底；超过 30 天的，用户已同意。 | 手工：核对渠道政策与结账日期。 | not run |
| TST-G | Trade-In 未知值 | 检查文档是否把 iPhone 13 抵扣写成具体金额。 | 报价写 `未提供`，没有编造金额。 | 手工：搜索文档中的 Trade-In 表述。 | not run |
| TST-H | 决策记录冲突 | 检查 ARD-A 有没有记录三个预算说法，并写明以哪一个为准。 | ARD-A 和 PRD-A 的数字一样；另外两个没有被采用。 | 手工：对照 decision-history 与上下文包。 | not run |
| TST-I | AppleCare+ 补购 | 首单不买 AppleCare+ 时，在 Apple 官方页面核对补购期是不是 30 天、从哪一天算起。首单就买的，`Result` 写 `n/a: 首单已买`。 | 下单前写明补购的期限（QUES-O）。 | 手工：核对 Apple 官方页面与 DSGN-G。 | not run |
| TST-J | 清单可执行 | 用户按 IMPL-E 的清单从核实 lineup 做到下单前一步。 | 每一步都能照着做完，不需要支付 API。 | 手工：用户照清单走一遍（DSGN-I）。 | not run |
| TST-K | 下单后的记录 | 用户下单以后，检查订单确认、到货日期和 AppleCare+ 补购提醒。 | 订单确认和到货日期已保存；首单没买 AppleCare+ 的，提醒设在期限之前。 | 手工：对照 IMPL-E 的 `Verify`。 | not run |
| TST-L | 没有合格候选 | 候选表里没有一个满足全部硬条件时，检查写了什么。有合格候选的，`Result` 写 `n/a: 有合格候选`。 | 写明每个候选缺哪一条，停在下单之前，由用户决定；没有替用户放宽。 | 手工：对照候选表与 DSGN-J。 | not run |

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
10. TST-L（没有合格候选）。
11. TST-J（清单可执行）。
12. TST-K（下单后的记录，下单以后才做）。

## Expected Pass Threshold

下单之前，除 TST-K 以外的用例都要通过，或标为 `n/a: <原因>`（不适用）；只有 TST-I 和 TST-L 可以这样标。TST-A 至 TST-F 有一个失败，就停止下单，回到对应的 IMPL 任务修正。TST-G 与 TST-H 失败时不得发布推荐。TST-I 或 TST-J 失败时，先改清单再下单。TST-L 失败时，先写明缺哪一条，再问用户。TST-K 在下单以后做，失败时补上缺的记录或提醒。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始测试计划；手工用例的结果均为未跑。 |
