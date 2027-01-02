---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# skill-factory — 设计

本篇是入口，讲 skill-factory 作为一个整体怎么工作。
需求见 [PRD](../prd/skill-factory-prd.md)，决策见 [decision-history](../decision-history/skill-factory-decision-history.md)。
现状以提交 `58d6a97`（2026-12-13）为准；walter-worker 的现状以它 master 上的合并提交 `a443159`（2026-12-25）为准。

细节在六个分篇里：

- [为什么要做，一个 skill 怎么搭](skill-factory-design-why-and-anatomy.md)（DSGN-A 到 DSGN-O）
- [怎么验证 skill，怎么安装和升级](skill-factory-design-verify-upgrade.md)（DSGN-P 到 DSGN-AE）
- [skill 目录、调用关系与共性问题](skill-factory-design-skill-catalog.md)（DSGN-AF 到 DSGN-AW）
- [skill 的命名空间：包和前缀](skill-factory-design-namespace.md)（DSGN-BD 到 DSGN-BI）
- [写 spec 之前的 skill 链](skill-factory-design-chain-before-spec.md)（DSGN-BJ 到 DSGN-BN）
- [从 spec 到代码的 skill 链](skill-factory-design-chain-delivery.md)（DSGN-BO 到 DSGN-BT）

harness 指运行 skill 的 AI 工具，这里是 Claude Code、Cursor 和 OpenCode。其他术语（SDD、ARD 等）见 [SDD 设计的术语表](../../spec-driven-development/design/spec-driven-development-design.md#glossary)。

## Problem Statement

好用的做法散落在各个项目和对话里，每次都要重新解释给 AI 听。
用户想把它们收成一份份 skill，放在一个地方：自己写的、从别人那里导入的、只给自己用的（2026-06-10，会话 ses_14b5b4b7）。
只有一堆文件还不够。没有统一的格式、检查和安装方法时，skill 会重复，彼此的引用会指向不存在的名字，装好的副本也会和源文件不一样。

## Solution

用一个 git 仓库做唯一的源头。
创建、修改、导入都走同一个 `skill-builder`。每次改动由脚本检查，walter-worker 再把这些 skill 装进三个 AI 工具：Claude Code 用 plugin，另外两个用脚本（分篇的 [DSGN-AA](skill-factory-design-verify-upgrade.md)）。
每个 skill 另有一份自己的 spec，说明为什么要有它、定过哪些决策。

## User Stories

见 [PRD](../prd/skill-factory-prd.md) 的 `## User Stories` 一节。

## Implementation Decisions

| 选择 | 理由 | 决策 |
|---|---|---|
| 一个 skill 一个文件夹，只留一个版本 | 用户嫌多层目录复杂；改动历史已经在 git 里 | [skill-builder 的 ARD-G](../features/skill-builder/decision-history/skill-builder-decision-history.md) |
| 三个目录，名字不加前缀 | 一眼能看出是自己写的、别人的还是个人用的；名字和文件夹一致 | [ARD-G](../decision-history/skill-factory-decision-history.md#ard-g) |
| Claude Code 里按包加前缀，源文件仍用裸名 | 看得出 skill 是谁的，又不绑在一个工具上 | [ARD-I](../decision-history/skill-factory-decision-history.md#ard-i) |
| 近似的 skill 合并成一个入口 | 同类 skill 太多时，人和 agent 都难选 | [ARD-A](../decision-history/skill-factory-decision-history.md#ard-a) |
| 出处写在 frontmatter 里，不另建元数据文件 | 出处跟着 skill 走，安装后也看得到 | [skill-builder 的 ARD-J](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-j) |
| 安装交给 walter-worker | 那边已经管着三个工具的目录和安装清单 | [ARD-D](../decision-history/skill-factory-decision-history.md#ard-d) |
| 文档规则交给 SDD | 一条规则只有一个出处 | [ARD-E](../decision-history/skill-factory-decision-history.md#ard-e) |

## Design

**DSGN-AX 三个部分。**
整个系统有三部分，各管一件事。

| 部分 | 管什么 | 不管什么 |
|---|---|---|
| 源仓库 `the-super-lab` | skill 的内容、spec、检查脚本 | 安装到哪里 |
| `walter-worker` | 把 skill 装到本机、删掉过时的副本、升级 | skill 写得对不对 |
| Claude Code、Cursor、OpenCode | 读取已安装的 skill 并执行 | 保存修改；直接改副本会在下次安装时丢失 |

```mermaid
flowchart LR
  A["写或改 skill<br/>（用 skill-builder）"] --> B["源仓库<br/>skills/、import-skills/ 和 personal-skills/"]
  B --> C["检查<br/>check_skills.py"]
  C --> D["pull request<br/>合并进 master"]
  D --> E["walter-worker<br/>plugin 和脚本"]
  E --> F["Claude Code<br/>文件夹副本"]
  E --> G["Cursor<br/>符号链接"]
  E --> H["OpenCode<br/>符号链接"]
```

**DSGN-AY 一个 skill 的一生。**
创建、修改和导入都通过 `/skill-builder` 完成，具体步骤见 [skill-builder 的设计](../features/skill-builder/design/skill-builder-design.md)。
写好以后，先在本机跑 `tools/check_skills.py`，再提交、开 pull request。合并进 master 以后更新安装，三个工具才拿到新版本（分篇的 DSGN-AC）。

移除一个 skill 没有专门的命令，现在靠人做三步：删掉源文件夹；改掉引用它的文档和 skill；更新安装，让旧副本消失（见分篇的 [DSGN-AB](skill-factory-design-verify-upgrade.md)）。
它的 spec 不删，把 `health` 改成 `deprecated` 或 `stale`，例如 `grill-with-docs`、`to-spec` 和 `to-tickets`。

**DSGN-AZ 四道检查。**

| 顺序 | 检查 | 什么时候跑 | 查什么 |
|---|---|---|---|
| 1 | `python3 tools/check_skills.py` | `/skill-builder` 保存以后 | skill 的格式和引用，查哪几项见分篇的 [DSGN-W](skill-factory-design-verify-upgrade.md)（PRD-J） |
| 2 | `tools/git-hooks/pre-commit` | 提交时；每个克隆要先启用一次 | 同上，只查这次改到的 skill |
| 3 | `.github/workflows/skills-check.yml` | 每个 pull request；推送到 master 时哪些改动才跑，见分篇的 [DSGN-X](skill-factory-design-verify-upgrade.md) | 同上，查全部 skill |
| 4 | 用户看差异并同意合并 | 合并前 | 内容对不对 |

前三道查的是格式和引用，查不出内容的好坏。SDD 自己的 skill 另有测试和评测，见分篇的 [DSGN-X](skill-factory-design-verify-upgrade.md) 和 [DSGN-Y](skill-factory-design-verify-upgrade.md)。
GitHub 上的 master 分支有保护，第 3 道检查不通过就不能合并（[spec-checks 的 ARD-F](../../spec-driven-development/features/spec-checks/decision-history/spec-checks-decision-history.md#ard-f)）。

**DSGN-BA spec 放在哪里。**
本 feature 的总文档只讲整个工厂。每个 skill 的需求、设计和决策在 `docs/features/skill-factory/features/<skill>/`。
每个 skill 的 design 在 `## Design` 后面有 `## Flow` 一节，用中文的 Mermaid 流程图画出每一步和每个分支；`SKILL.md` 用 `Spec:` 一行写明 spec 在哪。新建和修改 skill 都先改 spec，再改 `SKILL.md`；导入别人的 skill 时不写 spec，等到第一次在这里修改之前再补上（ARD-J）。`tools/check_skills.py` 检查这一行在不在，以及它指向的文件有没有 Flow 一节（分篇的 [DSGN-W](skill-factory-design-verify-upgrade.md)）。
图里不留「没有写」的分支：画图时发现 skill 没有说明的地方先标出来，再把规则补进 skill（PRD-X、QUES-K）。现在图里已经没有这个标记，这一点由 test-plan 的 TST-Y 检查。
`spec-write` 和 `spec-review` 也在这里各有 spec，它们遵守的标准和决定归 SDD 管（ARD-M）。参考文件 `spec-organize`、`spec-pipeline` 和标准文件夹 `spec-html-standard` 的 spec 归 [spec-driven-development](../../spec-driven-development/design/spec-driven-development-design.md) 管。
所有文档由 `tools/build_sdd_site.py` 生成一个网站，合并进 master 后用 `/spec-publish` 部署到本机的 `http://localhost:8099/specs/`（spec-publish 的 [DSGN-B](../features/spec-publish/design/spec-publish-design.md)）。

**DSGN-BB 出处和许可。**
本仓库用 MIT 许可。导入的 skill 放在 `import-skills/`，每个都带着原作者的 `LICENSE`，并在 `metadata` 里写明 `source_author` 和带提交号的 `source_url`（ARD-G）。
每周检查一次原仓库有没有变，怎么更新见 [skill-builder 的 DSGN-F](../features/skill-builder/design/skill-builder-design.md)。
如果内容经过合并改写，还要在文件里带上原作者的版权行和许可声明，例如 `skills/research/INTERVIEW.md`。
README 把导入的 skill 列在单独一张表里，[导入清单](../../../book/imported-skills.md)写明每个 skill 的来历。

### 每条需求落在哪里

| 需求 | 设计条款 | 2026-12-13 做到了吗 |
|---|---|---|
| PRD-A 创建 | DSGN-AY、DSGN-M | 部分：流程有；“至少找 10 个仓库，再选导入、借鉴或自己写”和“收紧边界、配例子”两步在 2026-08-02 的合并里丢了；第 3 步要读的 `CONVENTIONS.md` 已放回仓库（ARD-H） |
| PRD-B 修改 | DSGN-AY、DSGN-M | 部分：会先看差异；不检查目标是否存在，接近重写时也不转去创建 |
| PRD-C 导入 | DSGN-AY、DSGN-BB | 做到 |
| PRD-D 退役 | DSGN-AY | 部分：没有命令，靠人做三步；没有 `archived/` 文件夹 |
| PRD-E 格式 | DSGN-I、DSGN-J | 部分：11 个 skill 缺必备章节 |
| PRD-F 命名 | DSGN-L | 做到 |
| PRD-G 配置和隐私 | DSGN-BC | 部分：`check_skills.py` 查写死的用户目录；密钥和个人信息靠人看 |
| PRD-H 可以整个搬走 | DSGN-K | 做到：`check_skills.py` 会报写死的本机路径 |
| PRD-I 从纠正中学习 | DSGN-AM | 部分：疑似的纠正会自动记下来，但 `bug` 读的是另一个位置，两边没有接上 |
| PRD-J 自动检查 | DSGN-AZ、DSGN-W、DSGN-X | 部分：不查五个字段是否齐全，也不查必备章节 |
| PRD-K 帮助测试的 skill | DSGN-AF | 做到：`auto-tdd` |
| PRD-L 合并要批准 | DSGN-AZ | 部分（2026-12-26）：第 3 道检查不过不能合并，由分支保护挡住；用户同意靠约定 |
| PRD-M 导入内容的安全 | [skill-builder 的 DSGN-C](../features/skill-builder/design/skill-builder-design.md) | 部分（2026-12-25）：agent 导入前先读一遍，有危险的指令就问用户；没有脚本查 |
| PRD-N 目录 | DSGN-AF | 部分：README 和目录分篇都是手写；README 和实际目录不一致时 `check_skills.py` 会报 |
| PRD-O 贡献说明 | 没有设计 | 没做：README 没有这一节 |
| PRD-P 决策有记录 | DSGN-BA | 做到 |
| PRD-Q 每个 skill 有 spec | DSGN-BA | 做到；每个 `SKILL.md` 用 `Spec:` 一行写明 spec 在哪（ARD-J） |
| PRD-R 装进三个工具 | DSGN-AA | 做到；副本和源文件是否一致没有自动检查 |
| PRD-S 归属边界 | DSGN-F | 做到 |
| PRD-T 自己造自己 | DSGN-C | 做到：创建、修改、导入的流程就是 `skill-builder` |
| PRD-U 收进常用的本地 skill | 没有设计 | 靠人：用户点名以后由 agent 收进来，没有专门的步骤（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)） |
| PRD-V 名字带出处 | DSGN-BD 到 DSGN-BI | 做到（2026-12-25）：Claude Code 里带前缀，见[分篇](skill-factory-design-namespace.md#现在做到哪里) |
| PRD-W 装成插件后仍找得到文件 | DSGN-BG、DSGN-W、DSGN-AA | 做到：`check_skills.py` 查路径存不存在、链接出没出文件夹；`CONVENTIONS.md` 在 git 里由 TST-AE 查（ARD-R）；skill 不靠 spec 也完整由 TST-AF 查（ARD-S） |
| PRD-Y 离线开关 | DSGN-BU | 做到（2026-12-27）：五个 skill 引用同一节规则 |
| PRD-Z 新旧两种文件名都认得 | DSGN-BV | 做到（2026-12-28）：工具由 TST-AI 查，skill 引用同一节规则 |
| PRD-X 每个分支都写明怎么走 | DSGN-BA | 做到（2026-12-26 查过）：图里没有「没有写」的标记 |

还没做到的，要做什么写在 [impl-plan](../impl-plan/skill-factory-impl-plan.md) 里。

**DSGN-BC 个人信息。**
仓库是公开的，`personal-skills/` 也在里面，所以任何人都读得到。
个人资料（姓名、联系方式）放在本机的 `~/.person_info.md`，现在只有 `luma-event-scout` 会读它。密钥用环境变量。
只在某一台机器上成立的路径也不写进 skill（PRD-G）。例如 `import-media` 用到的照片盘位置，就放在环境变量或 `~/.config/import-media/env` 里。
现在没有脚本检查 skill 里有没有混进个人信息。

**DSGN-BU 离线开关（PRD-Y、[ARD-T](../decision-history/skill-factory-decision-history.md#ard-t)）。**
开关是一行 `offline: true`，写在项目的私有文件（DSGN-BV），或者全局的 `~/.claude/CLAUDE.md`；两处都有时项目的算。除了 `false`，写什么值都算打开，写错字也不会悄悄上网。
规则和查开关的命令只写在 `CONVENTIONS.md` 的 Offline 一节。会自己上网或往外发内容的五个 skill 引用它：`research`、`devil-advocate`、`spec-review`、`skill-builder` 不上网搜，`github-issue-reporter` 把 issue 写成本地文件。能在本机做的部分照做，回复里写明跳过了哪几步。
在 Claude Code 里，插件的 hook `hooks/offline.sh` 会在整个会话里拒绝 `WebSearch` 和 `WebFetch`。别的命令（`gh`、`curl`、脚本），以及 Codex、OpenCode 和 Cursor，只靠这条规则，没有东西硬挡；对话本身仍然发给模型的提供商。tracker 是另一个设置，`tracker: local` 才让它留在本机。
Codex 在调用搜索、连接器、远端服务或派工前单独查开关并等结果，子任务沿用限制。其他包读不到主包的约定，联网入口自带这条规则。
只有 `sdd_tracker.py` 是例外，它自己会挡：离线开关不会把 tracker 换成本地的，所以 tracker 在 GitHub 上时它停下，不运行 `gh`（[spec-ticket](../features/spec-ticket/design/spec-ticket-design.md) 的 DSGN-C）。

**DSGN-BV 项目的两个文件（PRD-Z）。**
每个项目有两个给 agent 读的文件。私有的一个不进 git，写着正在做的 feature、总 issue、`tracker:` 和 `offline:`；共用的一个写项目的规则，进 git。

| 内容 | 文件 | 旧名字 |
|---|---|---|
| 私有的 | `AGENTS.local.md` | `CLAUDE.local.md` |
| 共用的规则 | `AGENTS.md` | `CLAUDE.md` |

读的时候一项一项找：正在做的 feature、`tracker:`、`offline:`，每一项先看新文件，新文件没写才看旧的。新文件可能只为一行而建，旧文件里写的不能就这样不算数。总 issue 跟着它的 feature：只有旧文件写的是同一个 feature，才用旧文件里的。私有的内容写进已经有的那一个；两个都有或者都没有，就写新的，不新建旧文件。旧文件只有一行 `@AGENTS.local.md` 或 `@AGENTS.md` 时，它只是指向新文件，不算有。
共用的规则两个文件都读，不在它们之间移动或删除内容：有的是私有的，别的工具又只读 `AGENTS.md`。写的时候有一处例外：项目的文件夹或它上面的文件夹里有 `CLAUDE.md`、`.claude/CLAUDE.md` 或 `CLAUDE.local.md` 时，Claude Code 默认不读 `AGENTS.md`（[它的文档](https://code.claude.com/docs/en/memory.md)）。
所以项目的 `CLAUDE.md` 有自己的内容、又没有引入 `AGENTS.md` 时，新规则写进它；别的情况写进 `AGENTS.md`。
写进 `AGENTS.md` 而它不会被读到时，告诉用户 Claude Code 默认读不到、是哪个文件挡住的，以及两个办法：旁边放一个只有 `@AGENTS.md` 的 `CLAUDE.md`，或者把设置改成 `claude-md-and-agents-md`。
规则只写在 `CONVENTIONS.md` 的 Project Files 一节，`skills/` 下的 skill 写出两个名字，再引用它。`implement` 在另一个包里，引用不到，所以自己写全。
用户给所有项目写的 `~/.claude/CLAUDE.md` 不改名。本仓库的文档只写新名字，在还没有迁移的项目里指的是旧文件；决策记录和旧的变更记录保持原样。

## Testing Decisions

检查分三种：脚本查格式和引用（DSGN-AZ）；SDD 的 skill 有自动测试和模型评测（DSGN-Y）；其余 skill 靠人在真实任务里用。
用例见 [test-plan](../test-plan/skill-factory-test-plan.md)。

## Out of Scope

见 [PRD](../prd/skill-factory-prd.md#out-of-scope) 的 `## Out of Scope` 一节。`personal-skills/` 里各个 skill 的合并不在本篇范围内。

## Further Notes

旧版设计里 devil-advocate 和 work-review 两个 skill 的完整设计已经不在本篇。work-review 的做法现在在 `skills/spec-review/SKILL.md` 里；devil-advocate 2026-12-26 恢复，有[自己的 spec](../features/devil-advocate/design/devil-advocate-design.md)（ARD-N）。怎么找到旧全文，见 [ARD-F](../decision-history/skill-factory-decision-history.md#ard-f)。
2026-08-02 的合并表（旧版的 Skill Consolidation 一节）已移到 [ARD-A](../decision-history/skill-factory-decision-history.md#ard-a)。子 feature 里写“见 parent design 的合并表”的地方，现在都指那里。
本仓库以前叫 `skill-factory`，2026-08-02 改名 `the-super-lab`（提交 `3aa4987`），所以 feature 名和仓库名不同。

## Alternatives Considered

| 权衡 | 选了什么 | 理由 |
|---|---|---|
| 控制长度，还是保证内容完整 | 内容完整优先，长度只作提醒 | 为了压行数删掉必要的说明，会让 skill 变差 |
| 扁平还是多层目录 | 扁平：`skills/<name>/SKILL.md` | 两种都能用，扁平的路径更短、更不容易乱 |
| 导入时遇到不清楚的地方 | 一次只问一个问题 | 用户明确要求；这样既减少打断，又保证关键的地方会问到 |
| 很多小 skill，还是少数合并的入口 | 合并（ARD-A） | 入口少，用户和 agent 都更容易选对 |
| 用插件市场安装，还是用安装脚本 | Claude Code 用 plugin（ARD-I），另外两个工具用脚本（ARD-D） | 只有 plugin 能给名字加前缀；另外两个工具没有 plugin |
| 单独的导入目录，还是和自写的放一起 | 单独的 `import-skills/`（ARD-G，取代 ARD-B） | 别人的作品单独放，守住版权；在 Claude Code 里它是单独的一个包（ARD-I） |
| 名字带不带出处 | Claude Code 里按包加前缀，源文件用裸名（ARD-I） | 没选的做法见[分篇](skill-factory-design-namespace.md#没有选的做法) |

## Drawbacks

- 改完一个 skill 要经过合并和重装，三个工具才看得到（分篇的 [DSGN-AA](skill-factory-design-verify-upgrade.md)），中间会有一段时间源文件和副本不一样。
- 分发依赖另一个仓库。walter-worker 的安装脚本变了，本仓库的说明就可能过时，这种情况在 2026-11 到 12 月已经发生过。
- 检查只看格式，一个格式正确但没有用的 skill 也能通过。
- 反复出现的其他问题见分篇的 [共性问题](skill-factory-design-skill-catalog.md#共性问题)。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 导入的 skill 带有恶意指令 | agent 导入前先读一遍，有危险的指令就问用户（[skill-builder 的 DSGN-C](../features/skill-builder/design/skill-builder-design.md)）；合并前由人再读一遍。脚本只查格式 |
| 个人或公司内部信息进了公开仓库 | 合并前由人看差异；规则见 DSGN-BC 和 [ARD-H](../decision-history/skill-factory-decision-history.md#ard-h) |
| 从落后的分支安装，装回旧版本 | plugin 和脚本都只取 GitHub 上的 master，不看本机检出的分支（分篇的 DSGN-AA） |
| 改名或删除以后留下旧引用 | `check_skills.py` 从 git 历史里找出已不存在的名字，引用到就报错 |
| 导入的包和原作者自己发布的 plugin 同名，都叫 `mattpocock-skills` | 同一台机器上不装原作者的那个；清单的说明写明这是改过的副本；要改名时，按分篇的 [DSGN-BI](skill-factory-design-namespace.md) 做 |
| 总文档再次过时 | 改动影响到总文档写的事实时，同一个 pull request 里一起改 |

## 子问题归属

| 子问题 | 归属 | 依据 |
|---|---|---|
| 旧文档里哪些说法不再成立 | AI 查 | 提交 `58d6a97` 的仓库内容；ARD-F 的划掉表 |
| skill 的格式规则放在哪里 | 人决定 | ARD-H |
| 个人 skill 要不要公开 | 人决定 | ARD-H |
| 数量和使用量的目标要不要保留 | 人决定 | QUES-C |
| 质量门和行数限制要不要恢复 | AI 查完人决定 | QUES-D；DSGN-V |
| 常用的本地 skill 怎么收进来 | 人决定 | QUES-E；ARD-P |
| SDD 以外的 skill 要不要自动测试 | 人决定 | QUES-F；DSGN-R |
| 导入的 skill 要不要单独一个目录 | 人决定 | QUES-G；ARD-G |
| skill 的名字怎么带出处 | 人决定 | ARD-I |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | `CONVENTIONS.md` 要不要放回仓库？ | 已定：放回，Cursor 的位置已改（[ARD-H](../decision-history/skill-factory-decision-history.md#ard-h)） | cicidi | no |
| QUES-B | `personal-skills/` 要不要继续放在公开仓库里？ | 已定：继续公开，但不放个人数据（[ARD-H](../decision-history/skill-factory-decision-history.md#ard-h)） | cicidi | no |
| QUES-C | PRD 目标表里的数字（50 个 skill、每月 20 个 fork 等）要不要保留？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保留数字，出处仍是 UNKNOWN；它们是愿望，不当验收条件 | cicidi | no |
| QUES-D | 质量门（MUST 门挡住提交）和 150 行的限制还算不算规则？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：去掉 150 行限制；skill 里的 Quality Gates 是给 AI 看的清单，能挡住提交的只有 `tools/check_skills.py` 和 CI | cicidi | no |
| QUES-E | “调用超过 10 次就收进来”（PRD-U 原来的要求）要不要做？ | 已定（用户 2026-12-27 确认）：不做；由用户点名要收哪个 skill（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)） | cicidi | no |
| QUES-F | SDD 以外的 skill 要不要有自动测试？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不要求，SDD 以外只做格式检查；如果 skill 带脚本，改脚本时要实际跑一次 | cicidi | no |
| QUES-G | 导入的 skill 要不要单独放在根目录的 `import-skills/`？你 2026-08-02 这样要求过（会话 b682481a），但 agent 把它们并进了 `skills/` | 已定：要。用户 2026-12-13 确认，已经搬过去（ARD-G） | cicidi | no |
| QUES-H | OpenCode 里要不要按包分目录？ | 已定：不分，和 Cursor 一样放在 `<裸名>`。分不分在 OpenCode 里看不出来（用户 2026-12-25，[ARD-I](../decision-history/skill-factory-decision-history.md#ard-i)） | cicidi | no |
| QUES-I | design 的 Flow 一节（ARD-J）的图写的步骤比正文多，一张图的节点也超过 9 个。SDD 的插图规则要求图里的事实正文都要写，这一节要不要照办？ | 已定：不用。用户 2026-12-25：「Flow 只有图就行」。这一节里图就是正文（spec-driven-development 的 ARD-DI） | cicidi | no |
| QUES-J | 用户说的「spec imprt 不用写spec」，agent 读成：用 `/skill-builder import` 导入别人的 skill 时不写 spec。读得对吗？ | 已定：读得对。用户 2026-12-25 确认：导入时不写 spec，以后用 `/skill-builder edit` 修改时才写（ARD-J） | cicidi | no |
| QUES-K | Flow 一节的图里标「没有写」的分支，是 skill 没有说明的地方。要不要逐条补上？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：全部补上。用户 2026-12-25 先说只补每天用的几个，后来又说「还有那些没做完的 一口气干完 别再问我了」 | AI 查完人决定 | no |
| QUES-L | 用户不经 wayfinder、直接用 research 的访谈方法时，访谈得出的结论下一步交给哪个 skill？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：`INTERVIEW.md` 不点名下一个 skill；用户选择写进 spec 时，由 spec-ingest 接。原来是 discovery-research 的 QUES-E（ARD-M） | cicidi | no |
| QUES-M | 写代码这最后一步，是从 spec-ticket 进 implement，还是直接进 auto-tdd？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：走 implement，它把写代码这一步转给 auto-tdd，因为只有 implement 写了认领工单、标完成和改任务状态这几步。原来是 downstream-delivery 的 QUES-A（ARD-M） | cicidi | no |
| QUES-N | 不经 wayfinder 的交付，PR 合并以后由谁运行 spec-publish？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：由做完合并的那个会话运行，用户也可以自己叫。原来是 downstream-delivery 的 QUES-G（ARD-M） | cicidi | no |

分篇和子 feature 自己的问题记在它们各自的文档里。

## Reversibility

所有 skill 和文档都在 git 里，用 `git revert` 就能撤回。
已经装到本机的副本不会跟着变，要更新安装才会变（分篇的 DSGN-AC）。plugin 和脚本默认都取 GitHub 上的 master（分篇的 [DSGN-AA](skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-07-24 | 1.0: 基于全部开发决策，首次编写完整设计文档 |
| — | 2026-09-25 | Merged the companion document of the same type into this file; added frontmatter and the drift table |
| — | 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| — | 2026-12-13 | 按现在的实现重写：加 DSGN-AX 到 DSGN-BC、需求对照表和 QUES-A 到 QUES-G；旧的开发流水账已在早期决策里，不再重复（ARD-F） |
| — | 2026-12-13 | 网站部署到本机 `localhost:8099/specs/`，不用 GitHub Pages（ARD-DA） |
| — | 2026-12-14 | 导入的 skill 搬到 `import-skills/`，QUES-G 已定（ARD-G） |
| — | 2026-12-14 | QUES-A、QUES-B 已定（ARD-H） |
| — | 2026-12-25 | 新增分篇：skill 的命名空间，DSGN-BD 到 DSGN-BI；对照表加 PRD-V；加 QUES-H 和一条同名的风险（ARD-I） |
| — | 2026-12-25 | QUES-H 已定：OpenCode 里不按包分目录（ARD-I） |
| — | 2026-12-25 | 风险表一行改到新的安装方式（ARD-I） |
| — | 2026-12-25 | 每个 skill 的 design 加 Flow 一节（流程图），改 skill 先改 spec（ARD-J），写进 DSGN-BA；QUES-I 已定，新增 QUES-J、QUES-K；PRD-Q 做到 |
| — | 2026-12-25 | `skill` 改名为 `skill-builder`（ARD-K）；QUES-J 已定 |
| — | 2026-12-25 | QUES-K：用户定下先补每天用的五个 skill，其余等要改时再补 |
| — | 2026-12-25 | QUES-C、D、E、F 由 agent 定下；QUES-K 改为全部补上（用户的话） |
| — | 2026-12-26 | 加两个分篇：写 spec 之前和从 spec 到代码的 skill 链；加 QUES-L 到 QUES-N；DSGN-BA 写明 spec-write 和 spec-review 的 spec 在这里（ARD-M） |
| — | 2026-12-26 | Further Notes：devil-advocate 恢复成单独的 skill（ARD-N） |
| — | 2026-12-26 | 对照表加 PRD-W、PRD-X，PRD-G 和 PRD-M 两行按现状改；DSGN-AZ、BA、BC 写明 PRD-J、PRD-X、PRD-G（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-AZ：master 有分支保护，检查不过不能合并 |
| 0.2.0 | 2026-12-26 | 新写的 skill，Flow 一节只画分支多的步骤（SDD 的 ARD-DY） |
| 0.2.1 | 2026-12-27 | DSGN-BB：每周检查导入的 skill 的来源 |
| 0.3.0 | 2026-12-27 | Flow 一节恢复成每个 skill 都画全（SDD 的 ARD-EE） |
| 0.3.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.2 | 2026-12-27 | 用 `skill-builder` 现在的名字；PRD-A、PRD-E 两行更新到现状 |
| 0.3.3 | 2026-12-27 | DSGN-AZ 的检查项和 CI 触发条件改成引用分篇的 DSGN-W、DSGN-X；Solution、DSGN-BA、Drawbacks、Reversibility 注明 DSGN-AA、DSGN-W 和 spec-publish 的 DSGN-B；四处“见某条”“按某条”带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.4.0 | 2026-12-27 | PRD-U 一行和 QUES-E：用户确认由用户点名才收（ARD-P） |
| 0.5.0 | 2026-12-27 | 订正 正文、DSGN-AX、每条需求落在哪里、Out of Scope：说法和出处、现在的实现对齐 |
| 0.6.0 | 2026-12-27 | PRD-W 一行：`CONVENTIONS.md` 随包部署，加 DSGN-AA 和 TST-AE（ARD-R） |
| 0.7.0 | 2026-12-27 | PRD-W 一行：skill 不靠 spec 也完整，加 TST-AF（ARD-S） |
| 0.8.0 | 2026-12-27 | 加 DSGN-BU：离线开关（PRD-Y、ARD-T） |
| 0.8.1 | 2026-12-28 | 离线时写本地文件的 skill 由 bug 改成 github-issue-reporter |
| 0.9.0 | 2026-12-28 | 加 DSGN-BV：项目的两个文件；DSGN-BU 改用新名字（PRD-Z、issue #138） |
| 0.10.0 | 2026-12-28 | DSGN-BV：一项一项先新后旧地找，新文件不挡住旧文件；写进 `AGENTS.md` 而 Claude Code 读不到时告诉用户（issue #138） |
| 0.11.0 | 2026-12-28 | DSGN-BV：不在两个共用的文件之间移动或删除内容（issue #138） |
| 0.12.0 | 2026-12-28 | DSGN-BU：写明离线开关打开而 tracker 在 GitHub 上时怎么办（issue #143） |
