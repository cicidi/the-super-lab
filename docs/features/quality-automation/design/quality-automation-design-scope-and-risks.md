---
feature: quality-automation
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Quality Automation — 设计分篇：范围、共同做法和风险

本篇是[设计入口](quality-automation-design.md)的一个分篇。
它放的是和整个 feature 有关的内容：哪件事归哪个 feature 管、每个工具共同的做法、这些工具自己怎么被测试、缺点和风险，以及未决问题清单。
讲具体工具的三个分篇是[规格检查](quality-automation-design-checks.md)、[评测](quality-automation-design-evaluation.md)和[闸门](quality-automation-design-gates.md)。

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的。是推断、不是直接从代码读到的话，句子里会写明「推断」。
SDD 指 spec-driven-development 这个 feature，也就是本仓库先写规格再开发的那套做法。
skill 指放在仓库里、教 AI 编程助手怎么做一类事的说明文件夹。

## Design

### DSGN-X — 哪件事归哪个 feature 管

这些工具是作为 SDD 的一部分做出来的，SDD 的文档已经规定了其中的大部分。
一件事只写在一个地方，所以本 feature 只写每个工具和每道闸门怎么运行、挡住什么，其余的都链到归属的 feature。下表是对照。

| 内容 | 归谁管 | 本 feature 补什么 |
|---|---|---|
| spec 文档必须有什么：路径、章节、编号、行数 | SDD 的 [document-standard design](../../spec-driven-development/features/document-standard/design/document-standard-design.md) | 不补；规格检查分篇的 DSGN-D 只说哪个检查对哪个目标运行 |
| 测什么、怎样算通过、两个分数、评测用的文件、`eval.yaml` 的键 | [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) | 每个工具的运行约定：输入、需要什么、输出、退出码、结果写到哪里 |
| 做出这些工具的任务 | [SDD 的 impl-plan](../../spec-driven-development/impl-plan/spec-driven-development-impl-plan.md) | 现在验证每一块用的命令，以及为发现的缺口列的任务 |
| 测试和工具放在哪 | SDD design 的 [DSGN-D](../../spec-driven-development/design/spec-driven-development-design.md#dsgn-d) | 不补 |
| 改 spec 的提交要带的两行 | SDD：pipeline design 的 PIPE-A-D，ARD-CQ、ARD-CT、ARD-DE | 钩子怎么调用工具，工具的输出和退出码（闸门分篇的 DSGN-S） |
| 判分用哪个模型、怎么调用、投票规则、Claude 的核对 | SDD：ARD-DG、ARD-CJ | 调用了什么、语料、新鲜度、push 前的刷新（评测分篇的 DSGN-M，闸门分篇的 DSGN-T） |
| 功能开关 `judge-strict` 和 `gold-eval-repair` | SDD：ARD-DF | 只写它们改了哪个工具的行为（评测分篇的 DSGN-K、DSGN-M） |
| 生成和发布 spec 网站：`build_sdd_site.py`、`build_sdd_reader.py`、`build_version.py`、`validate_sdd_reader.py`、`check_site_reachable.py`、`spec-site.yml` | SDD：document-standard 的 reader 分篇（reader 指把 SDD 的全部 spec 拼成一个 HTML 页面的那一页），ARD-DA、ARD-CN | 只写机械闸门和网站 workflow 调用了它们（闸门分篇的 DSGN-R、DSGN-V） |
| 给 skill 盖版本戳：`build_spec_skills.py`、`verify_sdd_skills_map.py` | SDD：ARD-CK | 只写机械闸门调用它们的只读模式 |
| 清理旧 spec 文件的脚本和它的测试 `test_spec_cleanup.py` | SDD 的子 feature spec-cleanup | 不补；这个测试文件只是放在同一个目录里 |
| skill 文件的格式规则 | skill-factory 和它的子 feature skill-builder（ARD-K 到 ARD-N；skill-factory 的 ARD-I、ARD-J） | `check_skills.py` 的运行约定（闸门分篇的 DSGN-W） |
| auto-tdd 这个 skill | skill-factory 的子 feature [auto-tdd](../../skill-factory/features/auto-tdd/design/auto-tdd-design.md) | 不补 |
| bug 这个 skill | skill-factory 的子 feature [bug](../../skill-factory/features/bug/design/bug-design.md) | 不补 |
| spec-review 这个 skill | SDD 的 [skill 契约](../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md) | 它的机械测试案例（规格检查分篇的 DSGN-H），和提交上的审查记录（闸门分篇的 DSGN-S） |
| `tools/check_spec_ticket_fixture.py` | skill-factory 的子 feature [spec-ticket](../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) | 不补 |
| 评测里用的 mock 工具服务器 | SDD 的 test-plan 的 TST-Q | 不补 |

PRD 入口点了三个 skill 的名。按 commit `660a6b1` 三个都在：`skills/auto-tdd/SKILL.md`、`skills/bug/SKILL.md` 和 `skills/spec-review/SKILL.md`。
PRD 入口里关于它们的需求，由别的 feature 的文档满足：

- PRD-A（auto-tdd 在真实的接缝上走红绿循环）和 PRD-F1（auto-tdd 的流程）由 skill-factory 的子 feature auto-tdd 规定。
- PRD-F2（bug 这个 skill）由 skill-factory 的子 feature bug 规定。
- PRD-B（一遍找茬式的 spec-review）和 PRD-F3（spec-review 这个 skill，和存放标准的 spec-organize 配对）由 SDD 的 skill 契约规定。本 feature 贡献的是上表里点到的那两个机制。

本 feature 该不该只写运行约定、把规则都留在 SDD，没有找到用户对这件事的决定，见 QUES-N。

## Implementation Decisions

下面这些做法对三个分篇里的 Python 工具成立，例外在句子里点了名。它们是从代码读出来的；有决策记录的，在[决策记录](../decision-history/quality-automation-decision-history.md)里有链接。

每个工具是一个 Python 文件，放在 `tools/` 下；spec-review 案例的检查放在 `skills/spec-review/tests/` 下。
机械闸门和三个 git 钩子不在此列，它们是 shell 脚本。
工具从自己所在的位置找仓库，不从启动它的目录找，所以从哪里运行都行，而且永远作用在它所在的那个仓库上。
有两个例外：提交闸门工具和钩子问 git 当前目录属于哪个仓库。

Python 工具用退出码表示结果：0 是通过，1 是失败。
有两个例外：`check_commit_gates.py` 还用 2，表示命令行写错；`tst_a_registry_stats.py` 只报告数字，退出码永远是 0。
成批的问题打印在标准输出（程序放正常结果的输出通道）里；小检查的一句话原因打印在标准错误（放出错信息的通道）里。

工具依赖的东西很少。
全部需要 Python 3；CI 用 Python 3.12，没有文件写明最低版本：UNKNOWN，要问 cicidi 最低支持到哪个版本。
有 11 个工具需要 PyYAML（读写 YAML 文件的 Python 包）。
8 个直接导入它：`check_skills.py`、`judge_claude.py`、`render_eval_report.py`、`run_gold_ref.py`、`run_readability.py`、`score_eval.py`、`tst_a_anchor_check.py` 和 `tst_a_scan_must_registry.py`。
3 个是间接需要：`score_run.py` 导入 `score_eval`；`run_gold_eval.py` 在第一次模型调用之后导入 `score_run`；`tst_a_registry_stats.py` 会启动扫描器。
测试需要 pytest（Python 的测试运行器）。
调用模型都经过 `tools/claude_cli.py` 去启动 `claude` 命令行，不依赖任何厂商的库（SDD 的 ARD-DG）。
工具自己不读 API 密钥，只把运行时的环境变量原样交给命令行；命令行用哪个凭据是 UNKNOWN，见评测分篇的 DSGN-Q。

大多数工具只读。会写文件的名单很短，下表是全部；PRD-M 说的「名单」就是它。

| 谁写 | 写什么 |
|---|---|
| `judge_claude.py` | `skills/spec-organize/tests/judgments/` 下的两个复核结论文件，它们要提交 |
| `run_gold_eval.py` | `skills/spec-organize/tests/runs/` 下生成的 spec，被 git 忽略 |
| `run_readability.py --out` | 给定路径上的一个 JSON 文件 |
| `render_eval_report.py` | 一份 HTML 报告，默认在 `skills/spec-organize/tests/runs/` 下，被 git 忽略 |
| `tst_a_scan_must_registry.py --write` 和 `tag_must_registry_checks.py` | MUST 清单，一个已提交的文件 |
| `pre-push` 钩子 | 结论全部通过时，一个只含两个结论文件的提交；有条目没通过时，把两个文件放进工作目录，不提交 |
| 生成网站和给 skill 盖版本戳的脚本 | 归 SDD 管；闸门只调用它们的只读模式 |

## Testing Decisions

这些工具由放在它们旁边的样例和 pytest 文件测试，这是 SDD 给它所有测试定的做法（[SDD 的 ARD-Q](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-q)）。
本 feature 各条需求的用例在 [test-plan](../test-plan/quality-automation-test-plan.md) 和它的[工具分篇](../test-plan/quality-automation-test-plan-tooling.md)里。

有三个做法决定了这些测试的样子。
第一，没有测试调用模型：可读性的测试用内置的替身，判分的测试只测计票。
第二，需要 git 仓库的测试在临时目录里自己建一个；共用的设置文件 `conftest.py` 先清掉 git 的环境变量，这样的测试就碰不到真的仓库（闸门分篇的 DSGN-T）。
第三，读生成结果的测试在结果目录不存在时跳过自己，因为那个目录从不提交。

CI 只跑这些测试的一部分（QUES-C）。

## Further Notes

评测和文档标准的术语在 [SDD 的术语表](../../spec-driven-development/design/spec-driven-development-design.md#glossary)里；本设计每个分篇用到的词，在第一次出现的地方解释。

PRD 入口有五个以数字结尾的编号：PRD-F1 到 PRD-F4 和 PRD-N1。
标准不允许编号里有数字，而编号又不能改名，所以它们原样保留，并作为问题记下来（QUES-D）。
新的需求编号接着用字母，并跳过 F 和 N，这样新编号不会被看成旧编号的前半截。

有子问题的 design 通常带一张「子问题归属」表，写明每个子问题由谁定。
本 feature 每一件没定的事都是下面 Open Questions 表里的一行，每行有负责人，依据在这一行引用的条款里；SDD 允许用问题清单代替那张表（SDD 的 ARD-AY）。

## Alternatives Considered

决策记录和 git 历史里能找到这些被放弃的方案：

- 只把提交前的两条规则写在 skill 的文字里。SDD 发现这样执行得不稳定，才改成由钩子检查；它放弃的另一个方案是钩子只提醒不拦（SDD 的 ARD-CQ）。
- 判分跑 3 次。同样的内容出现过一次结论翻转，SDD 改成 5 次；它放弃的方案是 5 次都一致才算通过，以及换更贵的模型（SDD 的 ARD-CJ）。
- 判分换成别家的模型，或者去掉判分。SDD 选了经 `claude` CLI 调用 Claude Haiku（SDD 的 ARD-DG）。
- 每个用到检查脚本和建站脚本的仓库各复制一份。SDD 放弃了它（SDD 的 ARD-CP）；替代的做法还没做。
- 沿用旧的 skill 测试 shell 脚本。skill-factory 的子 feature skill-builder 放弃了它，因为它指向一个已经不存在的目录（那里的 ARD-K）。
- 继续用 GitHub Pages 发布网站。SDD 放弃了它（SDD 的 ARD-DA）。

有三个做法是这一块自己的：CI 和开发者共用一个闸门脚本、用问题个数做基线、在 pre-push 钩子里刷新结论。引入它们的提交都没有写放弃了什么方案：UNKNOWN，要问 cicidi 当时比较过哪些做法。

## Drawbacks

- 每次改了 SDD 的文档、skill 正文、检查模块或列在索引里的工具，pre-push 钩子都要做 10 次模型调用（按钩子的注释，每次大约 75 万个字符），还会加一个不是作者写的提交。
- 结论的指纹盖住整个文件。检查模块里改一句注释，和改一条规则一样会让结论过期。
- 写文档的和判分的是同一家的模型，换一家模型来复核的好处没有了（SDD 的 ARD-DG 在「代价」里写的）。
- 钩子要每个克隆自己打开。从没运行过那条设置命令的克隆，提交和 push 都没有闸门。
- 机械闸门在第一个失败处停下，所以一次运行只露出一个问题。
- 基线比的是个数。修掉一个问题、又新出一个问题，个数不变。
- 有几个工具按名字绑在 SDD 这个 feature 上：打分的默认目标、可读性运行的术语表、追溯检查和划掉链接的检查。不改代码就不能让它们指向别的 feature。

## Risks and Mitigations

| 风险 | 后果 | 现在怎么应对 |
|---|---|---|
| 任何 feature 的文档没有列进 `docs/INDEX.md` | SDD 目录的问题个数上涨，一次没碰 SDD 的改动也会让机械闸门失败（规格检查分篇的 DSGN-D 和 DSGN-G） | 在同一次提交里把文档列进 INDEX。补别的 feature 的行不会让判分的结论过期；补讲 SDD 的行会，要重新判分（评测分篇的 DSGN-M） |
| 从 linked worktree 里运行的钩子作用到真的仓库上 | 被 push 的分支上多出测试提交，共享的配置被改坏；2026-12-05 发生过 | 钩子和测试的设置文件清掉 git 的环境变量，有两个测试重放这个场景（commit `1250dd5`） |
| 内容被发给模型服务 | 判分脚本发出 SDD 的文档、skill 正文和工具源码；可读性运行发出交给它的任何文件 | 调用只从运行者自己机器上的 `claude` 命令行发出，CI 里不调用。没有检查确认一个文件适不适合发 |
| 模型的结论在两次运行之间变了 | 一条规则今天通过、明天不通过，而内容没有变 | 跑 5 次、4 次一致才算定论，再由 Claude 核对（SDD 的 ARD-CJ） |
| 本机开关 `judge-strict` 改了提示，结论文件却不记录 | 两个人对同一份语料判出不同的结论，从文件上看不出原因；这是从代码推断的，没有实际遇到 | 没有应对（QUES-M） |
| 有人用 `--no-verify` 绕过闸门 | 一个缺那两行的 spec 提交到了服务器，服务器上没有任何东西重查 | CI 里的机械闸门仍然能发现过期的结论和检查问题。提交说明的两行不会被重查（QUES-L） |
| MUST 清单的工具重写了手工改过的内容 | 手工设的标签被换掉（规格检查分篇的 DSGN-E） | 清单是已提交的文件，`git diff` 看得到改动，git 也能恢复 |
| 一份新鲜的结论文件里记着「不通过」 | CI 仍然是绿的，因为闸门只比指纹 | `verify_gates.py` 和完整的 pytest 运行会在这上面失败，但它们都不在 CI 里（QUES-H） |

## Open Questions

quality-automation 这个 feature 的未决问题只有一张清单：[设计入口](quality-automation-design.md#open-questions)里的 QUES-A，加上下表的 QUES-B 到 QUES-O。别的文档链到这里，不抄。
「阻塞」一栏写 no，意思是这个问题不挡住本 feature 这些文档的提交，也不挡住已经做完的任务（impl-plan 的 IMPL-A 到 IMPL-J）。
格子里点了名的任务是 impl-plan 里的缺口任务，它要等这个问题有了回答才开始。

| ID | 问题 | 目前的回答 | 负责人 | 阻塞 |
|---|---|---|---|---|
| QUES-B | 机械闸门和基线只检查 `docs/features/spec-driven-development`；对整棵树运行时又不检查每个 feature 的文档类型齐不齐。test-plan 入口要求已提交的树上 0 个问题。要不要让每个 feature 都被检查、都进基线？ | 未定。2026-12-25 用 `run_spec_checks.py --summary` 对五个顶层 feature 目录逐个运行，每个都是 0 个问题，所以现在加进闸门不会马上失败 | cicidi | no；IMPL-K 等它 |
| QUES-C | CI 只跑 `skills/spec-organize/tests/` 下 30 个测试文件里的 3 个，`tests/` 下的 5 个一个不跑。`test_tst_a_registry.py`、`test_tst_x_l1_delta.py`、`tests/test_check_skills.py` 这些都只能手工跑。这是有意的吗？ | 未定。`tools/verify_gates.py` 跑那 30 个，但没有闸门调用它 | cicidi | no；IMPL-L 等它 |
| QUES-D | `ids` 检查不报 `PRD-F1` 这样的编号，而标准不允许。要不要让它报？本 feature 的五个这样的编号要不要换掉，并留一张新旧对照表？ | 未定。编号暂时原样保留。discovery-research 和 downstream-delivery 两个 feature 的 PRD 里也有这样的编号 | cicidi | no；IMPL-M 等它 |
| QUES-E | 没有闸门运行 L1 内容检查（不调用模型）和可读性运行（调用模型）。L1 检查要不要进机械闸门或者某个钩子？ | 未定 | cicidi | no；IMPL-N 等它 |
| QUES-F | `eval.yaml` 的大多数键，以及环境变量 `SDD_EVAL_REPO`，没有任何干活的工具读（评测分篇的 DSGN-J）。是让工具去读这个文件，还是把文件减到只剩被读的部分？ | 未定 | cicidi | no；IMPL-P 等它 |
| QUES-G | SDD 的 test-plan 说生成的 spec 放在以运行命名的分支上，报告放在 `reports/<run_id>.html`，`run_id` 是日期加分支名。工具把两样都写到 `skills/spec-organize/tests/runs/` 下，`run_id` 是 UTC 时间；手册又写了第三个目录。哪个对？ | 未定。默认路径上的报告，`check_eval_reports.py` 看不到 | cicidi | no；IMPL-P 等它 |
| QUES-H | CI 检查结论文件新不新鲜，不检查结论是不是通过。`score_eval.py` 要不要进机械闸门？ | 未定。按 commit `660a6b1`，所有结论都是通过 | cicidi | no；IMPL-O 等它 |
| QUES-I | SDD 的 test-plan 写的评测里，有几部分没有工具：四种有坑的输入（那里的 TST-F）、外部参照里有问题的那个快照（那里的 TST-T）、对照 `gold/v1/annotations.yaml` 打分、建评测分支。这些是要补的缺口，还是本来就留给人做？ | 未定。手册为第一项写了手工流程 | cicidi | no；IMPL-P 等它 |
| QUES-J | PRD-B 要求文档标成 `final` 之前过一遍 spec-review。没有任何东西盯着这个变化；钩子要求的是每次改 spec 的提交带一条审查记录，而记录可以是 `skipped by user`。PRD-B 要不要改写成实际执行的那条规则？ | 未定 | cicidi | no |
| QUES-K | test-plan 入口的 TST-C，也就是 auto-tdd 和 bug 两个 skill 的冒烟测试，没有实现。是写一个，还是把这个用例搬到 skill-factory？ | 未定。`check_skills.py` 只查格式 | cicidi | no |
| QUES-L | 2026-12-25 用 GitHub 的 API 查到 `master` 没有分支保护，仓库也没有 ruleset，所以红的检查不拦合并；钩子也要每个克隆自己打开。这两件事是有意这样，还是要加上保护？ | 现状已查到（闸门分篇的 DSGN-V）；是不是有意的：UNKNOWN，要问 cicidi | cicidi | no |
| QUES-M | 判分的宽严由本机开关 `judge-strict` 决定，结论文件和指纹都不记录用的是哪一种（评测分篇的 DSGN-M）。要不要把开关的状态写进结论文件？ | 未定。这是核对代码时发现的，没有人提过 | cicidi | no |
| QUES-N | 本 feature 的文档只写「怎么运行、挡住什么」，规则留在 SDD；PRD 工具分篇的 PRD-C 到 PRD-M 是按代码倒推写下的。这样分工、这些需求，用户确认过吗？ | UNKNOWN：没有找到会话或提交记着用户对这件事的决定。要问 cicidi；它和入口里的 QUES-A（这个 feature 要不要保留）是连着的。在 cicidi 确认之前，本 feature 的这些文档保持 `draft` | cicidi | no |
| QUES-O | 仓库根目录的 `tests/` 下有五个测试文件，不在 SDD 的 ARD-Q 定的位置（`skills/<skill>/tests/`）。是有意放在那里，还是该搬？ | 未定。在 `docs/features/` 下搜这五个文件名，只找到用到它们的测试用例，没有找到解释这个位置的决定 | cicidi | no |

## Reversibility

- 一个克隆里的钩子用 `git config --unset core.hooksPath` 关掉；用 `git commit --no-verify` 或 `git push --no-verify` 跳过一次。
- 一个 workflow 可以通过删掉或停用 `.github/workflows/` 下它的文件来停掉。
- pre-push 钩子建的结论提交是一个普通的提交：可以 revert，结论文件也可以重新运行判分脚本生成。
- 生成的 spec 和报告被 git 忽略，随时可以删。
- MUST 清单和基线是已提交的文本文件，git 能恢复到以前的版本。
- 在仓库之外，这些工具只留下它们自己会删掉的临时目录，和用户用 `--out` 点名的文件。已经发给模型的调用收不回来。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建：DSGN-X、几个共同的章节，以及 QUES-B 到 QUES-O |
