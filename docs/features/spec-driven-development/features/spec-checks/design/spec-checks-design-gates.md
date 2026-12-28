---
feature: spec-checks
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 设计分篇：闸门和 CI

本篇是[设计入口](spec-checks-design.md)的一个分篇。
闸门指一个自动检查：它失败时会拦下一个动作，比如一次提交、一次 push 或一次合并。
本篇讲仓库里的每一道闸门：机械闸门脚本、三个 git 钩子、全量检查命令、四个 CI workflow，以及 skill 检查脚本。
另外三个分篇是[spec 检查](spec-checks-design-rules.md)、[评测](spec-checks-design-evaluation.md)和[范围和风险](spec-checks-design-scope-and-risks.md)。

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的。
SDD 指 spec-driven-development 这个 feature。本篇用到三个词：

- **git 钩子**：git 在固定时刻自己运行的脚本。`pre-commit` 在建立提交之前，`commit-msg` 在提交说明写好之后，`pre-push` 在把提交发到服务器之前。
- **CI**（continuous integration，持续集成）：这里指 GitHub Actions 的 workflow，在 push 之后或者有 pull request 时，在 GitHub 的服务器上运行。
- **linked worktree**：用 `git worktree add` 给同一个仓库另开的一个工作目录。

下表是全貌，后面的条款是细节。它实现 PRD-I：每种错误都在最早能看见它的地方被拦下。

| 时刻 | 闸门 | 什么情况下拦 | 调用模型吗 |
|---|---|---|---|
| 提交 | `pre-commit` 钩子 | 暂存区里某个 skill 目录的顶层 `.md` 文件有格式问题 | 不 |
| 提交 | `commit-msg` 钩子 | 提交改了 spec 文档，而提交说明里缺 `Tracker:` 一行或 `Spec-Review:` 一行 | 不 |
| push | `pre-push` 钩子 | 复核结论文件和被 push 的 commit 对不上 | 重新判分时调用 |
| push 之后，或者有 pull request 时 | workflow `SDD mechanical` | 机械闸门的任何一步失败 | 不 |
| push 之后，或者有 pull request 时 | workflow `Skills check` | skill 检查脚本报出问题 | 不 |
| push 到 `master` 之后 | workflow `Spec site check` | 网站生成不出来，或者有页面从首页点不到；它只给出一个红的检查，不发布任何东西 | 不 |
| 人手工运行 | `tools/verify_gates.py` | 什么都不拦，只报告 | 不 |

## Design

### DSGN-R — 机械闸门

机械闸门是一个 shell 脚本：`skills/spec-organize/tests/run_mechanical.sh`。
`tools/run_sdd_mechanical.sh` 是放在 `tools/` 下的一层包装，只负责启动它。
不调用模型的检查只有这一张名单，CI 跑的也是这同一个脚本；这就是 PRD-H：在开发者机器上通过，就能预计在 CI 里通过。
检查每个顶层 feature 目录、跑全部测试、看已提交的 MUST 结论，这三件是 PRD-U。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 没有参数。脚本自己切到仓库根目录。 |
| 需要什么 | Bash、Python 3、PyYAML、pytest 和 git。找不到 pytest 时打印怎么安装，退出码 1。 |
| 跑什么 | 按固定顺序跑 24 条命令，再用 pytest 跑 `skills/spec-organize/tests` 和 `tests` 下的全部测试。 |
| 退出码 | 在第一条失败的命令处停下，返回那条命令的退出码。后面的命令不跑，所以一次运行只露出一个失败。 |
| 写什么 | 不写被跟踪的文件。 |
| 挡住什么 | workflow `SDD mechanical`（DSGN-V）；pre-push 钩子重新跑它时，还挡住 push（DSGN-T）。 |

24 条命令，按讲它们的分篇分组：

