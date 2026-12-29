---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — 为什么要做，一个 skill 怎么搭

本篇是 [skill-factory 设计](skill-factory-design.md) 的一个分篇（part）。
13 个必备章节只在入口文件里，本篇只回答两个问题。
第一，skill-factory 为什么存在，用户最初想要什么。
第二，在本仓库里，一个 skill 由哪些部分组成，又怎样从创建走到安装。

## 证据从哪里来

用户的原话来自本机的 opencode 会话库（`~/.local/share/opencode/opencode.db`）和 Claude Code 的输入历史（`~/.claude/history.jsonl`）。
下文用会话 id 的前 8 位加日期引用，例如 ses_14b5b4b7（2026-06-10）。
opencode 库里记的是 UTC 时间，下文日期一律换算成用户本地时间（太平洋时间）。
仓库事实引用 commit 短哈希，现状以提交 `58d6a97`（2026-12-13）为准。
旧决策引用 [decision-history](../decision-history/skill-factory-decision-history.md) 里的四位编号，例如第 0018 条。
找不到证据的地方写 UNKNOWN，不猜。

## 为什么要有 skill-factory

**DSGN-A 起点：把三类 skill 放在一处。**
skill 是一份 SKILL.md 文件，告诉 AI agent 遇到某类任务时按什么步骤做。
用户的第一句话是"我要做一个skill factory"（ses_14b5b4b7，2026-06-10）。
用户要放三类东西：自己写的好 skill；导入的别人的 skill，并且"复合版权，著名出处"；
以及只给自己用的 personal skill，放进 gitignore（git 不跟踪的文件清单）。
仓库的第一个提交是 `5d9747e`（2026-06-10），内容就是 skill-create。

**DSGN-B 开源。**
skill 正文里不写某个人自己的 tracker 仓库，只写 `<owner>/<tracker repo>`：照着字面做的人，会把工单开到别人的仓库里。由 `test_tst_af_tracker.py` 检查。
用户在同一场会话里说"我想做开源"（ses_14b5b4b7，2026-06-10），对应第 0009 条决策。

**DSGN-C 自举并迭代。**
自举的意思是：用工厂里的第一个 skill 去造工厂的其他工具。
用户说 create skill 是"最基础的一个skill"（ses_14bdec5d，2026-06-10）。
用户要求 skill-create 造出 skill-import 和 skill-edit；
产品不好时，先修 skill-create，再重新生成并复审，如此反复（ses_14aa890f，2026-06-10）。
对应第 0087、0088 条决策。具体需求见 [skill-builder 的 PRD-I](../features/skill-builder/prd/skill-builder-prd.md)。

**DSGN-D 一个 skill 一个文件，只留一个版本。**
用户问过"为什么不是世界一个Skill.md 就行了，为什么做那么多层"（ses_14b5b4b7，2026-06-10）。
用户还说工厂"可以没有deploy 概念"，"就保留一个版本"，change log 放在 git 历史里（ses_14bdec5d，2026-06-10）。
"没有 deploy"后来成为质量门槛，见第 0112 条决策。

**DSGN-E 先查重，再动手。**
用户要求 skill-create 先去 GitHub 搜"至少10个热门的repo"。
然后让用户三选一：导入后再改、只吸收灵感、自己从头写（ses_14aa890f，2026-06-11）。
实现见 commit `d30f01c`，决策见第 0021、0083 条。

**DSGN-F 归属边界。**
2026-08-02 用户划了一条线：和 walter-worker 运行无关的 skill 都搬到 skill-factory，和运行有关的留在 walter-worker（b682481a，2026-08-02）。
walter-worker 是用户的另一个项目，负责安装、记忆和会话分析。
同一场会话里，用户举例说 research skill 应该放在 skill-factory。

**DSGN-G 后来加上的两个目标。**
2026-07-24 用户提出：一个本地 skill 被调用超过 10 次，就导入 skill-factory 的 personal 目录（71979623，2026-07-24）。
2026-10-30 用户提出：整个项目要有一个类似 spec 的网站，介绍 skill-factory，spec-driven 是其中一个 feature（d5833bbe，2026-10-30）。

这两个目标写进了 [PRD](../prd/skill-factory-prd.md) 的 PRD-U 和 PRD-Q。第一个目标 2026-12-27 改成由用户点名才收（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)）。

