---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — 怎么验证 skill，怎么装进 AI 工具并升级

本篇是 [skill-factory 设计](skill-factory-design.md) 的一个分篇（part）。
13 个必备章节只在入口文件里，本篇只回答两个问题。
第一，skill-factory 怎样检查一个 skill 写得对不对，包括质量门、测试、评审和评测。
第二，skill 怎样被安装、分发和升级到 Claude Code、OpenCode 和 Cursor 这三个 AI 工具里。
每个问题都先写用户要过什么，再写现在有什么，最后用一张表对照差距。
skill 的组成和生命周期见 [为什么要做，一个 skill 怎么搭](skill-factory-design-why-and-anatomy.md)，本篇不重复。

## 证据从哪里来

用户的原话来自本机 opencode 会话库和 Claude Code 输入历史（`~/.claude/history.jsonl`）。
下文用会话 id 的前 8 位加日期引用，例如 ses_14aa890f（2026-06-10）。
本仓库的现状以提交 `58d6a97`（2026-12-13）为准。
walter-worker 是用户的另一个项目，负责安装和升级；它的现状以它 master 上的 `ede9720`（2026-12-13）为准。
旧决策引用 [decision-history](../decision-history/skill-factory-decision-history.md) 的四位编号，例如第 0105 条。
文中"运行结果"都是 2026-12-13 在本机实际跑出来的，另写日期的除外。
找不到证据的地方写 UNKNOWN，不猜。

几个术语先说明。
质量门（quality gate）是一条检查规则，不满足就不许提交。
CI（持续集成）是每次推送代码时由 GitHub 自动运行的检查。
评测（eval）是让 skill 真的跑一遍任务，再按标准答案打分。
harness 指运行 skill 的 AI 工具，这里是 Claude Code、OpenCode 和 Cursor。
manifest（安装清单）是安装脚本写下的"我装了哪些文件"的记录，位置是 `~/.coworker/install-manifest.json`。
prune（修剪）指删除上一次装过、这一次不再产出的文件。

## 用户在验证方面要过什么

**DSGN-P 用多个 agent 互相评审，反复迭代。**
用户要求先用一个 agent 模拟用户、在 skill-create 引导下造出 skill-edit；再用另一个 agent 自评；再来一个 subagent 审查，找出 skill-create 哪里出了问题，然后重复（ses_14aa890f，2026-06-10）。
用户还说，skill 做得不好时要修 skill-create，重新生成，再评审，"如此迭代"（同一会话）。
这件事做过一轮。
commit `1d7bb7e` 提交了 Agent-A 造出的两个 skill，`d9baa43` 提交了 Agent-B 的评估报告，结论是两个都 PASS（第 0002 条）。
commit `33e48d2` 按这轮评审改进了 skill-create 的质量门（第 0001 条）。
这些评审记录放在 `docs/superpowers/rounds/round-01/`，2026-06-23 被移出 git（commit `add4f31`）。
此后再没有第二轮的记录，也没有可以重复运行的脚本。

**DSGN-Q 先写测试计划，再由另一个 agent 执行。**
用户要一个 work-review skill：第一个 agent 只写测试计划，不写测试代码；第二个 agent 执行计划，可以写代码、跑 Playwright（浏览器自动化工具）、跑开发者自己的单元测试（ses_145b2d79，2026-06-12）。
对应第 0122、0123 条。
work-review 后来并进 doc-review（commit `6086424`），doc-review 又在 2026-11-04 从 `skills/` 删除（commit `c44e983`）。
现在承担评审的是 `spec-review`，它审的是 spec 文档，不审 SKILL.md。

**DSGN-R 改 skill 时同时写测试，跑到通过为止。**
用户在本仓库说"现在开始 impl skill 或者修改 skill 然后同时写 test 跑 test 直到 test 过了"（2891600e，2026-11-04）。
用户还要一个循环：用 spec-review 审 spec，改 spec，"重新 train skill，验证 skill 好不好，跑一遍测试"，再审，直到找不出新问题（f62ad5e2，2026-11-23；14c9ad77，2026-11-24）。
在另一个项目里，用户也要求用 subagent 把同一个 skill 跑好几次，看产出有没有问题（eb214735，2026-10-09）。
这些话都是在做 spec-driven-development（SDD）相关 skill 时说的。
它们是否也要求其他 skill 有同样的测试，没有找到原话，记为 UNKNOWN。

