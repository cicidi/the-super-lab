---
feature: spec-ticket
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# spec-ticket — 需求

本篇写用户对 `spec-ticket` 这个 skill 的需求。skill 已经实现，文件是 `skills/spec-ticket/SKILL.md`。
实现方案见 [design](../design/spec-ticket-design.md)。
决策的来由见 [decision-history](../decision-history/spec-ticket-decision-history.md)。
PRD-A 到 PRD-J 来自用户 2026-11-24（会话 80291c19）的原话和问答，下文简称"用户 2026-11-24"；后来加的条目各自写明出处。

## Overview

ticket 指 issue tracker 上的一条工单；issue tracker 是问题跟踪系统，例如 GitHub Issues 或 Jira。
impl-plan 是 spec 里的实施计划文档，每一步写成一个 `IMPL-*` 小节，并写明它依赖谁、挡住谁、怎样算完成。
`spec-ticket` 读一份 impl-plan，为每条 `IMPL-*` 开一张工单，发到用户配置的 tracker。
用户的出发点是："to ticket 可以转成jira 或者github issue 。 看用户自己的配置"（用户 2026-11-24）。
灵感来自 Matt Pocock 的 to-tickets；to-tickets 已在 commit `5370f61` 移除（PRD-I）。
与它配对的上游新 skill 是 spec-ingest，负责把聊天和已有材料整理进 spec，见
`docs/features/skill-factory/features/spec-ingest/prd/spec-ingest-prd.md`。

## Goals and Success Metrics

目标一：把 impl-plan 里已经拆好的每一步，变成 tracker 上能看、能跟踪的工单（PRD-A）。
目标二：tracker 由用户自己选，GitHub、Jira 或本地文件都行（PRD-B）。
用途说明：用户说这"只是为了demo/track job"，"目前没发现什么实际用途。比如提高 工作效率，准确度"（用户 2026-11-24）。
所以本 skill 的目标是演示和跟踪进度，不承诺提高效率或准确度。
成功指标：UNKNOWN。用户没有给出可量化的指标；可检查的底线是重跑不产生重复工单（PRD-E）。

## User Stories

- 作为开发者，impl-plan 定稿后，我调用 spec-ticket，每条 IMPL 在 tracker 上都有一张对应的工单。
- 作为开发者，我在工单上能看出哪张挡住哪张，知道哪些现在能开工。
- 作为开发者，我在 impl-plan 里加了新的 IMPL，再跑一次，只多出新的那几张，旧的不重复。
- 作为演示者，我想给别人看"spec 里的计划"和"tracker 上的工单"是一一对应的。

## Functional Requirements

**PRD-A 一条 IMPL 一张工单。** 用户说"to ticket 可以是impl 也要对应git issue or jira"（用户 2026-11-24）。
用户同意的最小方案是：读 impl-plan 里的每条 `IMPL-*`，每条开一张工单（Q8"按照建议来"）。

**PRD-B 按用户配置选 tracker。** 可选 GitHub issue、Jira 或本地 markdown，"看用户自己的配置"（用户 2026-11-24）。
配置是 CLAUDE 文件里的一行 `tracker:`，没有配置就写本地；用户 2026-12-07 确认（ARD-C、ARD-T，读取的顺序见 design 的 [DSGN-C](../design/spec-ticket-design.md)）。

**PRD-C 阻塞关系来自 IMPL 自己写的依赖。** 每条 IMPL 写明依赖谁、挡住谁（`skills/spec-organize/SPEC-STANDARD.md`）。
工单之间的阻塞边（谁必须先完成）照这两项连，不另行推断（用户 2026-11-24，Q8）。

**PRD-D 记下 IMPL 和工单的对应关系。** 工单开在 GitHub 或 Jira 时，对应表是 `docs/features/<f>/raw/state/spec-ticket-map.md`（用户 2026-11-24，Q8）。
这个目录被 git 忽略（`.gitignore` 的 `docs/features/**/raw/` 规则），不进提交。
工单存在本机时，文件放在 `~/.ww/tracker/<f>/issues/`：每个 feature 一个文件夹，在所有仓库之外。文件名就是对应关系，不另存表（ARD-J）。

**PRD-E 重跑只加新的，不重复。** 再次运行时只为新出现的 IMPL 开工单，已开过的不再开（用户 2026-11-24，Q8）。

**PRD-F 单向，不回写。** 不做双向同步，也不把工单状态写回 spec 文档（用户 2026-11-24，Q8）。
双向同步指 tracker 上的改动会自动反映回 spec，反之亦然。

**PRD-G 保留 Jira，给其他人用。** 用户说"jira 保留，给其他人用。保留三个选项"（用户 2026-11-24 审阅）。 本机没有 Jira 连接：没有 Jira 的 MCP 服务；GitHub 有 gh 命令行和 GitHub MCP。
所以 Jira 这一路在本机没法对着真的 Jira 实测，只对照模拟服务器跑过（design 的 Testing Decisions）；早先"先只留接口"（Q8）的决定已被取代（ARD-I）。只支持云版 Jira，不支持自建版（ARD-P）。

**PRD-H 有阻塞问题时不开工单。** wayfinder 规定：feature design 里有标为 blocking 的 `QUES-*` 还开着时，
不开始下游工作，包括拆工单（`import-skills/wayfinder/SKILL.md` 的 PIPE-E-A 规则）。spec-ticket 同样遵守。
该 feature 下面每一级子 feature 的 design 也算在内；父 feature 的不算（ARD-U）。

**PRD-I 取代 to-tickets。** 用户说 Matt 的 to-spec 和 to-tickets"可以去掉"（用户 2026-11-24，Q5）。
移除在新 skill 可用之后进行；引用旧 skill 的文件（`grep -rln 'to-spec\|to-tickets'` 找到的每一个），在同一次改动里改指向。
顺序是：spec、spec-review、用户审阅、写 SKILL.md、最后移除旧 skill 并改指向（用户 2026-11-24，Q9）。

