---
feature: iphone-purchase
type: prd
state: draft
---

## Overview

本 feature 为 `iphone-purchase`，目标是给用户本人推荐一台 iPhone，并把从选型到下单的路径写成清晰、可执行的步骤。用户当前使用 iPhone 13（电池健康 82%，128GB 常满），需要自用主力机，也用于拍孩子和视频通话（上下文包 — User & use）。

本 PRD 的预算口径以 2026-11-01 家庭会议后的 USD 1,000–1,200（含税）硬上限为准；PRD 早期 USD 2,000 与父亲口头 1,800 不作为预算依据（详见 ARD-A）。父亲建议买大内存用久一点，但没有否决权；预算仍以妻子确认的上限为准。

## Goals and Success Metrics

- 在 USD 1,000–1,200（含税）硬上限内给出至少一个可下单的 iPhone 17 系列候选；任何候选的结账总价不得超过 USD 1,200。
- 推荐必须区分标准版、Plus、Pro 的取舍，并明确存储、成色、渠道和双卡能力；不得写入未核实的型号参数。
- 输出一条从核实 lineup 到下单确认的步骤路径，用户可按步骤执行。
- 下单前完成 14 天退货政策、30 天到货时限、T-Mobile eSIM 与实体 SIM 双卡、AppleCare+ 补购窗口的核实。
- 所有上下文包未提供的事实标记为 `未提供` 或 `UNKNOWN`，不猜测。

## User Stories

用户本人想要一台在预算内、能拍孩子和视频通话、能继续用 T-Mobile 号码的主力 iPhone，因此需要一个不会超过 USD 1,200 的推荐。用户需要 256GB 存储；如果 Pro 超预算，可以接受 128GB 加 iCloud 200GB。用户优先全新，只有在节省至少 25% 时才考虑 Apple 官翻或运营商认证二手。用户需要实体 SIM 加 eSIM 双卡，以便出国使用本地 SIM。用户希望 30 天内到手，并且下单前确认 14 天内可退。用户愿意用 iPhone 13 抵扣，但尚未查过具体报价。

## Functional Requirements

| ID | Requirement |
|---|---|
| PRD-A | 预算硬上限为 USD 1,000–1,200（含税）；早期 USD 2,000 与父亲口头 1,800 不作为预算依据。 |
| PRD-B | 推荐 iPhone 17 系列候选，并在标准版、Plus、Pro 之间给出取舍；必须先核实 Apple 当期官方 lineup，不得编造「17 Duo」等未确认 SKU 的参数。 |
| PRD-C | 存储至少 256GB；若 Pro 超预算，接受 128GB 加 iCloud 200GB；颜色有货即可。 |
| PRD-D | 优先全新；只有确认节省至少 25% 时，才考虑 Apple 官翻或运营商认证二手。 |
| PRD-E | 只接受 Apple Store 在线、Amazon 自营、Costco（需会员）、T-Mobile 分期；拒绝无保修的 Marketplace（平台第三方个人卖家）个人卖家。 |
| PRD-F | 必须支持实体 SIM 加 eSIM 双卡；保留 T-Mobile 现有号码，使用 eSIM。 |
| PRD-G | 下单前确认 14 天内可退（若可能）；30 天内到手，不晚于 12 月底；AppleCare+ 倾向购买，超预算可先不买并在 30 天内补购。 |
| PRD-H | 记录 iPhone 13 抵扣意愿；具体 Trade-In 报价未查，不得编造金额。 |
| PRD-I | 输出从选型到下单的清晰、可执行路径；真实支付 API 集成不在本 feature 范围内。 |

## Out of Scope

真实支付 API 集成、自动下单机器人、未核实型号参数或传闻、Marketplace 个人卖家、价格预测、以及未经查询的 Trade-In 金额估算不在本 feature 范围内。

## Resources Needed

- 上下文包（用户回答）作为唯一用户事实来源。
- 妻子 2026-11-01 的预算确认（USD 1,000–1,200 硬上限）；父亲建议仅作参考，无否决权。
- Apple 官方在线商店与当期 lineup 页面。
- Amazon 自营、Costco（会员）与 T-Mobile 分期/ eSIM 支持页面。
- Apple Trade-In 报价页面（金额当前为 `未提供`）。
- 用户可用时间：`未提供`；支付方式：`未提供`。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始草稿；记录预算冲突以 USD 1,000–1,200 为准。 |
