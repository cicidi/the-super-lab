---
feature: iphone-purchase
type: prd
state: draft
---

## Overview

本 feature 为 `iphone-purchase`，目标是给用户本人推荐一台 iPhone，并把从选型到下单的路径写成清晰、可执行的步骤。用户当前使用 iPhone 13（电池健康 82%，128GB 常满），需要自用主力机，也用于拍孩子和视频通话（上下文包 — User & use）。本 feature 是评测用的示例，但按真的要买来写。上下文包是事先写好的模拟用户回答，文件是 `skills/spec-organize/tests/gold/v1/context.md`，括号里写的是其中的小节名。收货地在美国加州湾区（上下文包 — Purchase channels）。五篇文档用到的术语都在 design 的[术语](../design/iphone-purchase-design.md#术语)里解释。

预算的数字见 [PRD-A](#functional-requirements)；为什么用这个数字，见 [ARD-A](../decision-history/iphone-purchase-decision-history.md#ard-a--预算上限)。父亲建议买大内存用久一点，但没有否决权；预算以妻子确认的上限为准。妻子反对为 Pro Max 付溢价（上下文包 — Stakeholders）。

## Goals and Success Metrics

- 给出至少一个可下单的 iPhone 17 系列候选，结账总价不超过硬上限（PRD-A）。一个合格的都没有时，按 [PRD-J](#functional-requirements) 处理。
- 推荐必须区分标准版、Plus、Pro 的取舍，并明确存储、成色、渠道和双卡能力；不得写入未核实的型号参数。
- 输出一条从核实 lineup 到下单确认的步骤路径，用户可按步骤执行。
- 下单前完成 14 天退货政策、到货时限、T-Mobile eSIM 与实体 SIM 双卡、AppleCare+ 补购窗口的核实。
- 所有上下文包未提供的事实标记为 `未提供` 或 `UNKNOWN`，不猜测。

## User Stories

用户本人想要一台在预算内、能拍孩子和视频通话、能继续用 T-Mobile 号码的主力 iPhone，因此需要一个不超过硬上限（PRD-A）的推荐。对存储、成色、渠道、双卡、退货、到货和旧机抵扣的要求，见 [Functional Requirements](#functional-requirements) 的 PRD-C 到 PRD-H。

## Functional Requirements

| ID | Requirement |
|---|---|
| PRD-A | 预算为 USD 1,000–1,200，硬上限是 1,200。1,000 的含义上下文包没有说明，所以判断时只用 1,200。上限暂按含税算，见 design 的 [QUES-M](../design/iphone-purchase-design.md#open-questions)。总价包含哪几项，见 [DSGN-A](../design/iphone-purchase-design.md#implementation-decisions)。 |
| PRD-B | 推荐 iPhone 17 系列候选，并在标准版、Plus、Pro 之间给出取舍；Pro Max 不列入候选，因为上下文包的可选范围里没有它，妻子也反对它的溢价；候选先按 Apple 当期官方 lineup 核实，做法见 [DSGN-B](../design/iphone-purchase-design.md#implementation-decisions)。 |
| PRD-C | 存储至少 256GB；什么时候可以例外、颜色怎么选，见 [DSGN-C](../design/iphone-purchase-design.md#implementation-decisions)。 |
| PRD-D | 优先全新；只有确认节省至少 25% 时，才考虑 Apple 官翻或运营商认证二手。 |
| PRD-E | 只接受 Apple Store 在线、Amazon 自营、Costco（需会员）、T-Mobile 分期；拒绝无保修的 Marketplace 个人卖家。 |
| PRD-F | 必须支持实体 SIM 加 eSIM 双卡；保留 T-Mobile 现有号码，使用 eSIM；出国时要能用当地的 SIM。 |
| PRD-G | 只要有渠道支持就要能退货，到手最晚 12 月底，AppleCare+ 倾向购买；全部期限、例外和做法见 [DSGN-G](../design/iphone-purchase-design.md#implementation-decisions)，AppleCare+ 超预算时怎么办见 [DSGN-A](../design/iphone-purchase-design.md#implementation-decisions)。 |
| PRD-H | 记录 iPhone 13 抵扣意愿；具体 Trade-In 报价未查，不得编造金额。 |
| PRD-I | 输出从选型到下单的清晰、可执行路径；真实支付 API 集成不在本 feature 范围内。 |
| PRD-J | 没有一个候选满足全部硬条件时，停下，写明每个候选缺哪一条，由用户决定放宽哪一条或者不买。 |

## Out of Scope

真实支付 API 集成、自动下单、未核实型号参数或传闻、Marketplace 个人卖家、价格预测、未经查询的 Trade-In 金额估算，以及旧手机的数据迁移，都不在本 feature 范围内。

## Resources Needed

- **限制：** 预算见 [PRD-A](#functional-requirements)，不做的事见 [Out of Scope](#out-of-scope)。
- **偏好：** 见 [PRD-B 到 PRD-H](#functional-requirements)；父亲的建议仅作参考，无否决权。
- **时间：** 到手最晚 12 月底（[PRD-G](#functional-requirements)）；用户什么时候有空，见 design 的 [QUES-I](../design/iphone-purchase-design.md#open-questions)。
- **资源：** 上下文包（用户回答），它是唯一的用户事实来源；妻子 2026-11-01 的预算确认（ARD-A）。支付方式见 design 的 [QUES-I](../design/iphone-purchase-design.md#open-questions)。
- **工具：** [PRD-E](#functional-requirements) 列出的四个渠道的页面，Apple 当期 lineup 页面，T-Mobile 的 eSIM 支持页面，以及 Apple Trade-In 报价页面。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始草稿；记录预算冲突以 USD 1,000–1,200 为准。 |
