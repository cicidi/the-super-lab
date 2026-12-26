---
feature: iphone-purchase
type: design
state: draft
---

## Problem Statement

用户需要一台自用主力 iPhone，用于日常通讯、微信、拍照/短视频、偶尔原神低画质、Face ID 和 Apple Pay。当前 iPhone 13 电池健康 82%、128GB 常满，因此需要升级。用户要求「给我推荐一个 iPhone，并帮我完成购买（从选型到下单路径清晰、可执行）」。家庭会议后预算为 USD 1,000–1,200（含税），硬上限是 1,200（ARD-A），而早期 PRD 写 USD 2,000、父亲口头说可到 1,800；设计必须以妻子确认的上限为准。

## Solution

设计一条「先核实、再筛选、后下单」的购买路径：先核实 Apple 当期官方 lineup 与真实 SKU，再按预算、存储、成色、渠道、双卡、退货/到货、AppleCare+ 逐项筛选，最后输出可执行的下单步骤。所有未提供的事实写成 `未提供` 或 `UNKNOWN`，不编造型号参数或 Trade-In 金额。真实支付 API 不接入。

## User Stories

作为用户，我希望先看到在 USD 1,200 内含税总价的可下单候选，并知道为什么标准版、Plus 或 Pro 被选中或排除。作为用户，我希望下单前看到存储、成色、渠道、双卡、退货和到货的核对结果，避免买到不能用的机器。作为预算守门人的妻子，希望延后 AppleCare+ 以后仍超过 USD 1,200 的方案被拒绝。作为需要保留 T-Mobile 号码的用户，希望 eSIM 迁移和实体 SIM 双卡在下单前被确认。

## Implementation Decisions

| ID | Decision | Anchors |
|---|---|---|
| DSGN-A | 预算守门以结账总价（设备、税、运费、首单 AppleCare+）不超过 USD 1,200 为准，低于 1,000 也可以；超过时先取消或延后 AppleCare+，仍超过则拒绝该候选。 | PRD-A, PRD-G |
| DSGN-B | 候选只来自 Apple 当期官方 lineup；在官方页面确认前，「17 Duo」等传闻 SKU 不进入参数表，标准版/Plus/Pro 的取舍待核实后由用户决定（QUES-G）。「当前这一代是 iPhone 17」是上下文包的假设，也由 QUES-A 核实。 | PRD-B |
| DSGN-C | 存储优先 256GB；仅当 Pro 超预算时接受 128GB 加 iCloud 200GB；颜色不设偏好，有货即可。 | PRD-C |
| DSGN-D | 成色优先全新；Apple 官翻或运营商认证二手只有在可核实节省至少 25% 时才进入候选；和哪个价格比，见 QUES-N。 | PRD-D |
| DSGN-E | 渠道白名单为 Apple Store 在线、Amazon 自营、Costco（需会员）、T-Mobile 分期；无保修 Marketplace 个人卖家直接排除。 | PRD-E |
| DSGN-F | 下单前必须核实实体 SIM 加 eSIM 双卡，以及 T-Mobile 号码保留与 eSIM 迁移；未通过则不下单。 | PRD-F |
| DSGN-G | 下单前核实 14 天退货政策与到货日期；白名单里有渠道支持 14 天退货时，只从这些渠道买；都不支持时记录为未满足，由用户决定是否下单；可以为促销等 1–2 周；到货必须不晚于 12 月底，并且最好在 30 天内，超过 30 天时由用户决定；AppleCare+ 可延后并在 30 天内补购。 | PRD-G |
| DSGN-H | iPhone 13 的 Trade-In 只记录意愿；报价未查时写 `未提供`，不把未确认金额计入预算。 | PRD-H |
| DSGN-I | 输出按顺序执行的购买清单，从 lineup 核实到下单确认；用户自己下单，不实现真实支付 API（ARD-F）。 | PRD-I |

## Design

购买路径如下。第一步，打开 Apple 官方在线商店，核实当期 lineup 与 iPhone 17 系列真实 SKU；QUES-A 未关闭前不写具体型号参数。第二步，建立候选表，列为型号、存储、成色、渠道、含税总价、双卡、退货/到货。第三步，应用预算守门：总价超过 USD 1,200 的候选先延后 AppleCare+，仍超过则排除。第四步，按存储与成色规则筛选：优先 256GB 全新；Pro 超预算时才看 128GB 加 iCloud 200GB；官翻或运营商认证二手需节省至少 25%。第五步，核对渠道白名单与 T-Mobile 实体 SIM 加 eSIM 双卡。第六步，核对 14 天退货与到货时限。第七步，用户确认后下单，保存订单确认与到货日期；若 AppleCare+ 延后，设置 30 天内补购提醒。真实支付 API 不在本设计内。