| 组 | 命令 | 讲它的地方 |
|---|---|---|
| spec 检查 | 对每个顶层 feature 目录各运行一次 `run_spec_checks.py`、`tst_g_real_tree.py`、`run_neg_fixtures.py`、`run_pos_fixtures.py`、三个目录核对工具、`run_case_checks.py` | spec 检查分篇的 DSGN-C 到 DSGN-H |
| MUST 清单 | `must_registry_coverage.py`、`tst_a_anchor_check.py`、`tst_a_registry_stats.py` | spec 检查分篇的 DSGN-E |
| 评测准备 | `run_gold_ref.py`（带一个清单名字）、`test_gold_annotations.py`、`eval_preflight.py`、`check_gold_run_scaffold.py`、`check_eval_config.py`、`check_eval_reports.py`、`score_eval.py`（只读已提交的结论） | 评测分篇的 DSGN-L 和 DSGN-P |
| 工具索引 | `verify_sdd_tools_manifest.py`，确认 `tools/README-SDD.md` 点名的每个工具都存在 | 本条 |
| 网站、skill 版本戳、标准的副本 | `build_sdd_reader.py --check-sources`、`validate_sdd_reader.py`、`check_site_reachable.py`、`build_spec_skills.py --check`、`verify_sdd_skills_map.py` | 归 SDD 管，见范围和风险分篇的 [DSGN-X](spec-checks-design-scope-and-risks.md#dsgn-x--哪件事归哪个-feature-管) |

表里文件名中的 reader，指把 SDD 的全部 spec 拼成一个 HTML 页面的那一页。

机械闸门跑两个测试目录的全部测试（QUES-C）：`skills/spec-organize/tests` 和仓库根目录的 `tests`。
最常失败的是新鲜度测试：只要改了判分语料里的文件，结论文件就过期，要重新判分；语料收哪些文件，见评测分篇的 [DSGN-M](spec-checks-design-evaluation.md#dsgn-m--判分脚本)。

闸门没有覆盖所有东西：

- 基线只记 SDD 一个目录（QUES-B）。别的 feature 的改动也可能让 SDD 的检查失败，原因在 spec 检查分篇的 DSGN-D 和 DSGN-G。
- 它不跑 L1 内容检查，也不跑可读性运行（QUES-E）。
- 它跑 `score_eval.py`，MUST 规则有没通过的结论就失败；10 条标注的结论没通过时不失败（QUES-H）。
- `verify_sdd_tools_manifest.py` 确认的是「列出来的工具都存在」，不是「每个工具都列出来了」。`tools/` 下有些 Python 文件不在索引里；索引的开头说明了其中几个是有意不列的，因为列进去就会进判分的语料。

### DSGN-S — 提交时的两个钩子

钩子是 `tools/git-hooks/` 下的文件。
刚克隆下来的仓库里它们不生效。每个克隆要由人运行一次 `git config core.hooksPath tools/git-hooks`，三个钩子才一起打开（`README.md`）。
别的仓库没有 `tools/git-hooks/`，由用户在那里运行一次随 plugin 安装的 `tools/enable_commit_hook.sh`，只打开 `commit-msg` 这一个钩子（[SDD 的 ARD-DU](../../../decision-history/spec-driven-development-decision-history.md#ard-du)）。
没有任何东西检查一个克隆做没做这一步，服务器上也不重复提交时的这两项检查；所以没设这一项的克隆，提交和 push 都不经过它们；合并前的那两个检查（DSGN-V）仍然会跑。

**`pre-commit` 钩子。** 提交动到 skill 目录（`skills/`、`import-skills/`、`personal-skills/` 下有 `SKILL.md` 的目录）的顶层 `.md` 文件时，它对这些目录运行 skill 检查脚本（DSGN-W）；脚本报出问题时，钩子说明怎么绕过一次（`git commit --no-verify`），并拦下这次提交。
它执行的规则属于 skill-factory 的子 feature skill-builder（那里的 [ARD-L](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-l) 和 [ARD-M](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-m)）。

**`commit-msg` 钩子。** 它对提交说明文件运行三次和自己装在一起的 `tools/check_commit_gates.py`，依次是 `tracker`、`review` 和 `deps`。
前两次里有一次失败就拦下提交；`deps` 只打印警告，从不拦。
哪些提交要查、两行必须写什么、谁可以绕过钩子，是 SDD 的规则：[pipeline design](../../../features/pipeline/design/pipeline-design.md) 的 PIPE-A-D，决定 [ARD-CQ](../../../decision-history/spec-driven-development-decision-history.md#ard-cq)、[ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct) 和 [ARD-DE](../../../decision-history/spec-driven-development-decision-history.md#ard-de)，以及 SDD 的 test-plan 的 [TST-AE](../../../test-plan/spec-driven-development-test-plan.md#tst-ae--git-钩子检查-tracker-和审查记录)。
两行指提交说明里的 `Tracker:` 一行和 `Spec-Review:` 一行；tracker 是记工单和进度的地方。`Spec-Review:` 一行写的报告要在本仓库的 `raw/review/` 目录下，指到仓库外的不接受。
暂存区里有 decision-history 时，`deps` 会点名这样的决定：它依赖的某个决定变过，它自己却没有记处理结果（[SDD 的 ARD-DO](../../../decision-history/spec-driven-development-decision-history.md#ard-do)，规则在 document-standard 的 [DSGN-J](../../document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)）。
本条只补上这个工具的运行约定：

| 方面 | 行为 |
|---|---|
| 对什么运行 | `check_commit_gates.py tracker <提交说明文件>`、`check_commit_gates.py review <提交说明文件>` 或 `check_commit_gates.py deps <提交说明文件>`，在仓库里运行。它向 git 读暂存区的改动。 |
| 需要什么 | Python 3 和 git。不需要网络：它不去问 tracker 这一条存不存在。 |
| 退出码 | 通过是 0，有问题是 1，命令行写错是 2（这时打印用法）。`deps` 有没有警告都是 0。 |
| 写什么 | 不写。 |

合并、cherry-pick 或 rebase 进行到一半时，工具不检查，直接以 0 退出，因为这时重放的提交已经查过。
只改了任务状态和测试结果的提交不用 `Spec-Review:` 一行。
怎么认出这样的提交、失败时打印什么，见 `tools/check_commit_gates.py`。

钩子保证的是记录存在，不判断记录好不好。
`Spec-Review:` 一行可以写 `skipped by user`，PRD-B 写的就是这条规则（QUES-J）。

### DSGN-T — pre-push 钩子

`pre-push` 钩子让复核结论文件和被 push 的 commit 保持一致。
没有它的话，一次改了语料里任何文件的 push 会带着过期的结论到达服务器，workflow `SDD mechanical` 就在新鲜度测试上失败（理由见 [ARD-D](../decision-history/spec-checks-decision-history.md#ard-d)）。
钩子实现 PRD-I 和 PRD-K 里关于 push 的那一半。

对每个要 push 的分支，钩子把被 push 的 commit 检出到一个临时的 linked worktree，在那里跑新鲜度测试，看结论过期没有。
结论过期时，它在同一个 worktree 里对 `must` 和 `gold` 两个目标重新运行判分脚本（两个目标各判什么，见评测分篇的 [DSGN-M](spec-checks-design-evaluation.md#dsgn-m--判分脚本)）。这就是调用模型的地方：按钩子自己的注释，一共 10 次调用，每次大约 100 万个字符。
下表是每种情况的结果，从上往下看，符合哪一行就按哪一行。

| 情况 | 钩子做什么 | 这次 push |
|---|---|---|
| 删除分支的 push，或者 commit 里没有新鲜度测试 | 跳过这个分支 | 不拦 |
| 结论是新鲜的 | 什么都不做，去看下一个分支 | 不拦 |
| 结论过期，被 push 的 commit 不是当前检出的那个 | 不判分，请用户先检出它再 push | 拦下 |
| 结论过期，PATH 里没有 `claude` CLI | 不判分，告诉用户自己对两个目标各跑一遍判分脚本 | 拦下 |
| 重新判分没有跑完 | 说明这一点，什么都不留 | 拦下 |
| 判完了，有条目没通过 | 把两个新鲜的结论文件复制到用户的工作目录里，但不提交（PRD-O）；请用户给每条没通过的条目填 `claude_audit`（SDD 的 ARD-CJ），提交这两个文件，再 push | 拦下 |
| 全部通过，但接着在临时 worktree 里跑整个机械闸门时失败 | 说明这一点，什么都不提交 | 拦下 |
| 全部通过，机械闸门也通过 | 把两个结论文件复制到用户的检出里，只提交这两个文件，提交说明是 `chore(sdd): refresh judgments (pre-push hook)`；打印新的 commit，请用户再 push 一次 | 拦下 |

所以发现结论过期的那次 push 永远过不去；下一次 push 带着新的提交，就能通过。
只有每个被 push 的 commit 的结论都新鲜时，钩子才以 0 退出。
`git push --no-verify` 可以跳过钩子一次。

有三个细节容易漏看：

- 判分模型看到的是被 push 的 commit 里已提交的内容，不是用户目录里的文件，因为判分在临时 worktree 里运行。
- 钩子只有在启动 git 的那个 shell 里找得到已登录的 `claude` CLI 时才能重新判分，否则停在表里「没有 `claude` CLI」那一行。
- 钩子会建一个不是作者自己写的提交。

钩子开头为什么先清掉 git 的一些环境变量，见 [ARD-E](../decision-history/spec-checks-decision-history.md#ard-e)。

### DSGN-U — 全量检查命令

`tools/verify_gates.py` 跑四件事并逐件报告：用 pytest 跑 `skills/spec-organize/tests/` 下的每个测试文件、对 SDD 的 feature 目录运行 spec 检查器、`must_registry_coverage.py`、`score_eval.py`。
它开头的说明写着，它用于 `/loop` 验证循环，也就是 agent 手工启动的一种反复运行。

一件失败了它也把四件都跑完，只有四件都通过时才以 0 退出。
它需要 Python 3、PyYAML 和 pytest，不写被跟踪的文件，不调用模型：分数是用已提交的结论文件算的。

它和机械闸门有重叠：全部测试文件里它只跑 `skills/spec-organize/tests/` 下的，不跑仓库根目录的 `tests/`；打分两边都跑。它比机械闸门多的只有一点：一件失败了，后面的也跑完。
它更窄的地方：不调用反例和正例的运行器、目录核对工具、基线工具和网站命令，不过有些测试文件覆盖了同样的内容。
没有钩子或 workflow 调用它。

### DSGN-V — CI workflow

四个 workflow 是 `.github/workflows/` 下的文件。
没有一个带密钥，没有一个调用模型（PRD-J）。

| workflow 文件 | 什么时候开始 | 跑什么 | 失败意味着 |
|---|---|---|---|
| `sdd-mechanical.yml` | push 到 `main`、`master` 或 `refactor/` 下的分支时，条件是改动碰了 skill、工具、测试、spec 文档、`docs/INDEX.md` 或这个 workflow 文件（确切的路径写在 workflow 文件里）；以及每个 pull request，不看改了什么 | 运行 `./tools/run_sdd_mechanical.sh` | commit 或 pull request 上出现一个红的检查 |
| `skills-check.yml` | push 到同样的分支时，条件是改动碰了 skill、`README.md`、`tools/check_skills.py` 或这个 workflow 文件；以及每个 pull request，不看改了什么 | 运行 `python3 tools/check_skills.py` | commit 或 pull request 上出现一个红的检查 |
| `spec-site.yml` | push 到 `master`，或者手工启动 | 从 markdown 重新生成网站和 reader，再运行 `validate_sdd_reader.py` 和 `check_site_reachable.py` | commit 上出现一个红的检查；它不上传也不部署，所以对已经发布的网站没有影响 |
| `imported-skills.yml` | 每周一次，或者手工启动 | 运行 `python3 tools/update_imported_skills.py check`，看引进的 skill 在来源那里改过没有 | 有一个改过，GitHub 会发邮件；它不改东西，也不挡合并 |

push 到不在 `refactor/` 下的 feature 分支，在有 pull request 之前不会启动任何 workflow。
push 时，如果改动碰到的文件都不在上面这些路径里，前两个 workflow 就不会启动。
pull request 不看路径，因为 `master` 要求这两个检查通过：一个没有启动的检查，GitHub 会一直等下去，那个 pull request 就永远不能合并。

网站只部署到本机，CI 只生成和检查（[SDD 的 ARD-DA](../../../decision-history/spec-driven-development-decision-history.md#ard-da)）。
怎么生成网站、每页都要能从首页点到，这些规则归 SDD 管（那里 impl-plan 的 [IMPL-V](../../../impl-plan/spec-driven-development-impl-plan.md#impl-v--网站检查和部署)）。

红的检查会不会拦住合并，取决于仓库在 GitHub 上的分支保护设置，这些设置不存在仓库里。
用户 2026-12-26 定：`master` 要有分支保护，CI 不过就不能合并（[ARD-F](../decision-history/spec-checks-decision-history.md#ard-f)）。
设置是：`check-skills` 和 `mechanical` 两个检查必须通过，对仓库主人也一样；不要求别人审批，也不要求分支先跟上 `master`。
这些设置下，不能直接 push 到 `master`，除非那个 commit 已经通过这两个检查。
查现在的设置：`gh api repos/cicidi/the-super-lab/branches/master/protection`。

### DSGN-W — skill 检查脚本和仓库根目录的测试

`tools/check_skills.py` 检查 skill 文件的格式。
查什么由别的 feature 规定：skill-factory 的子 feature skill-builder（那里的 [ARD-K](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-k)、[ARD-M](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-m) 和 [ARD-N](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-n)），以及 skill-factory 自己的 ARD-I（插件里的路径）和 [ARD-J](../../../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)（`Spec:` 一行）。
它一共查哪些项，见 skill-factory 的 [DSGN-W](../../../../skill-factory/design/skill-factory-design-verify-upgrade.md)；打印出来的检查项名字各指什么，见 `python3 tools/check_skills.py --help`。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 作为参数给出的 skill 目录；不带参数时，是 `skills/`、`import-skills/` 和 `personal-skills/` 下的每个 skill。除了 `SKILL.md`，它也查同一目录下其他顶层 `.md` 文件的正文。 |
| 需要什么 | Python 3、PyYAML 和 git。它读全部 git 历史来得到曾经有过的 skill 名，所以 workflow 要取完整的历史。 |
| 打印什么 | 每个问题一行，`<文件>:<行号> <检查项>: <说明>`；最后是 `# skills: N  findings: M`。 |
| 退出码 | 有问题时是 1，否则是 0。 |
| 写什么 | 不写。 |
| 挡住什么 | 提交（经 `pre-commit` 钩子），和 workflow `Skills check`。 |

它是对名字、链接和路径的静态检查，不运行任何 skill。
本 feature 的 test-plan 入口里的 TST-C，也就是 auto-tdd 和 bug 两个 skill 的冒烟测试，不在本 feature 做（QUES-K）。

仓库根目录的 `tests/` 测 `tools/` 下的脚本（包括这个检查脚本）、CI workflow（必过的检查在每个 pull request 上都启动，ARD-F）和几个 skill 的脚本。
机械闸门用 pytest 运行它们，所以 CI 也运行（QUES-C；它们留在这个目录，见 QUES-O）。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，DSGN-R 到 DSGN-W |
| 0.2 | 2026-12-25 | `tests/` 下是四个测试文件、34 个测试：`test_spec_publish.py` 随旧脚本删除（spec-publish 的 ARD-D） |
| 0.3 | 2026-12-25 | DSGN-S、DSGN-W 跟上 QUES-J、QUES-K、QUES-O 的回答（agent 定的） |
| 0.4 | 2026-12-25 | DSGN-R、DSGN-V、DSGN-W 跟上改过的闸门：查每个 feature、跑全部测试、看已提交的结论（IMPL-K、IMPL-L、IMPL-O） |
| 0.5.0 | 2026-12-26 | DSGN-S：别的仓库怎么打开 `commit-msg` 钩子（SDD 的 ARD-DU） |
| 0.5.1 | 2026-12-26 | DSGN-R、DSGN-S、DSGN-T 写明对应的 PRD-U、PRD-B、PRD-O；改掉「只检查 SDD、只跑三个测试文件、不看结论」三处过时的话 |
| 0.6.0 | 2026-12-26 | DSGN-S：`commit-msg` 钩子多跑一次 `deps`，只警告，不拦提交（SDD 的 ARD-DO） |
| 0.6.1 | 2026-12-26 | DSGN-W：`tests/` 下是六个测试文件；去掉会过时的测试个数 |
| 0.7.0 | 2026-12-26 | DSGN-V：`master` 有分支保护，两个必过的检查在每个 pull request 上都跑（ARD-F）；DSGN-S 跟着改一句；DSGN-W 加上 `test_ci_workflows.py` |
| 0.7.1 | 2026-12-27 | DSGN-W：新增 `conflict`；`import` 也查提交号；去掉会过时的测试个数和 commit |
| 0.7.2 | 2026-12-27 | DSGN-R、DSGN-S：语料收哪些文件、提交说明的两行各写什么，不再写出，改为引用评测分篇的 DSGN-M 和 SDD pipeline 的 PIPE-A-D；另有四处编号补上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.8.0 | 2026-12-27 | 订正 DSGN-T：说法和出处、现在的实现对齐 |
| 0.8.1 | 2026-12-27 | 删掉当天运行的记录、会过时的个数和名单、workflow 的安装步骤、网站以前发布到 GitHub Pages 的经过；DSGN-T 的九步改成一张按情况查的表，两个判分目标链到评测分篇的 DSGN-M；DSGN-W 的检查项改为引用 skill-factory 的 DSGN-W，2026-12-05 的事故改为引用 ARD-E；又删掉脚本内部的做法：DSGN-R、DSGN-S、DSGN-U 打印的格式，DSGN-S 怎么读暂存区和提交说明，DSGN-T 清理临时目录和环境变量的细节，DSGN-V 的运行环境，DSGN-W 里 `--help` 没列的两个名字（SDD 的 ARD-EK）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.8.2 | 2026-12-28 | DSGN-V 补上第四个 workflow `imported-skills.yml` |
| 0.8.3 | 2026-12-28 | DSGN-R 的表：`build_spec_skills.py --check` 也比对标准的副本（SDD 的 ARD-EL） |
| 0.8.4 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
