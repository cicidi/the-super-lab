---
feature: skill-factory
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# skill-factory — 需求

本篇讲 skill-factory 作为一个整体要做到什么。
怎么做见 [design](../design/skill-factory-design.md)，决策见 [decision-history](../decision-history/skill-factory-decision-history.md)，验收见 [test-plan](../test-plan/skill-factory-test-plan.md)，还没做的事见 [impl-plan](../impl-plan/skill-factory-impl-plan.md)。
单个 skill 的需求写在它自己的子 feature 里，本篇不重复。

## Overview

skill 是一个文件夹，里面有一份 `SKILL.md`，告诉 AI agent 遇到某类任务时按什么步骤做。
skill-factory 是存放、创建、检查和分发这些 skill 的地方，仓库名是 `the-super-lab`。
它不绑定某一个 agent：任何读得懂 `SKILL.md` 的 agent 都能用，一个 skill 可以整个文件夹复制到别的项目里。

它服务三类人：

- **写 skill 的人**，想创建、修改和分享可以重复使用的能力。
- **用 AI 助手的人**，想用现成的、验证过的 skill 扩展助手的本领。
- **维护者**，要管 skill 的质量、一致性和版本。

最初的想法和用户原话见 [design 分篇](../design/skill-factory-design-why-and-anatomy.md) 的 DSGN-A 到 DSGN-G。

## Goals and Success Metrics

