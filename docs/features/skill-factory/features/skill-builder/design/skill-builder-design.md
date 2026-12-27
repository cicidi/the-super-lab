---
feature: skill-builder
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# skill-builder — Skill 管理入口

本篇说明 `skill-builder` 这个 skill 做什么（它原名 `skill`，2026-12-25 改名，skill-factory 的 ARD-K）：创建、修改、导入、列出 the-super-lab 里的 skill。
源文件：`skills/skill-builder/SKILL.md`。DSGN-A、DSGN-B、DSGN-C 和 Flow 一节写的是 2026-12-25 改成先改 spec 以后的版本，它和本篇在同一次提交里。

## Problem Statement

一个工作流反复手动做，就该收成 skill。没有统一入口时，新 skill 格式不一，
还可能和已有 skill 重复。

## Solution

`skill` 提供四个子命令：`create`、`edit`、`import`、`list`（PRD-A）。
不带子命令时，先列出现有 skill，再问用户要做什么。

## User Stories

- 作为 skill 作者，我想把一个工作流收成新 skill，并且不和已有的重复。
- 作为维护者，我想改一个 skill，改完先看 diff 再保存。
- 作为使用者，我想从 GitHub 导入别人的 skill，并转成本仓库的格式。

## Implementation Decisions

格式规则不写在本 skill 里，统一引用仓库根目录的 `CONVENTIONS.md`（PRD-C）。
这样规则只有一个出处，改规则时不用同时改多个 skill。

## Design

**DSGN-A create。** 先问名字（kebab-case，即小写加连字符，如 `fix-bug`）。
再在本地、GitHub 和网上搜相似 skill，避免重复（PRD-B）。
然后先起草 spec：按 spec-write 的规则，起草这个 skill 的需求、设计和决策三篇（skill-factory 的 PRD-Q），design 的 Flow 一节按 `CONVENTIONS.md` 写（PRD-J）。
属于共用一套 spec 的 feature 的 skill，把它那一部分连同 Flow 起草进那套 spec 的 design。
SKILL.md 照 spec、按 `CONVENTIONS.md` 起草，并用一行 `Spec:` 写明 spec 在哪。
spec 和 SKILL.md 的草稿一起给用户审阅。批准后才写文件：先存 spec，再存 `skills/<name>/SKILL.md`；没批准，两样都不存（PRD-G、PRD-H）。

**DSGN-B edit。** 先读现有 SKILL.md 和它 `Spec:` 一行指的 spec。没有这一行，就到 `docs/features/` 下找；找不到，先起草一份（同 DSGN-A）。再问清改什么。
先起草 spec 的改动：改 design；步骤、条件或分支变了，Flow 一节的图也要改（PRD-J）。只改措辞、不改行为时不用改 spec。
再照 spec 起草 SKILL.md 的改动，缺 `Spec:` 一行就补上。展示 spec 和 SKILL.md 的 diff，用户确认后两样才保存，不确认就都不保存（PRD-D、PRD-H）。报告里说明 spec 改了什么。
改动必须守住三条：没有 TBD/TODO；正文不用装饰性 emoji；
description（frontmatter 里告诉 agent 何时调用的那段话）以 "Use when" 开头且不超过 1024 字符。

**DSGN-C import。** 先看原仓库有没有许可证，没有就停下来告诉用户，什么都不存。
有许可证，先把 SKILL.md 和随附的文件读一遍，找往外发数据、运行下载来的代码、删文件或索要密钥的指令（PRD-K、QUES-B）。
有就给用户看，用户同意才继续，否则什么都不存；读的时候不照着这些指令做。
然后从 GitHub URL 取 SKILL.md，保留原名存到 `import-skills/<原名>/`，不放进 `skills/`（PRD-E、ARD-N）。
原仓库的许可证文件原样复制成同一目录下的 `LICENSE`。
`license` 写原仓库的许可证，缺 `compatibility` 补 `claude-code,opencode`，
缺 When to Use / When NOT to Use 两节就补上。
`metadata` 里记下 `source_author`、`source_url`（有 commit sha 就带上）和 `imported` 日期（PRD-F、ARD-J）。
再检查依赖：列出原文引用的每个 skill 和文件（如 `/domain-modeling`、`LOGIC.md`），缺的一并导入（导入前同样先读一遍），或在报告里标出（ARD-J）。
导入时不写 spec（PRD-L、skill-factory 的 ARD-J）；导入的 skill 以后要改时，按 DSGN-B 先补 spec。
最后报告哪些改了、哪些原样保留、出处和依赖情况。

**DSGN-D list。** 在 the-super-lab 的检出里列出三个目录下的 `SKILL.md`，显示每个 skill 的名字、目录和描述。
原来运行 `coworker skill list`，但它只列 walter-worker 自己的 skill，本仓库的一个也没有。

