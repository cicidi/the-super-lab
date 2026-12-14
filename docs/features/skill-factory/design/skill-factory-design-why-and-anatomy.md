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
用户在同一场会话里说"我想做开源"（ses_14b5b4b7，2026-06-10），对应第 0009 条决策。

**DSGN-C 自举并迭代。**
自举的意思是：用工厂里的第一个 skill 去造工厂的其他工具。
用户说 create skill 是"最基础的一个skill"（ses_14bdec5d，2026-06-10）。
用户要求 skill-create 造出 skill-import 和 skill-edit；
产品不好时，先修 skill-create，再重新生成并复审，如此反复（ses_14aa890f，2026-06-10）。
对应第 0087、0088 条决策。具体需求见 [skill 的 PRD-I](../features/skill/prd/skill-prd.md)。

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

这两个目标写进了 [PRD](../prd/skill-factory-prd.md) 的 PRD-U 和 PRD-Q。

## 目标与现状对照

下表把用户说过的目标和现状并排放。
每条需求做到了没有，见入口的[需求对照表](skill-factory-design.md#每条需求落在哪里)。
"不符"一列只陈述事实，要不要改由用户决定。

| 用户的目标 | 现状 | 符合吗 | 证据 |
|---|---|---|---|
| personal skill 不进 git（DSGN-A） | `personal-skills/` 下 9 个 skill 都被 git 跟踪；`.gitignore` 只写了 `personal/` | 不符，见入口的 QUES-B | ses_14b5b4b7；第 0018 条；commit `a2e4724` 起跟踪 |
| 导入的 skill 单独放一个目录 | 2026-08-02 起和自写的 skill 混在 `skills/` 里，只靠 README 的 🔗 标记和 `metadata.source_author` 区分 | 不符，见入口的 QUES-G | ses_14aa890f；commit `8d451059`、`93d4a4a` |
| 安装后名字带前缀 | 前缀已去掉 | 不符 | ses_14b5b4b7、ses_14aa890f；commit `bc4d6cc`、`6086424` |
| 格式规则只有一个出处 `CONVENTIONS.md` | 2026-08-02 起按用户的要求被 gitignore 并移出 git，只在本机的主工作目录里有一份；新克隆的仓库和别的工作目录都没有 | 不符，见入口的 QUES-A | commit `226ef65`；[skill 的 PRD-C](../features/skill/prd/skill-prd.md) |
| 导入时保留作者和出处 | 现有的 4 个导入的 skill（domain-modeling、implement、prototype、wayfinder）都有 `source_author` 和 `source_url`；`/skill import` 第 3 步规定要记 | 符合 | 第 0085 条；[skill 的 ARD-J](../features/skill/decision-history/skill-decision-history.md#ard-j) |
| 查重至少搜 10 个 repo（DSGN-E） | `/skill create` 保留了搜索，但没有写下限 | 部分符合 | [skill 的 PRD-B](../features/skill/prd/skill-prd.md) |
| 修 create 再重新生成，反复迭代（DSGN-C） | 没有自动测试来判断"产品好不好" | 不符 | [skill 的 QUES-A](../features/skill/design/skill-design.md) |
| 调用超过 10 次就导入 personal 目录（DSGN-G） | 没找到按次数导入的代码；walter-worker 的 pending 队列把批准的 skill 放到 `~/.coworker/skills`，不是本仓库 | 未找到实现 | walter-worker `src/coworker/memory/pending.py`（commit `1096d01`） |

2026-08-02 的合并（commit `6086424`，见 [ARD-A](../decision-history/skill-factory-decision-history.md#ard-a)）还删掉了用户在 06-23 要过的改动，其中大部分在 2026-11-24 恢复了。
例子见 [bug 的 design](../features/bug/design/bug-design.md) 和 [auto-tdd 的 design](../features/auto-tdd/design/auto-tdd-design.md) 的 Open Questions。

## 一个 skill 由什么组成

**DSGN-H 目录。**
每个 skill 是一个文件夹，里面必须有一份大写的 `SKILL.md`（`CONVENTIONS.md` 的 File Structure 一节；这份文件不在 git 里，见入口的 QUES-A）。
仓库只有两个放 skill 的目录。
`skills/` 放在本仓库写的 skill 和导入的 skill，有 17 个。
`personal-skills/` 放用户自己用的 skill，有 9 个。
`skills/spec-html-standard/` 只放标准文件，没有 `SKILL.md`，不算一个 skill。
早期的 `import-skills/` 和 `walter-worker-skills/` 已经不存在（commit `8d451059`、`93d4a4a`）。

**DSGN-I frontmatter。**
frontmatter 是 SKILL.md 开头两行 `---` 之间的 YAML 元数据，agent 靠它决定何时调用这个 skill。
规定的字段有五个：`name`、`description`、`license`、`compatibility`、`metadata`（`CONVENTIONS.md` 的 Frontmatter 一节）。
`description` 以 "Use when" 开头，写触发条件，不写流程。
现在有 5 个不是这样开头的：`research` 按自己的决定先写触发词（[find-unknowns 的 ARD-V](../features/find-unknowns/decision-history/find-unknowns-decision-history.md)），另外 4 个是 `english-grammar-fix`、`spec-organize`、`spec-pipeline` 和 `video-production-pip-style`。
`metadata` 是一个自由的键值表，本仓库常用 `triggers`；导入的 skill 还用 `when_to_use`、`source_author`、`source_url`（例如 `skills/wayfinder/SKILL.md`）。
26 个 skill 里，24 个五个字段齐全。
`personal-skills/create-video-workflow` 和 `personal-skills/transcribe-audio` 只有 `name` 和 `description`。

**DSGN-J 正文章节。**
`CONVENTIONS.md` 的 Body Structure 一节规定了正文章节，必备的是标题加概述、`## When to Use`、`## When NOT to Use`、`## Process`。
有 9 个 skill 至少缺一个必备章节。
4 个是导入的（domain-modeling、implement、prototype、wayfinder），它们把什么时候用写进了 `metadata`，而不是正文章节。
[skill 的 DSGN-C](../features/skill/design/skill-design.md) 说导入时要补齐，但这 4 个没有补。
`spec-ingest` 和 `spec-ticket` 也是这样，另外 3 个是 `personal-skills/` 下的 `luma-event-scout`、`video-production-pip-style` 和 `create-video-workflow`。
禁止的写法（如正文里写 Changelog、TBD 占位）也在 `CONVENTIONS.md` 的 Prohibited 一节。

**DSGN-K 附属文件。**
一个 skill 可以在 `SKILL.md` 旁边放别的文件，例如 `skills/domain-modeling/ADR-FORMAT.md`、`personal-skills/pic-to-txt/ocr.py`、`skills/spec-review/tests/`。
一个 skill 有几种做法时，`SKILL.md` 只做入口，每种做法写成一份大写名字的方法文件，用到时才读。`research` 就是这样，有 6 份（[find-unknowns 的 ARD-O](../features/find-unknowns/decision-history/find-unknowns-decision-history.md)）。
安装时复制的是文件夹顶层的文件，所以附属文件会跟着 skill 走；`tests/` 这样的子目录不会被复制（walter-worker `setup/install.sh` 的 Step 11b，commit `a3d08d7`）。

**DSGN-L 命名。**
名字用 kebab-case，即全小写、用连字符连接，格式是"动词-对象"或"领域-动作"（`CONVENTIONS.md` 的 Skill Naming 一节）。
`name` 字段必须和文件夹名一致，用户原话是"name 和文件夹必须匹配"（ses_14aa890f，2026-06-11）。
26 个 skill 都满足这一条，由 `tools/check_skills.py` 检查。
导入的 skill 保留原名，见 [skill 的 PRD-E](../features/skill/prd/skill-prd.md)。

## 生命周期：创建、修改、导入、安装

**DSGN-M 创建、修改、导入。**
这三件事都通过一个 `/skill` 命令完成，用子命令区分（commit `6086424` 把原来四个 skill 合成一个）。
每一步做什么，见 [skill 的 design](../features/skill/design/skill-design.md) 的 DSGN-A 到 DSGN-C，本篇不重复。
三者共同的规则是：只在源仓库 `~/project/the-super-lab/` 里改，草稿或 diff 给用户确认后才写入文件。

**DSGN-N 安装。**
改动合并进 master 以后，由 walter-worker 的 `setup/install.sh` 把 skill 部署到三个 harness（运行 skill 的 AI 工具）。
Claude Code 和 Cursor 各得到一份文件夹副本，分别在 `~/.claude/skills/<name>/` 和 `~/.cursor/skills/<name>/`。
OpenCode 得到一个指回源目录的符号链接（symlink），`skills/` 进 `the-super-lab`，`personal-skills/` 进 `the-super-lab-personal`。
以上见 `setup/install.sh` Step 11b 的注释（commit `a3d08d7`，2026-11-23）。细节见 [DSGN-AA](skill-factory-design-verify-upgrade.md)。
不要直接改部署出去的副本，下次安装会覆盖（`CONVENTIONS.md` 的 Source Repo vs Deployed Copies 一节）。
改名或删除以后，安装脚本会按安装清单删掉旧副本，例外见 DSGN-AB。

**DSGN-O 列出。**
`/skill list` 运行 `coworker skill list`（`skills/skill/SKILL.md`）。它只列出 walter-worker 配置里登记的 skill，列不出本仓库的，见 DSGN-AE。

## 各个 skill 的规格

每个 skill 自己的需求、设计和决策写在子 feature 里，本篇只链接。
目录是 `docs/features/skill-factory/features/<skill>/`，每个下面有 prd、design、decision-history 三份，`find-unknowns` 还有 impl-plan 和 test-plan。
现有 skill 的完整列表和链接见[目录分篇](skill-factory-design-skill-catalog.md)的 DSGN-AF。
`grill-with-docs`、`to-spec`、`to-tickets` 三个 skill 已经移除，规格留作记录：它们分别由 `research`、`spec-ingest` 和 `spec-ticket` 取代。

## 未知项

- PRD 里的量化目标（50 个 skill、每月 20 个 fork 等）出自哪里：UNKNOWN，见入口的 QUES-C。
- `CONVENTIONS.md` 是用户 2026-08-02 要求加进 `.gitignore` 的（会话 b682481a）。为什么，用户没有说，UNKNOWN。
- `personal-skills/` 被 git 跟踪是否已经改了主意：没找到用户改口的原话，UNKNOWN。

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | 初版：从会话和 git 历史整理 skill-factory 的动机、目标与现状对照、skill 的组成和生命周期 |
| 2026-11-24 | 各 skill 规格一节加注：to-spec、to-tickets 已移除并被取代 |
| 2026-12-13 | 现状更新到提交 `58d6a97`：导入的 skill 剩 4 个、方法文件、缺章节的 skill、安装和列出的做法；规格列表并到目录分篇（ARD-F） |
