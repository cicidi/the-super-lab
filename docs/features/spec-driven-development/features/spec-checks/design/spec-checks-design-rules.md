---
feature: spec-checks
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# Spec Checks — 设计分篇：spec 检查和 MUST 清单

本篇是[设计入口](spec-checks-design.md)的一个分篇。
它讲不调用语言模型就能检查 spec 文档的那些工具：spec 检查器和它的检查模块、围绕 MUST 清单的工具、反例和正例、真实目录的基线、spec-review 案例的检查，以及 L1 内容检查。
另外三个分篇是[评测](spec-checks-design-evaluation.md)、[闸门](spec-checks-design-gates.md)和[范围和风险](spec-checks-design-scope-and-risks.md)。

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的；写着「2026-12-25 运行」的输出是当天实际跑出来的。
文档必须遵守哪些规则，本篇不重复：它们写在 spec-driven-development 这个 feature（下面叫 SDD，意思是先写 spec 再开发的那套做法）的文档标准里，测试用例写在 [SDD 的 test-plan](../../../test-plan/spec-driven-development-test-plan.md) 里。
本篇只写每个工具的运行约定：对什么运行、需要什么、打印什么、退出码是多少、写什么文件、挡住什么。

下面几个词全篇都用：

- **问题**（代码里叫 finding）：检查报出来的一条违规，由检查编号、文件路径和一句说明组成。
- **MUST 规则和 NICE 规则**：违反 MUST 规则算失败；NICE 规则只是提醒，永远不让运行失败（[SDD 的 ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn)）。
- **退出码**：一个命令结束时交给 shell 的数字。0 表示成功，钩子和 CI 把别的数字都当作失败。
- **标准输出和标准错误**：程序的两个输出通道，前一个放正常结果，后一个放出错信息。
- **机械闸门**：一个脚本，把所有不调用模型的检查按固定顺序跑一遍，见闸门分篇的 [DSGN-R](spec-checks-design-gates.md#dsgn-r--机械闸门)。
- **PyYAML**：读写 YAML 文件的 Python 包。**pytest**：Python 的测试运行器。

## Design

### DSGN-C — spec 检查器

spec 检查器是 `tools/run_spec_checks.py`。它实现 PRD-C，以及入口 PRD 里较早的 PRD-N1（用一条 `python3` 命令就能跑检查）。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 一个可选的路径：一个 feature 目录、它下面的子目录，或者整棵 `docs/features/`。不给路径时，检查当前目录所在仓库的 `docs/features/`（[SDD 的 ARD-DU](../../../decision-history/spec-driven-development-decision-history.md#ard-du)）。 |
| 需要什么 | Python 3。不需要 PyYAML，也不需要网络。`no_commit` 这个检查要问 git 哪些文件已被跟踪；不在 git 检出里时跳过这一问，运行继续。 |
| 选项 | `--summary` 只打印 MUST 问题的个数。`--help` 或 `-h` 打印用法，退出码 0。 |
| 打印什么 | 每个 MUST 问题一行：检查编号、路径、说明，用制表符隔开。然后每个 NICE 问题一行，以 `nice` 开头。最后是 `# findings: N` 和 `# nice: N` 两行。 |
| 退出码 | 至少有一个 MUST 问题时是 1，否则是 0。NICE 问题不影响退出码。路径不存在时打印 `missing: <路径>`，退出码 1。 |
| 写什么 | 什么都不写。 |
| 挡住什么 | 它自己不挡任何事。机械闸门对每个顶层 feature 目录运行它，退出码不是 0 就停（闸门分篇的 DSGN-R）；基线工具拿它的个数去比（DSGN-G）。 |

2026-12-25 运行的三个例子：对一棵没有问题的 `docs/features/` 运行，打印 `# findings: 0`，退出码 0；对反例目录 `skills/spec-organize/tests/fixtures/neg/bad-ids` 运行，打印 7 个问题，退出码 1；给一个不存在的路径，打印 `missing:` 一行，退出码 1。

路径也可以是一个 markdown 文件：逐文件一组只检查这个文件，下面 DSGN-D 的仓库级一组照常跑。2026-12-26 之前，这个文件本身不会被检查，却照样打印 0 个问题。

没有装 diagram-design 这个 skill 时，检查器在标准错误里多打印一行 `# skipped: figure geometry (diagram-design not installed)`。这时不检查插图的几何尺寸，运行也不因此失败。

路径在另一个仓库里时，仓库级的检查都看那个仓库，不看工具所在的仓库。那个仓库没有 `docs/INDEX.md` 时，不查 INDEX。

检查器跳过三类文件：名字以 `._` 开头的、在 `raw/` 目录下的、在 `.scratch` 目录下的。只看项目里面的目录：项目自己放在一个叫 `raw` 的文件夹下时，照样检查。
一个不是 UTF-8 文本的文件会变成一个问题，检查编号是 `encoding`。
没有被豁免的路径：工具里的豁免名单是空的。
有一对名字的撞名问题不报：`collision` 检查报出的问题里，说的是 `delivery-pipeline` 和 `pipeline` 这两个 feature 名的那一条会被去掉。代码注释只写了一句：这样的名字对已经记下要改名，在改完之前不让它们挡住检查。

spec-review 这个 skill 的机械检查一步跑的就是这个检查器，spec-write 也点名用它（两个 skill 的 `SKILL.md`，commit `660a6b1`）。
本篇其余的 Python 工具大多是同一个样子，这就是 PRD-M：一个 Python 文件，从哪个目录启动都行，结果打印出来，只用退出码表示失败。
有一个例外：`tools/tst_a_registry_stats.py` 只报告数字，退出码永远是 0（DSGN-E）。

### DSGN-D — 哪些检查对哪个目标运行

检查模块是 `skills/spec-organize/tests/checks/` 下的 Python 文件，这是入口 PRD 里较早的 PRD-F4。
这个目录有 38 个 Python 文件：35 个检查模块，加上 `__init__.py`、`runners.py`、`doc_types.py` 三个辅助文件（`tools/must_registry_coverage.py` 把这三个排除在检查模块之外）。
每个模块查什么规则，由 SDD 的文档标准规定，并列在 MUST 清单里（DSGN-E），本篇不重复。
别的文档都没有写的一点是：检查器不是对每个目标都跑同一组模块。
这一点对 PRD-C 很要紧，因为「一个目录没有问题」和「整棵树没有问题」说的不是同一件事。

| 组 | 模块 | 什么时候跑 | 查的是什么 |
|---|---|---|---|
| 逐文件 | `checks/runners.py` 列出的 23 个检查函数：19 个模块各一个（其中有 `frontmatter`、`paths`、`sections`、`ids`、`size`、`decision_log`、`open_questions`、`anchors`、`impl_tasks`、`marks`），加上 `research` 模块的 4 个 | 总是跑 | 目标路径下的每个 markdown 文件 |
| 仓库级 | 十二个模块，查的是要把整个仓库放在一起才看得出的事。`collision` 查 feature 和文件有没有撞名；`no_commit` 查有没有提交了不该提交的路径；`index_book` 查 `docs/INDEX.md` 有没有断掉的链接和漏列的文档；`book` 和 `publish_nav` 查 `docs/book/` 下的摘要页和导航是不是只指向已提交的正式文档；`build_version` 查 build 号是不是只印在首页；`paired_html` 查手工维护的 HTML 和它的 markdown 是否一致；`registry_provenance` 查 MUST 清单每一条的出处找不找得到；`figure_tree` 查有没有没人引用的插图；`wording` 查有没有用 spec 的中文译名，也查各个 skill 目录，只对 the-super-lab 自己跑；`decision_deps` 查决定之间的依赖；`refs` 查 `REF` 编号和引用的格式，也查 spec 有没有链到 skill 的文件（SDD 的 ARD-EF） | 传进来的路径里含有 `docs/features` 这段文字时 | 目标路径所在的整个仓库，不只是目标目录 |
| 只查 SDD | `test_trace`、`struck_links` | 同上 | 永远是 `docs/features/spec-driven-development` 这个目录，不管目标是什么 |
| 只查目标 | `parent_complete` | 只在目标本身是顶层 feature 目录 `docs/features/<名字>/` 时 | 这一个 feature 的文档类型齐不齐：一般是五种，研究类 feature 是三种，只放 `report` 的 feature 不要求 |
| 研究类 | `checks/research.py` 里按 feature 查的规则 | 对目标和它下面每个研究类 feature 的目录 | 这个 feature 的证据、判断和预测 |

从这张表可以推出四件事。

第一，对一个 feature 目录运行，也会报出属于别的 feature 的问题，因为仓库级一组看的是整个仓库。
例如别的 feature 加了一篇文档却没有列进 `docs/INDEX.md`，每个 feature 的运行结果里都会出现一个 `index_book` 问题。

第二，对整棵树运行时，不检查每个 feature 的文档类型齐不齐，因为这时目标是 `docs/features/`，不是某个 feature 目录。
一个缺 impl-plan 的 feature，只有单独检查它的目录时才会被报出来；机械闸门就是对每个顶层 feature 目录各跑一次（QUES-B、PRD-U）。

第三，`test_trace`（每条 PRD 需求都出现在 test-plan 的 Traceability 表里）和 `struck_links`（正文不能链到已划掉的决定）只对 SDD 这个 feature 运行。别的 feature 都没有这两项检查，本 feature 也没有。

第四，仓库级一组查的是目标路径所在的仓库，也就是放着那个 `docs/features/` 的目录，不是工具所在的仓库。
所以随 plugin 安装的一份工具可以检查任何一个仓库，两边的问题不会混在一起；SDD 的 TST-BF 拿一个临时仓库测这一点。
别的仓库不复制工具，直接运行安装好的那一份（[SDD 的 ARD-CP](../../../decision-history/spec-driven-development-decision-history.md#ard-cp)）。

单个文件有两种特殊情况。
本地的翻译副本，文件名是 `<名字>.<语言>.md`，只查开头有没有写明原文是哪一篇。
辅助文件，也就是放在某个类型目录下、自己没有 `type:` 一行、被同一个 feature 的正式文档链接的 markdown 文件，只按它所在目录的行数上限查。

下面几个模块的行为值得单独说一句。

`size` 数行数时不算 Mermaid 流程图代码块，连同开头和结尾的围栏一起不算；`## Open Questions` 一节里表格的行也不算（SDD 的 ARD-DJ）。Mermaid 是一种用文字画图的写法。
哪种代码块算流程图，由 [SDD 的 ARD-DH](../../../decision-history/spec-driven-development-decision-history.md#ard-dh) 和 document-standard 的 [DSGN-B](../../document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分) 规定；`test_tst_b_fixtures.py` 里有 13 个测试覆盖算和不算的各种情况（2026-12-25 运行通过）。

`open_questions` 发现未决问题表不在入口 design 里时报错，比如在 design 的分篇里：清单要放在入口 design（SDD 的 ARD-DJ）。

`resolved_refs` 核对正文里紧挨着问题编号写的「未决」或「已定」，和问题清单说的是不是一样（SDD 的 ARD-BC）。
它认三种写法：`QUES-A 已定`、`还没定（QUES-A）`、`还没有定，见 design 的 QUES-A`，英文同理。
清单里，编号划掉或答案以「已定」「已解决」这类词开头，算已决；答案以「未定」这类词开头，或写了「留着：」，算未决。
编号前面写了别的 feature 的名字，就查那个 feature 的清单。
写成条件的不算，例如「等 QUES-A 已定以后再做」「如果 QUES-A 还没定」。
两边有一边没有明说、找不到清单，或者那句话在 Change Log、代码或删除线里，它都不报，所以换一种说法的矛盾它查不出来。

`marks` 检查 impl-plan 里任务的状态一行和 test-plan 里用例的结果（PRD-V），写法由 [SDD 的 ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy) 规定。它只查已经写了的标记，没写标记的旧任务和旧用例不报。

`change_log` 除了查 Change Log 是不是最后一节，还查 Version 列：2026-12-27 起的行和所有三段号的行，写法要对，并且比上一行高；有 2026-12-27 起的行却没有 Version 列，也报错（[SDD 的 ARD-DN](../../../decision-history/spec-driven-development-decision-history.md#ard-dn)）。

`decision_deps` 只报 NICE。它比较磁盘上的文件和 `HEAD`；工具所在目录不是 git 检出的顶层时，只看被划掉的决定（[SDD 的 ARD-DO](../../../decision-history/spec-driven-development-decision-history.md#ard-do)）。

`anchors` 查每个写成 `[文字](地址)` 的本地链接（引用式链接和 HTML 标签不查）：文件要存在，带锚点的，锚点也要在那篇文档里。标题的锚点按 GitHub 的规则算，同名的第二个标题是 `#名字-1`。代码块、行内代码和注释里的链接是例子，不查；指向 `raw/` 的链接不算死链（SDD 的 ARD-BW）。2026-12-26 之前，不带锚点的链接完全不查。

`decision_log` 查决策表的行，`impl_tasks` 查 `## IMPL-…` 和 `### IMPL-…` 标题，报同一篇里用了两次的编号，因为编号不能复用（document-standard 的 DSGN-F）。
`IMPL-N-A` 这样的子编号算另一个任务。一个任务到下一个任务或同级标题为止，后面章节里的完成标准不算它的。

`sections` 和 `change_log` 不把代码块里的标题当成章节。

`ids` 只报「前缀加纯数字」的编号，例如 `PRD-1`，而且只在它加粗写在行首、在表格第一格（加不加粗都算），或者开头一个标题时才报。
「字母后面跟数字」的编号，例如 `PRD-F1`，它不报，虽然标准不允许编号里有数字。
本 feature 的 PRD 入口里就有这样的编号，检查能通过（QUES-D）。

`skills/spec-organize/tests/checks/README.md` 列了 35 个检查模块里的 27 个。
没列的 8 个是 `book`、`build_version`、`figures`、`figure_tree`、`publish_nav`、`registry_provenance`、`research` 和 `test_trace`。以目录里实际有的文件为准。

### DSGN-E — MUST 清单的工具

MUST 清单（代码里叫 registry）是 `skills/spec-organize/tests/must_registry.yaml` 这个文件。
它列出 SDD 六篇 design 里的每一条 MUST 规则（扫描器扫的就是这六篇，research-standard 和 spec-cleanup 等子 feature 不在内），每条有编号、出处的行号、原文，以及由谁判断：检查模块（`method: python`）还是语言模型（`method: llm`）。
它的格式和用途由 SDD 的 test-plan 规定（Test Assets 一节和那里的 [TST-A](../../../test-plan/spec-driven-development-test-plan.md#tst-a--生成-must-清单)）。
2026-12-26 运行 `tools/must_registry_coverage.py`，清单有 68 条：22 条由检查模块判断，46 条由模型判断。
有五个工具保持它前后一致，这是 PRD-E。

| 工具 | 做什么 | 通过时打印 | 退出码 | 写什么 |
|---|---|---|---|---|
| `tools/must_registry_coverage.py` | 确认每条 `python` 规则写的检查模块都存在；确认每个检查模块要么被某条规则用到，要么列在工具里的「辅助」名单里并写了理由 | `items=66 python=20 llm=46` | 有 `python` 规则没写模块、写了不存在的模块，或者辅助名单里的模块又被规则用到时是 1，否则是 0 | 不写 |
| `tools/tst_a_anchor_check.py` | 确认每条规则的出处那一行，开头仍然是规则的原文 | `ok: 66 registry anchors` | 行挪了、改了，或者文件没了时是 1 | 不写 |
| `tools/tst_a_registry_stats.py` | 比较清单的条数和扫描器找到的候选行数 | 两个数字，清单更少时多一行提示，最后是 `ok` | 永远是 0 | 不写 |
| `tools/tst_a_scan_must_registry.py` | 扫描六篇 SDD design，把每一行规则打印出来 | 候选行和 `# candidates: N` | 0 | 加 `--write` 时重写清单文件 |
| `tools/tag_must_registry_checks.py` | 按一张固定的文字模式表，给每条规则设 `method` 和 `check` | `updated <文件>; python-tagged items: N` | 0 | 重写清单文件；加 `--check` 时不写，再跑会改动文件就是 1 |

前三个在机械闸门里跑。后两个在 design 改了以后由人手工跑，SDD 的 test-plan 把这件事写成那里的 TST-M。
出处工具和扫描器需要 PyYAML；统计工具会启动扫描器，所以也需要。另外两个只需要 Python 3。
前两个工具失败的路径，2026-12-25 在仓库的一份临时副本里试过：把一条规则的模块名改成不存在的名字，覆盖工具打印 `unknown check modules:` 并以 1 退出；把一条规则的出处行号加一，出处工具打印 `drifted` 并以 1 退出。

扫描器的规则是：原文没变的规则保留原来的编号、`method` 和 `check`；新规则拿下一个没用过的字母，`method` 是 `llm`。
打标签的工具会覆盖每条规则的 `method` 和 `check`：一个人手工设的、任何模式都产生不了的标签，会被换成 `llm` 和空的 `check`。
这两个工具都重写一个已提交的文件，所以提交前要用 `git diff` 看一遍结果。

design 里新加一行 MUST 规则而没有进清单，前三个工具都不会失败：统计工具能看出来，但它的退出码永远是 0。
能让机械闸门失败的是测试 `skills/spec-organize/tests/test_tst_a_registry.py`（commit `4a982a7` 加的）：它把清单和一次新的扫描两边对比，多一条少一条都失败，还确认 document-standard 和 pipeline 两个子 feature 的每篇 design 分篇都在扫描范围里。
机械闸门会跑这个测试，所以清单漏一条规则，闸门就失败（QUES-C、PRD-E）。
2026-12-26 运行：清单 68 条，扫描到的候选行也是 68 条，测试通过。

检查模块 `registry_provenance` 也读清单，它由 spec 检查器在仓库级一组里运行：确认每条规则的出处能找到，并且大部分规则来自 document-standard design 的契约条款。

### DSGN-F — 反例、正例和它们的目录核对

这里的样例（代码里叫 fixture）指为了测试而保留的一小棵文档目录。
反例故意违反一条规则，对应的检查必须把它报出来。正例是对的，任何检查都不能报它。
用例本身由 SDD 的 test-plan 规定（那里的 [TST-B](../../../test-plan/spec-driven-development-test-plan.md#tst-b--检查脚本的反例和正例)）。
下面的工具证明 PRD-D：没有一个它查得出来的样例，就不信任一个检查模块。

| 工具 | 做什么 | 通过时打印 | 退出码 |
|---|---|---|---|
| `tools/run_neg_fixtures.py` | 对 `fixtures/neg/` 下每个反例的目录运行它对应的检查，要求至少有一个问题带着预期的检查编号 | `ok: 40 neg fixtures` | 有反例没被报出来时是 1，每个这样的反例打印一行 |
| `tools/run_pos_fixtures.py` | 对 `fixtures/pos/` 下每个 markdown 文件运行全部逐文件检查 | `ok: 16 pos markdown file(s)` | 有问题时是 1，每个问题打印一行 |
| `tools/check_neg_fixture_catalog.py` | 把 `fixtures/neg/` 下的目录和运行器里的反例名单对一遍 | `ok: 37 neg fixtures synced with runner` | 有目录不在名单里，或者名单里的反例没有目录时是 1 |
| `tools/check_pos_fixture_catalog.py` | 把 `fixtures/pos/` 下的目录和工具里写死的五个名字对一遍 | `ok: 5 pos fixtures synced with README` | 两边不一样时是 1 |
| `tools/check_review_case_catalog.py` | 把带 `expected.yaml` 的 spec-review 案例目录和 `cases/README.md` 里的表对一遍；再查每个 `semantic:` 段的字段齐全、编号不重复 | `ok: 19 review cases synced with README, 7 semantic blocks well formed` | 两边不一样，或者有一段写得不对时是 1 |

样例目录在 `skills/spec-organize/tests/fixtures/` 下。
这五个工具都只读，只需要 Python 3，失败信息打印在标准错误里，都在机械闸门里跑。上表的输出是 2026-12-26 运行的，两个反例工具和审查案例那三行是 2026-12-27 的。
40 和 37 两个数字不一样，是因为 40 个反例里有 4 个共用 `figures/` 这一个目录。
三个核对工具失败的路径，2026-12-25 在仓库的一份临时副本里试过：各加一个没登记的目录，三个工具都以 1 退出并说出多的是哪个目录。

有两点容易漏看。
正例的核对工具比的是它自己写死的名单，不是 `fixtures/README.md` 的文字，所以那个文件写错了也不会失败。
有 8 个检查模块在 `fixtures/neg/` 下没有目录：`book`、`build_version`、`marks`、`publish_nav`、`registry_provenance`、`research`、`struck_links` 和 `test_trace`。
它们的坏样例是在 pytest 文件里现造的：`marks` 和 `registry_provenance` 的在 `test_checks.py`；其余的在 `test_gates.py`、`test_build_version.py`、`test_research_checks.py`、`test_report_type.py` 和 `test_struck_links.py`。机械闸门跑全部这些文件（QUES-C）。
SDD 的 test-plan 要求每个检查至少有一个反例目录；没有工具会发现一个检查模块缺反例目录。

### DSGN-G — 真实目录的基线

`tools/tst_g_real_tree.py` 守着 PRD-G。
基线指一份已提交的预期数字。它读 `skills/spec-organize/tests/tst_g_baselines.txt`，这个文件每行是一个路径和这个路径预期的 MUST 问题个数。
对每一行，它用 `--summary` 对这个路径运行 spec 检查器，再比较个数。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 没有参数。路径来自基线文件。 |
| 需要什么 | Python 3。 |
| 打印什么 | 个数一样时打印 `ok TST-G <路径> (N findings)`；不一样时在标准错误里打印 `TST-G FAIL <路径>: expected N findings, got M`。 |
| 退出码 | 任何一个个数不一样（多了少了都算），或者列出的路径不存在时是 1。 |
| 写什么 | 不写。基线文件由人手工改；旁边的说明 `TST-G.md` 写着，只有用户同意了 spec 的改动才改它。 |
| 挡住什么 | 机械闸门，以及经由它的 CI。 |

按 commit `660a6b1`，基线只有一行：`docs/features/spec-driven-development`，0 个问题。
别的顶层 feature 目录都没有行，它们的问题由机械闸门直接运行检查器来拦（QUES-B）。

个数里包含 DSGN-D 的仓库级一组。所以像 DSGN-D 的第一点说的那样，别的 feature 的一篇文档没有列进 `docs/INDEX.md`，SDD 目录的个数就会涨，一次完全没碰 SDD 目录的改动也可能让闸门在这个工具上失败。
办法是在同一次提交里把这篇文档列进 INDEX，文档标准本来就这样要求。
给别的 feature 补 INDEX 行不会让判分的结论过期，因为判分的语料只收 INDEX 里讲 SDD 的行（评测分篇的 DSGN-M）。
个数比基线少也算失败：2026-12-25 在仓库的一份临时副本里把基线改成比实际多 1，工具以 1 退出。

SDD 的 test-plan 里的 TST-G 要的比这个工具做的多：它还要拿 spec-review 报出来的问题和检查的结果对比。这一步没有工具，SDD 的 test-plan 把那个用例的结果写成没跑。

### DSGN-H — spec-review 案例的检查

`skills/spec-review/tests/run_case_checks.py` 测的是 spec-review 测试案例的输入，不是这个 skill 本身。
`skills/spec-review/tests/cases/` 下每个案例目录有一棵埋了问题的 `input/` 目录和一个 `expected.yaml`。
工具对输入目录运行 10 个逐文件检查，案例要求时再运行 `parent_complete`，然后拿结果和 `expected.yaml` 里 `mechanical:` 或 `tree:` 一段比：问题个数的下限或上限、必须出现的检查编号、说明里必须包含的文字。

它对每个案例打印 `ok <案例> (N findings)` 或 `FAIL <案例>: <原因>`，最后打印 `all 19 cases ok`（2026-12-27 运行）：11 个埋了机械问题的，1 个干净的，7 个语义案例。语义案例的输入不许有机械问题，不然脚本就能找到埋下的问题。
有案例失败，或者通过的案例少于脚本里 `EXPECTED_MECHANICAL` 的个数（现在是 19）时，退出码是 1。
它只读，只需要 Python 3，在机械闸门里跑。
它不启动 spec-review 这个 skill，也不调用模型，所以它证明的是「埋的问题能被检查查出来」，不是「skill 能找到它们」。
`EXPECTED-YAML.md` 里讲的 `semantic:` 一段它跳过，由下面的 DSGN-H-A 执行。

#### DSGN-H-A — 语义案例的执行器

`skills/spec-review/tests/run_semantic_cases.py` 测 spec-review 这个 skill 本身：埋下的问题要读懂内容才能发现，看它找不找得到。
它由人启动，CI 和机械闸门都不跑它，因为它要调用模型（评测分篇的 DSGN-Q）。
每个案例跑两步：

1. 把案例的 `input/` 复制成一个临时 git 仓库，用本检出的 spec-review 审查它。审查的模型看不到 `expected.yaml`，也看不到案例目录。
2. 把写出的报告、埋下的问题和正确的改法交给另一次调用，问报告有没有指出同一个问题、严重度多少、建议的改法对不对。

判断要附上报告里的原话。原话在报告里找不到、回答的格式不对，或者 spec-review 没写报告，这一次记为 `error`，不算找到。
严重度低于案例要求的，记为 `missed`。
每个案例默认跑 3 次，`--runs` 可以改。跑几次、怎样算一个案例通过、怎样算整套通过，按 SDD 的 [REF-AZT](../../../test-plan/spec-driven-development-test-plan.md#ref-azt)。
每次运行打印一行，每个案例打印一行，最后一行是整套：通过几个案例、改法对几个。整套没通过时退出码是 1。次数少于 3 时另打印一行，说这一次是试跑。

加 `--clean` 时审的是认可过的范例（SDD 的 TST-BI），一共三轮，每轮用一个新的临时目录，看不到前一轮的报告。
它列出严重度 3 及以上的问题，不判断是不是误报。报告读不懂时算出错，退出码是 1，不当作没有问题。

### DSGN-I — L1 内容检查

`tools/check_l1_delta.py` 比较 spec 目录的两个版本，报告消失了的内容。
它服务的规则属于 SDD（那里 test-plan 的 TST-X）：决定性的内容叫 L1，不能为了让检查通过而删掉。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 一个可选的路径，默认 `docs/features`。`--base` 是较旧的 git 版本，默认 `HEAD~1`。`--head` 是较新的版本；不给时读磁盘上的文件。`--repo` 指向另一个检出。 |
| 需要什么 | Python 3 和 git。 |
| 打印什么 | 每个问题一行：`l1_delta`、文件、说明，用制表符隔开；最后是 `# findings: N`。 |
| 退出码 | 有问题时是 1。 |
| 写什么 | 不写。 |
| 挡住什么 | 什么都不挡。没有钩子、闸门脚本或 workflow 调用它（QUES-E）。 |

它报两种情况：一个以编号开头的标题（例如 `### DSGN-C`）在旧版本的文件里有、现在没了；一个文件里含 MUST 字样的行比以前少。
如果两个版本之间，某篇 decision-history 新加的行里提到了这个文件，就不算问题；只提到编号时，要写在同一个 feature 或它上级的 decision-history 里，因为同一个编号在别的 feature 里是另一件事。
名字要整个对上：`DSGN-BA` 不算提到 `DSGN-B`。子编号（例如 `DSGN-N-F`）的标题也看。
`raw/` 下的文件不看。整篇被删掉的文档，算它的标题全丢了。
它的测试是 `skills/spec-organize/tests/test_tst_x_l1_delta.py`，5 个测试 2026-12-25 运行通过；机械闸门也跑它们（QUES-C）。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，DSGN-C 到 DSGN-I |
| 0.2 | 2026-12-25 | `size` 不算未决问题表的行；`open_questions` 报不在入口 design 里的未决问题表（SDD 的 ARD-DJ） |
| 0.3 | 2026-12-26 | 文件名改为 rules，因为 feature 改名后和旧文件名撞名；去掉已删的 PRD-F3（SDD 的 ARD-DL） |
| 0.4 | 2026-12-26 | DSGN-C：路径可以是一个文件。DSGN-D：链接的文件都要存在，编号不能用两次，代码块里的标题不算章节 |
| 0.5.0 | 2026-12-26 | DSGN-C、DSGN-D：检查目标所在的仓库，不再是工具所在的仓库（SDD 的 ARD-DU） |
| 0.6.0 | 2026-12-26 | DSGN-D：`resolved_refs` 认表格形式的问题清单和没有链接的引用（SDD 的 IMPL-AJ）；反例加到 34 个 |
| 0.6.1 | 2026-12-26 | DSGN-D、DSGN-E 写明对应的 PRD-U、PRD-V；写清 MUST 清单的扫描范围；改掉「CI 不跑这些测试」等过时的话 |
| 0.7.0 | 2026-12-26 | DSGN-D 加 `wording`、`decision_deps` 两个模块和 `change_log` 的版本号检查（SDD 的 ARD-DN、ARD-DO） |
| 0.8.0 | 2026-12-26 | 新增 DSGN-H-A：语义案例的执行器；DSGN-F、DSGN-H 的案例数改为 17（SDD 的 IMPL-Y、IMPL-K） |
| 0.9.0 | 2026-12-26 | DSGN-C：检查另一个仓库时，仓库级的检查看那个仓库，不看工具所在的仓库（SDD 的 TST-H 发现） |
| 0.10.0 | 2026-12-26 | DSGN-H-A：加 `--clean`，审干净的范例（SDD 的 IMPL-BE） |
| 0.11.0 | 2026-12-27 | DSGN-I：哪些决定能放行删除写清楚；看子编号和中文文件名 |
| 0.11.1 | 2026-12-27 | `impl_tasks` 也查 `###` 标题和子编号；一个任务到哪里为止写清楚 |
| 0.11.2 | 2026-12-27 | 审查案例的两处打印结果改成 19 个、7 个语义案例（SDD 的 IMPL-BG） |
| 0.12.0 | 2026-12-27 | DSGN-D：新增仓库级检查 `refs`（SDD 的 ARD-EF）；模块数、反例数跟着改 |
| 0.12.1 | 2026-12-27 | DSGN-D、DSGN-E、DSGN-F：三处代替规则的编号补上链接，document-standard 的 DSGN-B 和 SDD 的 TST-A、TST-B（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.12.2 | 2026-12-27 | 正文 里的编号带上链接或锚点 |
| 0.13.0 | 2026-12-27 | `tag_must_registry_checks.py` 加 `--check`，再跑一次不改文件；`tools/` 的每个程序都有 `--help`（`tests/test_tool_help.py`） |
| 0.14.0 | 2026-12-27 | DSGN-H-A：每个案例默认跑 3 次，怎样算通过改为引用 SDD 的 [REF-AZT](../../../test-plan/spec-driven-development-test-plan.md#ref-azt)；多打印每个案例一行，退出码看整套（SDD 的 ARD-EJ） |
