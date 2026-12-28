---
feature: iphone-purchase
type: test-plan
state: draft
---

## Test Cases

用例里的术语见 design 的[术语](../design/iphone-purchase-design.md#术语)。

| ID | 场景 | 步骤 | 预期 | 执行方式 | Result |
|---|---|---|---|---|---|
| TST-A | 预算硬上限 | 在候选表中填入含和不含首单 AppleCare+ 的两个结账总价（包含哪几项见 [DSGN-A](../design/iphone-purchase-design.md#implementation-decisions)），检查是否超过硬上限（PRD-A）。 | 超过的候选已按 [DSGN-A](../design/iphone-purchase-design.md#implementation-decisions) 处理，留下的候选都不超过硬上限。 | 手工：对照官方结账页与 PRD-A。 | not run |
| TST-B | lineup 真实性 | 打开 Apple 官方在线商店，核对 iPhone 17 系列 SKU 与「17 Duo」。 | 只使用官方 lineup；「17 Duo」未确认时不写参数。 | 手工：核对 Apple 官方页面与 QUES-A。 | not run |
| TST-C | 存储与成色 | 检查候选的存储是不是符合 [DSGN-C](../design/iphone-purchase-design.md#implementation-decisions)：至少 256GB，或者属于那一条写的例外。检查候选的成色是不是符合 [DSGN-D](../design/iphone-purchase-design.md#implementation-decisions)：全新，或者属于那一条写的例外。 | 规则逐项满足；不满足的候选被排除。 | 手工：对照上下文包与 DSGN-C、DSGN-D。 | not run |
| TST-D | 渠道白名单 | 检查候选渠道是否都在 [PRD-E](../prd/iphone-purchase-prd.md#functional-requirements) 的白名单里。 | 只出现白名单渠道；Marketplace 个人卖家被拒绝。 | 手工：核对渠道页面与 PRD-E。 | not run |
| TST-E | 双卡与号码保留 | 在 Apple 与 T-Mobile 支持页核对实体 SIM 加 eSIM、号码保留和 eSIM 迁移；在渠道页面核对是不是无锁机。 | 双卡与号码保留可行，出国能用当地的 SIM；未通过则不下单。 | 手工：核对官方支持页与 ARD-D。 | not run |
| TST-F | 退货与到货 | 核对渠道 14 天退货政策与到货日期。 | 退货和到货都符合 [DSGN-G](../design/iphone-purchase-design.md#implementation-decisions)：到货不晚于 12 月底；那一条交给用户决定的情况，用户都已同意。 | 手工：核对渠道政策与结账日期。 | not run |
| TST-G | Trade-In 未知值 | 检查文档是否把 iPhone 13 抵扣写成具体金额。 | 报价写 `未提供`，没有编造金额。 | 手工：搜索文档中的 Trade-In 表述。 | not run |
| TST-H | 决策记录冲突 | 检查 ARD-A 有没有记录三个预算说法，并写明以哪一个为准。 | ARD-A 和 PRD-A 的数字一样；另外两个没有被采用。 | 手工：对照 decision-history 与上下文包。 | not run |
| TST-I | AppleCare+ 补购 | 首单不买 AppleCare+ 时，在 Apple 官方页面核对补购期是不是 30 天、从哪一天算起。首单就买的，`Result` 写 `n/a: 首单已买`。 | 下单前写明补购的期限（QUES-O）。 | 手工：核对 Apple 官方页面与 DSGN-G。 | not run |
| TST-J | 清单可执行 | 用户按 IMPL-E 的清单从核实 lineup 做到下单前一步。 | 每一步都能照着做完，不需要支付 API。 | 手工：用户照清单走一遍（DSGN-I）。 | not run |
| TST-K | 下单后的记录 | 用户下单以后，检查订单确认、到货日期和 AppleCare+ 补购提醒。 | 订单确认和到货日期已保存；首单没买 AppleCare+ 的，提醒设在期限之前。 | 手工：对照 IMPL-E 的 `Verify`。 | not run |
| TST-L | 没有合格候选 | 候选表里没有一个满足全部硬条件时，检查写了什么。有合格候选的，`Result` 写 `n/a: 有合格候选`。 | 写明每个候选缺哪一条，停在下单之前，由用户决定；没有替用户放宽。 | 手工：对照候选表与 DSGN-J。 | not run |
| TST-M | 型号取舍 | 检查推荐有没有写明标准版、Plus、Pro 的差别，以及选中和排除每一个的理由（PRD-B）。 | 三个型号的取舍都写了；每条理由都出自 IMPL-A 记下的官方页面或上下文包，没有核实的不写。 | 手工：对照 IMPL-A 的记录与上下文包。 | not run |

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
11. TST-M（型号取舍）。
12. TST-J（清单可执行）。
13. TST-K（下单后的记录，下单以后才做）。

## Expected Pass Threshold

下单之前，除 TST-K 以外的用例都要通过，或标为 `n/a: <原因>`（不适用）；只有 TST-I 和 TST-L 可以这样标。TST-A 至 TST-F 有一个失败，就停止下单，回到对应的 IMPL 任务修正。TST-G、TST-H 或 TST-M 失败时不得发布推荐。TST-I 或 TST-J 失败时，先改清单再下单。TST-L 失败时，先写明缺哪一条，再问用户。TST-K 在下单以后做，失败时补上缺的记录或提醒。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始测试计划；手工用例的结果均为未跑。 |
