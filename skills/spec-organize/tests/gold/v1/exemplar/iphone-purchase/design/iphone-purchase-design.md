---
feature: iphone-purchase
type: design
state: draft
---

## Problem Statement

用户需要一台自用主力 iPhone，用于日常通讯、微信、拍照/短视频、偶尔原神低画质、Face ID 和 Apple Pay。当前 iPhone 13 电池健康 82%、128GB 常满，因此需要升级。用户要求「给我推荐一个 iPhone，并帮我完成购买（从选型到下单路径清晰、可执行）」。家庭会议后预算为 USD 1,000–1,200（含税）硬上限（ARD-A），而早期 PRD 写 USD 2,000、父亲口头说可到 1,800；设计必须以妻子确认的上限为准。

## Solution

设计一条「先核实、再筛选、后下单」的购买路径：先核实 Apple 当期官方 lineup 与真实 SKU，再按预算、存储、成色、渠道、双卡、退货/到货、AppleCare+ 逐项筛选，最后输出可执行的下单步骤。所有未提供的事实写成 `未提供` 或 `UNKNOWN`，不编造型号参数或 Trade-In 金额。真实支付 API 不接入。

## User Stories

作为用户，我希望先看到在 USD 1,200 内含税总价的可下单候选，并知道为什么标准版、Plus 或 Pro 被选中或排除。作为用户，我希望下单前看到存储、成色、渠道、双卡、退货和到货的核对结果，避免买到不能用的机器。作为预算守门人的妻子，希望任何超过 USD 1,200 的方案被直接拒绝。作为需要保留 T-Mobile 号码的用户，希望 eSIM 迁移和实体 SIM 双卡在下单前被确认。

## Implementation Decisions

| ID | Decision | Anchors |
|---|---|---|
| DSGN-A | 预算守门以结账总价（设备、税、运费、首单 AppleCare+）不超过 USD 1,200 为准；超过时先取消或延后 AppleCare+，仍超过则拒绝该候选。 | PRD-A, PRD-G |
| DSGN-B | 候选只来自 Apple 当期官方 lineup；在官方页面确认前，「17 Duo」等传闻 SKU 不进入参数表，标准版/Plus/Pro 的取舍待核实后决定。 | PRD-B |
| DSGN-C | 存储优先 256GB；仅当 Pro 超预算时接受 128GB 加 iCloud 200GB；颜色不设偏好，有货即可。 | PRD-C |
| DSGN-D | 成色优先全新；Apple 官翻或运营商认证二手只有在可核实节省至少 25% 时才进入候选。 | PRD-D |
| DSGN-E | 渠道白名单为 Apple Store 在线、Amazon 自营、Costco（需会员）、T-Mobile 分期；无保修 Marketplace 个人卖家直接排除。 | PRD-E |
| DSGN-F | 下单前必须核实实体 SIM 加 eSIM 双卡，以及 T-Mobile 号码保留与 eSIM 迁移；未通过则不下单。 | PRD-F |
| DSGN-G | 下单前核实 14 天退货政策与到货日期；到货不得晚于 30 天且不晚于 12 月底；AppleCare+ 可延后并在 30 天内补购。 | PRD-G |
| DSGN-H | iPhone 13 的 Trade-In 只记录意愿；报价未查时写 `未提供`，不把未确认金额计入预算。 | PRD-H |
| DSGN-I | 输出按顺序执行的购买清单，从 lineup 核实到下单确认；不实现真实支付 API。 | PRD-I |

## Design

购买路径如下。第一步，打开 Apple 官方在线商店，核实当期 lineup 与 iPhone 17 系列真实 SKU；QUES-A 未关闭前不写具体型号参数。第二步，建立候选表，列为型号、存储、成色、渠道、含税总价、双卡、退货/到货。第三步，应用预算守门：总价超过 USD 1,200 的候选先延后 AppleCare+，仍超过则排除。第四步，按存储与成色规则筛选：优先 256GB 全新；Pro 超预算时才看 128GB 加 iCloud 200GB；官翻或运营商认证二手需节省至少 25%。第五步，核对渠道白名单与 T-Mobile 实体 SIM 加 eSIM 双卡。第六步，核对 14 天退货与到货时限。第七步，用户确认后下单，保存订单确认与到货日期；若 AppleCare+ 延后，设置 30 天内补购提醒。真实支付 API 不在本设计内。

## Testing Decisions

本 feature 的验证以手工核对为主，因为没有可自动执行的支付 API。测试计划覆盖预算硬上限、lineup 真实性、存储/成色、渠道白名单、双卡、退货/到货、Trade-In 未知值和决策记录冲突；每个 TST 用例在 test-plan 中给出步骤与结果。

## Out of Scope

真实支付 API 集成、自动下单、未核实型号参数、Marketplace 个人卖家、价格预测、未经查询的 Trade-In 金额估算不在本设计范围。实际下单由用户按清单执行。

## Further Notes

### 子问题归属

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

### 术语

lineup 指 Apple 当期官方在售机型集合。硬上限指含税结账总价不可超过 USD 1,200。eSIM 指嵌入式 SIM，不需要插卡即可使用运营商号码。Marketplace 指平台上的第三方个人卖家。Trade-In 指旧机抵扣回收。UNKNOWN 表示上下文包未提供且尚未核实。

## Alternatives Considered

- 按早期 USD 2,000 或父亲口头 USD 1,800 预算购买：拒绝，因为妻子在 2026-11-01 确认的 USD 1,000–1,200 硬上限为准（ARD-A）。
- 直接锁定 Pro Max：拒绝，因为妻子反对 Pro Max 溢价，且可能超过硬上限。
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
| 到货超过 30 天或 12 月底 | 下单前看到货日期；超期则换渠道或库存。 |
| 14 天退货不适用 | 换到支持 14 天退货的渠道；若不可能，记录为未满足。 |
| Trade-In 金额未知 | 不把未确认金额计入预算；下单前再查报价。 |
| AppleCare+ 30 天窗口错过 | 下单时设置提醒；预算允许则首单购买。 |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Apple 当期官方 lineup 是否包含「17 Duo」，以及 iPhone 17 标准/Plus/Pro 的真实 SKU 与价格是什么？ | 未提供；不得编造型号参数。 | AI 查 | yes |
| QUES-B | Apple Trade-In 对 iPhone 13 的具体报价是多少？ | 未提供具体金额；用户有抵扣意愿。 | AI 查 | no |
| QUES-C | 加州湾区销售税与最终结账总价是多少？ | 未提供。 | AI 查 | yes |
| QUES-D | 用户是否有 Costco 会员？ | 未提供。 | 人决定 | no |
| QUES-E | AppleCare+ 首单购买还是 30 天内补购？ | 倾向要；超预算可先不买，30 天内可补购。 | 人决定 | no |
| QUES-F | T-Mobile 分期资格或信用检查结果？ | 未提供。 | AI 查 | no |

## Reversibility

下单前可随时改型号、存储或渠道。下单后若渠道支持 14 天退货，可在窗口内退回；保留 iPhone 13 直到新机数据迁移与双卡验证完成。AppleCare+ 若延后，可在 30 天内补购。Trade-In 应在数据迁移和新机验证后再寄出，避免不可逆丢失旧机。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始草稿；建立预算守门、渠道白名单、双卡和未知项处理。 |
