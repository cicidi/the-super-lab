---
feature: research
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 实现计划

本篇讲怎样把 `research` 做成唯一的调研入口。
需求见 [PRD](../prd/research-prd.md)，设计见 [design](../design/research-design.md)，决策见 [decision-history](../decision-history/research-decision-history.md)，验收见 [test-plan](../test-plan/research-test-plan.md)。
进度记在 tracker 的地图 issue：cicidi/agent-job-tracker#17。

要改的位置最初来自一份只读的盘点 `raw/research/merge-reference-inventory.md`。这份盘点只在本地，别的工作目录看不到，所以必须改的位置都抄进了下面各个任务。
行号是 2026-12-12 在提交 `6fd1f3c` 上数的，动手前要再看一眼。

## Global Constraints

- 方法文件放在哪、怎么起名、写不写 frontmatter，按 design 的 [DSGN-P](../design/research-design.md)。
- 搬过来的内容保持原意。从上游导入的内容怎么写出处和许可，按 design 的 [DSGN-R](../design/research-design.md)（QUES-O）。
- 不改 walter-worker 仓库里的 `memory` skill（ARD-S）。
- 改 `docs/` 下已有的 markdown 时，每次修改的行数和字符数有上限，按 SDD 的 [PRD-C](../../../../spec-driven-development/prd/spec-driven-development-prd.md)。
- 删除或修改本仓库以外的东西之前先问用户。这包括 `~/.claude/skills/` 下已安装的目录、`~/.claude/settings.json` 里的配置，也包括重跑安装脚本，因为它会删东西（见 IMPL-G）。
- `tools/check_skills.py` 查不查方法文件，见 skill-builder 的 [ARD-M](../../skill-builder/decision-history/skill-builder-decision-history.md#ard-m)。方法文件里的旧名字，靠 IMPL-F 的 grep 来查。
- 用户工作电脑上的查 bug skill 和报告样例还没有拿到。拿到以后再补 `DEBUG.md`，不挡住本计划。

## IMPL-A — 写六份方法文件

**目标：** 在 `skills/research/` 顶层新建六份文件。

| 文件 | 内容来源 | 要写进去的新规则 |
|---|---|---|
| `INTERVIEW.md` | `skills/research/SKILL.md` 的发现未知分支；`skills/grilling/SKILL.md`；`skills/grill-with-docs/SKILL.md` | 问多深分两档（DSGN-R）；可选的领域建模步骤；第一行的出处注释、版权行和许可声明 |
| `COMPARE.md` | `skills/research/SKILL.md` 的写设计文档分支 | 先轻后重：默认做到给出推荐和取舍为止（DSGN-T） |
| `DEBUG.md` | `skills/bug/SKILL.md` 第 58 到 169 行的 Hunt 分支，和第 257 到 262 行、第 272 行的质量门 | [DSGN-Q](../design/research-design.md) 的规则；报告的八个章节；报告存在哪里，写之前检查忽略规则，找不到 feature 时的兜底位置；停止标准怎么估 |
| `LOOKUP.md` | `skills/research/SKILL.md` 的无人值守调研分支 | 先判断是探索还是定向（DSGN-M）；有人在场时查资料的步骤（DSGN-U）；写文件前检查忽略规则（DSGN-K） |
| `QUIZ.md` | `skills/research/SKILL.md` 的小测验分支 | 无 |
| `SOURCES.md` | 新写 | 探索还是定向的判断表（DSGN-M）；`coworker memory search` 和 `coworker memory query` 两条命令；公开网络的两种用法；公开查询不带内部信息；academic 只用于个人课题（DSGN-S） |

每份方法文件都写明无人在场时怎么办（DSGN-O）。

`DEBUG.md` 里原来指回 bug skill 的三处这样改：

- 结尾“建议运行 heal 分支”改为：规律可以推广时，建议用户运行 `/bug` 的 Heal。
- “把报告交给 Report 提 issue”改为：报告保存成文件；用户要求提 issue 时，才用 `/bug` 的 Report（PRD-AB）。
- “记一条 heal trace”改为：同第一处，指向 `/bug` 的 Heal。

**依赖：** 无。**挡住：** IMPL-B、IMPL-H。

**Verify:** test-plan 的 TST-A、TST-B、TST-G、TST-H、TST-I、TST-J、TST-P、TST-U、TST-V 通过。

## IMPL-B — 把根 SKILL.md 改成入口

**目标：** `skills/research/SKILL.md` 只留入口（DSGN-O、DSGN-P）。留下的内容：

- `description`：开头写关键触发词，包括访谈类的（grill me、interview me）和找根因类的（debug、why is this failing），总长不超过 1,024 个字符（PRD-AG；字符数的上限来自 skill-builder 的 [DSGN-B](../../skill-builder/design/skill-builder-design.md)）。
- 什么时候用、什么时候不用。
- 怎么判断目的、追问几题、怎么开始、多个目的怎么排，按 design 的 [DSGN-O](../design/research-design.md)。
- 查事实的三条规则（DSGN-N）。
- 一张“什么情况读哪份文件”的表。
- metadata 里加上 `source` 和 `source_url` 两个出处字段（QUES-O、QUES-D）。

四条分支的正文搬走以后从这里删掉。
删掉两句和新决定矛盾的话：第 48 行“已在实现阶段时改用 /bug hunt”，第 49 到 51 行“查 bug 是另一个独立的 skill”。
`docs/features/skill-factory/test-plan/skill-factory-test-plan.md` 里描述 research 旧分支的三行跟着改：第 378、379、436 行。
触发词 prototype 归谁，做这个任务时先不动；后来由 agent 定为归 prototype skill（design 的 QUES-H）。

**依赖：** IMPL-A。**挡住：** IMPL-C、IMPL-D、IMPL-E。

**Verify:** TST-C、TST-D、TST-E、TST-F、TST-K、TST-Q、TST-R、TST-S、TST-T、TST-X、TST-Y、TST-Z、TST-AA 通过；`python3 tools/check_skills.py skills/research` 通过。

## IMPL-C — bug skill 去掉 Hunt

**目标：** `skills/bug/SKILL.md` 只留 Report 和 Heal（bug 的 PRD-K、ARD-O）。
Hunt 分支换成一句话，指向 research。描述、触发词、开头的三选一问题和质量门里关于 Hunt 的部分一起改。

spec 跟着改：

- bug design 的 Solution、DSGN-A 到 DSGN-E、DSGN-I，bug PRD 的 Overview：改成两条分支，Hunt 的条款指向本 feature 的 DSGN-Q。
- `docs/features/skill-factory/test-plan/skill-factory-test-plan.md` 里讲 Hunt 的两行：第 371 行（T3.4.1）和第 433 行。

**依赖：** IMPL-B。**挡住：** IMPL-F。

**Verify:** TST-L 里关于 bug 的一条通过；`python3 tools/check_skills.py skills/bug` 通过；`grep -n 'Hunt' skills/bug/SKILL.md` 只剩指向 research 的那一句。

## IMPL-D — wayfinder 改接口和引用

**目标：** 按 wayfinder 的 [ARD-M](../../wayfinder/decision-history/wayfinder-decision-history.md#ard-m) 改 `import-skills/wayfinder/SKILL.md`。

- 接口表：`interview` 的默认实现改成 research 的访谈方法加 domain-modeling；`investigate` 一行改名为 `lookup`。
- 正文里三处调用 `/grilling` 的地方（第 128、370、383 行）改成 research 的访谈方法。调用时点名方法，research 就不再判断目的（DSGN-O）。
- 调研子 agent 的结果写到地图所属 feature 的 `raw/research/`，不再用一次性的 `research/<name>` 分支；结论必须写进 brief 的解决评论。
- brief 类型 `grilling` 不改名。
- `docs/book/imported-skills.md` 第 65、183 行提到接口名的地方一起改。
- wayfinder 属于 spec bundle，改完要重建它的版本戳（`tools/build_spec_skills.py`）。

**依赖：** IMPL-B。**挡住：** IMPL-E。

**Verify:** TST-M 通过。

## IMPL-E — 删掉两个访谈 skill，改其余引用

**目标：** 删除 `skills/grilling/` 和 `skills/grill-with-docs/`。
在 `tools/check_skills.py` 的通用词名单（`GENERIC`，一批既是旧 skill 名、又是普通词的名字）里加上 `grilling`，因为 wayfinder 的 brief 类型还用这个词。

其余要改的位置：

- skill 正文：`import-skills/implement/SKILL.md` 第 19 行、`skills/spec-ingest/SKILL.md` 第 25 行、`skills/skill-builder/SKILL.md` 第 90 行。
- `skills/spec-pipeline/` 下四份文件：`PIPE-OPERATIONS.md`、`SEQUENCE.md`、`INTEGRATIONS.md`、`EXTERNAL-SDD-MAP.md`。
- 评测工具：`tools/run_gold_eval.py` 第 94 到 95 行按名字读 `skills/<name>/SKILL.md`，目录没了也不报错。合并后 research 的根文件只是入口，注入它等于什么都没注入。所以要改成能读指定的方法文件，读不到时报错。
- 评测矩阵 `skills/spec-organize/tests/eval/TST-J-MATRIX.md` 第 9、10 行：改成注入 `skills/research/INTERVIEW.md`。`tools/render_eval_report.py` 第 246 行的说明文字跟着改。
- 定义这个矩阵的 spec：spec-driven-development 的 test-plan 第 136 行、design 第 339 行、pipeline design 第 91 和 116 行。

评测改成读方法文件，是 spec-review 提出后 agent 定的做法，用户没有逐条确认。

**依赖：** IMPL-B、IMPL-D。**挡住：** IMPL-F、IMPL-G。

**Verify:** TST-L 通过：两个目录不存在，`python3 tools/check_skills.py` 报 0 个问题；`python3 -m pytest -q skills/spec-organize/tests tests` 里和评测配置有关的测试通过。

## IMPL-F — 同步文档和目录页

**目标：** 有些文档仍然把这两个 skill 当作现状来写，要改掉。记录历史的句子不改。

- `README.md`：删掉 grill-with-docs 一行，改写 bug 和 research 两行的说明。
- `docs/INDEX.md`、skill-factory design 的两个分篇（skill 目录、why-and-anatomy）、`docs/book/imported-skills.md`。
- 其他 feature 的文档：domain-modeling、discovery-research、implement、to-spec、prototype 里写“由 grill-with-docs 调起”这类现状的句子。
- grill-with-docs 的三份文档把 `health` 改成 `deprecated`。
- 最后运行 `python3 tools/build_sdd_site.py` 重建网站。
- spec 改完后，LLM 评审的结果对应的是旧文档，要重跑 `tools/judge_claude.py`。它用 `claude` CLI 调 Claude Haiku（SDD ARD-DG）。

**依赖：** IMPL-C、IMPL-E。**挡住：** 无。

**Verify:** TST-N 通过；`grep -rnE 'grill-with-docs|/grilling|bug hunt' skills tools README.md docs/book --exclude-dir=html` 只剩下写明是历史或出处的行。

## IMPL-G — 同步已安装的副本和用户设置

**目标：** 让三个地方装上的 skill 和仓库一致：Claude Code（`~/.claude/skills/`）、Cursor（`~/.cursor/skills/`）、OpenCode（`~/.config/opencode/skills/the-super-lab/`）。

- walter-worker 的安装脚本从 master 那份检出部署（`setup/install.sh` 第 20 到 26 行），不是从这个工作目录。所以要等合并进 master、那份检出更新之后再跑。不要用环境变量 `THE_SUPER_LAB_DIR` 指到这个工作目录，原因见下一条。
- `~/.cursor/skills/` 下的大多数 skill，以及 `~/.claude/skills/` 下的 spec-review 和 spec-write，是指向 master 检出的链接。从别的目录部署时，安装脚本会顺着链接把文件写进 master 检出。
- 有些 skill 只存在于 master 检出里，从别的目录部署还会删掉它们的已安装副本（2026-12-13 时是没提交的 import-media），并把 OpenCode 的链接全部改指到那个目录。
- 合并之前只想让 Claude Code 先用上：把这个分支里改过的 skill 文件直接复制到 `~/.claude/skills/` 下不是链接的目录，其余两处等合并后重跑安装脚本。
- 安装脚本会按安装清单 `~/.coworker/install-manifest.json` 删掉上次装过、这次不再产生的路径（第 941 到 1017 行）。清单里有 `grilling` 和 `grill-with-docs`，重跑脚本就会直接删掉它们已安装的副本，不会询问。所以运行之前先问用户。
- Cursor 和 OpenCode 那边是指向仓库目录的链接；目录删掉以后链接会悬空，要确认安装脚本清掉了它们。
- `~/.claude/settings.json` 的 `skillOverrides`：`research` 一项改成显示描述（PRD-AG）；`grilling` 一项删掉。两处都是问过用户再改。`bug` 一项不动。

**依赖：** IMPL-E。**挡住：** 无。

**Verify:** TST-O 和 TST-W 通过。

## IMPL-H — DEBUG.md 的报告改用 report 目录

**状态：** 已完成 2026-12-14（分支 feat/report-type）

**目标：** spec-driven-development 的 IMPL-AO 做完以前，`DEBUG.md` 把报告存到所属 feature 的 `raw/research/`。IMPL-AO 已做完，现在改成存到 `docs/features/<f>/report/`，文件名带日期和简称（document-standard 的 DSGN-O）。

**依赖：** IMPL-A；spec-driven-development 的 IMPL-AO。**挡住：** 无。

**Verify:** TST-V 里关于保存位置的一条，按新路径通过。

## Execution order

先做不依赖别人的任务，被挡住的后做：

1. IMPL-A
2. IMPL-B（等 IMPL-A）
3. IMPL-C、IMPL-D（都等 IMPL-B，可以同时做）
4. IMPL-E（等 IMPL-B、IMPL-D）
5. IMPL-F（等 IMPL-C、IMPL-E）、IMPL-G（等 IMPL-E），可以同时做
6. IMPL-H（等 IMPL-A 和 spec-driven-development 的 IMPL-AO），什么时候都可以插进来

IMPL-E 内部的顺序要注意：先在通用词名单里加上 `grilling`，再删目录。反过来做，`python3 tools/check_skills.py` 会因为 wayfinder 里的 brief 类型名报错。

## Acceptance Criteria

- test-plan 里的文本检查全部通过，行为场景达到 test-plan 写的门槛。
- `python3 tools/check_skills.py` 报 0 个问题。
- `python3 tools/run_spec_checks.py` 报的问题不多于改动前的 11 个，而且没有一个在 research 下。
- `python3 -m pytest -q skills/spec-organize/tests tests` 全部通过。
- `skills/` 下没有 `grilling` 和 `grill-with-docs` 两个目录；`skills/bug/SKILL.md` 里没有 Hunt 分支。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版：IMPL-A 到 IMPL-G，把 research 做成唯一的调研入口（ARD-O 到 ARD-T） |
| — | 2026-12-12 | spec-review 后：把必须改的位置抄进各任务；加 IMPL-H；IMPL-G 写明安装脚本会删什么、从哪里部署；改正关于检查脚本的一句（ARD-U、ARD-V、ARD-W） |
| — | 2026-12-12 | 复审后：改正 IMPL-B、IMPL-C 引错的行号；规则各归哪份文件写全；IMPL-F 加重跑 LLM 评审 |
| — | 2026-12-12 | IMPL-A 的审查后：判断表归到 `SOURCES.md` |
| — | 2026-12-13 | IMPL-G：不再建议把 `THE_SUPER_LAB_DIR` 指到工作目录，写明原因和合并前的做法 |
| — | 2026-12-14 | IMPL-H 完成 |
| — | 2026-12-16 | IMPL-F：复核脚本改名为 `judge_claude.py`（SDD ARD-DG） |
| — | 2026-12-26 | IMPL-B：QUES-H 已定，正文跟上 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | Global Constraints 四条改成引用 design 的 DSGN-P、DSGN-R，SDD 的 PRD-C 和 skill-builder 的 ARD-M；IMPL-B 的「怎么判断目的」改成引用 design 的 DSGN-O；IMPL-A 的 DSGN-Q 和 IMPL-D 的 wayfinder ARD-M 加链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 IMPL-B：说法和出处、现在的实现对齐 |