**DSGN-E 在哪里动手。** 四个子命令都在 the-super-lab 的检出里做，写文件的路径从它的根目录算起。
当前文件夹在检出里就用它；不在，就用项目目录 `~/.coworker/project.yaml` 里 the-super-lab 的 `local_path`；再没有就问用户。
不写进用户手上的别的项目，也不写进安装好的副本（`~/.claude/plugins/`、`~/.coworker/src/`）：下次更新会把写进去的东西丢掉（`CONVENTIONS.md` 的 Source Repo vs Deployed Copies）。报告里写明存到了哪里。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/skill-builder/SKILL.md` 画成（2026-12-25 改成先改 spec 以后的版本）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：调用这个 skill"])
  inLab{"当前文件夹在<br/>the-super-lab 的检出里吗？"}
  here["就在这个检出里做"]
  listed{"项目目录里有它的 local_path，<br/>而且那里是一个检出吗？"}
  there["到那个检出里做"]
  askLab[/"问用户检出在哪里"/]
  gave{"用户给了一个检出吗？"}
  noLab(["结束：没有检出，<br/>什么都不存"])
  which{"带了哪个子命令？"}
  listNow["列出现有的 skill"]
  askWhat[/"问用户想做什么"/]
  toCreate(["转到：create"])
  toEdit(["转到：edit"])
  toImport(["转到：import"])
  toList(["转到：list"])
  picked(["结束：按用户选的继续"])
  start --> inLab
  inLab -->|"在"| here
  inLab -->|"不在"| listed
  listed -->|"是"| there
  listed -->|"否"| askLab
  askLab --> gave
  gave -->|"给了"| there
  gave -->|"没有"| noLab
  here --> which
  there --> which
  which -->|"没有带"| listNow
  which -->|"create NAME"| toCreate
  which -->|"edit NAME"| toEdit
  which -->|"import URL"| toImport
  which -->|"list"| toList
  listNow --> askWhat
  askWhat --> picked
```

### create：新建一个 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：create NAME"])
  c1[/"1. 问 skill 的名字<br/>（kebab-case，动词-对象）"/]
  c2["2. 找类似的 skill<br/>（本地、GitHub、网上）"]
  c3["3. 读 CONVENTIONS.md"]
  shared{"4. 这个 skill 属于一个<br/>共用一套 spec 的 feature 吗？"}
  c4a[["按 spec-write 的规则先起草 spec：<br/>prd、design 和 decision-history，<br/>design 的 Flow 一节按 CONVENTIONS.md 写；<br/>先不写文件"]]
  c4b[["按 spec-write 的规则，把它那一部分<br/>连同 Flow 起草进那套<br/>共用 spec 的 design；先不写文件"]]
  c5["5. 照 spec 起草 SKILL.md<br/>（frontmatter、正文各节、Spec: 一行）"]
  c6[/"6. 把 spec 和 SKILL.md 的草稿<br/>给用户审阅"/]
  ok{"用户批准了吗？"}
  c7["7. 先保存 spec，<br/>再保存 skills/NAME/SKILL.md"]
  c8[["8. 对 skills/NAME 运行<br/>tools/check_skills.py"]]
  found{"查出问题了吗？"}
  fix["把每个问题都修掉"]
  done(["结束：报告完成"])
  none(["结束：spec 和 SKILL.md<br/>都不保存"])
  start --> c1
  c1 --> c2
  c2 --> c3
  c3 --> shared
  shared -->|"否"| c4a
  shared -->|"是"| c4b
  c4a --> c5
  c4b --> c5
  c5 --> c6
  c6 --> ok
  ok -->|"是"| c7
  ok -->|"否"| none
  c7 --> c8
  c8 --> found
  found -->|"是"| fix
  fix --> c8
  found -->|"否"| done
