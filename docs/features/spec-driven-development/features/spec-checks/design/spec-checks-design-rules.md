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

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的；2026-12-28 加的内容按 commit `8d2dbbfe` 核对。
文档必须遵守哪些规则，本篇不重复：它们写在 spec-driven-development 这个 feature（下面叫 SDD，意思是先写 spec 再开发的那套做法）的文档标准里，测试用例写在 [SDD 的 test-plan](../../../test-plan/spec-driven-development-test-plan.md) 里。
本篇只写每个工具的运行约定：对什么运行、需要什么、打印什么、退出码是多少、写什么文件、挡住什么。
一个检查怎样认出一种写法、跳过哪些行、怎样解析一个值，写在那个脚本自己的文件里，本篇不写。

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
| 选项 | `--summary` 只打印 MUST 问题的个数。`--ready` 不跑检查，只说能不能开始写计划，见本条末尾。`--help` 或 `-h` 打印用法，退出码 0。 |
| 打印什么 | 每个 MUST 问题一行：检查编号、路径、说明，用制表符隔开。然后每个 NICE 问题一行，以 `nice` 开头。最后是 `# findings: N` 和 `# nice: N` 两行。 |
| 退出码 | 至少有一个 MUST 问题时是 1，否则是 0。NICE 问题不影响退出码。路径不存在时打印 `missing: <路径>`，退出码 1。 |
| 写什么 | 什么都不写。 |
| 挡住什么 | 它自己不挡任何事。机械闸门对每个顶层 feature 目录运行它，退出码不是 0 就停（闸门分篇的 DSGN-R）；基线工具拿它的个数去比（DSGN-G）。 |

路径也可以是一个 markdown 文件：逐文件一组只检查这个文件，下面 DSGN-D 的仓库级一组照常跑。

没有装 diagram-design 这个 skill 时，检查器在标准错误里多打印一行 `# skipped: figure geometry (diagram-design not installed)`。这时不检查插图的几何尺寸，运行也不因此失败。

路径在另一个仓库里时，仓库级的检查都看那个仓库，不看工具所在的仓库。那个仓库没有 `docs/INDEX.md` 时，不查 INDEX。

检查器跳过三类文件：名字以 `._` 开头的、在 `raw/` 目录下的、在 `.scratch` 目录下的。
没有被豁免的路径：工具里的豁免名单是空的。
有两对 feature 名的撞名问题不报（`collision` 检查）：`delivery-pipeline` 和 `pipeline`，已经记下要改名；`research` 和 `youtube-research`，因为 `research` 这个名字是用户选的。

