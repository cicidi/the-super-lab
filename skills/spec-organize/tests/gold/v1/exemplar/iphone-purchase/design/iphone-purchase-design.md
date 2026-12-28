---
feature: iphone-purchase
type: design
state: draft
---

## Problem Statement

用户需要一台自用主力 iPhone，用于日常通讯、微信、拍照/短视频、偶尔原神低画质、Face ID 和 Apple Pay。当前 iPhone 13 的电池和存储状况见 PRD 的 [Overview](../prd/iphone-purchase-prd.md#overview)，因此需要升级。用户要求「给我推荐一个 iPhone，并帮我完成购买（从选型到下单路径清晰、可执行）」，原文在 `skills/spec-organize/tests/gold/v1/requirement.md`。预算前后有过三个说法，设计以妻子确认的硬上限为准（[PRD-A](../prd/iphone-purchase-prd.md#functional-requirements)，理由见 [ARD-A](../decision-history/iphone-purchase-decision-history.md#ard-a--预算上限)）。

## Solution

设计一条「先核实、再筛选、后下单」的购买路径，步骤见 [Design](#design)。没有查到或用户没有给的事实不编造，写法见[术语](#术语)。真实支付 API 不接入（ARD-F）。

## Implementation Decisions

| ID | Decision | 对应需求 |
|---|---|---|
| DSGN-A | 结账总价包括设备、税、运费和首单 AppleCare+，不得超过 [PRD-A](../prd/iphone-purchase-prd.md#functional-requirements) 的硬上限；没有下限。分期付款的，按全部付款之和算（QUES-Q）。超过时，先把 AppleCare+ 移出首单再算一次，以后仍可补购（DSGN-G）。不含 AppleCare+ 仍超过硬上限的，拒绝该候选。以后补购的 AppleCare+ 暂不算进硬上限（QUES-P）。 | PRD-A, PRD-G |
| DSGN-B | 候选只来自 Apple 当期官方 lineup 里的标准版、Plus 和 Pro，不列 Pro Max（PRD-B）；在官方页面确认前，「17 Duo」等传闻 SKU 不进入参数表，标准版/Plus/Pro 的取舍待核实后由用户决定（QUES-G）。「当前这一代是 iPhone 17」是上下文包的假设，也由 QUES-A 核实。 | PRD-B |
| DSGN-C | 存储至少 256GB；仅当 Pro 超预算时接受 128GB 加 iCloud 200GB；颜色不设偏好，有货即可。 | PRD-C |
| DSGN-D | 成色优先全新；Apple 官翻或运营商认证二手只有在可核实节省至少 25% 时才进入候选；和哪个价格比，见 [QUES-N](#open-questions)。 | PRD-D |
| DSGN-E | 渠道白名单就是 [PRD-E](../prd/iphone-purchase-prd.md#functional-requirements) 列出的四个渠道；无保修的 Marketplace 个人卖家直接排除。 | PRD-E |
| DSGN-F | 下单前必须核实实体 SIM 加 eSIM 双卡，以及 T-Mobile 号码保留与 eSIM 迁移；未通过则不下单。出国要用当地的 SIM，所以还要核实是不是无锁机（QUES-R）。 | PRD-F |
| DSGN-G | 选定候选之前，核实每个渠道的 14 天退货政策和到货日期。白名单里有渠道支持 14 天退货时，只从这些渠道买，其他渠道的候选排除。都不支持时，候选保留，标上「无 14 天退货」，由用户决定是否下单。到货必须不晚于 12 月底，最好在 30 天内；超过 30 天的，由用户决定。用户可以为了促销多等 1–2 周再下单，上面的到货期限不变。首单不买 AppleCare+ 的，可以在 30 天内补购；从哪天算起，要在下单前核实（QUES-O）。 | PRD-G |
| DSGN-H | iPhone 13 的 Trade-In 只记录意愿；报价未查时写 `未提供`，不把未确认金额计入预算。 | PRD-H |
| DSGN-I | 输出按顺序执行的购买清单，从 lineup 核实到下单确认；用户自己下单，不实现真实支付 API（ARD-F）。 | PRD-I |
| DSGN-J | 硬条件是硬上限、存储、成色、渠道、双卡、无锁机和 12 月底到货，分别见 [DSGN-A](#implementation-decisions)、DSGN-C 到 DSGN-G。没有一个候选全部满足时，停下，写明每个候选缺哪一条，由用户决定放宽哪一条或者不买；不替用户放宽。14 天退货不是硬条件，因为上下文包写的是「若可能」：标了「无 14 天退货」的候选不算缺一条，按 [DSGN-G](#implementation-decisions) 处理。 | PRD-J |

## Design

购买路径如下。

1. 打开 Apple 官方在线商店，核实当期 lineup 与 iPhone 17 系列真实 SKU；QUES-A 未关闭前不写具体型号参数。
2. 建立候选表，列为型号、存储、成色、渠道、含首单 AppleCare+ 的结账总价、不含它的结账总价、iCloud 费用、双卡、退货、到货。
3. 按 [DSGN-A](#implementation-decisions) 检查预算。
4. 按 [DSGN-C](#implementation-decisions) 和 [DSGN-D](#implementation-decisions) 检查存储与成色。
5. 按 [DSGN-E](#implementation-decisions) 和 [DSGN-F](#implementation-decisions) 检查渠道与双卡。
6. 按 [DSGN-G](#implementation-decisions) 检查 14 天退货与到货时限。
7. 从剩下的候选里由用户选定一个；一个都不剩时，按 [DSGN-J](#implementation-decisions) 停下。
8. 用户确认后下单，保存订单确认与到货日期；首单没买 AppleCare+ 的，设置补购提醒。

## Testing Decisions

本 feature 的验证以手工核对为主，因为没有可自动执行的支付 API。用例、步骤和结果见 test-plan 的 [Test Cases](../test-plan/iphone-purchase-test-plan.md#test-cases)。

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
| Apple Trade-In 对 iPhone 13 的报价 | 人决定 | UNKNOWN |
| 预算上限冲突 | 人决定 | ARD-A |
| 是否接受官翻或运营商认证二手 | 人决定 | ARD-C |
| Costco 会员资格 | 人决定 | UNKNOWN |
| AppleCare+ 首单或 30 天内补购 | 人决定 | UNKNOWN |
| T-Mobile eSIM 与实体 SIM 双卡兼容 | AI 查 | UNKNOWN |
| 14 天退货与到货时限 | AI 查 | UNKNOWN |
| T-Mobile 分期资格或信用检查 | 人决定 | UNKNOWN |
| 号码保留与 eSIM 迁移步骤 | AI 查 | UNKNOWN |
| 支付方式与用户可用时间 | 人决定 | UNKNOWN |
| 标准版、Plus、Pro 选哪一个 | 人决定 | UNKNOWN |
| AppleCare+ 的 30 天补购期从哪一天算起 | AI 查 | UNKNOWN |
| 以后补购的 AppleCare+ 算不算进硬上限 | 人决定 | UNKNOWN |
| 分期付款怎样和硬上限比 | 人决定 | UNKNOWN |
| 候选是不是无锁机 | AI 查 | UNKNOWN |
| 「30 天内到手」从哪一天算起 | 人决定 | UNKNOWN |
| iCloud 费用算不算进预算 | 人决定 | UNKNOWN |
| 硬上限含不含税 | 人决定 | UNKNOWN |
| 「节省至少 25%」和哪个价格比 | 人决定 | UNKNOWN |

### 术语

USD 指美元。成色指机器的新旧状况：全新、Apple 官翻，或运营商认证二手。首单指买手机的那一次下单；补购指下单以后再单独买。lineup 指 Apple 当期官方在售机型集合。结账总价指为这次购买要付的全部钱，包括哪几项、分期怎么算，见 [DSGN-A](#implementation-decisions)。硬上限指结账总价不能超过的金额，数字见 [PRD-A](../prd/iphone-purchase-prd.md#functional-requirements)。硬条件指不满足就不能下单的条件，见 [DSGN-J](#implementation-decisions)。SIM 是手机里存放运营商号码的小卡，实体 SIM 是插进机身的那张。eSIM 指嵌入式 SIM，不需要插卡即可使用运营商号码。Marketplace 指平台上的第三方个人卖家。Trade-In 指旧机抵扣回收。Amazon 自营指 Amazon 自己卖的商品，不是平台上别的卖家的。`未提供` 是上下文包的回答，表示用户没有给出这件事。`UNKNOWN` 表示这件事还没有查证，或者还没有人决定。

上下文包指事先写好的模拟用户回答，本 feature 的用户事实都出自它。SKU 指商店里可以单独下单的一种具体商品。官翻指 Apple 官方翻新后再出售的机器。运营商认证二手指运营商检查过再出售的二手机。AppleCare+ 是 Apple 的付费保修服务。iCloud 是 Apple 的网上存储空间。Plus、Pro 和 Pro Max 是 iPhone 的型号名；当期有哪些型号、价格多少，见 [QUES-A](#open-questions)。「17 Duo」是一个还没有核实的传闻机型名。T-Mobile 是美国的手机运营商。T-Mobile 分期指在 T-Mobile 买手机、按月付款。号码保留指换了手机还用原来的号码。Costco 是美国的会员制超市。Face ID 是 iPhone 的人脸解锁，Apple Pay 是 Apple 的手机支付。API 指一个程序提供给别的程序调用的接口；真实支付 API 指能真的付款的那一种。无锁机指没有绑定某一家运营商、能用别家 SIM 的手机。双卡指一台手机同时用实体 SIM 和 eSIM 两个号码。

编号的前缀：PRD 是需求，DSGN 是设计条款，ARD 是决策记录，IMPL 是任务，TST 是测试用例，QUES 是未决问题。

## Alternatives Considered

- 按更早的两个预算数字购买：拒绝，理由见 [ARD-A](../decision-history/iphone-purchase-decision-history.md#ard-a--预算上限)。
- 把 Pro Max 列入候选：拒绝，理由见 [PRD-B](../prd/iphone-purchase-prd.md#functional-requirements)。
- 把「17 Duo」当作已确认 SKU 写参数：拒绝，因为上下文包明确要求待核实 Apple 当期 lineup，不得编造。
- 无条件购买官翻或二手：拒绝，理由见 [ARD-C](../decision-history/iphone-purchase-decision-history.md#ard-c--成色与存储)。
- 接受 Marketplace 个人卖家：拒绝，理由见 [ARD-B](../decision-history/iphone-purchase-decision-history.md#ard-b--购买渠道)。
- 没有合格候选时自动放宽一条：拒绝，因为上下文包没有说哪一条可以放宽。

## Drawbacks

硬上限可能迫使 Pro 用 [DSGN-C](#implementation-decisions) 的例外，降低本地存储。只接受白名单渠道会错过其他渠道的短期折扣。手工核实 lineup、税费、双卡和退货政策比自动比价慢。所有未知项都写 `未提供` 会让早期方案看起来不够完整，但这是避免编造的必要代价。

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| 含税总价超过硬上限 | 下单前用官方结账页核对，超过时按 [DSGN-A](#implementation-decisions) 处理；仍超则换型号或渠道，都超时按 [DSGN-J](#implementation-decisions) 处理。 |
| 当期机型都没有实体 SIM 卡槽，或某个渠道卖的没有 | IMPL-C 先核实（QUES-J）；没有一个候选满足时按 [DSGN-J](#implementation-decisions) 处理。 |
| 「17 Duo」等传闻导致错误型号 | 只信 Apple 官方 lineup，按 [DSGN-B](#implementation-decisions) 处理。 |
| 256GB 与 Pro 预算冲突 | 按 [DSGN-C](#implementation-decisions) 的例外处理，或换标准版、Plus。 |
| 买到绑定运营商的手机，出国用不了当地的 SIM | IMPL-C 先核实每个渠道卖的是不是无锁机（QUES-R）。 |
| 官翻或二手的折扣不足 25%（DSGN-D） | 直接回到全新候选。 |
| T-Mobile eSIM 迁移失败 | 下单前查 T-Mobile eSIM 支持页；未通过不下单（DSGN-F）。 |
| 到货日期不符合 [DSGN-G](#implementation-decisions) | 下单前看到货日期；晚于 12 月底就换渠道或库存，都晚时按 [DSGN-J](#implementation-decisions) 处理；其余情况按 [DSGN-G](#implementation-decisions) 处理。 |
| 14 天退货不适用 | 换到支持的渠道；都不支持时按 [DSGN-G](#implementation-decisions) 处理。 |
| Trade-In 金额未知 | 按 [DSGN-H](#implementation-decisions) 处理。 |
| 错过 AppleCare+ 的补购期限 | 预算允许就首单购买；否则下单后马上设提醒，期限见 [QUES-O](#open-questions)。 |

## Open Questions

Blocking 说的是挡不挡写计划。下面的问题都不挡：它们由计划里的任务去查、去问，QUES-B 没有任务回答，但不影响选型。QUES-A、QUES-C、QUES-J、QUES-K 和 QUES-R 没有答案时，没有候选可比，不能给出型号或总价，也不能下单。其余的没有答案也能往下查和比较，暂时怎么做写在答案一栏；到 IMPL-D 和 IMPL-E，要用户选定或确认的，等用户答了才算完成。由哪个任务回答，也写在答案一栏。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Apple 当期这一代是不是 iPhone 17？官方 lineup 是否包含「17 Duo」，以及 iPhone 17 标准/Plus/Pro 的真实 SKU 与价格是什么？ | UNKNOWN；不得编造型号参数。由 IMPL-A 回答；当期不是 17 时，停下问用户。 | AI 查 | no |
| QUES-B | Apple Trade-In 对 iPhone 13 的具体报价是多少？ | 未提供具体金额；用户有抵扣意愿。没有任务回答它：报价要看旧机的状况，用户想抵扣时自己到 Apple 的页面查，金额不影响选型。 | 人决定 | no |
| QUES-C | 各渠道的价格与促销、加州湾区销售税和最终结账总价是多少？ | UNKNOWN。由 IMPL-B 回答。 | AI 查 | no |
| QUES-D | 用户是否有 Costco 会员？ | 未提供；没有答案前不把 Costco 的候选列为可下单。由 IMPL-B 问用户。 | 人决定 | no |
| QUES-E | AppleCare+ 首单购买还是 30 天内补购？ | 倾向要；超预算时怎么办，见 [DSGN-A](#implementation-decisions)。由 IMPL-D 回答。 | 人决定 | no |
| QUES-F | T-Mobile 分期资格或信用检查结果？ | 未提供；没有答案前不把 T-Mobile 分期的候选列为可下单。由 IMPL-B 问用户。 | 人决定 | no |
| QUES-G | 标准版、Plus、Pro 选哪一个？ | 用户还没有最终选定；QUES-A 有答案后，由 IMPL-D 回答。 | 人决定 | no |
| QUES-H | 「30 天内到手」从哪一天算起？ | 未提供；没有答案前按下单日核对，12 月底的期限不变。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-I | 用什么支付方式，用户什么时候有空？ | 未提供；由 IMPL-E 在下单前问用户。 | 人决定 | no |
| QUES-J | 候选能不能实体 SIM 加 eSIM 双卡，T-Mobile 号码怎样保留并迁移到 eSIM？ | UNKNOWN；由 IMPL-C 回答，未通过则不下单。 | AI 查 | no |
| QUES-K | 每个渠道的 14 天退货政策和到货日期是什么？ | UNKNOWN；由 IMPL-B 按 [DSGN-G](#implementation-decisions) 回答。 | AI 查 | no |
| QUES-L | iCloud 200GB 的费用算不算进预算？ | 未提供；没有答案前不算进结账总价，在候选表里单独写出这笔费用。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-M | 硬上限含不含税？ | 未提供；没有答案前按含税算，这是更严的读法。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-N | 「节省至少 25%」是和哪个价格比？ | 未提供；没有答案前不把官翻或二手列入候选。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-O | AppleCare+ 的 30 天补购期从哪一天算起？ | 上下文包写了 30 天，没有写起点；没有答案前从下单日算，这是最早的起点。由 IMPL-D 在 Apple 官方页面核实，天数也一起核对。 | AI 查 | no |
| QUES-P | 以后补购的 AppleCare+ 算不算进硬上限？ | 上下文包只说超预算时可以先不买、以后补购；没有答案前不算进去，但把加上它以后的总数写给用户看。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-Q | 分期付款的候选，用哪个数和硬上限比？ | 未提供；没有答案前按全部付款之和比，这是更严的读法。由 IMPL-D 请用户确认。 | 人决定 | no |
| QUES-R | 每个候选是不是无锁机，T-Mobile 分期买的什么时候解锁？ | UNKNOWN；没有答案前不列为可下单。由 IMPL-C 回答。 | AI 查 | no |

## Reversibility

下单前可随时改型号、存储或渠道。下单后能不能退，看按 [DSGN-G](#implementation-decisions) 核实过的渠道退货政策；保留 iPhone 13，直到用户自己迁移完数据、确认双卡能用。首单没买 AppleCare+ 的，以后还能补购，期限见 [QUES-O](#open-questions)。怎样寄出抵扣的旧机，本 feature 不写步骤（DSGN-H）。

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | 初始草稿；建立预算守门、渠道白名单、双卡和未知项处理。 |