**DSGN-S 安装和升级也要测，要有验收。**
用户要求检查"安装 upgrade 测试是否完整"（d4853c97，2026-07-14）。
同一天用户还要求"所有的完成都必须证据，安排一个验收的 subagent，实际考察验收"（84019fa1，2026-07-14）。

## 用户在安装和升级方面要过什么

**DSGN-T 同一份 skill 装进所有 AI 工具。**
2026-07-14 用户说，安装和升级都要覆盖两个 IDE，"script and skill 都要作"（6d322231，2026-07-14）。
2026-07-24 用户要求 skill 同时放进 Claude Code 和 OpenCode 的 skill 目录，并问两者能否共用一个目录（71979623，2026-07-24）。
2026-09-24 用户把规则定下来：the-super-lab 是唯一的源头，每次先改这里，再部署到 Claude Code、OpenCode 和 Cursor（ef7cf4dd，2026-09-24）。
2026-11-23 用户问 Claude Code 和 Cursor 的 skill 地址变没变，walter-worker 的安装还能不能用（00df8b66，2026-11-23）。
这一问直接引出了 walter-worker 的 commit `a3d08d7`。

**DSGN-U 升级由一个 skill 全包，修复也走升级。**
用户说 upgrade skill 要"全包"：安装 skill，更新 CLAUDE.md（7b214ca4，2026-07-17）。
用户还要求发现问题时先改 walter-worker 本身，再通过升级把修复带回来（6d322231，2026-07-14；e5b482e3，2026-07-17）。
这就是 `walter-worker-fix` 和 `walter-worker-upgrade` 两个 skill 的来历。它们在 walter-worker 仓库里。

## 现在怎么验证