下面的数字来自 2026-07-24 的第一版 PRD，那一版是从决策记录自动生成的，会话里找不到用户说这些数字的原话（出处 UNKNOWN）。
数字要不要保留，记在 design 的 [QUES-C](../design/skill-factory-design.md#open-questions)。

| 目标 | 成功指标 | 2026-12-13 的情况 |
|---|---|---|
| 增加 skill 的数量 | PRD 通过后 6 个月内有 50 个以上能用的 skill；没有写明哪天算通过，属于 UNKNOWN | 26 个 |
| 守住质量 | 因格式问题被退回的 pull request 少于 5% | 没有统计过 |
| 降低创建的门槛 | 新贡献者做出第一个 skill 的平均时间少于 30 分钟 | 没有测过 |
| 有人在用 | 每月 20 个以上的 fork 或 clone | fork 为 0；clone 没有统计 |
| 从纠正中学习 | 同类纠正重复出现时，能变成一条预防规则 | 有流程，由用户决定何时运行，见 PRD-I |
| 可以重复使用 | 没有写死的绝对路径；个人信息放在 `~/.person_info.md` 或环境变量里（PRD-G） | 2026-12-14 起没有写死的本机路径，`check_skills.py` 会查，见 impl-plan 的 [IMPL-D](../impl-plan/skill-factory-impl-plan.md#impl-d--去掉写死的本机路径) |

## User Stories

- 作为写 skill 的人，我想用一个有引导的流程创建新 skill，这样产出的 `SKILL.md` 格式正确、带示例，并且存在正确的仓库里。
- 作为维护者，我想修改已有的 skill 时先看到差异再保存，这样改动有版本记录、可以追查。
- 作为外部贡献者，我想把别的项目的 skill 导入进来，同时保留原作者和出处。
- 作为使用 agent 的人，我想复制一个文件夹就能用上一个 skill，不用管依赖和运行环境。
- 作为关心质量的人，我想在合并之前自动检查每个 skill，发现格式错误和断掉的引用。
- 作为找 skill 的人，我想在一个地方看到所有 skill 的名字、用途和出处。
- 作为重度用户，我想让反复出现的纠正变成规则，这样同样的错误不再犯。

## Functional Requirements

优先级沿用第一版：P0 是必须有，P1 是应该有，P2 是以后再说。

| 优先级 | 需求 |
|---|---|
| P0 | PRD-A、PRD-B、PRD-E、PRD-G、PRD-J、PRD-L、PRD-O |
| P1 | PRD-C、PRD-F、PRD-I、PRD-K、PRD-N、PRD-P |
| P2 | PRD-D |
| 第一版没有标，或者是后来提出的 | PRD-H、PRD-M、PRD-Q、PRD-R、PRD-S、PRD-T、PRD-U、PRD-V、PRD-W、PRD-X、PRD-Z |

### skill 的一生

**PRD-A 创建。** 提供一个有引导的创建流程：先查有没有类似的，再起草，给用户看过才保存，最后跑检查。
具体步骤归 [skill-builder 的 PRD](../features/skill-builder/prd/skill-builder-prd.md)（PRD-B、PRD-H）。

**PRD-B 修改。** 修改只在源仓库里进行。目标 skill 必须已经存在；保存前给用户看差异。如果改动接近重写，就转去走创建流程。

**PRD-C 导入。** 可以从别的项目导入 skill。导入时保留原名、原作者、许可和带提交号的出处链接，并检查它依赖的文件和 skill 有没有一起导入。导入的 skill 放在单独的 `import-skills/`，带上原作者的许可文件；没有许可证的不导入。

**PRD-D 退役。** 不再用的 skill 可以移除。移除之前先说明它要废弃，以及由谁取代；也可以不删，把它移到 `archived/` 文件夹。移除时要同时处理三个地方：源仓库里的文件夹、引用它的文档、已经装到各个工具里的副本。它的 spec 保留下来，并标明已废弃。

### skill 的样子

**PRD-E 格式。** 每个 skill 有一份 `SKILL.md`。开头的元数据有 `name`、`description`、`license`、`compatibility`、`metadata` 五个字段；正文说明什么时候用、什么时候不用、按什么步骤做。

**PRD-F 命名。** 名字全小写、用连字符连接，说明做什么事，不用笼统的词。`name` 字段和文件夹名一致。导入的 skill 保留原名。

**PRD-G 配置和隐私。** 密钥和个人信息不写进 skill 文件夹，放在 `~/.person_info.md` 或环境变量里。只在某一台机器上成立的路径也不写进去，放在本机的配置文件或环境变量里，运行时再读。

**PRD-H 可以整个搬走。** 除了一个读得懂 `SKILL.md` 的 agent，skill 不要求别的运行环境。确实需要外部工具（例如 Playwright、Whisper）时，在 `SKILL.md` 里写明。

### 质量

**PRD-I 从纠正中学习。** 用户对 AI 的纠正可以记下来；同类纠正重复出现时，可以变成写进 `AGENTS.md` 的预防规则。

**PRD-J 自动检查。** 每个 skill 在合并前都要通过一个脚本检查，至少查元数据、断掉的引用、失效的链接和不存在的路径。凡是改到 skill 的 pull request，都自动跑这个检查。
`SKILL.md` 旁边的方法文件（把一种做法单独写成的 `.md` 文件）也要查。
每个 skill 还要查：有没有写明 spec 在哪，那个文件存不存在，文件里有没有流程图一节。导入的 skill 如果还没有 spec，则是例外。

**PRD-K 帮助测试的 skill。** 工厂里有帮助别的工作做测试的 skill，供其他 skill 调用。

**PRD-L 通过检查并经过批准才合并。** 改动走 pull request，检查通过并且用户同意后，才进入 master 分支。

**PRD-M 导入内容的安全。** 导入的 skill 在合并前要查有没有恶意内容，例如注入命令、读取环境变量里的密钥。

### 文档和分发

**PRD-N 目录。** 有一处列出所有 skill，写明名字、用途，以及是不是导入的。它由脚本生成，不靠手写。

**PRD-O 贡献说明。** README 告诉别人怎样创建和导入 skill。

**PRD-P 决策有记录。** 决策、理由和被否决的方案都能查到，旧决策不删。

**PRD-Q 每个 skill 有 spec。** 每个 skill 有自己的需求、设计和决策文档，和整个项目的文档一起做成可以浏览的网页（用户 2026-10-30，会话 d5833bbe）。设计文档里有流程图，画出这个 skill 的每一步和每个分支；改 skill 先改 spec（ARD-J）。

**PRD-R 一处修改，装进三个工具。** 源仓库是唯一的源头。改完以后，同一份 skill 部署到 Claude Code、OpenCode 和 Cursor（用户 2026-09-24，会话 ef7cf4dd）。

**PRD-S 归属边界。** 和 walter-worker 运行有关的 skill 放在 walter-worker，其余的放在这里（用户 2026-08-02，会话 b682481a）。

**PRD-T 自己造自己。** 创建、修改、导入 skill 的流程，本身也是工厂里的 skill。

**PRD-U 收进常用的本地 skill。** 用户点名要收哪个只在本机的 skill，就把它收进 `personal-skills/`；不按调用次数自动收（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)）。

**PRD-V 名字带出处。** 在支持的工具里，skill 的名字前面带着它所属的包名，让人看得出它是自己写的、个人用的，还是从哪个仓库导入的。源文件里的名字不变（用户 2026-12-25，会话 8613cccd）。

**PRD-W 装成插件后仍找得到文件。** 插件（plugin）是 Claude Code 安装 skill 的单位，安装时整个文件夹会被拷到别处。
skill 引用自己文件夹以外的文件时，从插件的根目录写起（`${CLAUDE_PLUGIN_ROOT}/…`），不用 `../` 这样的相对路径。
写 skill 的规矩 `CONVENTIONS.md` 和 skill 一起部署，在 `the-super-lab` 包的根目录。所有 skill 共用的规则只写在它里面，skill 引用它（[ARD-R](../decision-history/skill-factory-decision-history.md#ard-r)）。
skill 不靠 spec 也完整：模型照着它做事要用的规则、取值和格式，都写在 skill 自己的文件里（[ARD-S](../decision-history/skill-factory-decision-history.md#ard-s)）。

**PRD-X 每个分支都写明怎么走。** skill 里每个判断的每个分支，都要写明接下来做什么。
画流程图时如果发现有分支没写明，先在图里标「没有写」，不猜；等规则补进 skill 以后，图里就不再留这个标记（design 的 QUES-K）。

**PRD-Y 离线开关。** 有的机器上，数据不许往外发。用户写一行设置以后，skill 不上网搜，也不往外部服务发内容；本机能做的部分照做，并说明跳过了哪几步（[ARD-T](../decision-history/skill-factory-decision-history.md#ard-t)）。

**PRD-Z 新旧两种文件名都认得。** walter-worker 把项目的私有内容和共用规则搬到 `AGENTS.local.md` 和 `AGENTS.md`。skill 和工具在搬过的项目里找得到它们，在没有搬的项目里照旧找到 `CLAUDE.local.md` 和 `CLAUDE.md`。两个文件都在时，旧文件里写的不会不声不响地丢掉。

## Out of Scope

- **规定要有哪些 skill。** 本篇讲平台，不讲某个 skill 的内容。
- **自带一个 AI agent。** 工厂依赖外部的 agent，例如 Claude Code 和 OpenCode。
- **市场或注册中心。** 除了本仓库的目录，没有别的发现渠道，也不收费、不强制许可。
- **管理运行时依赖。** skill 可以要求某些工具，但工厂不负责安装它们。
- **托管运行环境。** 工厂是一批静态文件，不提供云端执行。
- **形式化验证。** 质量靠脚本检查、测试和人审，不做数学证明。
- **spec 文档怎么写。** 由 [spec-driven-development](../../spec-driven-development/prd/spec-driven-development-prd.md) 规定。

## Resources Needed

- **限制：** 仓库是公开的，所以密钥、个人信息和公司内部信息都不能写进来（PRD-G）。只能在源仓库里改，不能改已安装的副本。
- **偏好：** 一个 skill 一个文件夹，只留一个版本，改动历史放在 git 里（用户 2026-06-10，会话 ses_14bdec5d）。
- **时间：** 除了上面 50 个 skill 的期限，没有记录别的期限，属于 UNKNOWN。
- **资源：** 每次创建、修改、导入都要用户看一遍。人力和预算没有记录，属于 UNKNOWN。
- **工具：** git 和 GitHub；Python 3 和 PyYAML，用来跑检查；walter-worker 的安装脚本，用来分发。

## 附录：旧编号对照

2026-12-13 以前，本篇用 F1 到 F16、N1 到 N6 编号。下表说明每一条去了哪里。
“划掉”的内容和理由见 decision-history 的 [ARD-F](../decision-history/skill-factory-decision-history.md#ard-f)。

| 旧编号 | 现在 | 旧编号 | 现在 |
|---|---|---|---|
| F1 创建 | PRD-A | F12 INDEX.md | PRD-N |
| F2 修改 | PRD-B | F13 README 贡献说明 | PRD-O |
| F3 导入 | PRD-C | F14 决策日志 | PRD-P |
| F4 删除或归档 | PRD-D | F15 PR 流水线 | PRD-J；在沙盒里试跑一项划掉 |
| F5 SKILL.md 结构 | PRD-E | F16 验证后合并 | PRD-L |
| F6 命名 | PRD-F；类型后缀划掉 | N1 可移植 | PRD-H |
| F7 配置存放 | PRD-G | N2 安全 | PRD-M |
| F8 state 文件 | 划掉，归 SDD 管 | N3 规模 | 划掉 |
| F9 测试用的 skill | PRD-K | N4 可维护 | PRD-T |
| F10 自愈 | PRD-I | N5 向后兼容 | 划掉 |
| F11 格式校验 | PRD-J | N6 每个 skill 的 CHANGELOG | 划掉 |

PRD-Q、PRD-R、PRD-S、PRD-U、PRD-V 是用户后来提出的，旧版没有。
PRD-W、PRD-X 是 2026-12-26 按已经实现的做法补写的，旧版也没有。
PRD-Z 来自 [issue #138](https://github.com/cicidi/the-super-lab/issues/138)，2026-12-28 加入。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-07-24 | 1.0: Initial PRD – based on 126 decisions covering skill creation/management/import workflows |
| — | 2026-07-26 | Auto-generated from 126 session decisions |
| — | 2026-09-25 | 加上 frontmatter；章节名改成标准写法；Change Log 移到最后 |
| — | 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| — | 2026-12-13 | 按现在的实现重写：改用 PRD-A 到 PRD-U，加 4 条用户后来提出的需求，划掉不再成立的几条（ARD-F） |
| — | 2026-12-14 | PRD-C：导入的放在 `import-skills/`，没有许可证的不导入（ARD-G） |
| — | 2026-12-25 | 新增 PRD-V：名字带出处（ARD-I） |
| — | 2026-12-26 | 加 PRD-W（装成插件后仍找得到文件）、PRD-X（每个分支都写明怎么走）；PRD-G 加上本机路径；PRD-J 加上方法文件、spec 位置和流程图（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | PRD-Q：新写的 skill，流程图只画分支多的步骤（SDD 的 ARD-DY） |
| 0.3.0 | 2026-12-27 | PRD-Q：恢复成每个 skill 都画全（SDD 的 ARD-EE） |
| 0.3.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.2 | 2026-12-27 | 目标表一行注明 PRD-G，QUES-C 和 IMPL-D 带上链接（SDD 的 ARD-EF） |
| 0.4.0 | 2026-12-27 | PRD-U：由用户点名才收，不再按调用次数（ARD-P） |
| 0.5.0 | 2026-12-27 | 订正 Goals and Success Metrics：说法和出处、现在的实现对齐 |
| 0.6.0 | 2026-12-27 | PRD-W：`CONVENTIONS.md` 和 skill 一起部署，共用的规则只写在它里面（ARD-R） |
| 0.7.0 | 2026-12-27 | PRD-W 加一句：skill 不靠 spec 也完整，要用的规则写在 skill 自己的文件里（ARD-S） |
| 0.8.0 | 2026-12-27 | 加 PRD-Y：离线开关（ARD-T） |
| 0.9.0 | 2026-12-28 | 加 PRD-Z：新旧两种文件名都认得；PRD-I 改用新名字（issue #138） |
| 0.10.0 | 2026-12-28 | PRD-Z：两个文件都在时，旧文件里写的不丢（issue #138） |