## 目标与现状对照

下表把用户说过的目标和现状并排放。
每条需求做到了没有，见入口的[需求对照表](skill-factory-design.md#每条需求落在哪里)。
"不符"一列只陈述事实，要不要改由用户决定。

| 用户的目标 | 现状 | 符合吗 | 证据 |
|---|---|---|---|
| personal skill 不进 git（DSGN-A） | 2026-12-14 改主意：`personal-skills/` 继续公开，不放个人数据 | 已改 | [ARD-H](../decision-history/skill-factory-decision-history.md#ard-h) |
| 导入的 skill 单独放一个目录 | 放在 `import-skills/`，带原作者的 `LICENSE`。2026-08-02 到 2026-12-14 曾经混在 `skills/` 里 | 符合 | ses_14aa890f；ARD-G |
| 安装后名字带前缀 | 2026-12-25 定了规则：Claude Code 里按包加前缀（[分篇](skill-factory-design-namespace.md)），同一天装上 | 已改 | ses_14b5b4b7、ses_14aa890f；commit `bc4d6cc`、`6086424` |
| 格式规则只有一个出处 `CONVENTIONS.md` | 在仓库根目录，进 git。2026-08-02 到 2026-12-14 曾经被忽略，只在本机有。随 `the-super-lab` 包一起部署，skill 怎么引用也写在里面（[ARD-R](../decision-history/skill-factory-decision-history.md#ard-r)） | 符合 | [ARD-H](../decision-history/skill-factory-decision-history.md#ard-h)；[skill-builder 的 PRD-C](../features/skill-builder/prd/skill-builder-prd.md) |
| 导入时保留作者和出处 | 6 个导入的 skill 都有 `source_author` 和带提交号的 `source_url`；`/skill-builder import` 第 3 步规定要记 | 符合 | 第 0085 条；[skill-builder 的 ARD-J](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-j) |
| 查重至少搜 10 个 repo（DSGN-E） | `/skill-builder create` 保留了搜索，但没有写下限 | 部分符合 | [skill-builder 的 PRD-B](../features/skill-builder/prd/skill-builder-prd.md) |
| 修 create 再重新生成，反复迭代（DSGN-C） | 没有自动测试来判断"产品好不好" | 不符 | [skill-builder 的 QUES-A](../features/skill-builder/design/skill-builder-design.md) |
| 调用超过 10 次就导入 personal 目录（DSGN-G） | 没找到按次数导入的代码；walter-worker 的 pending 队列把批准的 skill 放到 `~/.coworker/skills`，不是本仓库 | 未找到实现 | walter-worker `src/coworker/memory/pending.py`（commit `1096d01`） |

2026-08-02 的合并（commit `6086424`，见 [ARD-A](../decision-history/skill-factory-decision-history.md#ard-a)）还删掉了用户在 06-23 要过的改动，其中大部分在 2026-11-24 恢复了。
例子见 [bug 的 design](../features/bug/design/bug-design.md) 和 [auto-tdd 的 design](../features/auto-tdd/design/auto-tdd-design.md) 的 Open Questions。

## 一个 skill 由什么组成

**DSGN-H 目录。**
每个 skill 是一个文件夹，里面必须有一份大写的 `SKILL.md`（`CONVENTIONS.md` 的 File Structure 一节）。
仓库有三个放 skill 的目录（ARD-G）。
`skills/` 放在本仓库写的 skill。
`import-skills/` 放导入的别人的 skill，每个带原作者的 `LICENSE`。
`personal-skills/` 放用户自己用的 skill。
每个目录现在有多少个 skill，见目录分篇的 [DSGN-AF](skill-factory-design-skill-catalog.md)。
`skills/spec-html-standard/` 只放标准文件，没有 `SKILL.md`，不算一个 skill。
早期的 `walter-worker-skills/` 已经不存在（commit `93d4a4a`）。

**DSGN-I frontmatter。**
frontmatter 是 SKILL.md 开头两行 `---` 之间的 YAML 元数据，agent 靠它决定何时调用这个 skill。
规定的字段有五个：`name`、`description`、`license`、`compatibility`、`metadata`（`CONVENTIONS.md` 的 Frontmatter 一节）。
`description` 以 "Use when" 开头，写触发条件，不写流程。
先概括它管哪一类请求，再写几句用户平时会说的话，中文和英文都写。
必须赶在 agent 动手之前加载的 skill，再写一句先加载它、再打开文件或运行命令（[ARD-Q](../decision-history/skill-factory-decision-history.md#ard-q)）。
只供查阅的 `spec-organize` 和 `spec-pipeline` 除外，它们以 "Not an entry skill" 开头。`tools/check_skills.py` 检查开头，这两个名字写在它的 `REFERENCE_ONLY` 里。
`metadata` 是一个自由的键值表，本仓库常用 `triggers`；导入的 skill 还用 `source_author`、`source_url` 和 `imported`（导入的日期）（例如 `import-skills/wayfinder/SKILL.md`）。
29 个 skill 的五个字段都齐全。

**DSGN-J 正文章节。**
`CONVENTIONS.md` 的 Body Structure 一节规定了正文章节，必备的是标题加概述、`## When to Use`、`## When NOT to Use`、`## Process`。
有 11 个 skill 至少缺一个必备章节。
6 个是导入的：humanizer 和 humanizer-zh 只缺 `## Process`；另外 4 个（domain-modeling、implement、prototype、wayfinder）把“什么时候用”写进了 `metadata`，没有写成正文章节。
[skill-builder 的 DSGN-C](../features/skill-builder/design/skill-builder-design.md) 说导入时要补齐，但这 6 个没有补。
`spec-ingest` 和 `spec-ticket` 也是这样，另外 3 个是 `personal-skills/` 下的 `luma-event-scout`、`video-production-pip-style` 和 `create-video-workflow`。
禁止的写法（如正文里写 Changelog、TBD 占位）也写在 `CONVENTIONS.md` 的 Prohibited 一节。

**DSGN-K 附属文件。**
一个 skill 可以在 `SKILL.md` 旁边放别的文件，例如 `import-skills/domain-modeling/ADR-FORMAT.md`、`personal-skills/pic-to-txt/ocr.py`、`skills/spec-review/tests/`。
一个 skill 有几种做法时，`SKILL.md` 只做入口，每种做法写成一份大写名字的方法文件，用到时才读。`research` 就是这样，有 6 份（[research 的 ARD-O](../features/research/decision-history/research-decision-history.md)）。
Claude Code 把整个包连同子目录一起拷进缓存，附属文件和 `tests/` 也都在里面；另外两个工具链接的是整个文件夹（[DSGN-AA](skill-factory-design-verify-upgrade.md)）。

**DSGN-L 命名。**
名字用 kebab-case，即全小写、用连字符连接，格式是"动词-对象"或"领域-动作"（`CONVENTIONS.md` 的 Skill Naming 一节）。
`name` 字段必须和文件夹名一致，用户原话是"name 和文件夹必须匹配"（ses_14aa890f，2026-06-11）。
29 个 skill 都满足这一条，由 `tools/check_skills.py` 检查。
导入的 skill 保留原名，见 [skill-builder 的 PRD-E](../features/skill-builder/prd/skill-builder-prd.md)。

## 生命周期：创建、修改、导入、安装

**DSGN-M 创建、修改、导入。**
这三件事都通过一个 `/skill-builder` 命令完成，用子命令区分（commit `6086424` 把原来四个 skill 合成一个）。
每一步做什么，见 [skill-builder 的 design](../features/skill-builder/design/skill-builder-design.md) 的 DSGN-A 到 DSGN-C，本篇不重复。
三者共同的规则是：只在源仓库里改（在哪个文件夹里动手，见 skill-builder 的 [DSGN-E](../features/skill-builder/design/skill-builder-design.md)），草稿或 diff 给用户确认后才写入文件。

**DSGN-N 安装。**
改动合并进 master 以后，Claude Code、OpenCode 和 Cursor 三个工具才取得到它。每个工具从哪里取、装成副本还是符号链接（symlink），见 [DSGN-AA](skill-factory-design-verify-upgrade.md)；名字带不带包名前缀，见命名空间分篇的 [DSGN-BF](skill-factory-design-namespace.md)。
旧的 `setup/install.sh` 已在 walter-worker 的合并提交 `a443159` 里删除。
不要直接改装出去的副本：Claude Code 更新时会换掉缓存里的副本；另外两个工具的链接指向 `~/.ww/src/` 里的克隆，改了这个克隆会挡住下一次更新。
改名或删除以后旧副本怎么消失，见 [DSGN-AB](skill-factory-design-verify-upgrade.md)。

**DSGN-O 列出。**
`/skill-builder list` 列出本仓库三个目录下的 `SKILL.md`（`skills/skill-builder/SKILL.md`），见 [DSGN-AE](skill-factory-design-verify-upgrade.md)。

## 各个 skill 的 spec

每个 skill 自己的需求、设计和决策写在子 feature 里，本篇只链接。
目录是 `docs/features/skill-factory/features/<skill>/`，每个下面有 prd、design、decision-history 三份，`research` 还有 impl-plan 和 test-plan。
现有 skill 的完整列表和链接见[目录分篇](skill-factory-design-skill-catalog.md)的 DSGN-AF。
已经移除的 skill，spec 留作记录；是哪几个、各由谁取代，见目录分篇 [DSGN-AF](skill-factory-design-skill-catalog.md) 里「已经移除」的那张表。

## 未知项

- PRD 里的量化目标（50 个 skill、每月 20 个 fork 等）出自哪里：UNKNOWN，见入口的 [QUES-C](skill-factory-design.md#open-questions)。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从会话和 git 历史整理 skill-factory 的动机、目标与现状对照、skill 的组成和生命周期 |
| — | 2026-11-24 | 各 skill spec 一节加注：to-spec、to-tickets 已移除并被取代 |
| — | 2026-12-13 | 现状更新到提交 `58d6a97`：导入的 skill 剩 4 个、方法文件、缺章节的 skill、安装和列出的做法；spec 列表并到目录分篇（ARD-F） |
| — | 2026-12-14 | DSGN-H：导入的 4 个 skill 单独放在 `import-skills/`（ARD-G） |
| — | 2026-12-14 | `CONVENTIONS.md` 放回 git，personal skill 继续公开（ARD-H） |
| — | 2026-12-25 | 对照表“安装后名字带前缀”一行：规则已定，还没有装上（ARD-I） |
| — | 2026-12-25 | DSGN-N 改到 plugin 和新脚本的安装方式（ARD-I） |
| — | 2026-12-25 | `/skill` 改写成 `/skill-builder`，链接跟着改（ARD-K） |
| — | 2026-12-26 | 加 devil-advocate（ARD-N），移除 english-grammar-fix（ARD-O） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | skill 的数目、缺章节的名单和“安装后名字带前缀”一行更新到现状 |
| 0.1.3 | 2026-12-27 | DSGN-H 的数目改成引用 DSGN-AF，DSGN-N 的安装方式改成引用 DSGN-AA 和 DSGN-BF；DSGN-O 的 DSGN-AE、未知项的 QUES-C 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.1.4 | 2026-12-27 | DSGN-G：按次数导入的目标改成由用户点名（ARD-P） |
| 0.2.0 | 2026-12-27 | DSGN-I：描述写上用户平时说的话；要先于动手加载的 skill 写明先加载（ARD-Q）；`research` 的例外改指 ARD-AC |
| 0.3.0 | 2026-12-27 | 订正 各个 skill 的 spec、目标与现状对照、DSGN-M：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-27 | DSGN-I：描述先概括哪一类请求，再举例（ARD-Q 后来的修改） |
| 0.4.0 | 2026-12-27 | 对照表 `CONVENTIONS.md` 一行：随包部署，skill 怎么引用写在里面（ARD-R） |
| 0.5.0 | 2026-12-27 | DSGN-B：skill 不写某个人的 tracker 仓库；DSGN-I：`video-production-pip-style` 改成以 Use when 开头，导入的 skill 都写日期 |
| 0.6.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.6.1 | 2026-12-28 | DSGN-I：导入的 skill 不再用 `when_to_use` 字段，写成正文的两节（skill-builder 的 ARD-P） |
| 0.6.2 | 2026-12-28 | skill 现在是 29 个 |
| 0.6.3 | 2026-12-28 | DSGN-I：`research` 也以 "Use when" 开头；`check_skills.py` 检查描述的开头（issue #145） |