spec-review 这个 skill 的机械检查一步跑的就是这个检查器，spec-write 也点名用它。
本篇其余的 Python 工具大多是同一个样子，见 [PRD-M](../prd/spec-checks-prd-tooling.md#functional-requirements) 和范围分篇的 [Implementation Decisions](spec-checks-design-scope-and-risks.md#implementation-decisions)，例外也写在那里。

**`--ready`：能不能开始写计划。** 写 test-plan 和 impl-plan 之前，运行 `python3 tools/run_spec_checks.py --ready docs/features/<f>/`，看这个 feature 还缺什么。
什么算缺，由 pipeline design 的 [PIPE-E](../../pipeline/design/pipeline-design.md#pipe-e--converge收敛) 规定。这个选项查那里的 PIPE-E-A 和 PIPE-E-B；PIPE-E-C 问 design 写得够不够，脚本判断不了，只提醒人去读。

| 查什么 | 说明 |
|---|---|
| 阻塞的问题 | 这个 feature 和它下面每一级子 feature 的未决问题表里，Blocking 一栏标着阻塞的每一行。上级和平级的不算 |
| 缺的文档 | PRD、design、decision-history。子 feature 自己没有 PRD 或 decision-history 时，用上一级 feature 的。研究类 feature 看 proposal、synthesis、judgment-log |
| 五项资源 | PRD 的 `## Resources Needed` 里没写的限制、偏好、时间、资源、工具。标签放在一行、一格或一句的开头，后面跟冒号、句号或表格的竖线，例如 `- **Limits.** …`、`- **限制（limits）**：…`、`| 工具 | … |`；内容可以缩进写在下一行 |

每缺一项打印一行：`ready`、路径、说明，用制表符隔开；最后一行是 `# not ready: N`，退出码 1。
什么都不缺时打印 `# ready: …`，退出码 0。给的目录不是一个 feature 时报一句话，退出码 1。
五项里写着 `UNKNOWN` 的，另外列在一行里，提醒去问用户，不算缺：规则只禁止留空，已有的 PRD 也有意写 `UNKNOWN`。
它不看答案对不对，只看 Blocking 一栏。
它是单独的选项，不并进平常的检查：不少旧 PRD 的五项不全，并进去以后，和这次改动无关的旧文档也会报错。

### DSGN-D — 哪些检查对哪个目标运行

检查模块是 `skills/spec-organize/tests/checks/` 下的 Python 文件，这是入口 PRD 里较早的 PRD-F4。
每个模块查什么规则，由 SDD 的文档标准规定，并列在 MUST 清单里（DSGN-E），本篇不重复。
别的文档都没有写的一点是：检查器不是对每个目标都跑同一组模块。
这一点对 PRD-C 很要紧，因为「一个目录没有问题」和「整棵树没有问题」说的不是同一件事。

| 组 | 模块 | 什么时候跑 | 查的是什么 |
|---|---|---|---|
| 逐文件 | `checks/runners.py` 列出的检查函数，例如 `frontmatter`、`sections`、`ids`、`size`、`anchors`、`marks` | 总是跑 | 目标路径下的每个 markdown 文件 |
| 仓库级 | 十五个模块，查的是要把整个仓库放在一起才看得出的事。`collision` 查 feature 和文件有没有撞名；`no_commit` 查有没有提交了不该提交的路径；`index_book` 查 `docs/INDEX.md` 有没有断掉的链接和漏列的文档；`book` 和 `publish_nav` 查 `docs/book/` 下的摘要页和导航是不是只指向已提交的正式文档；`build_version` 查 build 号是不是只印在首页；`paired_html` 查手工维护的 HTML 和它的 markdown 是否一致；`registry_provenance` 查 MUST 清单每一条的出处找不找得到；`figure_tree` 查有没有没人引用的插图；`wording` 查有没有用 spec 的中文译名，也查各个 skill 目录，只对 the-super-lab 自己跑；`decision_deps` 查决定之间的依赖；`refs` 查 `REF` 编号和引用的格式，也查 spec 有没有链到 skill 的文件（SDD 的 ARD-EF）；`ids`、`test_trace` 和 `struck_links` 查每个 feature 的编号、需求和失效决定的链接，见下面第三点 | 传进来的路径里含有 `docs/features` 这段文字时 | 目标路径所在的整个仓库，不只是目标目录 |
| 只查目标 | `parent_complete` | 只在目标本身是顶层 feature 目录 `docs/features/<名字>/` 时 | 这一个 feature 的文档类型齐不齐：一般是五种，研究类 feature 是三种，只放 `report` 的 feature 不要求 |
| 研究类 | `checks/research.py` 里按 feature 查的规则 | 对目标和它下面每个研究类 feature 的目录 | 这个 feature 的证据、判断和预测 |

从这张表可以推出四件事。

第一，对一个 feature 目录运行，也会报出属于别的 feature 的问题，因为仓库级一组看的是整个仓库。
例如别的 feature 加了一篇文档却没有列进 `docs/INDEX.md`，每个 feature 的运行结果里都会出现一个 `index_book` 问题。

第二，对整棵树运行时，不检查每个 feature 的文档类型齐不齐，因为这时目标是 `docs/features/`，不是某个 feature 目录。
一个缺 impl-plan 的 feature，只有单独检查它的目录时才会被报出来；机械闸门就是对每个顶层 feature 目录各跑一次（QUES-B、PRD-U）。

第三，编号有没有重复、需求有没有进 design 和 test-plan、正文有没有链到已划掉的决定，不管给的是哪个路径，都查整棵 `docs/features/`，每个 feature 各算各的。

第四，仓库级一组查的是目标路径所在的仓库，也就是放着那个 `docs/features/` 的目录，不是工具所在的仓库。
所以随 plugin 安装的一份工具可以检查任何一个仓库，两边的问题不会混在一起；SDD 的 TST-BF 拿一个临时仓库测这一点。
别的仓库不复制工具，直接运行安装好的那一份（[SDD 的 ARD-CP](../../../decision-history/spec-driven-development-decision-history.md#ard-cp)）。

写文档时最容易碰到的是下面这些检查。「问题」会让退出码变成 1，「提醒」以 `nice` 开头，不影响退出码。

| 查出什么 | 检查编号 | 算什么 |
|---|---|---|
| 同一个 feature 的同一类文档里，一个编号定义了两次 | `ids` | 问题 |
| PRD 的编号没有出现在任何 design 文档里。分篇和下级 feature 的 design 都算；一篇 design 都没有时不查 | `test_trace` | 问题 |
| 正文链到已划掉的决定 | `struck_ard_link` | 问题 |
| 决定表里划掉了一行，却没有写被哪条取代 | `decision_log` | 问题 |
| `decision-history/` 和 `judgment-log/` 目录以外的正文里有删除线 | `strikethrough` | 问题 |
| 「子问题归属」表里的归属不是规定的三种之一。后面可以加备注，例如 `AI 查（问学校）` | `ownership` | 问题 |
| markdown 文件不在文档类型的目录里 | `paths` | 问题 |
| 引用的编号，在本 feature 和它的上下级里都没有定义 | `ids` | 提醒 |
| PRD 的编号没有被 test-plan 覆盖（入口和所有分篇一起算）；有 PRD 的 feature 没有自己的 test-plan | `test_trace` | 提醒 |
| 未决问题的答案没有写明是已定还是没定 | `answer_mark` | 提醒 |
| `last_verified` 超过 90 天 | `frontmatter` | 提醒 |
| 预测过了到期日，还没有 `VER-*` 验证它 | `research` | 提醒 |
| 仓库里还有旧目录 `docs/adr` 或 `docs/initiatives` | `no_commit` | 提醒 |

检查废弃决定链接时，`Change Log` 内的表格行作为历史记录跳过。遇到下一个同级或更高层级的标题时恢复检查。
章节边界识别井号标题与 Setext 标题。行内代码中的注释标记不会遮住标题。

为什么后六项只提醒：

- 标准没有规定每条需求都要有测试用例，很多 feature 也没有自己的 test-plan。SDD 自己要求得更严：`test_gates.py` 的 `test_test_trace_is_clean_on_repo` 不许它漏掉任何一条。
- 正文不一定写明一个编号属于哪个 feature，脚本会猜错。句子里点了别的 feature 的名字时，脚本跳过这一句，所以有些错的编号它也看不到。
- 其余四项要由人判断该怎么办。

编号怎么算：

- 「从某个编号到某个编号」这样的范围，算提到了两端和中间每一个定义过的编号。
- 新旧编号对照表里的旧编号、已划掉的行、入口文档里只有标题和一个指向分篇的链接的小节，都不算定义。`decision-history/` 和 `judgment-log/` 里划掉的行除外，仍算定义：作废的编号不能再给别的决定用。
- 一个编号可以有标题、加粗开头、表格行三种写法。只要其中一种只出现一次，就不算重复，其余的当作对它的说明。`IMPL-*` 在同一个文件里定义两次，由 `impl_tasks` 报。

`test_trace` 只看编号有没有出现。编号写在 design 里，不等于那一条真的实现了它，这要由读的人判断。

本地的翻译副本（文件名是 `<名字>.<语言>.md`）和辅助文件（放在某个类型目录下、自己没有 `type:` 一行、被同一个 feature 的正式文档链接的 markdown 文件）只查一部分，查哪些见 `checks/runners.py`。

每个模块认哪些写法，写在 `checks/` 下它自己的文件里。下面只写会影响写文档的人的几点。

`size` 数行数时不算 Mermaid 流程图代码块；`## Open Questions` 一节里表格的行也不算（SDD 的 ARD-DJ）。Mermaid 是一种用文字画图的写法。
哪种代码块算流程图，由 [SDD 的 ARD-DH](../../../decision-history/spec-driven-development-decision-history.md#ard-dh) 和 document-standard 的 [DSGN-B](../../document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分) 规定。

`open_questions` 发现未决问题表不在入口 design 里时报错，比如在 design 的分篇里：清单要放在入口 design（SDD 的 ARD-DJ）。

`resolved_refs` 核对正文里紧挨着问题编号写的「未决」或「已定」，和问题清单说的是不是一样（SDD 的 ARD-BC）。
它认三种写法：`QUES-A 已定`、`还没定（QUES-A）`、`还没有定，见 design 的 QUES-A`，英文同理。
换一种说法的矛盾它查不出来。
问题清单里 `### QUES-X` 一节的状态，看它的 Status 一行，没有就看答案一行（Answer、Answer so far、答案）。
这一行以 decided、已定这类已决的词开头才算已决，前面可以有日期、记号和 still、目前 这类词；其余都算未决。
两行都没有时看整节，但问题本身的文字不算。
表格形式的清单看编号和「Answer so far」一格：编号划掉或答案以已决的词开头算已决，答案以未决的词开头或写着「留着：」算未决，都不是时这一行没有状态。

`counts` 把每个「all N questions」里的数和 QUES 的行数相比（SDD 的 ARD-BB）。
按状态的数量只从一种固定写法里读：一句话以 `All N questions:` 开头，后面只有数和状态词，如 `All 2 questions: 1 open, 1 closed.`；或者是 `All 2 questions are open.`。
别的句子、这句后面的句子和问句都不读。
没有状态的行可能是任一种，所以只报怎么算都对不上的数。同一句同时声明两种状态时，两者合计必须等于问题的行数。

`marks` 检查 impl-plan 里任务的状态一行和 test-plan 里用例的结果（PRD-V）。它只查已经写了的标记，没写标记的旧任务和旧用例不报。

`decision_deps` 只报 NICE。它比较磁盘上的文件和 `HEAD`（[SDD 的 ARD-DO](../../../decision-history/spec-driven-development-decision-history.md#ard-do)）。

`anchors` 查写成 `[文字](地址)` 的本地链接，看文件和锚点在不在。引用式链接和 HTML 标签它不查；指向 `raw/` 的链接不算死链（SDD 的 ARD-BW）。

`ids` 看单个文件时，只报「前缀加纯数字」的编号，例如 `PRD-1`。
「字母后面跟数字」的编号，例如 `PRD-F1`，它不报，虽然标准不允许编号里有数字。
本 feature 的 PRD 入口里就有这样的编号，检查能通过（QUES-D）。

每个模块报什么编号，列在 `skills/spec-organize/tests/checks/README.md` 里。

### DSGN-E — MUST 清单的工具

MUST 清单（代码里叫 registry）是 `skills/spec-organize/tests/must_registry.yaml` 这个文件。
它列出 document-standard 的 `SPEC-STANDARD.md` 和 SDD 六篇 design 里的每一条 MUST 规则（扫描器扫的就是这七个文件，research-standard 和 spec-cleanup 等子 feature 的 design 不在内；研究类的规则写在 `SPEC-STANDARD.md` 里，所以在内），每条有编号、出处的行号、原文，以及由谁判断：检查模块（`method: python`）还是语言模型（`method: llm`）。
它的格式和用途由 SDD 的 test-plan 规定（Test Assets 一节和那里的 [TST-A](../../../test-plan/spec-driven-development-test-plan.md#tst-a--生成-must-清单)）。
清单现在有多少条、各由谁判断，运行下表第一个工具就能看到。
有五个工具保持它前后一致，这是 PRD-E。

| 工具 | 做什么 | 通过时打印 | 退出码 | 写什么 |
|---|---|---|---|---|
| `tools/must_registry_coverage.py` | 确认每条 `python` 规则写的检查模块都存在；确认每个检查模块要么被某条规则用到，要么列在工具里的「辅助」名单里并写了理由 | `items=N python=N llm=N` | 有 `python` 规则没写模块、写了不存在的模块，或者辅助名单里的模块又被规则用到时是 1，否则是 0 | 不写 |
| `tools/tst_a_anchor_check.py` | 确认每条规则的出处那一行，开头仍然是规则的原文 | `ok: N registry anchors` | 行挪了、改了，或者文件没了时是 1 | 不写 |
| `tools/tst_a_registry_stats.py` | 比较清单的条数和扫描器找到的候选行数 | 两个数字，清单更少时多一行提示，最后是 `ok` | 永远是 0 | 不写 |
| `tools/tst_a_scan_must_registry.py` | 扫描上面七个文件，把每一行规则打印出来 | 候选行和 `# candidates: N` | 0 | 加 `--write` 时重写清单文件 |
| `tools/tag_must_registry_checks.py` | 按一张固定的文字模式表，给每条规则设 `method` 和 `check` | `updated <文件>; python-tagged items: N` | 0 | 重写清单文件；加 `--check` 时不写，再跑会改动文件就是 1 |

在 `SPEC-STANDARD.md` 里，正文中带「(MUST」标记的一行是一条规则，标题不算。改了一条规则的文字，又要留住它的编号时，先在清单里把那一条的 `text` 改成新的一行，再运行扫描器。

前三个在机械闸门里跑。后两个在这七个文件改了以后由人手工跑，SDD 的 test-plan 把这件事写成那里的 TST-M。
出处工具和扫描器需要 PyYAML；统计工具会启动扫描器，所以也需要。另外两个只需要 Python 3。

打标签的工具会覆盖每条规则的 `method` 和 `check`：一个人手工设的、任何模式都产生不了的标签，会被换成 `llm` 和空的 `check`。
这两个工具都重写一个已提交的文件，所以提交前要用 `git diff` 看一遍结果。

design 里新加一行 MUST 规则而没有进清单，前三个工具都不会失败：统计工具能看出来，但它的退出码永远是 0。
能让机械闸门失败的是测试 `skills/spec-organize/tests/test_tst_a_registry.py`：它把清单和一次新的扫描两边对比，多一条少一条都失败，还确认 document-standard 和 pipeline 两个子 feature 的每篇 design 分篇都在扫描范围里。
机械闸门会跑这个测试，所以清单漏一条规则，闸门就失败（QUES-C、PRD-E）。
检查模块 `registry_provenance` 另外确认 `SPEC-STANDARD.md` 里每个标了 MUST 的小节都至少有一条进了清单；Sub-problem ownership 一节除外，它的出处在 pipeline design。这样扫描器认不出规则时，不会悄悄漏掉一整节。

### DSGN-F — 反例、正例和它们的目录核对

这里的样例（代码里叫 fixture）指为了测试而保留的一小棵文档目录。
反例故意违反一条规则，对应的检查必须把它报出来。正例是对的，任何检查都不能报它。
用例本身由 SDD 的 test-plan 规定（那里的 [TST-B](../../../test-plan/spec-driven-development-test-plan.md#tst-b--检查脚本的反例和正例)）。
下面的工具证明 PRD-D：一个检查模块至少要有一个它查得出来的样例，才会被信任。

| 工具 | 做什么 | 通过时打印 | 退出码 |
|---|---|---|---|
| `tools/run_neg_fixtures.py` | 对 `fixtures/neg/` 下每个反例的目录运行它对应的检查，要求至少有一个问题带着预期的检查编号 | `ok: N neg fixtures` | 有反例没被报出来时是 1，每个这样的反例打印一行 |
| `tools/run_pos_fixtures.py` | 对 `fixtures/pos/` 下每个 markdown 文件运行全部逐文件检查 | `ok: N pos markdown file(s)` | 有问题时是 1，每个问题打印一行 |
| `tools/check_neg_fixture_catalog.py` | 把 `fixtures/neg/` 下的目录和运行器里的反例名单对一遍 | `ok: N neg fixtures synced with runner` | 有目录不在名单里，或者名单里的反例没有目录时是 1 |
| `tools/check_pos_fixture_catalog.py` | 把 `fixtures/pos/` 下的目录和工具里写死的五个名字对一遍 | `ok: N pos fixtures synced with README` | 两边不一样时是 1 |
| `tools/check_review_case_catalog.py` | 把带 `expected.yaml` 的 spec-review 案例目录和 `cases/README.md` 里的表对一遍；再查每个 `semantic:` 段的字段齐全、编号不重复 | `ok: N review cases synced with README, N semantic blocks well formed` | 两边不一样，或者有一段写得不对时是 1 |

样例目录在 `skills/spec-organize/tests/fixtures/` 下。
这五个工具都只读，前四个只需要 Python 3，最后一个还需要 PyYAML；失败信息打印在标准错误里，都在机械闸门里跑。

有两点容易漏看。
正例的核对工具比的是它自己写死的名单，不是 `fixtures/README.md` 的文字，所以那个文件写错了也不会失败。
有几个检查模块在 `fixtures/neg/` 下没有目录，它们的坏样例是在 pytest 文件里现造的，机械闸门跑全部这些文件（QUES-C）。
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

基线只有一行：`docs/features/spec-driven-development`，0 个问题。
别的顶层 feature 目录都没有行，它们的问题由机械闸门直接运行检查器来拦（QUES-B）。

个数里包含 DSGN-D 的仓库级一组。所以像 DSGN-D 的第一点说的那样，别的 feature 的一篇文档没有列进 `docs/INDEX.md`，SDD 目录的个数就会涨，一次完全没碰 SDD 目录的改动也可能让闸门在这个工具上失败。
办法是在同一次提交里把这篇文档列进 INDEX，文档标准本来就这样要求。
给别的 feature 补 INDEX 行不会让判分的结论过期，因为判分的语料只收 INDEX 里讲 SDD 的行（评测分篇的 DSGN-M）。

SDD 的 test-plan 里的 TST-G 要的比这个工具做的多：它还要拿 spec-review 报出来的问题和检查的结果对比。那一步由 `tools/compare_review_report.py` 做，见评测分篇的 [DSGN-Y](spec-checks-design-evaluation.md#dsgn-y--要靠模型判的三个用例以及审查报告的对比)。

### DSGN-H — spec-review 案例的检查

`skills/spec-review/tests/run_case_checks.py` 测的是 spec-review 测试案例的输入，不是这个 skill 本身。
`skills/spec-review/tests/cases/` 下每个案例目录有一棵埋了问题的 `input/` 目录和一个 `expected.yaml`。
工具对输入目录运行 10 个逐文件检查，案例要求时再运行 `parent_complete`，然后拿结果和 `expected.yaml` 里 `mechanical:` 或 `tree:` 一段比：问题个数的下限或上限、必须出现的检查编号、说明里必须包含的文字。

它对每个案例打印 `ok <案例> (N findings)` 或 `FAIL <案例>: <原因>`，最后打印 `all N cases ok`。案例有三种：埋了机械问题的、干净的，和语义案例。语义案例的输入不许有机械问题，不然脚本就能找到埋下的问题。
有案例失败，或者通过的案例少于脚本里 `EXPECTED_MECHANICAL` 的个数时，退出码是 1。
它只读，只需要 Python 3，在机械闸门里跑。
它不启动 spec-review 这个 skill，也不调用模型，所以它证明的是「埋的问题能被检查查出来」，不是「skill 能找到它们」。
`EXPECTED-YAML.md` 里讲的 `semantic:` 一段它跳过，由下面的 DSGN-H-A 执行。

#### DSGN-H-A — 语义案例的执行器

`skills/spec-review/tests/run_semantic_cases.py` 测 spec-review 这个 skill 本身：埋下的问题要读懂内容才能发现，看它找不找得到。
它由人启动，CI 和机械闸门都不跑它，因为它要调用模型（评测分篇的 DSGN-Q）。
它需要 Python 3、PyYAML、git 和已登录的 `claude` CLI。
每个案例跑两步：

1. 把案例的 `input/` 复制成一个临时 git 仓库，用本检出的 spec-review 审查它。审查的模型看不到 `expected.yaml`，也看不到案例目录。
2. 把写出的报告、埋下的问题和正确的改法交给另一次调用，问报告有没有指出同一个问题、严重度多少、建议的改法对不对。

一次运行有三种结果：`found` 是找到了；`missed` 是没找到，或者报告给的严重度低于案例的要求；`error` 是这一次出错，不算找到。具体怎样判，写在这个脚本里。
每个案例默认跑 3 次，`--runs` 可以改。跑几次、怎样算一个案例通过、怎样算整套通过，按 SDD 的 [REF-AZT](../../../test-plan/spec-driven-development-test-plan.md#ref-azt)。
每次运行打印一行，每个案例打印一行，最后一行是整套：通过几个案例、改法对几个。整套没通过时退出码是 1。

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
它的测试是 `skills/spec-organize/tests/test_tst_x_l1_delta.py`，机械闸门也跑它（QUES-C）。

### DSGN-Z — 网页是不是最新

`python3 tools/build_sdd_site.py --check` 查 `docs/book/html/` 是不是由现在的 markdown 生成的。
什么时候要重新生成网页，见 document-standard 的 reader 分篇的 [DSGN-N-F](../../document-standard/design/document-standard-design-spec-reader-html.md#dsgn-n-f--什么时候重新生成)。怎样建站归 SDD 管（范围分篇的 [DSGN-X](spec-checks-design-scope-and-risks.md#dsgn-x--哪件事归哪个-feature-管)），本条只写这个只读的检查。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 当前目录所在的仓库。`--root <项目目录>` 换一个项目，`--out <目录>` 换放网页的目录。 |
| 需要什么 | Python 3 和 git。 |
| 打印什么 | 每个不对的文件一行，状态和路径用制表符隔开。文件是网页，和网页共用的 `styles.css`、`app.js`。状态有三种：`stale` 是过期，`missing` 是缺少，`left over` 是文档已经没了、页面还在。最后一行说有几个文件要重建。全部最新时只有一行 `ok: …`。 |
| 退出码 | 全部最新是 0；有任何一个文件不对，或者汇编页（把 SDD 的全部 spec 拼成的那一页）要用的文档不见了，是 1；仓库里没有 `docs/features/`，或者命令写错，是 2。 |
| 写什么 | 不写，build 号也不加。 |
| 挡住什么 | 什么都不挡。没有钩子、闸门脚本或 workflow 调用它。闸门只挡住过期的汇编页（SDD 的 [TST-R](../../../test-plan/spec-driven-development-test-plan.md#tst-r--网页不能比-markdown-旧)），别的网页过期了，要靠运行这条命令才知道。 |

它比较内容，不看文件的修改时间，因为刚克隆下来的仓库里，修改时间没有意义。
它不比较首页的 build 号，也不比较汇编页第一行的 git 版本。仓库里没有 SDD 的 spec 时，不要求有汇编页。
已知的一个例外：一个仓库第一次建站以后，链到 `build-version.txt` 的页面会被报成过期，再建一次就好。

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
| 0.14.1 | 2026-12-27 | 删掉当天运行的输出、会过时的个数和脚本内部的做法（怎样认写法、怎样解析、边缘情况，这些看脚本），PRD-M 的重复改成引用；顺手改正或补上三处：不报的撞名有两对、TST-G 的对比已有工具、核对审查案例的工具和语义案例的执行器需要 PyYAML（SDD 的 ARD-EK）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.14.2 | 2026-12-28 | DSGN-D：`checks/README.md` 已经列全 |
| 0.15.0 | 2026-12-28 | DSGN-E：清单也扫描 `SPEC-STANDARD.md`，写明怎样留住编号；`registry_provenance` 改查每个 MUST 小节（SDD 的 ARD-EL） |
| 0.16.0 | 2026-12-28 | DSGN-C：新增 `--ready`，说一个 feature 能不能开始写计划。DSGN-D：`test_trace` 和 `struck_links` 改为查每个 feature；列出新增和改过的检查，六种算问题、六种只提醒；写明编号怎么算。新增 DSGN-Z：`build_sdd_site.py --check` 查网页是不是最新（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.1 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.17.0 | 2026-12-28 | DSGN-D：划掉的决定没有写被哪条取代时，decision_log 报问题。SDD 的 TST-F 里模型划掉过仍有效的决定 |
| 0.17.1 | 2026-12-28 | DSGN-E：研究类的规则写在 `SPEC-STANDARD.md` 里，也进 MUST 清单；`registry_provenance` 只放过 Sub-problem ownership 一节（SDD 的 IMPL-BP） |
| 0.18.0 | 2027-01-02 | DSGN-D：问题一节的状态怎样读；表格里两样都不是的答案没有状态；counts 按状态比数量，只读固定写法（#158） |
| 0.19.0 | 2027-01-02 | DSGN-D：同时声明 open 和 closed 时，两项合计须等于问题行数（#188） |
| 0.20.0 | 2027-01-02 | DSGN-D：限定废弃决定链接检查对历史表格行的豁免范围（#193） |
| 0.20.1 | 2027-01-02 | DSGN-D：明确 Setext 标题与行内代码的章节边界（#193） |