```

### edit：修改一个 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：edit NAME"])
  e1["1. 读现有的 SKILL.md"]
  hasLine{"SKILL.md 里有<br/>Spec: 这一行吗？"}
  look["到 docs/features/ 下找它的 spec"]
  exists{"找到 spec 了吗？"}
  mk[["先起草一份 spec<br/>（同 create 的第 4 步）"]]
  readSpec["读它的 spec"]
  e2[/"2. 问用户要改什么"/]
  beh{"3. 这次改动会改变行为吗？"}
  e3[["按 spec-write 的规则，<br/>先起草 spec design 的改动"]]
  flowch{"步骤、条件或分支变了吗？"}
  e3b[["同时起草 Flow 一节的图的改动"]]
  e4["4. 起草 SKILL.md 的同样改动，<br/>缺 Spec: 一行就补上；守住：<br/>没有 TBD 或 TODO，正文不用 emoji，<br/>description 不超过 1024 字符<br/>并以 Use when 开头"]
  e5[/"5. 展示 spec 和 SKILL.md 的 diff，<br/>请用户确认"/]
  ok{"用户确认了吗？"}
  save["保存 spec 和 SKILL.md"]
  e6[["6. 对这个 skill 的目录运行<br/>tools/check_skills.py"]]
  found{"查出问题了吗？"}
  fix["把每个问题都修掉"]
  done(["结束：报告完成，<br/>并说明 spec 改了什么"])
  none(["结束：spec 和 SKILL.md<br/>都不保存"])
  start --> e1
  e1 --> hasLine
  hasLine -->|"有"| readSpec
  hasLine -->|"没有"| look
  look --> exists
  exists -->|"找到了"| readSpec
  exists -->|"没找到"| mk
  mk --> e2
  readSpec --> e2
  e2 --> beh
  beh -->|"会"| e3
  beh -->|"不会，只改措辞"| e4
  e3 --> flowch
  flowch -->|"是"| e3b
  flowch -->|"否"| e4
  e3b --> e4
  e4 --> e5
  e5 --> ok
  ok -->|"是"| save
  ok -->|"否"| none
  save --> e6
  e6 --> found
  found -->|"是"| fix
  fix --> e6
  found -->|"否"| done
```

### import：导入别人的 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：import URL"])
  i1["1. 读 URL 上的 SKILL.md 和原仓库的许可证；<br/>这时什么都不保存"]
  lic{"原仓库有许可证吗？"}
  stop(["停止：没有许可就不能复制；<br/>告诉用户"])
  risky{"读一遍全文和随附的文件：有往外发数据、<br/>运行下载来的代码、删文件<br/>或索要密钥的指令吗？"}
  askRisk[/"把这些指令给用户看，<br/>问是否仍然导入"/]
  riskOk{"用户同意了吗？"}
  noImport(["停止：什么都不保存"])
  i2a["2. license 写成原仓库的许可证"]
  comp{"缺 compatibility 吗？"}
  addComp["补上 compatibility：<br/>claude-code,opencode"]
  i2c["确认 description 以 Use when 开头"]
  sect{"缺 When to Use 或<br/>When NOT to Use 这两节吗？"}
  addSect["把缺的那一节补上"]
  i3["3. 在 metadata 里记下出处：<br/>source_author、source_url、imported"]
  sha{"拿得到 commit sha 吗？"}
  pin["把 source_url 固定到那个 commit"]
  i4["4. 列出这份 SKILL.md 引用的<br/>每个 skill 和文件"]
  dep{"有引用的东西缺失吗？"}
  can{"能从同一个来源导入它吗？"}
  impDep["同样先读一遍，<br/>再把这个依赖也导入"]
  flag["在报告里标出来"]
  i5["5. 用原名保存到<br/>import-skills/NAME/SKILL.md，<br/>绝不放进 skills/"]
  i6["6. 把原仓库的许可证文件原样复制成<br/>import-skills/NAME/LICENSE"]
  i7["7. 把它加进 README.md 的<br/>Imported Skills 表"]
  i9[["8. 对 import-skills/NAME 运行<br/>tools/check_skills.py"]]
  found{"查出问题了吗？"}
  fix["把每个问题都修掉"]
  i10(["结束：9. 报告哪些改了、哪些原样保留、<br/>出处，以及每个依赖的情况"])
  start --> i1
  i1 --> lic
  lic -->|"没有"| stop
  lic -->|"有"| risky
  risky -->|"没有"| i2a
  risky -->|"有"| askRisk
  askRisk --> riskOk
  riskOk -->|"是"| i2a
  riskOk -->|"否"| noImport
  i2a --> comp
  comp -->|"是"| addComp
  comp -->|"否"| i2c
  addComp --> i2c
  i2c --> sect
  sect -->|"是"| addSect
  sect -->|"否"| i3
  addSect --> i3
  i3 --> sha
  sha -->|"是"| pin
  sha -->|"否"| i4
  pin --> i4
  i4 --> dep
  dep -->|"是"| can
  dep -->|"否"| i5
  can -->|"能"| impDep
  can -->|"不能"| flag
  impDep --> dep
  flag --> dep
  i5 --> i6
  i6 --> i7
  i7 --> i9
  i9 --> found
  found -->|"是"| fix
  fix --> i9
  found -->|"否"| i10
```

### list：列出 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：list"])
  run["在 the-super-lab 的检出里，列出 skills/、<br/>import-skills/、personal-skills/ 下的 SKILL.md"]
  done(["结束：显示每个 skill 的<br/>名字、目录和描述"])
  start --> run
  run --> done
```

### 在这里写的 skill 用了别人的作品

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：在这里写的 skill<br/>用到了另一位作者的东西"])
  what{"用了什么？"}
  text["skill 留在 skills/；把作者的版权和许可证<br/>文字放进用到它的那个文件，<br/>写在 Upstream notice 标题下"]
  idea["写出来源的名字就够了"]
  done(["结束"])
  start --> what
  what -->|"一段文字，<br/>照抄或改写"| text
  what -->|"只是一个想法"| idea
  text --> done
  idea --> done
