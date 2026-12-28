---
feature: spec-driven-development
type: impl-plan
state: draft
final_date: 2026-11-03
health: active
owner: cicidi
last_verified: 2026-12-27
---

# Spec-Driven Development — 实现计划

本篇列出把 SDD 做出来的任务和先后顺序。每个任务写明依赖哪个任务、挡住了哪个任务、做到什么程度算完成（document-standard 的 DSGN-E）。术语见 [parent design 的术语表](../design/spec-driven-development-design.md#glossary)。

## Global Constraints

- **先改 spec，再改 skill：** 做任务时发现 spec 有错，先问人，改好 spec，再改 skill 和测试。
- **skill 的写法：** `SKILL.md` 用 `skill-builder create` 或 `skill-builder edit`（见 `skills/skill-builder/SKILL.md`）来写。本篇只规定顺序。
- **测试：** 测什么见 [test-plan](../test-plan/spec-driven-development-test-plan.md)，测试文件放在 `skills/spec-organize/tests/`。
- **不做 wayfinder-import sub-feature**（[ARD-T](../decision-history/spec-driven-development-decision-history.md#ard-t)）。
- **评测：** 用 `claude-haiku-5-5`（[ARD-DG](../decision-history/spec-driven-development-decision-history.md#ard-dg)）生成 gold 和复核；各跑几次、哪些结果要提交，见 [ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)。打分用 iPhone 案例（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)）。
- **不迁移旧文档**，只修 SDD 自己这套（[ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)，重述 ARD-AF）。

## IMPL-A — skill 目录改名

**状态：** 已完成 2026-11-04（c44e983）

**目标：** `doc-organize` 改名为 `spec-organize`，`doc-review` 改名为 `spec-review`。

**步骤：** 用 `git mv` 移动目录；改 `SKILL.md` 里的 `name:` 和互相引用；部署时更新 `~/.coworker/project.yaml`（作者本机记录各项目装了哪些 skill 的配置文件）里的 skill 列表。

**依赖：** 无。**挡住：** IMPL-B、IMPL-C。

**Verify:** `ls skills/spec-organize skills/spec-review` 两个目录都在；触发词能找到对应的 skill。

## IMPL-B — spec-write 和 spec-review 的 SKILL.md

**状态：** 已完成 2026-12-26（PR #57）

**目标：** spec-write、spec-review 的 `SKILL.md` 和各自的契约（[spec-write design](../../skill-factory/features/spec-write/design/spec-write-design.md)、[spec-review design](../../skill-factory/features/spec-review/design/spec-review-design.md)）一致（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

**步骤：** 契约或标准改了，就用 `skill edit` 同步修改两份 `SKILL.md`。

**依赖：** IMPL-A、IMPL-C、IMPL-N。**挡住：** IMPL-E、IMPL-I、IMPL-AA。

**Verify:** `SKILL.md` 开头的 description（一句话说明什么时候用这个 skill）以「Use when」开头；`SKILL.md` 里有 MUST 门槛；职责和各自 design 里的契约一致；两个 skill 的正文都提到盖 shed、北京旅游、数学题、股票（PRD-Q），TST-S 通过。

## IMPL-C — 三份标准摘要

**状态：** 已完成 2026-11-24（a9ae422）

**目标：** `skills/spec-organize/SPEC-STANDARD.md`、`skills/spec-html-standard/SPEC-PRESENTATION.md` 和 `skills/spec-html-standard/SPEC-HTML-STANDARD.md` 是可执行的规则摘要；完整规则仍在 document-standard design 和 reader design（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch) 重述 ARD-BX）。

**步骤：** 每次 DSGN 规则改动，同一批修改摘要。

**依赖：** IMPL-A。**挡住：** IMPL-B、IMPL-F、IMPL-M、IMPL-N、IMPL-R。

**Verify:** 摘要里的每条 MUST 都能在 document-standard design 里找到出处；`must_registry.yaml` 里的每条 MUST 在摘要或写作 skill 里都有对应；没有和 design 矛盾的说法。

## IMPL-D — 测试骨架和 iPhone gold 的输入

**状态：** 已完成 2026-11-06（257efe5）

**目标：** 按 test-plan 在 `skills/spec-organize/tests/` 下建好测试骨架。

**要产出的文件：**

- `eval.yaml`；`must_registry.yaml`（通过 TST-A 扫描生成）
- `gold/v1/requirement.md` 和 `gold/v1/context.md`：iPhone 购买案例的输入（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)）
- `fixtures/neg/` 和 `fixtures/pos/`，随 TST-B 增加
- `checks/` 下的 Python 检查模块，实现 [TST-B](../test-plan/spec-driven-development-test-plan.md#tst-b--检查脚本的反例和正例)

**依赖：** 无。**挡住：** IMPL-J、IMPL-K、IMPL-L、IMPL-E、IMPL-AA、IMPL-AB。

**Verify:** 有检查模块时 TST-B 能跑；gold 的输入文件都在。

## IMPL-E — 自己跑一遍评测

**Status:** in progress: 评测已跑完，报告已生成；TST-F 通过（2026-12-27）；TST-V 还差 1 篇（15 篇过了 14 篇）

**目标：** 跑基线评测：`grill.skills: []`，输入是 iPhone 案例的需求和背景资料（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)）。

**步骤：** 用 spec-write 写出一套 feature spec；跑 TST-E、TST-F，再对写出的文档跑 TST-V，然后 TST-L、TST-K；失败时先改 spec。

**怎么跑的：** 2026-12-26 直接在工作目录里跑，没有新开分支 `eval/v1/<run_id>`，因为产出都在被 git 忽略的 `tests/runs/` 下。改之前的一批是 `20261226-baseline`，改之后的是 `20261226-after-fix`，大约 84 次模型调用。预算冲突的输入改好以后只重跑了这一种，和 IMPL-Q 的结果一起放在 `20261226-merged`。TST-L 没有在这里重跑，报告里用的是已提交的结论。

**依赖：** IMPL-B、IMPL-D、IMPL-J、IMPL-P、IMPL-AA；报告部分还依赖 IMPL-L 和 IMPL-X，可读性部分还依赖 IMPL-Q。**挡住：** IMPL-I。

**Verify:** 生成了 HTML 报告；分数按 test-plan 的 Scoring 计算；TST-V 通过。

## IMPL-F — 给人读的网页

**状态：** 已完成 2026-11-06（257efe5）

**目标：** 全站一个网站，parent 的汇编页 `spec-driven-development-reader.html` 在其中；入口在哪、页面怎么排，见 document-standard 的 [DSGN-N-I](../features/document-standard/design/document-standard-design-spec-reader-html.md#dsgn-n-i--全站目录)（[ARD-BG](../decision-history/spec-driven-development-decision-history.md#ard-bg)）。

**步骤：** markdown 改了之后，用 `tools/build_sdd_site.py` 和 `tools/build_sdd_reader.py` 重新生成；每页底部链到原文路径。

**依赖：** IMPL-C。**挡住：** IMPL-O、IMPL-S。

**Verify:** 用浏览器直接打开页面能看；页面里列出的原文路径都存在。

## IMPL-G — CLAUDE 层里的 SDD 段落

**状态：** 已完成 2026-12-14（当天核对 `CLAUDE.local.md`，它不进 git）

**目标：** CLAUDE 层只记当前 feature 的总 issue（ARD-CT、ARD-DC 改），进度本身在地图里（pipeline design 的 PIPE-H；[ARD-CG](../decision-history/spec-driven-development-decision-history.md#ard-cg)、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

**步骤：** 在项目的 CLAUDE 层（ARD-CG）里加一段 SDD：当前 feature 的总 issue（ARD-DC）、reader 网页的链接。

**依赖：** 无。**挡住：** 无。

**Verify:** spec-write 开始工作时能读到这一段。

## IMPL-H — 文档整理

**状态：** 已完成 2026-11-06（257efe5）

**目标：** INDEX 列出 parent 的 impl-plan 和新增的 design 分篇；删除旧的摘要网页。

**步骤：** 重新生成 `docs/INDEX.md`；删除 `spec-driven-development.html`，只保留 reader。

**依赖：** 无。**挡住：** IMPL-O、IMPL-V。

**Verify:** 没有链接指向已删除的摘要网页，也没有指向 wayfinder-import 的路径。

## IMPL-I — spec-review 报告机械 MUST

**Status:** in progress: 代码已完成（PR #57），机械 MUST 都能找出；TST-H 还没通过，干净的范例上有没有误报还不稳定

**目标：** spec-review 能找出机械 MUST 的违反，并给出修改建议（[ARD-P](../decision-history/spec-driven-development-decision-history.md#ard-p)）。

**步骤：** document-standard 和 test-plan 里关于 review 的部分稳定后，修改 `skills/spec-review/SKILL.md`。

**依赖：** IMPL-B、IMPL-K、IMPL-E；语义案例部分还依赖 IMPL-Y。**挡住：** 无。

IMPL-E 只剩 TST-V 一篇没过；本任务要用的评测结果已经有了，不用等它。

**Verify:** TST-H 的机械案例全部检出；语义案例由 IMPL-Y 的执行器判断，整套按 test-plan 的 [REF-AZT](../test-plan/spec-driven-development-test-plan.md#ref-azt) 算通过。

## IMPL-J — 评测配置和配置测试

**状态：** 已完成 2026-11-24（a9ae422）

**目标：** `eval.yaml` 能用 `claude-haiku-5-5`（[ARD-DG](../decision-history/spec-driven-development-decision-history.md#ard-dg)）生成 gold 和复核，各跑几次按 [ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)；目标仓库可以用环境变量覆盖；`test_eval_config.py` 在配置缺项时报错。

**依赖：** IMPL-D。**挡住：** IMPL-E、IMPL-Q、IMPL-AA。

**Verify:** `pytest test_eval_config.py` 通过；`eval.yaml` 包含所有必需的键。

## IMPL-K — 反例、正例和审查案例

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 每个检查至少一个反例和一个正例；spec-review 的审查案例（机械的和语义的，清单在 `skills/spec-review/tests/cases/README.md`）。

**依赖：** IMPL-D；语义案例部分还依赖 IMPL-Y。**挡住：** IMPL-I。

**Verify:** TST-B 全部通过；TST-H 的案例文件都在，语义案例带着 TST-I 要的 `expected_fix`；`python3 tools/check_review_case_catalog.py` 通过。

## IMPL-L — 评测报告脚本

**状态：** 已完成 2026-11-06（257efe5）

**目标：** `tools/render_eval_report.py` 生成一个 HTML 报告，包含分数 1、分数 2 和这次运行的信息。

**依赖：** IMPL-D。**挡住：** IMPL-E 的报告部分。

**Verify:** 对一次样例运行跑 TST-K 通过。

## IMPL-M — 检查脚本更新

**状态：** 已完成 2026-11-20（ac994d4）

**目标：** `sections.py` 检查五种文档的必需章节；`ids.py` 检查编号格式；去掉不该有的豁免。

**依赖：** IMPL-C。**挡住：** IMPL-P、IMPL-T、IMPL-Z。

**Verify:** TST-B 通过；`run_spec_checks.py` 跑 SDD 目录。

## IMPL-N — skill 契约

**状态：** 已完成 2026-11-24（a9ae422）

**目标：** 先写好 [skill 契约](../design/spec-driven-development-design-skill-contracts.md)，三个交付 skill 都有契约（契约是权威，`SKILL.md` 照着改）。spec-write 和 spec-review 的契约后来搬到各自的 design（[ARD-DL](../decision-history/spec-driven-development-decision-history.md#ard-dl)）。

**依赖：** IMPL-C。**挡住：** IMPL-B、IMPL-W。

**Verify:** 契约和 PRD-P、ARD-CH 一致：契约表里有 wayfinder 和不交付的 spec-organize，并链到 spec-write 和 spec-review 的契约。

## IMPL-O — 网页新鲜度

**状态：** 已完成 2026-11-06（257efe5）

**目标：** spec 改了之后重新生成网页；旧的 `spec-driven-development.html` 已删除。

**依赖：** IMPL-F、IMPL-H。**挡住：** 无。

**Verify:** TST-R 通过；没有死链。

## IMPL-P — 让代码和数据跟上 2026-11-20 的决定

**状态：** 已完成 2026-12-14（12061cd；TST-A 补全在分支 fix/tst-a-missing-must）

**目标：** 2026-11-20 那批整理（[ARD-BS](../decision-history/spec-driven-development-decision-history.md#ard-bs)，它重述了 ARD-BK）只改了 spec 的 markdown，下面这些 markdown 以外的文件当时还按旧规则写，需要同步修改：

| 文件 | 要改什么 | 依据 |
|---|---|---|
| `skills/spec-organize/tests/eval.yaml` | `gold.cases` 改回 iPhone 案例 `gold/v1`，不再指向 SDD 目录 | [ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl) |
| `skills/spec-organize/tests/must_registry.yaml` | 重新扫描（TST-A）。document-standard design 已改写，原来按行号记的出处都错位了。已于 2026-11-24 重新扫描，`registry_provenance` 报 0 个问题；把 reader design 的 MUST 也收进来（TST-A）；去掉「正文改动要留删除线」这条 MUST；标出改为 NICE 的规则 | TST-A、TST-M、[ARD-BM](../decision-history/spec-driven-development-decision-history.md#ard-bm)、[ARD-BN](../decision-history/spec-driven-development-decision-history.md#ard-bn) |
| `skills/spec-organize/tests/checks/sections.py` | 这个脚本检查必需章节。去掉一条旧豁免：以前 design 只要有「System Context」标题，就不检查必需章节；parent design 现在已有 13 个必需章节，不再需要这条豁免 | document-standard 的 DSGN-E |
| `.gitignore` | `docs/features/*/raw/` 改为 `docs/features/**/raw/`，把 sub-feature 下的 `raw/` 也排除 | document-standard 的 DSGN-B |
| `skills/spec-organize/tests/checks/` 里检查链接的脚本 | 指向 `raw/` 的链接不算死链 | [ARD-BW](../decision-history/spec-driven-development-decision-history.md#ard-bw) |
| `checks/section_refs.py`、`counts.py`、`diagram_steps.py` | 对应的规则已改为 NICE，报出的问题改为提醒，不算失败 | [ARD-BN](../decision-history/spec-driven-development-decision-history.md#ard-bn) |
| `skills/spec-organize/tests/gold/v1/annotations.yaml` | 去掉「改旧句没划线」这条坏例子，改为「正文里出现删除线」 | [ARD-BM](../decision-history/spec-driven-development-decision-history.md#ard-bm) |
| `docs/book/html/` 下的网页 | 用 `tools/build_sdd_site.py` 重新生成 | TST-R |

**依赖：** 本批 spec 修改完成；IMPL-M。**挡住：** IMPL-E、IMPL-Q。

**Verify:** `run_spec_checks.py` 跑 `docs/features/spec-driven-development/` 报 0 个问题（旧文档不迁移，不检查别的 feature）（包括 `registry_provenance`）；TST-A 覆盖率 100%；TST-R 通过。

## IMPL-Q — 可读性测试

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 实现 [TST-V](../test-plan/spec-driven-development-test-plan.md#tst-v--本科生读得懂)：让一个 LLM 扮演本科程序员读文档，测它读不读得懂；怎么出题、答题和找没解释的词，按 TST-V 的做法（[ARD-BO](../decision-history/spec-driven-development-decision-history.md#ard-bo)、[ARD-DV](../decision-history/spec-driven-development-decision-history.md#ard-dv)）。

**怎么跑的：** 2026-12-26 每篇跑一遍，和 IMPL-E 的预算冲突重跑一起，大约 200 次模型调用。结果写在 test-plan 的 TST-V。查出的词补了解释，只重查改过的文档。

**步骤：** 在 `skills/spec-organize/tests/` 下写出题、答题、判分的脚本；对照题不给文档，答对的题作废；结果写进评测报告。

**依赖：** IMPL-J、IMPL-P。**挡住：** IMPL-E 的可读性部分。

**Verify:** 对 SDD 的每篇已提交文档跑 TST-V，并在报告里列出每篇的答对率和没解释的术语。

## IMPL-R — CLAUDE 层和 skill 的规则同步

**状态：** 已完成 2026-12-14（当天核对 `CLAUDE.local.md`，它不进 git）

**目标：** parent design 的 DSGN-C 要求 CLAUDE 层（`CLAUDE.md`、`CLAUDE.local.md`）和 skill 里的规则一致。DSGN-A 的改动上限和 DSGN-B 的「什么时候记 ARD」要同时写进两处。

**步骤：** 标准文件改了之后，检查 CLAUDE 层里有没有对应的旧说法，一起改掉。2026-11-20 已改：`CLAUDE.local.md` 的改动上限从「10 行或 200 字符」改为「10 行并且 200 字符」，需求编号从不存在的 FR-12 改为 PRD-C（[ARD-CE](../decision-history/spec-driven-development-decision-history.md#ard-ce)）。

**依赖：** IMPL-C。**挡住：** 无。

**Verify:** CLAUDE 层里：改动上限写的是「并且」，并引用 PRD-C；没有 `FR-` 这类已禁止的编号；进度指向 tracker 里的总 issue（PRD-J、ARD-DC）；文档目录是 `docs/features/<f>/<类型>/`（document-standard 的 DSGN-B）；列出的 skill 是 spec-write、spec-review 和 wayfinder（ARD-CH）；写明 DSGN-B：decision-history 只记已生效的方向，AI 默认不自动加 ARD，拿不准就问人。2026-11-20 已按这几条改过 `CLAUDE.local.md`。

## IMPL-S — 插图与网页样式

**状态：** 已完成 2026-11-20（ac994d4）

**目标：** 网页里的插图用 diagram-design 的默认配色，SVG 文件在生成网页时嵌进页面；插图规则分清 MUST 和 NICE（[ARD-CA](../decision-history/spec-driven-development-decision-history.md#ard-ca)）。

**依赖：** IMPL-F。**挡住：** 无。

**Verify:** TST-W 通过。

## IMPL-T — L1 不减少的检查

**状态：** 已完成 2026-11-20（84002f5）

**目标：** 实现 [TST-X](../test-plan/spec-driven-development-test-plan.md#tst-x--l1-内容不减少)：`tools/check_l1_delta.py --base <git ref>`，默认和上一个 commit 比。

**依赖：** IMPL-M。**挡住：** 无。

**Verify:** `test_tst_x_l1_delta.py` 通过；对当前分支运行报 0 个问题。

## IMPL-U — spec bundle 版本戳

**状态：** 已完成 2026-11-24（1b00051）

**目标：** `tools/build_spec_skills.py` 给五个 SDD `SKILL.md` 打版本戳，每次 build 升版本号；是哪五个、升哪一位，见 [ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)。

**依赖：** 无。**挡住：** 无。

**Verify:** TST-Y 通过。

## IMPL-V — 网站检查和部署

**状态：** 已完成 2026-12-13（PR #18）

**目标：** `.github/workflows/spec-site.yml` 在 master 推送后重新生成并检查网站；按 [ARD-DA](../decision-history/spec-driven-development-decision-history.md#ard-da) 用 `/spec-publish` 部署到本机；删除从首页点不到的旧页面。

**依赖：** IMPL-H。**挡住：** 无。

**Verify:** TST-Z 通过；workflow 在 master 上通过；`localhost:8099/specs/` 列出本项目。

## IMPL-W — wayfinder 轻量改写

**状态：** 已完成 2026-12-07（4d23576）

**目标：** 按 [ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch) 改 `import-skills/wayfinder/SKILL.md`：地图目录当进度记录、任务再小也建（这两点已由 ARD-CT 改为 tracker 里的 issue、有要定的事才建），阻塞以 QUES 清单为准，审查关口用 spec-review，重新开始时给回顾。

**依赖：** IMPL-N。**挡住：** 无。

**Verify:** TST-AA 通过。

## IMPL-X — 复核 5 次加 Claude 核对

**状态：** 已完成 2026-11-24（de3f8e9）

**目标：** `tools/judge_claude.py` 默认跑几次、几次一致才算定论，按 [ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)；输出里留 `claude_audit` 给 Claude 填。

**依赖：** 无。**挡住：** IMPL-E 的报告部分、IMPL-Y。

**Verify:** TST-L 按 5 次判定。

## IMPL-Y — 语义审查案例的执行器

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 一个能跑 spec-review、再判它的输出有没有找出埋下的问题的执行器；有了它才能写 IMPL-K 的语义案例。它由人启动，CI 只查案例文件写得对不对，不调用模型。做法见 spec-checks 的 [DSGN-H-A](../features/spec-checks/design/spec-checks-design-rules.md)。

**依赖：** IMPL-X。**挡住：** IMPL-K 的语义部分、IMPL-I、IMPL-BE、IMPL-BG、IMPL-BN。

**Verify:** `python3 skills/spec-review/tests/run_semantic_cases.py` 对语义案例能自动判出找没找到；`tests/test_semantic_cases.py` 通过。

## IMPL-Z — 剩下的检查脚本接进 MUST 清单

**状态：** 已完成 2026-11-24（a9ae422）

**目标：** `must_registry_coverage.py` 报出的、还没对应到任何 MUST 条目的检查脚本，逐个对上 MUST 条目，或列为辅助检查：只查到规则的一部分、查的是 NICE 规则、或查的是工具本身，因此不单独给任何 MUST 打分；辅助检查写进 `must_registry_coverage.py` 的 `HELPER` 表，每个写明理由。

**依赖：** IMPL-M。**挡住：** 无。

**Verify:** `must_registry_coverage.py` 不再列出没对应的检查脚本：每个要么对上 MUST 条目，要么在 `HELPER` 表里。

## IMPL-AA — 生成并整理 gold v1

**状态：** 已完成 2026-12-14（PR #27）

**目标：** 按 [TST-C](../test-plan/spec-driven-development-test-plan.md#tst-c--生成-gold跑-3-次) 用 iPhone 案例跑 3 次，再按 [TST-D](../test-plan/spec-driven-development-test-plan.md#tst-d--提炼-gold) 整理出范例和 `gold/v1/annotations.yaml`。spec-write 之后的改动由 IMPL-E 的 TST-E 对照 gold v1 检查，不重做 gold；只有需求或背景输入变了才重跑 TST-C、TST-D。

**依赖：** IMPL-B、IMPL-D、IMPL-J。**挡住：** IMPL-E。

**Verify:** TST-C、TST-D 通过。

## IMPL-AB — mock MCP 服务器

**状态：** 已完成 2026-11-06（257efe5）

**目标：** 按 [PRD-O](../prd/spec-driven-development-prd.md) 和 [TST-Q](../test-plan/spec-driven-development-test-plan.md#tst-q--mock-mcp-的调用记录) 做一个共用的 mock MCP 服务器。

**依赖：** IMPL-D。**挡住：** 无。

评测不用这个 mock，所以它不挡住评测。

**Verify:** TST-Q 通过。

## IMPL-AC — 检查脚本和 skill 支持研究类文档

**状态：** 已完成 2026-11-26（9095ac4）

**目标：** 按 [research-standard design](../features/research-standard/design/research-standard-design.md)，让检查脚本、MUST 清单、SPEC-STANDARD.md、spec-write 和 spec-review 认识研究类的五种类型和编号。

**依赖：** 无。**挡住：** 无。

**Verify:** parent test-plan 的 TST-AB 通过；软件文档的检查结果和改之前一样。

## IMPL-AD — 检查脚本和 skill 支持 ARD-CO 的六条补充规则

**状态：** 已完成 2026-11-27（104ec9b）

**目标：** 检查脚本查「确认」一行、预测的两行、「来源级别」一列和划掉的证据；SPEC-STANDARD.md、spec-write、spec-review 写上新规则。

**依赖：** 无。**挡住：** 无。

**Verify:** parent test-plan 的 TST-AD 通过。

## IMPL-AE — 网站在证据页列出引用每条证据的判断

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 建站脚本读每条 `KJ-*` 的「依据」，在 evidence 页的每一行后面列出引用它的判断，不再靠人维护「支持的判断」一列（research-standard design 的 DSGN-F）。

**依赖：** 无。**挡住：** 无。

**Verify:** TST-AX 通过：样例研究的 evidence 页上，每条被引用的证据后面都列出了引用它的 `KJ-*`。

## IMPL-AF — 检查脚本和建站脚本随 skill 安装

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 按 [ARD-CP](../decision-history/spec-driven-development-decision-history.md#ard-cp)，检查脚本、建站脚本和它们依赖的文件随 skill 安装，脚本对着运行时所在的仓库工作。钩子脚本（IMPL-AG）也随 skill 安装；别的仓库用 `tools/enable_commit_hook.sh` 启用（[ARD-DU](../decision-history/spec-driven-development-decision-history.md#ard-du)）。stock 仓库删掉复制过去的脚本，在那个仓库里做，不算在本任务里。

**依赖：** 无。**挡住：** 无。

**Verify:** 在一个没有 `tools/` 的仓库里，用安装目录里的脚本能检查文档、生成网站，提交钩子能打开（parent test-plan 的 TST-BF）。

## IMPL-AG — 提交前的两条规则由 git 钩子检查

**状态：** 已完成 2026-12-05（e2b8a83）

**目标：** 按 [ARD-CQ](../decision-history/spec-driven-development-decision-history.md#ard-cq)，`tools/check_commit_gates.py` 检查地图和提交说明里的 `Spec-Review:` 一行。它由 `tools/git-hooks/` 下的 `pre-commit` 和 `commit-msg` 两个钩子调用。查地图一项已由 IMPL-AL 改为查 `Tracker:` 一行。2026-12-14 起，只改进度标记的提交不要 `Spec-Review:` 一行（ARD-DE）。

**依赖：** 无。**挡住：** 无。

**Verify:** parent test-plan 的 TST-AE 通过。

## IMPL-AH — skill 补两个缺口，删掉重复的文字

**状态：** 已完成 2026-12-05（e2b8a83）

**目标：** spec-write 动笔前先启动 wayfinder；spec-write 和 wayfinder 写上 PRD 的五项（pipeline design 的 PIPE-E-B）。删掉六份 skill 文件里重复、或者没有程序读的文字，净减约 130 行。

**依赖：** 无。**挡住：** 无。

**Verify:** `tools/build_spec_skills.py --check`、`tools/check_skills.py` 通过；`run_mechanical.sh` 除 `test_judge_freshness`（DeepSeek 复核过期）一项外通过。

## IMPL-AI — 检查脚本认真实文档的写法

**状态：** 已完成 2026-12-05（47425e9）

**目标：** 未决问题清单和 Decision Log 的三个检查，原来在真实文档上从不报错：`open_questions.py`、`counts.py` 只认带 `role: open-questions` 的文件，`decision_log.py` 只查表头。现在未决问题检查读 `## Open Questions` 下的五列表格（编号、五格、是否阻塞）；Decision Log 和 Judgment Log 多查两条：新的在上，每条没划掉的记录在附录里有一节。附录那一节写得好不好，仍由 spec-review 判断。`resolved_refs.py` 同样不报错，是 IMPL-AJ。

**还查不到的：** `counts.py` 现在会数表格的行，但只比对英文的「all N questions」；真实文档没有这句话，所以它仍然不会报。

**标准没写明、脚本这样处理的两点：** 表格必须正好五列；「是否阻塞」以 yes、no、是、否开头，后面可以写原因。每格都不能空。要不要写进标准，等人决定。

**Decision Log 的行：** 编号不是纯编号（带链接、加粗）或 Date 一格没有日期的行会报，因为顺序和附录在这种行上查不了。代码块里的例子不算。

**登记表：** 附录检查只看有没有 `### 编号` 一节，报在 `decision_log` 名下。「每条都有一节说明」仍标为由 spec-review 判断：理由写得好不好，脚本不看。

**依赖：** 无。**挡住：** 无。

**Verify:** TST-B 的正例和反例通过；本仓库真实文档的检查结果和改之前相同。

**带出来的结果：** 2026-11-06 生成的 gold 运行结果（不进 git）过不了新检查：没有逐条附录，有的日期写「未提供」。TST-E 要重新生成 gold 才能通过；提交进仓库的范例通过。

## IMPL-AJ — resolved_refs 认表格写法

**状态：** 已完成 2026-12-26（PR #57）

**目标：** `resolved_refs.py` 核对「引用处写的未决或已决」和清单是否一致。它原来只找 `### QUES-X` 标题，而真实文档的清单是表格，所以从不报错；现在表格也认，没有链接的引用（例如 `QUES-A 已定`）也核对。认哪些写法见 spec-checks design 的 [DSGN-D](../features/spec-checks/design/spec-checks-design-rules.md#dsgn-d--哪些检查对哪个目标运行)。

**依赖：** 无。**挡住：** 无。

**Verify:** TST-B 加一个反例：引用处写「未决」，清单表格里这一条已划掉；脚本报错。

## IMPL-AK — skill 补四处缺口（2026-12-05 审查，正反双方都同意的）

**状态：** 已完成 2026-12-05（0272ad3）

**目标：** 四处都是 spec 已有规则、skill 没写到：

- spec-organize 的 Lint 不再把研究类的五种目录当成放错并挪走；研究类的文件名也不再改；Sync 只报告、不直接改（直接修格式只归 Lint，ARD-BV）；Lint 写上改动上限（ARD-CE）。
- 研究类两条规则进了 skill：证据只记事实；验证结果由人确认（research-standard 的 DSGN-F、DSGN-G）。spec-review 的研究类清单加了「证据里写了判断」一项；「验证结果有没有人确认」没加，因为 spec 还没规定确认怎么写。
- spec-ingest 和 wayfinder 写明研究类题目用研究类的五种文档（ARD-CM）。
- wayfinder 写上四个阶段各是什么意思，并补上进入 Downstream 前的另外两个条件（PIPE-E-C；design 和 decision-history 都已存在，ARD-Z），都带上研究类的对应文档。

**依赖：** 无。**挡住：** 无。

**Verify:** `tools/build_spec_skills.py --check`、`tools/check_skills.py` 通过；`run_mechanical.sh` 除已知失败外通过（评判过期；主目录里另有旧 gold 一项）。

## IMPL-AL — 提交钩子改查 `Tracker:` 一行

**状态：** 已完成 2026-12-07（4d23576）

**目标：** 按 [ARD-CT](../decision-history/spec-driven-development-decision-history.md#ard-ct)，`tools/check_commit_gates.py` 不再查本地地图，改查提交说明里的 `Tracker:` 一行；`pre-commit` 不再调用它，`commit-msg` 两行都查。

**依赖：** 无。**挡住：** 无。

**Verify:** parent test-plan 的 TST-AE 通过。

## IMPL-AM — 三个 skill 改用私有 tracker

**状态：** 已完成 2026-12-07（4d23576）

**目标：** 按 [ARD-CT](../decision-history/spec-driven-development-decision-history.md#ard-ct) 和 pipeline design 的分篇「[tracker 和交接](../features/pipeline/design/pipeline-design-tracker.md)」改写 skill（2026-12-07 在真实 tracker 上实跑过）：wayfinder 有要定的事才建地图 issue；spec-ticket 读全局配置、加标签，提供认领、交接、接手三个操作；implement 通过 spec-ticket 认领和交接。

**依赖：** 无。**挡住：** IMPL-AN。

**Verify:** parent test-plan 的 TST-AA、TST-AF 通过；`tools/check_skills.py` 通过。

## IMPL-AN — 旧的本地地图搬进 tracker

**状态：** 已完成 2026-12-26（agent-job-tracker#1、#7、#8；本仓库的旧地图目录已移进回收站）

**目标：** 按 pipeline design 的 [PIPE-H-H](../features/pipeline/design/pipeline-design-tracker.md#pipe-h-h--旧的本地地图)，把 ARD-CT 之前的本地地图搬进 tracker。2026-12-07 搬成 agent-job-tracker 的 #1、#7、#8，本地文件开头加了 MOVED 指向。

**依赖：** IMPL-AM。**挡住：** 无。

**Verify:** tracker 里每个 feature 最多一个地图 issue；搬过的本地地图目录已删除。

## IMPL-AO — 加 `report` 文档类型

**状态：** 已完成 2026-12-14（分支 feat/report-type）

**目标：** 按 [ARD-CU](../decision-history/spec-driven-development-decision-history.md#ard-cu) 和 document-standard design 的 [DSGN-O](../features/document-standard/design/document-standard-design.md#dsgn-o--report-怎么写)，让标准和检查认得 `report`。改 `skills/spec-organize/SPEC-STANDARD.md` 的类型、路径和必需章节三处。

改 `skills/spec-organize/tests/checks/` 下的 `doc_types.py`、`paths.py`、`sections.py`、`size.py`，并补测试。

还要改三处：`checks/parent_complete.py`（只有 report 的 feature 怎么算）；`checks/research.py` 里软件类和研究类不能混用的规则；`must_registry.yaml` 的 MUST-B，它引的那句话已经改写。

行数上限和“默认只留本地”的做法按 document-standard 的 [QUES-F](../features/document-standard/design/document-standard-design.md)、[QUES-G](../features/document-standard/design/document-standard-design.md) 里 agent 的建议。改 `size.py`、忽略规则和 `tools/build_sdd_site.py`。提交到 git 的网站默认不列 report。

`SPEC-PRESENTATION.md` 里“图只能用静态 SVG”一条加上 report 的例外；本地的 HTML 要能渲染 report 里的 Mermaid 图，发布成 artifact 的页面也一样。

**依赖：** 无。**挡住：** 无。skill-factory 下 research 实现计划的最后一个任务在等它。

**Verify:** 在一个子 feature 下放一份八个章节齐全的 report，`python3 tools/run_spec_checks.py` 不报问题；少一个章节时报出来；这份文件默认不出现在 `git status` 里。上面列的其余每一处改动，各在 `skills/spec-organize/tests/` 里补一条测试并通过。

## IMPL-AP — spec-write 里 academic 那一句

**状态：** 已完成 2026-12-13（103731c）

**目标：** 按 [ARD-CV](../decision-history/spec-driven-development-decision-history.md#ard-cv) 改 `skills/spec-write/SKILL.md` 的 Research features 一节最后一段：什么课题才用 academic-research-skills。

**依赖：** 无。**挡住：** 无。

**Verify:** `skills/spec-write/SKILL.md` 里这一段写明“个人课题”这个条件；`python3 tools/check_skills.py` 通过。

## IMPL-AQ — 任务状态、测试结果，和代码一起交付

**Status:** done 2026-12-26 (PR #57；真实任务是 IMPL-BE)

**目标：** 按 [ARD-CY](../decision-history/spec-driven-development-decision-history.md#ard-cy) 和 [ARD-CZ](../decision-history/spec-driven-development-decision-history.md#ard-cz) 改 `SPEC-STANDARD.md`、spec-write、implement、auto-tdd、spec-publish、spec-ticket，加检查脚本 `marks.py`。

**依赖：** 无。**挡住：** 无。

**Verify:** TST-AG 通过；`./tools/run_sdd_mechanical.sh` 通过；在一个真实任务里用 implement 做完一个 `IMPL-*`，它的状态变成已完成，对应的 `TST-*` 有结果。

2026-12-26 在一个一次性的测试仓库里跑过（skill-factory 的 TST-X）：implement 做完 IMPL-A，把状态写成 `Status: done 2026-12-26 (e9e7a6b)`，给 TST-A 写上「通过 2026-12-26」，没有动别的任务和用例。

## IMPL-AR — 没有 feature 不能改文件，hook 读写交接

**状态：** 已完成 2026-12-14（分支 feat/feature-context-handoff，walter-worker PR #89）

**目标：** 按 [ARD-DB](../decision-history/spec-driven-development-decision-history.md#ard-db) 和 [ARD-DC](../decision-history/spec-driven-development-decision-history.md#ard-dc) 改 spec-ticket、wayfinder、implement 三个 skill；在 walter-worker 里加检查 feature 的 hook、新 worktree 补 `CLAUDE.local.md`、会话开始读交接、关闭时补写交接。`test_tst_af_tracker.py` 跟上新的交接格式。tracker 里有两个总 issue 的 feature 合并成一个。

**依赖：** 无。**挡住：** IMPL-AS。

**Verify:** TST-AF、TST-AH 通过；`./tools/run_sdd_mechanical.sh` 通过；walter-worker 的 `bats tests/hooks/` 通过。

## IMPL-AS — 新会话一开始就有固定信息

**状态：** 已完成 2026-12-14（the-super-lab PR #20、#21，walter-worker PR #91、#93）

**目标：** 按 [ARD-DD](../decision-history/spec-driven-development-decision-history.md#ard-dd) 和 pipeline design 的 [PIPE-H-M](../features/pipeline/design/pipeline-design-feature-context.md#pipe-h-m--会话开始时的固定信息) 改 walter-worker：feature 记录能存人和依赖，会话开始时给出固定信息，笔记按仓库归类和搜索。spec-ticket 的交接写明命令要完整、路径要绝对。

**依赖：** IMPL-AR。

**挡住：** 无。

**Verify:** TST-AF、TST-AI 通过；walter-worker 的测试通过。

## IMPL-AT — 交接加载、评测和判分的修复，加功能开关

**状态：** 已完成 2026-12-16（the-super-lab PR #28，walter-worker PR #133）

**目标：** 交接没加载要说，自动交接两次失败发骨架（PIPE-H-L）；生成评测带上 skill 并改两轮（TST-E）；判分看规则有没有被执行（TST-L）。新加的行为和每个 skill 都有开关（PIPE-H-N、ARD-DF）。

**依赖：** 无。

**挡住：** 无。

**Verify:** TST-E、TST-L、TST-AK 通过；walter-worker 的测试通过。

## IMPL-AU — 流程图代码不计入行数上限

**状态：** 已完成 2026-12-25（the-super-lab PR #33）

**目标：** `skills/spec-organize/tests/checks/size.py` 数行数时跳过 Mermaid 流程图代码块（ARD-DH，认法见 document-standard 的 [DSGN-B](../features/document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分)）；`SPEC-STANDARD.md` 的 Size 和 Figures 两节写上这条和 Flow 一节的例外（ARD-DI）。

**依赖：** 无。

**挡住：** 无。

**Verify:** TST-B 通过。

## IMPL-AV — 未决问题清单放入口 design，表不计入行数上限

**状态：** 已完成 2026-12-25（the-super-lab PR #36）

**目标：** `checks/size.py` 数行数时跳过 `## Open Questions` 一节里表格的行；`checks/open_questions.py` 报不在入口 design 里的未决问题表；规则写进 `SPEC-STANDARD.md`、document-standard 的 design 和 PRD-D；quality-automation、discovery-research、downstream-delivery 三个 feature 的清单搬进入口 design（ARD-DJ）。

**依赖：** 无。

**挡住：** 无。

**Verify:** TST-B 通过；`python3 tools/run_spec_checks.py docs/features` 报 0 个问题。

## IMPL-BA — 三段版本号，一律叫 spec

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 按 [ARD-DN](../decision-history/spec-driven-development-decision-history.md#ard-dn)，`checks/change_log.py` 查 Version 列里新的一行是不是三段号、有没有比上一行高；新的 `checks/wording.py` 查 spec 的中文译名；规则写进 document-standard 的 DSGN-E、`SPEC-STANDARD.md`、spec-write 和 spec-review。

**依赖：** 无。

**挡住：** 无。

**Verify:** TST-AP 通过；`python3 tools/run_spec_checks.py docs/features` 报 0 个问题。

## IMPL-BB — 决定之间的依赖

**状态：** 已完成 2026-12-26（PR #57）

**目标：** 按 [ARD-DO](../decision-history/spec-driven-development-decision-history.md#ard-do)，新的 `checks/decision_deps.py` 读依赖行，点名依赖了变过的决定、又没有记处理结果的决定；`run_spec_checks.py` 把它们列成 NICE，`commit-msg` 钩子经 `check_commit_gates.py deps` 打印警告；规则写进 document-standard 的 DSGN-J、`SPEC-STANDARD.md`、spec-write 和 spec-review。决策树图不在这个任务里。

**依赖：** 无。

**挡住：** 无。

**Verify:** TST-AQ 通过；在真实的仓库副本里推翻一条被依赖的决定，提交时能看到依赖它的那几条。

## IMPL-BC — 关键字用英文

**Status:** done 2026-12-26 (PR #67)

**目标：** 按 ARD-DX，脚本和 skill 读的关键字改用英文（后来被 ARD-EA 取代，见 [IMPL-BF](#impl-bf--关键字中英文都算对)）。

**Depends on:** none

**Blocks:** IMPL-BD、IMPL-BF

**Verify:** TST-BG 通过。

## IMPL-BD — 新写的 spec 要精简

**Status:** done 2026-12-26 (e63568a6)

**目标：** 按 [ARD-DY](../decision-history/spec-driven-development-decision-history.md#ard-dy) 改标准、`sections.py`、`open_questions.py` 和四个 skill。

**Depends on:** IMPL-BC

**Blocks:** IMPL-BG、IMPL-BH

**Verify:** TST-BH 通过。

## IMPL-BE — 审干净范例的脚本

**Status:** done 2026-12-26 (6fd21407)

**目标：** TST-H 里「干净的范例审三轮」一直靠没有提交的临时脚本跑，别人没法重跑。给 `run_semantic_cases.py` 加一个选项 `--clean`：把范例和它引用的背景资料放进临时仓库，用 spec-review 审三轮，留下三份报告，列出严重度 3 及以上的问题。是不是误报仍由人或 agent 对照（[ARD-DW](../decision-history/spec-driven-development-decision-history.md#ard-dw)），脚本不下结论。

**Depends on:** IMPL-Y.

**Blocks:** none.

**Verify:** TST-BI 通过；用真实模型跑一次 `--clean`，得到三份报告和一张问题清单。

## IMPL-BF — 关键字中英文都算对

**Status:** done 2026-12-27 (12cf5a91)

**目标：** 按 [ARD-EA](../decision-history/spec-driven-development-decision-history.md#ard-ea) 改 `SPEC-STANDARD.md`、spec-write、spec-review 和检查脚本的提示；spec-review 不再因为关键字的语言报问题。

**Depends on:** IMPL-BC

**Blocks:** none

**Verify:** TST-BG 通过；用范例改成英文关键字之前的版本（29c52248）审三轮，没有一条是关于语言的。

## IMPL-BG — 精简不分新旧、复议、申请例外

**Status:** done 2026-12-27 (4b60d73a)

**目标：** 按 [ARD-EB](../decision-history/spec-driven-development-decision-history.md#ard-eb)、[ARD-EC](../decision-history/spec-driven-development-decision-history.md#ard-ec)、[ARD-ED](../decision-history/spec-driven-development-decision-history.md#ard-ed) 改 `SPEC-STANDARD.md`、spec-write 和 spec-review，并加两个审查案例。

**Depends on:** IMPL-BD、IMPL-Y

**Blocks:** IMPL-BH、IMPL-BI、IMPL-BL

**Verify:** TST-BJ 和 TST-BK 通过；TST-H 的案例重跑，都找到；干净的范例审三轮，没有一条是没有证据就把带理由的决定再报一次；CLAUDE 层的改动上限写着申请例外（IMPL-R 的步骤）。

## IMPL-BH — 流程图都画全

**Status:** done 2026-12-27 (PR #70)

**目标：** 按 [ARD-EE](../decision-history/spec-driven-development-decision-history.md#ard-ee) 撤回「分支复杂才画图」。

**Depends on:** IMPL-BD、IMPL-BG

**Blocks:** none

**Verify:** 标准、skill 和 `CONVENTIONS.md` 里没有「少画流程图」的说法。

## IMPL-BI — 一句话只写一处，别处引用

**Status:** done 2026-12-27 (PR #102)

**目标：** 按 [ARD-EF](../decision-history/spec-driven-development-decision-history.md#ard-ef)：`SPEC-STANDARD.md`、spec-write 和 spec-review 写上引用的规则；新增检查 `refs`，查 `REF` 编号和引用的格式，也查 spec 有没有链到 skill 的文件；生成网页的脚本认得 `REF`；skill 的检查也查链接里的锚点；MUST 清单加「引用」一条，「编号的范围」那一条跟着改。已有文档里的重复不在这个任务里改，见 [IMPL-BJ](#impl-bj--已有的重复改成引用)。

**Depends on:** IMPL-BG

**Blocks:** IMPL-BJ、IMPL-BK

**Verify:** TST-BL 通过；TST-BJ 重跑，仍然找到，改法是引用。

## IMPL-BJ — 已有的重复改成引用

**Status:** in progress: 清单都改完了，范例也改了（a6d8c6ca）；还差用户认可改过的范例（TST-D）

**目标：** `docs/features/` 里已有的重复，按 [ARD-EF](../decision-history/spec-driven-development-decision-history.md#ard-ef) 改成引用。第一步是列清单：哪句话在哪几处、出处定在哪一处，记在这个 feature 的工单里（tracker 的总 issue）。然后照清单改：出处没有编号的给 `REF` 编号，别处换成编号加链接，可以留一句话。skill 里只改同一个 skill 文件夹内的重复，`import-skills/` 不改；spec 和 skill 之间的那一份照旧各写一遍。认可过的范例 `gold/v1/exemplar/` 也照这条改（用户 2026-12-27 说「可以」，会话 3dad7f41），改完重跑 TST-D、TST-H 的干净范例和 TST-F 的中途改主意。一组是一个 feature 的文档，每组一个 PR。

**Depends on:** IMPL-BI

**Blocks:** none

**Verify:** 清单的每一行都改了，或者标明是允许的重复；`python3 tools/run_spec_checks.py docs/features` 和 `python3 tools/check_skills.py` 没有发现；每个 PR 的说明里写着：对照这个 PR 的改动，没有一条规则只剩编号而出处里找不到；TST-X 的 MUST 句数减少的那几篇，在 ARD-EF 的附录里点名。

## IMPL-BK — design 的代码细节写到哪一层

**Status:** done 2026-12-27 (PR #116)

**目标：** 按 [ARD-EG](../decision-history/spec-driven-development-decision-history.md#ard-eg)：document-standard 的 DSGN-H 写上新的分界；skill 一侧写在 `SPEC-STANDARD.md` 的第 2 章，`SPEC-SCOPE.md`、`CONTENT-PRIORITY.md`、`AUTHORITY-BY-CONCERN.md`，和 spec-write、spec-review、spec-organize、spec-ingest、implement 的正文跟着改，能引用的引用第 2 章；skill 契约和各 skill 的 design 里照这些文件画的流程图跟着改。已有文档里比这一层更深的细节，这个任务不删也不改写。

**Depends on:** IMPL-BI

**Blocks:** none

**Verify:** TST-BM 通过；`python3 tools/run_spec_checks.py docs/features` 和 `python3 tools/check_skills.py` 没有发现。

## IMPL-BL — 做完的留在正文，带状态标记

**Status:** done 2026-12-27 (PR #116)

**目标：** 按 [ARD-EH](../decision-history/spec-driven-development-decision-history.md#ard-eh)：document-standard 的 DSGN-E 写上「做完的留在正文」；skill 一侧写在 `SPEC-STANDARD.md` 的「Finished items stay」一节，`CONTENT-PRIORITY.md` 引用它，spec-write 和 spec-review 的正文各写一句；MUST 清单加这一条；skill-factory 里回答已经给出、却不以「已定」开头的 12 行问题补上标记。任务和用例里面的记录不删；以前删掉的行不补回来。

**Depends on:** IMPL-BG

**Blocks:** none

**Verify:** TST-BN 通过；`python3 tools/run_spec_checks.py docs/features` 和 `python3 tools/check_skills.py` 没有发现。

## IMPL-BM — 做 spec 的事从 spec-write 开始

**Status:** done 2026-12-27 (a6d8c6ca)

**目标：** 按 [ARD-EI](../decision-history/spec-driven-development-decision-history.md#ard-ei)：spec-write 的 design 加 DSGN-G 和「起点：第 0 步」一图；`skills/spec-write/SKILL.md` 加第 0 步，description 写上做 spec 的事从这里开始，第 14 步写明由它调用 spec-review；README 和 `skills/SDD-DELIVERABLES.md` 写明从 spec-write 开始；加一个测试查这些写法。wayfinder 的 description 和正文、第一个 feature 目录由谁建，这个任务不改。

**Depends on:** none

**Blocks:** none

**Verify:** TST-BO 通过；`python3 tools/run_spec_checks.py docs/features` 和 `python3 tools/check_skills.py` 没有发现；`SKILL.md` 变了，TST-E、TST-F、TST-S 重跑；skill-factory 的 TST-AG 走一遍。

## IMPL-BN — 模型判的用例重复跑

**Status:** done 2026-12-27 (a6d8c6ca)

**目标：** 按 [ARD-EJ](../decision-history/spec-driven-development-decision-history.md#ard-ej)：重复跑的规则写在 test-plan 的 Scoring 一节，TST-F、TST-H、TST-I、TST-V 引用它。`tools/claude_cli.py` 加一个算通过的函数；语义案例的执行器 `skills/spec-review/tests/run_semantic_cases.py` 和 `tools/run_judged_cases.py` 的 `f` 都用它，默认各跑 3 次，`--runs` 可以改；`tools/run_readability.py` 算一篇文档也用它，行为不变。复核的脚本 `tools/judge_claude.py`、push 前的钩子，以及 `run_judged_cases.py` 的 `s` 和 `p`，这个任务不改。

**Depends on:** IMPL-Y

**Blocks:** none

**Verify:** TST-BP 通过；`python3 tools/run_spec_checks.py docs/features` 和 `python3 tools/check_skills.py` 没有发现；要调用模型的用例按新规则重跑，结果写回 test-plan：`python3 skills/spec-review/tests/run_semantic_cases.py`（TST-H 的语义案例、TST-I、TST-BJ、TST-BK）和 `python3 tools/run_judged_cases.py f`（TST-F）。

## Execution order

先做不依赖别人的任务，被挡住的后做：

1. IMPL-A、IMPL-D、IMPL-G、IMPL-H、IMPL-U、IMPL-X、IMPL-AC、IMPL-AD、IMPL-AE、IMPL-AF、IMPL-AG、IMPL-AH、IMPL-AI、IMPL-AJ、IMPL-AK、IMPL-AL、IMPL-AM、IMPL-AO、IMPL-AP、IMPL-AQ、IMPL-AR、IMPL-AT、IMPL-AU、IMPL-AV、IMPL-BA、IMPL-BB、IMPL-BC、IMPL-BM（互不依赖，可以同时做）
2. IMPL-BD、IMPL-BF（都等 IMPL-BC）；IMPL-C；IMPL-AS（它等 IMPL-AR）；IMPL-Y（它等 IMPL-X）；IMPL-AB（它等 IMPL-D）；IMPL-AN（它等 IMPL-AM）
3. IMPL-N、IMPL-F、IMPL-J、IMPL-K、IMPL-L、IMPL-M、IMPL-R、IMPL-BE（等 IMPL-Y）、IMPL-BG（等 IMPL-BD、IMPL-Y）、IMPL-BN（等 IMPL-Y）
4. IMPL-B、IMPL-W（都等 IMPL-N）、IMPL-O、IMPL-P、IMPL-S（等 IMPL-F）、IMPL-T（等 IMPL-M）、IMPL-V（等 IMPL-H）、IMPL-Z（等 IMPL-M）、IMPL-BH（等 IMPL-BD、IMPL-BG）、IMPL-BI（等 IMPL-BG）、IMPL-BL（等 IMPL-BG）
5. IMPL-Q；IMPL-AA（等 IMPL-B、IMPL-J）；IMPL-BJ、IMPL-BK（都等 IMPL-BI）
6. IMPL-E（评测要等 spec 可读、测试骨架齐全、gold 改回 iPhone 之后再跑）
7. IMPL-I

## Acceptance Criteria

- 分数 1 满分，并且 5 次独立复核里至少 4 次通过（ARD-CJ）。
- 分数 2 不低于同一 gold 版本的上一次运行（[ARD-R](../decision-history/spec-driven-development-decision-history.md#ard-r)：不设固定及格线）。
- 能执行的 TST-A 到 TST-AA 全部通过；`run_spec_checks.py` 跑 `docs/features/spec-driven-development/` 报 0 个问题。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-03 | Initial parent impl-plan; tasks 1–9 |
| — | 2026-11-03 | Task 6：Reader 改为富格式汇编，非 MD fetch |
| — | 2026-11-04 | Task 1–9 → IMPL-A–I；新增 IMPL-J–O：eval 配置、fixtures/cases、报告、检查器、skill 契约、reader |
| — | 2026-11-04 | Global Constraints 加 eval/no-migration；IMPL-D gold 路径改 iphone/v1 |
| — | 2026-11-18 | IMPL-D / IMPL-E：gold spec 改为这套 spec-driven-development（ARD-BJ） |
| — | 2026-11-20 | 每个 IMPL 写明依赖和挡住谁，执行顺序改为分组；IMPL-B 改为 spec-write 和 spec-review；IMPL-D、IMPL-E 改回 iPhone gold（ARD-BL）；IMPL-F 改为全站网页（ARD-BG）；验收的分数 2 从「不低于 6」改为「不低于上一次」，和 ARD-R、test-plan 一致；新增 IMPL-P（markdown 以外的欠账）和 IMPL-Q（可读性测试）；全文改为中文（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：依赖和挡住两头对齐（C 挡住 F；D 挡住 L；J 挡住 Q；E 依赖 J、L、Q；I 依赖 E） |
| — | 2026-11-20 | 第 2 轮审查后：IMPL-C 改为三份标准摘要（ARD-BX）；IMPL-P 加上 `.gitignore` 和 raw/ 链接两项，数字改为 15/32，解释 System Context 豁免；新增 IMPL-R（CLAUDE 层同步）；IMPL-G 写明暂定名也记在 CLAUDE.local.md（ARD-BU） |
| — | 2026-11-20 | 第 3 轮审查后：IMPL-A 解释 `~/.coworker/project.yaml`；IMPL-R 的检查加上进度路径、文档目录和 skill 列表 |
| — | 2026-11-20 | IMPL-P 除 MUST 清单出处外已完成；IMPL-Q 脚本就绪（未跑 API）；新增 IMPL-T |
| — | 2026-11-24 | IMPL-S、IMPL-T 移到依赖之后的批次；新增 IMPL-U；不迁移旧文档改链 ARD-CC |
| — | 2026-11-24 | 新增 IMPL-V：GitHub Pages 发布（ARD-CD） |
| — | 2026-11-24 | IMPL-K 进度：11 个机械审查案例已齐；5 个语义案例待 judge 执行器 |
| — | 2026-11-24 | IMPL-U 写明四个 skill；IMPL-P 现状更新；Verify 和验收只查 SDD 目录、覆盖到 TST-Z；IMPL-F、IMPL-H、IMPL-M 补上挡住的任务；IMPL-S 改成完整句子 |
| — | 2026-11-24 | IMPL-P 标为已完成，改引 ARD-BS |
| — | 2026-11-24 | 新增 IMPL-W、IMPL-X；IMPL-R 进度路径改为地图文件（ARD-CH）；IMPL-U 加升版本（ARD-CK） |
| — | 2026-11-24 | 第 8 轮审查后：IMPL-G 改为 CLAUDE 层只记地图路径；评测次数跟上 ARD-CJ；IMPL-U 五个 SKILL.md；验收改到 TST-AA |
| — | 2026-11-24 | 第 9 轮审查后：IMPL-W 目标跟上地图目录和 QUES 规则；改链 ARD-CK、ARD-CE |
| — | 2026-11-24 | 第 11 轮审查后：IMPL-E 先跑 TST-L 再跑 TST-K，依赖 IMPL-X；IMPL-K 写明现状 |
| — | 2026-11-24 | 第 12 轮审查后：新增 IMPL-Y 语义案例执行器；IMPL-I 只要求机械案例；IMPL-R 加 DSGN-B 检查 |
| — | 2026-11-24 | 第 13 轮审查后：IMPL-X、IMPL-K 补上和 IMPL-Y 的双向依赖；judgments/ 要提交 |
| — | 2026-11-24 | 第 17 轮审查后：新增 IMPL-Z；执行顺序第 2 步写清 IMPL-Y 等 IMPL-X |
| — | 2026-11-24 | 第 18 轮审查后：IMPL-Z 写明什么是辅助检查、记在哪，已完成 |
| — | 2026-11-24 | 第 20 轮审查后：IMPL-N 先于 IMPL-B（契约是权威）；新增 IMPL-AA（gold v1）、IMPL-AB（mock MCP），都已完成 |
| — | 2026-11-24 | 第 21 轮审查后：IMPL-N 只管契约，四个例子并入 IMPL-B；IMPL-W 等 IMPL-N；IMPL-AA 加依赖 IMPL-B、IMPL-J；IMPL-AB 不再挡住 IMPL-E |
| — | 2026-11-24 | 第 22 轮审查后：IMPL-AA 写明 gold v1 的基线条件；IMPL-E 加 TST-V |
| — | 2026-11-24 | 第 23 轮审查后：IMPL-AA 改正：spec-write 改动由 TST-E 对照 gold v1，不重做 gold |
| — | 2026-11-25 | 第 25 轮审查后：IMPL-K、IMPL-C 的 Verify 跟上现状 |
| — | 2026-11-26 | 新增 IMPL-AC：检查脚本和 skill 支持研究类文档（ARD-CM） |
| — | 2026-11-26 | IMPL-AC 已完成，Verify 改为 TST-AB |
| — | 2026-11-27 | 新增 IMPL-AD（已完成）、IMPL-AE、IMPL-AF（都还没做）：ARD-CO 的检查和 skill、证据页的反查表、脚本随 skill 安装（ARD-CP） |
| — | 2026-12-05 | 新增 IMPL-AG、IMPL-AH（都已完成）：git 钩子检查提交前的两条规则（ARD-CQ）；skill 补缺口、删重复 |
| — | 2026-12-05 | 审查后：IMPL-AH 的数字和 Verify 改成实际情况；IMPL-AF 加上钩子脚本 |
| — | 2026-12-05 | 新增 IMPL-AI（已完成）：未决问题和 Decision Log 的检查改成认真实文档的写法 |
| — | 2026-12-05 | 审查后：IMPL-AI 写明脚本查到哪里、哪两点标准没写；新增 IMPL-AJ（还没做） |
| — | 2026-12-05 | 新增 IMPL-AK（已完成）：skill 补审查双方同意的四处缺口；独立审查后改了五处 |
| — | 2026-12-07 | 新增 IMPL-AL、IMPL-AM、IMPL-AN：进度和交接搬进私有 tracker（ARD-CT） |
| — | 2026-12-12 | 新增 IMPL-AO（`report` 文档类型）和 IMPL-AP（spec-write 里 academic 那一句），都未开始（ARD-CU、ARD-CV） |
| — | 2026-12-12 | spec-review 后：IMPL-AO 补全要改的文件，改写 Verify |
| — | 2026-12-12 | 复审后：IMPL-AO 写明谁在等它、动手前先答哪两个问题，Verify 覆盖每一处改动，artifact 也要能渲染 Mermaid |
| — | 2026-12-13 | IMPL-AP 已完成：spec-write 的那一段按个人课题和工作课题分开写 |
| — | 2026-12-13 | IMPL-V 改为检查网站、部署到本机（ARD-DA） |
| — | 2026-12-13 | 新增 IMPL-AQ：任务状态、测试结果，和代码一起交付（ARD-CY、ARD-CZ） |
| — | 2026-12-14 | 新增 IMPL-AR：没有 feature 不能改文件，hook 读写交接（ARD-DB、ARD-DC） |
| — | 2026-12-14 | 新增 IMPL-AS：新会话一开始就有固定信息（ARD-DD） |
| — | 2026-12-14 | IMPL-AS 已完成（ARD-DD） |
| — | 2026-12-14 | IMPL-AO 完成 |
| — | 2026-12-14 | 41 个旧任务补上状态，删掉正文里重复的「现状」；IMPL-P、IMPL-AA 由已完成改为进行中（ARD-CY） |
| — | 2026-12-14 | IMPL-P 完成：MUST 清单补全（TST-A） |
| — | 2026-12-14 | IMPL-AG：只改进度标记的提交不要审查一行（ARD-DE） |
| — | 2026-12-14 | IMPL-AA：范例放进 `gold/v1/exemplar/`，等人工认可 |
| — | 2026-12-14 | IMPL-AA 完成：范例经 Walter Chen 认可（TST-D） |
| — | 2026-12-16 | 新增 IMPL-AT：交接加载、评测和判分的修复，加功能开关（ARD-DF） |
| — | 2026-12-16 | 评测和判分的模型改为 `claude-haiku-5-5`，脚本改名 `judge_claude.py`（ARD-DG） |
| — | 2026-12-25 | 新增 IMPL-AU：流程图代码不计入行数上限（ARD-DH、ARD-DI） |
| — | 2026-12-25 | 新增 IMPL-AV：未决问题清单放入口 design，表不计入行数上限（ARD-DJ） |
| — | 2026-12-26 | IMPL-B、IMPL-N 跟着契约的新位置改（ARD-DL） |
| — | 2026-12-26 | IMPL-AF：代码写好，等合并（ARD-DU）；stock 仓库删脚本改到那个仓库里做（agent 定的） |
| — | 2026-12-26 | IMPL-AE、IMPL-AJ 的代码写好，等合并 |
| — | 2026-12-26 | 新增 IMPL-BA（三段版本号，一律叫 spec，ARD-DN）和 IMPL-BB（决定之间的依赖，ARD-DO） |
| — | 2026-12-26 | IMPL-E 跑完，写明没有新开分支、哪两个用例没通过；IMPL-B 的 TST-S 已通过，等合并 |
| — | 2026-12-26 | IMPL-Q 跑过 SDD 的 31 篇，写明还差什么；IMPL-E 的 TST-F 已通过 |
| — | 2026-12-26 | IMPL-Y、IMPL-K、IMPL-I：语义案例和执行器已写好，跑过三遍（TST-H、TST-I）；IMPL-AQ 记下 implement 在测试仓库里做完一个任务 |
| — | 2026-12-26 | IMPL-I：11 个机械案例都由 spec-review 找出，只差 TST-H 的干净范例；IMPL-AQ：只差一个真实任务 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | IMPL-B、K、Q、Y、AE、AF、AJ、BA、BB 已完成（PR #57） |
| 0.1.2 | 2026-12-26 | IMPL-I 的状态按放宽后的 TST-H 改写（ARD-DW） |
| 0.1.3 | 2026-12-26 | IMPL-I：跟上 TST-H 最近的结果 |
| 0.2.0 | 2026-12-26 | 新增 IMPL-BC（ARD-DX）和 IMPL-BD（ARD-DY） |
| 0.3.0 | 2026-12-26 | 新增 IMPL-BE：审干净范例的脚本 |
| 0.3.1 | 2026-12-26 | IMPL-AQ、BE 已完成；IMPL-E、IMPL-I 跟上 TST-V、TST-H 的结果 |
| 0.4.0 | 2026-12-27 | 新增 IMPL-BF：关键字中英文都算对（ARD-EA） |
| 0.5.0 | 2026-12-27 | 新增 IMPL-BG（ARD-EB、ARD-EC、ARD-ED）；审查案例不再写个数 |
| 0.6.0 | 2026-12-27 | 新增 IMPL-BH（ARD-EE） |
| 0.7.0 | 2026-12-27 | 新增 IMPL-BI（引用的规则和检查）、IMPL-BJ（已有的重复改成引用）（ARD-EF） |
| 0.7.1 | 2026-12-27 | Global Constraints 的「评测」和 IMPL-F、J、Q、U、X、AB、AN、AP 里抄的规则去掉，改成引用 ARD-CJ、ARD-CK、ARD-CV、PRD-O、TST-V、document-standard 的 DSGN-N-I 和 pipeline design 的 PIPE-H-H；任务里「按」「见」「实现」后面代替规则的编号带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.8.0 | 2026-12-27 | 新增 IMPL-BK：design 的代码细节写到哪一层（ARD-EG）；IMPL-BI 的 Blocks 加上它 |
| 0.9.0 | 2026-12-27 | 新增 IMPL-BL：做完的留在正文，带状态标记（ARD-EH）；IMPL-BG 的 Blocks 加上它 |
| 0.10.0 | 2026-12-27 | 新增 IMPL-BM：做 spec 的事从 spec-write 开始（ARD-EI）。新写的任务超过 10 行，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.11.0 | 2026-12-27 | 新增 IMPL-BN：模型判的用例重复跑（ARD-EJ）；IMPL-Y 的「挡住」加上它；IMPL-I 的 Verify 里语义案例由「全部找到」改成按 test-plan 的 [REF-AZT](../test-plan/spec-driven-development-test-plan.md#ref-azt) 算。新写的任务超过 10 行，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.12.0 | 2026-12-27 | IMPL-BJ 的目标加一句：认可过的范例也改成引用（用户 2026-12-27 说「可以」），改完重跑 TST-D、TST-H 和 TST-F |