**DSGN-V 质量门只写在文字里，没有程序去执行。**
早期决策定过两级门：MUST 门不满足就挡住提交，NICE 门只给警告（第 0096、0105、0112 条）。
现在 `/skill` 的创建、修改和导入流程在保存以后只跑 `check_skills.py`，不检查 `## Quality Gates` 里写的条目。
26 个 skill 里，14 个有 `## Quality Gates` 一节，14 个文件超过 150 行。
所以这些门没有挡住过提交。要不要恢复或者去掉，见入口的 [QUES-D](skill-factory-design.md#open-questions)。

**DSGN-W 通用的检查脚本是 `tools/check_skills.py`。**
它取代了过时的 `tests/test_skills.sh`（[skill 的 ARD-K](../features/skill/decision-history/skill-decision-history.md#ard-k)，2026-11-24），查这些：

- 元数据能解析，`name` 等于文件夹名，`description` 不为空；
- 反引号里的 `/名字` 都指向存在的 skill，包括从 git 历史里找出已经移除的旧名字；
- 相对链接指向存在的文件；
- 反引号里的仓库路径存在；
- 别人的 skill 都在 `import-skills/`，写了原作者和出处，带原作者的 `LICENSE`；
- 没有只在一台机器上有的 `/home/<用户>/` 路径；
- 没有重名，README 的表和实际文件夹一致（这两项只在查全部时做）。

它也查 `SKILL.md` 旁边的方法文件（skill 的 ARD-M）。
它不查五个元数据字段是否齐全，不查必备章节，也不查内容好坏。
运行结果：26 个 skill，0 处问题。

**DSGN-X 三个 CI 工作流。**

| 工作流 | 什么时候跑 | 做什么 |
|---|---|---|
| `skills-check.yml` | 改到 skill 或检查脚本的 pull request，以及推送到 master | 对全部 skill 跑 `check_skills.py` |
| `sdd-mechanical.yml` | 改到 skill、工具或规格文档的 pull request，以及推送到 master | 跑 `tools/run_sdd_mechanical.sh`，查规格文档和 `spec-*` 系列 skill |
| `spec-site.yml` | 推送到 master 时 | 把文档构建成网站并检查，不部署 |

被 git 跟踪的测试都服务于 SDD 的 skill 和仓库工具：`skills/` 下的 `spec-organize`、`spec-review`、`spec-ingest`、`spec-ticket` 各有 `tests/`，根目录的 `tests/` 查 `check_skills.py`、`spec-publish` 和网站。
结论是：其余 skill 有格式检查，没有行为测试。

**DSGN-Y 行为评测也只覆盖 SDD。**
SDD 的 skill 有一套评测：用标准答案（gold）和裁判模型（judge）给 skill 的产出打分，配置在 `skills/spec-organize/tests/eval.yaml`。
最近一次是 commit `58d6a97`（2026-12-13）：43 条 MUST 和 10 份标准答案全过。
这套评测的设计见 [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md)，本篇不重复。
`research` 有一份写在测试计划里的行为场景表，由人读会话记录来判，2026-12-12 做过三次只读试跑（[find-unknowns 的 test-plan](../features/find-unknowns/test-plan/find-unknowns-test-plan.md)）。
其他 skill 没有类似的评测，也没有标准答案。

**DSGN-Z walter-worker 那一侧有安装测试。**
walter-worker 的 `tests/setup/test_install.bats` 用 bats（一个 shell 测试框架）测 `setup/install.sh`，共 51 个用例。
用例覆盖部署到三个 harness、跳过指回源目录的符号链接、按 manifest 修剪旧文件等。
运行结果：51 个全部通过。它的 `.github/workflows/ci.yml` 也跑这些用例。

`tests/python/test_skill_factory_integration.py` 检查本仓库的 skill 存在、元数据能解析，部署副本存在并且不是空的，共 11 个用例。
它不比较内容，所以副本过时的时候它也会通过。比较内容要用 test-plan 的 TST-I。
它默认到 `~/project/the-super-lab` 找本仓库，找不到就全部跳过。现在主工作目录在 `~/project/the-super-lab-worktrees/the-super-lab`，所以直接运行会全部跳过；用 `THE_SUPER_LAB_DIR` 指过去以后，11 个全部通过。
它还要求本仓库里有 `CONVENTIONS.md`，见入口的 QUES-A。

## 现在怎么安装和升级

**DSGN-AA 安装入口是 walter-worker 的 `setup/install.sh`。**
Step 3 先对本仓库做一次 `git pull --ff-only`，失败只警告、继续用本地版本。
本仓库的位置依次找 `THE_SUPER_LAB_DIR`、`~/project/the-super-lab` 和 `~/project/the-super-lab-worktrees/the-super-lab`（walter-worker 提交 `271e684`）。
它部署的是那个目录当前检出的分支，不一定是 master，所以不要让它指向某个功能分支的工作目录。
Step 11b 把 `skills/`、`import-skills/` 和 `personal-skills/` 下每个带 `SKILL.md` 的目录都部署出去，不看用户在前面选了哪些。
没有 `SKILL.md`、但有 `.md` 文件的目录（例如 `spec-html-standard/`）也一起部署，因为别的 skill 要读它。

| 工具 | 装到哪里 | 形式 |
|---|---|---|
| Claude Code | `~/.claude/skills/<name>/` | 顶层文件的副本 |
| Cursor | `~/.cursor/skills/<name>/` | 顶层文件的副本 |
| OpenCode | `~/.config/opencode/skills/the-super-lab/<name>` 和同级的 `the-super-lab-personal/<name>` | 指回源目录的符号链接 |

**DSGN-AB 修剪只删自己装过的东西。**
安装脚本把这次装了哪些文件写进 manifest。上一次记过、这一次不再产出的路径会被删掉。
从没被 manifest 记过的文件不会被删。
有两个例外要手工处理：

- 没有 `SKILL.md` 的目录（现在只有 `spec-html-standard/`）会被部署，但不记进 manifest，所以移除以后副本还在。
- 一个还在的 skill 如果少了一个附属文件，旧文件会留在副本里。因为 manifest 是照着已安装的目录记的，每次都会把它再记一遍。

2026-11 在 `~/.claude/commands/` 里残留的两个旧副本，现在已经没有了。

**DSGN-AC 升级用 `walter-worker-upgrade`。**
这个 skill 2026-12-05 按现在的安装方式重写过（walter-worker 提交 `c2dad71`）。
它先看两个仓库各在哪个分支、缺哪些提交，缺了就停下来问；再备份，然后运行 `setup/update.sh`，由安装脚本统一安装。
它自己不再另装一遍。装完以后比较前后的副本，并把结果报告给用户。

**DSGN-AD 修 walter-worker 自己用 `walter-worker-fix`。**
它 2026-12-05 改成走分支和 pull request，并去掉了不存在的试运行参数（walter-worker 提交 `742985a`）。
它只修 walter-worker。本仓库的 skill 出错时，就按普通改动处理：改源文件、检查、合并、重装。
要把纠正变成规则，用 [bug](../features/bug/design/bug-design.md) 的 Heal。

**DSGN-AE `/skill list` 看不到工厂里的 skill。**
它运行 `coworker skill list`，列出的是 walter-worker 配置里登记的 skill。
运行结果：列出 13 个，没有一个来自本仓库。
要看本仓库有哪些 skill，看 README 或者[目录分篇](skill-factory-design-skill-catalog.md)。

## 目标与现状对照

下表把用户要过的东西和现状并排放。
"差距"一列只陈述事实，要不要改由用户决定。

| 用户要什么 | 现在有什么 | 差距 | 证据 |
|---|---|---|---|
| 多 agent 评审、反复迭代 skill-create（DSGN-P） | 2026-06-10 做过一轮，记录已移出 git | 只做过一次，没有可重复的流程 | ses_14aa890f；`d9baa43`；`add4f31` |
| MUST 质量门挡住提交（DSGN-V） | 门只写在文字里 | 14 个 skill 有这一节，但没有程序检查 | 第 0096、0105 条；`skills/skill/SKILL.md` |
| 合并前跑格式校验（PRD-J） | `check_skills.py` 在本机、提交钩子和 CI 里都跑 | 不查字段是否齐全，也不查必备章节 | DSGN-W、DSGN-X |
| 改 skill 同时写测试、跑到通过（DSGN-R） | `spec-*` 有测试和评测 | 其余 skill 没有行为测试 | 2891600e；DSGN-X、DSGN-Y |
| 导入时审查内容安全（PRD-M） | 导入补格式、记出处、查依赖 | 没有内容审查 | [skill 的 QUES-B](../features/skill/design/skill-design.md) |
| 装进 Claude Code、OpenCode、Cursor（DSGN-T） | 安装脚本部署全部 skill | 符合 | ef7cf4dd；DSGN-AA |
| 改名或删除后不留旧副本 | manifest 修剪 | 部分：整个 skill 会清掉；共用目录和单个附属文件不会 | DSGN-AB |
| 升级由一个 skill 全包（DSGN-U） | `walter-worker-upgrade` 已重写 | 符合 | 7b214ca4；`c2dad71` |
| 安装和升级要测（DSGN-S） | 安装脚本有 51 个用例，更新脚本有自己的用例（`test_update.bats`） | 升级 skill 本身没有测试 | d4853c97；DSGN-Z |
| 先修 walter-worker 再升级分发（DSGN-U） | `walter-worker-fix` 已改好 | 符合 | 6d322231；`742985a` |
| 用本地 marketplace 安装（第 0012 条） | 改用安装脚本 | 决策已被取代 | [ARD-D](../decision-history/skill-factory-decision-history.md#ard-d) |

## 未知项

- OpenCode 是否能识别 `~/.config/opencode/skills/the-super-lab/<name>/` 这种多一层的目录：`install.sh` 的注释只说 OpenCode 从 `<config>/skills` 取 skill，没有说支持多深，UNKNOWN。
- 用户要的"写 skill 同时写测试"是否适用于 SDD 以外的 skill：UNKNOWN，见 DSGN-R 和入口的 QUES-F。
- 第 0012 条的 marketplace 方案是何时、为何放弃的：没有找到记录，UNKNOWN。

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | 初版：从会话、两个仓库的代码和本机运行结果整理 skill 的验证方式、安装与升级流程，以及目标与现状对照 |
| 2026-11-24 | 校验一行改为现状：test_skills.sh 已删，改用 check_skills.py |
| 2026-12-13 | DSGN-V 到 DSGN-AE 和对照表更新到现状：检查脚本和 CI、49 个安装用例、新的安装位置、重写过的升级和修复 skill（ARD-F） |
| 2026-12-13 | CI 表：网站 workflow 只检查、不部署（ARD-DA） |
| 2026-12-14 | DSGN-AA：也部署 `import-skills/`；DSGN-W 列全检查项；安装用例 51 个（ARD-G） |
