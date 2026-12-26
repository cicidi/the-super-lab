---
feature: iphone-purchase
type: impl-plan
state: draft
---

## Global Constraints

- 只使用上下文包作为用户事实来源；未提供的事实写 `未提供` 或 `UNKNOWN`，不编造型号参数、Trade-In 金额或税费。
- 预算硬上限为 USD 1,200（含税），以结账总价为准（ARD-A，包含哪几项见 DSGN-A）。
- 只走 Apple Store 在线、Amazon 自营、Costco（需会员）、T-Mobile 分期；拒绝 Marketplace 个人卖家（ARD-B）。
- 优先全新；只有节省至少 25% 才考虑 Apple 官翻或运营商认证二手（ARD-C）。
- 必须核实实体 SIM 加 eSIM 双卡与 T-Mobile 号码保留（ARD-D）。
- 不实现真实支付 API；下单由用户按清单执行。
- 先读后写：先核实官方 lineup、价格、税费和双卡，再输出推荐与下单步骤。
- design 的 [Open Questions](../design/iphone-purchase-design.md#open-questions) 里标为阻塞的问题没有答案前，不得给出最终型号参数或确认总价。

## Acceptance Criteria

- 至少一个候选的含税结账总价不超过 USD 1,200，并写明型号、存储、成色、渠道。
- 候选来自 Apple 当期官方 lineup；未确认的「17 Duo」没有被写成真实 SKU。
- 存储、成色、渠道、双卡、14 天退货、到货时限、AppleCare+ 补购窗口均已核对并记录。
- iPhone 13 Trade-In 报价保持 `未提供`，没有编造金额。
- 决策记录包含 ARD-A 至 ARD-F；测试计划 TST-A 至 TST-J 有明确结果。
- 用户可按下单清单完成购买，且不依赖真实支付 API。

## Execution Order

1. IMPL-A（无依赖，先做）。
2. IMPL-B 与 IMPL-C 在 IMPL-A 后并行。
3. IMPL-D 在 IMPL-B、IMPL-C 后做。
4. IMPL-E 在 IMPL-D 后做。

## IMPL-A — 核实 Apple 当期 lineup 与候选机型
**状态：** 未开始
**依赖：** 无
**挡住：** IMPL-B, IMPL-C
**完成标准：** 打开 Apple 官方在线商店，记录当期 iPhone 17 系列真实 SKU 与标准版/Plus/Pro 取舍；QUES-A 有了答案才算完成；没查到时写 `未提供`，任务保持未完成，IMPL-B 和 IMPL-C 不开始。

## IMPL-B — 建立预算与渠道比价
**状态：** 未开始
**依赖：** IMPL-A
**挡住：** IMPL-D
**完成标准：** 在 Apple Store 在线、Amazon 自营、Costco（会员）、T-Mobile 分期中记录含税总价；超过 USD 1,200 的候选被拒绝或先延后 AppleCare+；QUES-C 有了答案才算完成。

## IMPL-C — 核实双卡与 T-Mobile 兼容
**状态：** 未开始
**依赖：** IMPL-A
**挡住：** IMPL-D
**完成标准：** 在 Apple 与 T-Mobile 支持页面确认实体 SIM 加 eSIM 双卡、号码保留与 eSIM 迁移步骤；未通过则不下单。

## IMPL-D — 选定型号、存储、成色与 AppleCare+
**状态：** 未开始
**依赖：** IMPL-B, IMPL-C
**挡住：** IMPL-E
**完成标准：** 按 DSGN-C 和 DSGN-D 的存储与成色规则选定一个候选，并由用户确认型号（QUES-G）；写明 AppleCare+ 是下单时买，还是 30 天内补购。

## IMPL-E — 输出下单路径并记录订单确认
**状态：** 未开始
**依赖：** IMPL-D
**挡住：** 无
**完成标准：** 输出从核实 lineup 到下单确认的步骤；核对 14 天退货与 30 天/12 月底到货；用户下单后，保存订单确认并设好 AppleCare+ 提醒；Trade-In 金额写 `未提供`。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始实施计划；建立五个任务与执行顺序。 |