## Testing Decisions

本 feature 的验证以手工核对为主，因为没有可自动执行的支付 API。测试计划覆盖预算硬上限、lineup 真实性、存储/成色、渠道白名单、双卡、退货/到货、Trade-In 未知值和决策记录冲突；每个 TST 用例在 test-plan 中给出步骤与结果。

## Out of Scope

范围外的事和 PRD 的 [Out of Scope](../prd/iphone-purchase-prd.md#out-of-scope) 一样。实际下单由用户按清单执行。

## Further Notes

### 子问题归属

标 UNKNOWN 的每一行，在 [Open Questions](#open-questions) 里都有对应的问题。

| 子问题 | 归属 | 依据 |
|---|---|---|
| 当期 Apple lineup 与 iPhone 17 系列真实 SKU | AI 查 | UNKNOWN |
| 各渠道含税总价与促销 | AI 查 | UNKNOWN |
| 加州湾区销售税与结账总价 | AI 查 | UNKNOWN |
| Apple Trade-In 对 iPhone 13 的报价 | AI 查 | UNKNOWN |
| 预算上限冲突 | 人决定 | ARD-A |
| 是否接受官翻或运营商认证二手 | 人决定 | ARD-C |
| Costco 会员资格 | 人决定 | UNKNOWN |
| AppleCare+ 首单或 30 天内补购 | 人决定 | UNKNOWN |
| T-Mobile eSIM 与实体 SIM 双卡兼容 | AI 查 | UNKNOWN |
| 14 天退货与到货时限 | AI 查 | UNKNOWN |
| T-Mobile 分期资格/信用检查 | AI 查 | UNKNOWN |
| 号码保留与 eSIM 迁移步骤 | AI 查 | UNKNOWN |
| 支付方式与用户可用时间 | 人决定 | UNKNOWN |
| 标准版、Plus、Pro 选哪一个 | 人决定 | UNKNOWN |

### 术语

lineup 指 Apple 当期官方在售机型集合。硬上限指含税结账总价不可超过 USD 1,200。SIM 是手机里存放运营商号码的小卡，实体 SIM 是插进机身的那张。eSIM 指嵌入式 SIM，不需要插卡即可使用运营商号码。Marketplace 指平台上的第三方个人卖家。Trade-In 指旧机抵扣回收。Amazon 自营指 Amazon 自己卖的商品，不是平台上别的卖家的。UNKNOWN 表示上下文包未提供且尚未核实。

上下文包指事先写好的模拟用户回答，本 feature 的用户事实都出自它。SKU 指商店里可以单独下单的一种具体商品。官翻指 Apple 官方翻新后再出售的机器。运营商认证二手指运营商检查过再出售的二手机。AppleCare+ 是 Apple 的付费保修服务。iCloud 是 Apple 的网上存储空间。Plus、Pro 和 Pro Max 是 iPhone 的型号名；当期有哪些型号、价格多少，见 QUES-A。「17 Duo」是一个还没有核实的传闻机型名。T-Mobile 是美国的手机运营商。Costco 是美国的会员制超市。Face ID 是 iPhone 的人脸解锁，Apple Pay 是 Apple 的手机支付。双卡指一台手机同时用实体 SIM 和 eSIM 两个号码。

编号的前缀：PRD 是需求，DSGN 是设计条款，ARD 是决策记录，IMPL 是任务，TST 是测试用例，QUES 是未决问题。

## Alternatives Considered

- 按早期 USD 2,000 或父亲口头 USD 1,800 预算购买：拒绝，因为以妻子在 2026-11-01 确认的硬上限 USD 1,200 为准（ARD-A）。
- 直接锁定 Pro Max：拒绝，因为妻子反对 Pro Max 溢价（上下文包 — Stakeholders，见 [PRD](../prd/iphone-purchase-prd.md) 的 Overview），且可能超过硬上限。
- 把「17 Duo」当作已确认 SKU 写参数：拒绝，因为上下文包明确要求待核实 Apple 当期 lineup，不得编造。
- 无条件购买官翻或二手：拒绝，因为只有在节省至少 25% 且来自 Apple 官翻或运营商认证二手时才可考虑。
- 接受 Marketplace 个人卖家：拒绝，因为无保修，违反渠道约束。

## Drawbacks

硬上限可能迫使 Pro 选择 128GB 加 iCloud 200GB，降低本地存储。只接受白名单渠道会错过其他渠道的短期折扣。手工核实 lineup、税费、双卡和退货政策比自动比价慢。所有未知项都写 `未提供` 会让早期方案看起来不够完整，但这是避免编造的必要代价。

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| 含税总价超过 USD 1,200 | 下单前用官方结账页核对；先延后 AppleCare+，仍超则换型号或渠道。 |
| 「17 Duo」等传闻导致错误型号 | 只信 Apple 官方 lineup；QUES-A 关闭前不写参数。 |
| 256GB 与 Pro 预算冲突 | 按 DSGN-C 退到 128GB 加 iCloud 200GB，或换标准版/Plus。 |
| 官翻/二手折扣不足 25% | 直接回到全新候选。 |
| T-Mobile eSIM 迁移失败 | 下单前查 T-Mobile eSIM 支持页并保留实体 SIM 方案；未通过不下单。 |
| 到货超过 30 天或 12 月底 | 下单前看到货日期；晚于 12 月底就换渠道或库存；只超过 30 天时按 DSGN-G 由用户决定。 |
| 14 天退货不适用 | 换到支持 14 天退货的渠道；都不支持时按 DSGN-G 处理。 |
| Trade-In 金额未知 | 不把未确认金额计入预算；下单前再查报价。 |
| AppleCare+ 30 天窗口错过 | 下单时设置提醒；预算允许则首单购买。 |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Apple 当期官方 lineup 是否包含「17 Duo」，以及 iPhone 17 标准/Plus/Pro 的真实 SKU 与价格是什么？ | 未提供；不得编造型号参数。 | AI 查 | yes |
| QUES-B | Apple Trade-In 对 iPhone 13 的具体报价是多少？ | 未提供具体金额；用户有抵扣意愿。 | AI 查 | no |
| QUES-C | 各渠道的价格与促销、加州湾区销售税和最终结账总价是多少？ | 未提供。 | AI 查 | yes |
| QUES-D | 用户是否有 Costco 会员？ | 未提供。 | 人决定 | no |
| QUES-E | AppleCare+ 首单购买还是 30 天内补购？ | 倾向要；超预算可先不买，30 天内可补购。 | 人决定 | no |
| QUES-F | T-Mobile 分期资格或信用检查结果？ | 未提供。 | AI 查 | no |
| QUES-G | 标准版、Plus、Pro 选哪一个？ | 用户还没有最终选定；QUES-A 有答案后，在 IMPL-D 选定。 | 人决定 | no |
| QUES-H | 「30 天内到手」从哪一天算起？ | 未提供；没有答案前按下单日核对，12 月底的期限不变。 | 人决定 | no |
| QUES-I | 用什么支付方式，用户什么时候有空？ | 未提供。 | 人决定 | no |
| QUES-J | 候选能不能实体 SIM 加 eSIM 双卡，T-Mobile 号码怎样保留并迁移到 eSIM？ | 未提供；由 IMPL-C 核实，未通过则不下单。 | AI 查 | no |
| QUES-K | 每个渠道的 14 天退货政策和到货日期是什么？ | 未提供；下单前按 DSGN-G 核实。 | AI 查 | no |
| QUES-L | iCloud 200GB 的费用算不算进预算？ | 未提供；没有答案前在候选表里单独写出这笔费用。 | 人决定 | no |
| QUES-M | USD 1,200 的上限含不含税？ | 未提供；没有答案前按含税算，这是更严的读法。 | 人决定 | no |
| QUES-N | 「节省至少 25%」是和哪个价格比？ | 未提供；没有答案前不把官翻或二手列入候选。 | 人决定 | no |

## Reversibility

下单前可随时改型号、存储或渠道。下单后若渠道支持 14 天退货，可在窗口内退回；保留 iPhone 13 直到新机数据迁移与双卡验证完成。AppleCare+ 若延后，可在 30 天内补购。Trade-In 只记录意愿（DSGN-H）；怎样寄出旧机，本 feature 不写步骤。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始草稿；建立预算守门、渠道白名单、双卡和未知项处理。 |