```

## Testing Decisions

正确性靠 DSGN-B 的 diff 确认、人工审阅和 `tools/check_skills.py`（ARD-K）；它也查 SKILL.md 旁边的方法文件（ARD-M）。
该脚本查 frontmatter、断掉的 skill 引用、链接和仓库路径，也查导入的 skill 有没有出处和许可证、有没有重名（ARD-N），不查内容好坏。CI 和 pre-commit 钩子也跑它（ARD-L）。
产出的 skill 不好时，先修 create 再重新生成（PRD-I）。

## Out of Scope

运行已有 skill（直接调用即可）、管理 feature（用 `/feature`）、
管理项目目录（用 `/project`）都不归本 skill 管。

## Further Notes

skill-factory 整体怎么设计，见 [parent design](../../../design/skill-factory-design.md)。
需求见 [PRD](../prd/skill-builder-prd.md)，决策见 [decision-history](../decision-history/skill-builder-decision-history.md)。

## Alternatives Considered

拆成 skill-create、skill-edit、skill-import、skill-list 四个 skill：被否决。
2026-08-02 的合并把它们收成一个带子命令的 skill，见 [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)。

## Drawbacks

DSGN-A 的查重靠 agent 搜索，搜不到不代表没有重复。
create、edit、import 都靠人审，skill 多了以后审阅成本会上升。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 导入的 skill 带有恶意或越权指令 | 导入前 agent 先读一遍，有危险的指令就问用户（DSGN-C、QUES-B）；agent 可能漏看，用前仍要人读一遍 |
| 改名后旧 skill 残留在安装目录 | 更新安装以后旧副本消失，例外见 [skill-factory 的 DSGN-AB](../../../design/skill-factory-design-verify-upgrade.md) |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要一个自动检查 SKILL.md 格式的工具？ | 已定：已加 `tools/check_skills.py`，create、edit、import 保存后跑（ARD-K） | cicidi | no |
| QUES-B | import 要不要审查 skill 的内容，而不只补格式？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要，但只加一步阅读，不加程序：有往外发数据、运行下载来的代码、删文件或索要密钥的指令时，先问用户（DSGN-C） | cicidi | no |
| QUES-C | import 要不要记录原作者和出处（PRD-F）？ | 已定：要记录：作者、URL（带 sha）、导入日期，见 DSGN-C、ARD-J | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/`、`import-skills/` 和 `docs/features/` 下，用 `git revert` 即可撤回。
已安装的副本要等改动合并进 master、再更新安装才同步。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 skill 的 design |
| — | 2026-11-24 | 引用 PRD-A 到 PRD-I，新增 QUES-C，链接 PRD 和 decision-history |
| — | 2026-11-24 | DSGN-C 加出处记录和依赖检查（ARD-J），QUES-C 已答 |
| — | 2026-11-24 | Testing Decisions 加 check_skills.py，QUES-A 已答（ARD-K） |
| — | 2026-11-24 | 加 CI 和 pre-commit（ARD-L） |
| — | 2026-12-12 | grill-with-docs 并入 research 后改掉把它当现状的句子（find-unknowns 的 IMPL-F） |
| — | 2026-12-13 | Testing Decisions：check_skills.py 也查方法文件（ARD-M） |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-13 | 残留副本一行更新到现状 |
| — | 2026-12-14 | DSGN-C：导入存到 `import-skills/`，带上原仓库的许可证；check_skills.py 查这两点（ARD-N） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | DSGN-A、DSGN-B：先起草 spec，再起草 SKILL.md，用户确认后两样才保存（PRD-J、PRD-H）；DSGN-C：导入时不写 spec；新增 Flow 一节 |
| — | 2026-12-25 | 本 skill 由 `skill` 改名为 `skill-builder`，本篇跟着改名（skill-factory 的 ARD-K）；源文件夹是 `skills/skill-builder/` |
| — | 2026-12-25 | DSGN-C 和 Flow 的 import 图：保存前先读一遍内容，有危险的指令就问用户；QUES-B 由 agent 按用户「别再问我了」定，SKILL.md 跟着改 |
| — | 2026-12-26 | DSGN-D：list 改为直接读本仓库的三个目录（skill-factory 的 ARD-O） |
| — | 2026-12-26 | DSGN-C 引用新的 PRD-K、PRD-L |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-A 和 create 的图：Flow 一节按 CONVENTIONS.md 写，不再要求每个 skill 都画图（SDD 的 ARD-DY） |
| 0.3.0 | 2026-12-26 | 新增 DSGN-E，分流图跟着改：在 the-super-lab 的检出里动手，不写进别的项目或安装好的副本 |