**PRD-J 每个 feature 一个总 issue。** 有地图时是地图，否则是母工单（spec-driven-development 的 ARD-DC）。母工单正文只放已存在的 PRD、design 和 impl-plan 的链接，不抄内容；每张 IMPL 工单都挂在它下面。
用户选了方案 B（用户 2026-11-24 审阅回复"B"），见 decision-history 的 [ARD-O](../decision-history/spec-ticket-decision-history.md#ard-o)。
feature 还没有总 issue 时，第一次写交接或单独开工单会先开一张母工单；接手时不开，只报告还没有记录。
会话结束后由脚本自动写的交接也一样，没有总 issue 就先开一个（spec-driven-development 的 ARD-DD）。

**PRD-K 负责 tracker 上的认领和交接。** 用户说"spec-ticket 用来做交接的 skill"（用户 2026-12-07）。交接放在 feature 一层，新的分支或工作目录接手时先读交接（SDD 的 [ARD-CT](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)）。

**PRD-L 交接要写全。** 写明这次做了什么、还剩什么、定了什么和原因、文件在哪、有哪些坑、下一步做什么。每一项都写，没有就写「无」。
用户 2026-12-14 指出，只写做了什么不够（spec-driven-development 的 ARD-DC）。

**PRD-M 工单只存在本机时要警告。** 在用 SDD 的仓库（有 `docs/features/spec-driven-development/`）里，工单最后落到本机文件时，报告最上面必须写警告。
用户 2026-12-25：「要写，最上面写警告」（ARD-V）。

**PRD-N Jira 上也能认领和交接。** tracker 是 Jira 时，开单张工单、认领、完成、交接、接手这五个操作都有写法。
它们没有对着真的 Jira 跑过，报告里要写明这一点。用户 2026-12-25 选了补全、不测（ARD-W）。

**PRD-O 小任务可以单独开一张工单。** 没有未定的决定、也没有 impl-plan 的小任务，直接开一张工单，挂在总 issue 下面。
三种 tracker 都支持；存在本机时不覆盖已有的文件。本机的做法是用户 2026-12-25 要求补的（design 的 QUES-I）。

**PRD-P 交接时放开认领。** 交接列出的每张没做完的工单，都要写明已经交出，下一个会话不用等 24 小时就能接手。GitHub、Jira 和本机都一样。
脚本自动写的交接不放开认领（spec-driven-development 的 PIPE-H-E）。

**PRD-Q 已经结束的工单不能再认领。** 工单已经关闭或完成时，停下并报告；要不要重新打开由用户定。
这一条是 agent 2026-12-25 加的，用户没有逐条确认。

**PRD-R 工作提交以后才能标完成。** 测试通过、审查做完、改动已经提交，才把工单标成完成，并在工单上写下提交号。
「已经提交」是 agent 2026-12-25 补的，因为完成的那句话里要写提交号。

**PRD-S 固定的步骤由命令做。** 认领、完成、建工单、找下一张、按计划开工单、交接、接手，凡是步骤固定的部分都由脚本做，模型只写内容和做判断。Jira 除外，仍照 PRD-N 手工做；这个例外是 agent 定的。
这是用户 2026-12-27 定的方向（SDD 的 [ARD-EM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-em)），用到 tracker 上是 ARD-Y。做法见 design 的 [DSGN-P](../design/spec-ticket-design.md)。

## Out of Scope

v1 不做：双向同步、把状态写回 spec（PRD-F）。
不重新切分工作：to-tickets 的纵向切片（tracer bullet）不要了，切分已在 impl-plan 里做完（PRD-A）。
不写 spec 文档，那是 spec-ingest 和 spec-write 的事；不写代码，那是 implement 的事。

## Resources Needed

GitHub 这一路需要本机装好并登录 gh 命令行（本机已有）。
Jira 这一路需要 Jira 网址、账号邮箱、API token 和项目 key（环境变量），本机目前没有（PRD-G）。
输入需要一份已过 spec-review 的 impl-plan（PRD-A、PRD-H）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按用户 2026-11-24 的问答写出 spec-ticket 的前瞻式 PRD |
| — | 2026-11-24 | 按审阅改 PRD-D（本地路径）、PRD-G（保留 Jira）、PRD-I（改指向清单） |
| — | 2026-12-07 | 加 PRD-K：认领和交接（ARD-T） |
| — | 2026-11-24 | 加 PRD-J：每个 feature 一张母工单（ARD-O） |
| — | 2026-11-24 | 背景改为现状：to-tickets 已移除（5370f61） |
| — | 2026-12-14 | PRD-J：有地图的 feature 不再开母工单（spec-driven-development 的 ARD-DC） |
| — | 2026-12-25 | PRD-H：子 feature 的阻塞问题也挡住父 feature 开工单（ARD-U） |
| — | 2026-12-26 | 改掉过时的话（tracker #156）：skill 已经实现；PRD-B 的配置和 PRD-G 的云版已定；PRD-D 的本地工单在 `~/.coworker/tracker/` 下。PRD-J 补上何时开总 issue |
| — | 2026-12-26 | 加 PRD-L 到 PRD-R：按已经实现的做法补写（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | PRD-B 里 design 的 DSGN-C、PRD-J 里的 ARD-O 带上链接（SDD 的 ARD-EF） |
| 0.2.0 | 2026-12-27 | 订正 PRD-G、PRD-J：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.4.0 | 2026-12-28 | 加 PRD-S：固定的步骤由命令做（ARD-Y）。按例外做（ARD-ED；这次改动是用户要求的） |
