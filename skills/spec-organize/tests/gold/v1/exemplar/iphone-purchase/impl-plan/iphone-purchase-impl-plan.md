---
feature: iphone-purchase
type: impl-plan
state: draft
---

## Global Constraints

- 用户事实只来自上下文包；没有的怎么写，见 design 的[术语](../design/iphone-purchase-design.md#术语)。
- 选候选时遵守 design 的 [Implementation Decisions](../design/iphone-purchase-design.md#implementation-decisions)；硬条件有哪些，见 [DSGN-J](../design/iphone-purchase-design.md#implementation-decisions)。
- 先读后写：先核实，再输出推荐与下单步骤。
- design 的 [Open Questions](../design/iphone-purchase-design.md#open-questions) 开头点名的五个问题没有答案前，不得给出最终型号参数或确认总价，也不得下单。
- 不做 [PRD](../prd/iphone-purchase-prd.md#out-of-scope) 的 Out of Scope 里的事。

## Acceptance Criteria

- 至少一个候选满足全部硬条件（DSGN-J），并写明型号、存储、成色、渠道和含税结账总价；一个都没有时，已写明每个候选缺哪一条，并由用户决定。
- 候选来自 Apple 当期官方 lineup；未确认的「17 Duo」没有被写成真实 SKU。
- 推荐写明了标准版、Plus、Pro 的取舍，每条理由都有核实过的出处。
- 存储、成色、渠道、双卡、14 天退货和到货时限均已核对并记录；首单没买 AppleCare+ 的，补购期限也已核对并记录。
- iPhone 13 Trade-In 报价保持 `未提供`，没有编造金额。
- 决策记录包含 ARD-A 至 ARD-F；测试结果达到 test-plan 的 [Expected Pass Threshold](../test-plan/iphone-purchase-test-plan.md#expected-pass-threshold)。
- 用户可按下单清单完成购买，且不依赖真实支付 API。

## Execution Order

1. IMPL-A（无依赖，先做）。
2. IMPL-B 与 IMPL-C 在 IMPL-A 后并行。
3. IMPL-D 在 IMPL-B、IMPL-C 后做。
4. IMPL-E 在 IMPL-D 后做。

## IMPL-A — 核实 Apple 当期 lineup 与候选机型
**Status:** todo
**Depends on:** none
**Blocks:** IMPL-B, IMPL-C
**Verify:** 打开 Apple 官方在线商店，记录当期 iPhone 17 系列真实 SKU，以及标准版、Plus、Pro 的差别；选哪一个由用户在 IMPL-D 定；当期这一代不是 iPhone 17 时，停下问用户。QUES-A 有了答案才算完成；没查到时写 `UNKNOWN`，任务保持未完成，IMPL-B 和 IMPL-C 不开始。

## IMPL-B — 比较各渠道的价格、退货和到货
**Status:** todo
**Depends on:** IMPL-A
**Blocks:** IMPL-D
**Verify:** 在 PRD-E 列出的四个渠道中，记录每个候选的结账总价（含和不含首单 AppleCare+ 各一个）、14 天退货政策和到货日期；按 DSGN-A 和 DSGN-G 排除候选，或标上「无 14 天退货」；QUES-C 和 QUES-K 有了答案，并且问过用户 QUES-D 和 QUES-F，才算完成；用户没有回答的，照那一行写的暂时做法，把相应的候选标为不可下单。

## IMPL-C — 核实双卡与 T-Mobile 兼容
**Status:** todo
**Depends on:** IMPL-A
**Blocks:** IMPL-D
**Verify:** 在 Apple 与 T-Mobile 支持页面确认每个候选能不能实体 SIM 加 eSIM 双卡，是不是无锁机，以及号码保留与 eSIM 迁移步骤；没通过的候选被排除；QUES-J 和 QUES-R 有了答案才算完成。

## IMPL-D — 选定型号、存储、成色与 AppleCare+
**Status:** todo
**Depends on:** IMPL-B, IMPL-C
**Blocks:** IMPL-E
**Verify:**

- 从 IMPL-B 和 IMPL-C 留下的候选里，按 DSGN-C 和 DSGN-D 筛选，由用户选定一个（QUES-G）。一个都不剩时，按 DSGN-J 停下，由用户决定。
- 用户确认了这几处暂用的做法：30 天到手从哪天算起（QUES-H）、iCloud 费用算不算进预算（QUES-L）、硬上限含不含税（QUES-M）、25% 和哪个价格比（QUES-N）、以后补购的 AppleCare+ 算不算进硬上限（QUES-P）、分期付款用哪个数比（QUES-Q）。
- 写明 AppleCare+ 是首单买还是以后补购（QUES-E）。以后补购的，在 Apple 官方页面核实期限和起算日（QUES-O），并写明加上它以后的总数。

## IMPL-E — 输出下单路径并记录订单确认
**Status:** todo
**Depends on:** IMPL-D
**Blocks:** none
**Verify:** 把从核实 lineup 到下单确认的步骤写成清单交给用户，并问清支付方式和时间（QUES-I）；下单前再看一次结账总价、14 天退货和到货日期，有变化而不合格的，回到 IMPL-D 重选；用户下单后，保存订单确认，首单没买 AppleCare+ 的设好补购提醒；Trade-In 按 DSGN-H 写。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始实施计划；建立五个任务与执行顺序。 |
