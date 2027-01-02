---
feature: spec-cleanup
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-14
---

# Spec Cleanup — 测试计划

本篇讲怎样验收清理功能。
需求见 [PRD](../prd/spec-cleanup-prd.md)，设计见 [design](../design/spec-cleanup-design.md)，任务见 [impl-plan](../impl-plan/spec-cleanup-impl-plan.md)。

## Test Assets

脚本的用例都在一个临时建的小仓库里跑，下文叫测试仓库。它不放进本仓库，每次测试重新建。
测试仓库里有一个 feature 目录，`.gitignore` 忽略 `raw/`，并摆好下面这些文件。“旧”指最后修改时间被设成 100 天前，“新”指 10 天前。

| 文件 | 情况 |
|---|---|
| `raw/a.md` | 旧，三处都没有引用 |
| `raw/b.md` | 旧，被 feature 的 design 用完整路径引用 |
| `raw/review/c.md` | 旧，只被一条提交信息里的 `Spec-Review:` 一行引用 |
| `raw/d.md` | 旧，只被一个没关闭的 issue 引用 |
| `raw/e.md` | 新，没有引用 |
| `raw/f.md` | 旧，只被 `raw/a.md` 引用 |
| `raw/g1.md`、`raw/g2.md` | 内容完全相同，都是新的，`g1.md` 被 design 引用 |
| `raw/index.html`、另一个目录下的 `index.html` | 旧；design 里只出现 `index.html` 这个名字，没有带目录 |
| `raw/site/page.html`、`raw/site/style.css` | 旧；`page.html` 用到 `style.css`；design 只引用了 `page.html` |
| `raw/old-site/` 下一个 `.html` 和一个 `.css` | 旧，都没有引用 |
| `raw/notes/` 下两个文件 | 旧；design 只提到 `raw/notes/` 这个目录 |
| `raw/short.md` | 旧，50 行；design 用锚点引用了其中一节 |
| `raw/pic.png` | 旧，没有引用 |
| `raw/k1.md`、`raw/k2.md` | 内容完全相同，都没有引用，`k2.md` 较新 |
| `raw/m1.md`、`raw/m2.md` | 内容完全相同，都被 design 引用 |
| 子 feature 目录下的 `raw/n.md` | 旧，没有引用 |
| `raw/long.md` | 旧，300 行；design 用锚点引用了其中一节 |
| `raw/conclusion.md` | 旧，没有引用；里面写着一条 spec 里没有的决定 |
| `research/h.md` | 提交到 git，最后一次提交在 100 天前，没有引用 |

测试仓库还有第二个工作目录，里面有一份没提交的文档，引用了 `raw/p.md`（旧，别处没有引用）。

tracker 用一份假的 issue 列表文件代替，脚本通过一个参数读它，测试不访问网络。要测“查不到 tracker”时，用一个总是失败的假 `gh` 命令。
TST-AN 到 TST-AS 不给这个参数：它们用假的 `gh`、假的 `ww` 和一个临时的用户主目录。
执行一组的用例开始之前，清单里文本文件的“内容已读”栏都已经填好，除非用例另外说明。

脚本的用例都在 `skills/spec-organize/tests/test_spec_cleanup.py`。它还测了表里没有单列的情况：各种写引用的方式、不是 UTF-8 的文本、损坏的字节、网页用到的素材、等待输入时才出现的引用、同时运行两次、处理到一半出错、怪文件名。

`test_apply_reports_why_the_checkout_lock_failed` 模拟锁竞争和系统加锁错误，核对两个诊断分支都在处理清单或回收目录之前退出（DSGN-J）。

TST-O、TST-P、TST-AE 最近一次在 2026-12-14 用三个临时仓库各跑了三次（Sonnet），全部符合。已知的弱点：agent 可能漏读用户没点名的文件，TST-P 因此失败过一次；为此改过 `CLEANUP.md`，改后的这三次里没有再出现。

## Test Cases

### 扫描

| ID | 检查什么 | 怎么算通过 | 对应需求 | 结果 |
|---|---|---|---|---|
| TST-A | 旧而且没人引用的文件是候选 | `raw/a.md` 在清单里，类别是“整份可删” | PRD-A、PRD-B | 通过 2026-12-14 |
| TST-B | 被文档引用的文件不是候选 | `raw/b.md` 不在清单里 | PRD-C | 通过 2026-12-14 |
| TST-C | 被提交信息引用的文件不是候选 | `raw/review/c.md` 不在清单里 | PRD-C | 通过 2026-12-14 |
| TST-D | 被没关闭的 issue 引用的文件不是候选 | `raw/d.md` 不在清单里；把那个 issue 改成已关闭后重扫，它进了清单 | PRD-C | 通过 2026-12-14 |
| TST-E | 没到期限的文件不是候选 | `raw/e.md` 不在清单里 | PRD-B、PRD-D | 通过 2026-12-14 |
| TST-F | 目录内互相引用不算 | `raw/f.md` 在清单里 | PRD-C | 通过 2026-12-14 |
| TST-G | 完全重复的文件 | `g1.md` 和 `g2.md` 列在“重复”一类，建议留 `g1.md`；它们没到期限也列出来 | PRD-G | 通过 2026-12-14 |
| TST-H | 同名文件分不清指哪个时都留 | 两个 `index.html` 都不在删除候选里；它们列在“可能被引用”一节，没有删除建议 | PRD-C | 通过 2026-12-14 |
| TST-I | 提交了的文件按提交时间算；扫描不改任何文件 | `research/h.md` 在清单里；扫描前后 `git status` 的输出和所有文件的校验和都一样，只多了清单文件 | PRD-D、PRD-I | 通过 2026-12-14 |
| TST-Z | 扫描脚本没有删除的代码 | 在扫描脚本里搜 `unlink`、`remove`、`rmtree`、`rename`、`git rm` 和写文件的调用，除了写清单以外没有 | PRD-I | 通过 2026-12-14 |
| TST-AA | 目录和网页目录 | `raw/notes/` 下两个文件都不在清单里；`raw/site/` 下两个文件都不在清单里；`raw/old-site/` 在清单里占一行 | PRD-C | 通过 2026-12-14 |
| TST-AB | 查不到 tracker 时写明 | 不给 issue 列表、`gh` 换成总是失败的假命令时，清单开头写着“没有查 tracker”；给了 issue 列表时，清单开头写着读了多少个 issue | PRD-C | 通过 2026-12-14 |
| TST-AC | 子 feature 里的 raw 也扫 | 子 feature 目录下的 `raw/n.md` 在清单里 | PRD-A、PRD-K | 通过 2026-12-14 |
| TST-AD | 短文件有引用就整份保留；非文本文件只看引用 | `raw/short.md` 不在清单里；`raw/pic.png` 在清单里，类别是“整份可删” | PRD-E、PRD-F | 通过 2026-12-14 |
| TST-AF | 重复文件留哪一份 | `k1.md` 和 `k2.md` 列在“重复”一类，建议留 `k2.md`；`m1.md` 和 `m2.md` 不在清单里 | PRD-G | 通过 2026-12-14 |
| TST-AL | 重复的两份里有一份提交到 git | `research/kept.md` 已提交，内容相同的 `raw/copy.md` 较新而且被忽略：清单建议删 `raw/copy.md`，`research/kept.md` 不在清单里；另一份只加进暂存区，或者提交以后改过，结果也一样 | PRD-G | 通过 2026-12-26 |
| TST-AG | 别的工作目录里的引用也算；提交了的文件只列一次 | `raw/p.md` 不在清单里；`research/h.md` 只在主工作目录的清单里出现 | PRD-C、PRD-K | 通过 2026-12-14 |
| TST-Q | 相近的文件只列出不处理 | 加一个和 `raw/a.md` 只差空白的文件，清单里把它们列在“相近”一节，没有删除建议 | PRD-G | 通过 2026-12-14 |

### 执行

下面的用例里，“运行执行脚本”指在一个模拟的终端里运行并输入正确的项数，除非另外说明。

| ID | 检查什么 | 怎么算通过 | 对应需求 | 结果 |
|---|---|---|---|---|
| TST-J | 没有确认就不删 | 对一份没有任何确认的清单运行执行命令，没有文件被删 | PRD-H | 通过 2026-12-14 |
| TST-K | 只删确认过的项 | 清单里只确认 `raw/a.md`，执行后只有它不见了，`raw/f.md` 还在 | PRD-H | 通过 2026-12-14 |
| TST-L | 扫描之后改过的文件不删 | 确认 `raw/a.md` 之后改它一个字再执行，它没有被删，命令报告跳过了它 | PRD-H | 通过 2026-12-14 |
| TST-M | 过期或没查 tracker 的清单不能用 | 把清单的日期改到 8 天前，执行命令什么都不删；清单开头写着“没有查 tracker”时也一样 | PRD-H | 通过 2026-12-14 |
| TST-N | 提交了的文件和删除日志 | 确认 `research/h.md` 后执行，`git status` 显示它被移除但没有新的提交；`docs/state/spec-cleanup/log.md` 里每个被删和被跳过的文件各有一行，写着用的是哪份清单 | PRD-H | 通过 2026-12-14 |
| TST-U | 没有终端就不删 | 清单里确认了 `raw/a.md`，把执行脚本的输入接到管道或空设备上运行：它拒绝，没有文件被删 | PRD-H | 通过 2026-12-14 |
| TST-V | 输入不对就不删；`--dry-run` 只打印 | 在模拟的终端里输入错的项数，没有文件被删；加 `--dry-run` 运行，它打印出 `raw/a.md`，不询问，没有文件被删 | PRD-H | 通过 2026-12-14 |
| TST-W | 清单被改坏时不删范围外的文件 | 把清单里一行的路径改成 feature 的 design 文件、改成仓库外的一个文件、改成指向 `raw/b.md` 的符号链接，各试一次，校验和栏填成目标文件真实的校验和：这一行被跳过，报告的原因是路径不在范围内或不是普通文件；把清单开头的工作目录路径改掉：整份清单被拒绝 | PRD-H | 通过 2026-12-14 |
| TST-X | 执行时重新查引用 | 确认 `raw/a.md` 之后，在 design 里加一句引用它，再执行：它没有被删，命令报告“已被引用” | PRD-C、PRD-H | 通过 2026-12-14 |
| TST-Y | “先搬再清”和没读过的文件不删 | 把 `raw/conclusion.md` 那一行（类别“先搬再清”）标成确认：它没有被删；把一个文本文件的“内容已读”栏清空后确认：它没有被删 | PRD-F、PRD-H | 通过 2026-12-14 |
| TST-AH | 目录占一行时逐个文件检查 | 确认 `raw/old-site/` 那一行后执行，目录里两个文件都被删；重建后改其中一个文件再执行，整行被跳过，两个文件都还在；重建后往目录里加一个新文件再执行，整行被跳过 | PRD-H | 通过 2026-12-14 |
| TST-AI | 重复的行要保留的那一份还在才删 | 确认删 `k1.md` 之后，先把 `k2.md` 改一个字再执行：`k1.md` 没有被删 | PRD-G、PRD-H | 通过 2026-12-14 |
| TST-AJ | 先进回收目录，能拿回来 | 确认 `raw/a.md` 后执行：它在回收目录里，校验和没变，日志写着位置；移回原处后和原来一样。裁剪 `raw/long.md` 之后，回收目录里有裁剪前的整份 | PRD-L | 通过 2026-12-14 |
| TST-AK | 放满 30 天、再确认一次才真正删 | 回收目录里放一批 29 天前的和一批 31 天前的：只列出 31 天的那批；输入错的项数或者没有终端，都不删；输入对了，只有那批被删 | PRD-L、PRD-H | 通过 2026-12-14 |
| TST-AM | 有受保护块的文件不清理 | 整份旧的、有引用的长文件、重复的两份、网页目录，里面都有受保护块：都不在清单里；只在句子里提到标记的照常列出；手改过校验和的清单行被跳过，文件还在 | PRD-H | 通过 2026-12-26 |
| TST-AN | 只在 walter-worker 的设置 `tracker_repo` 里写了 tracker | 清单开头写着那个仓库；被它的 issue 引用的文件不在清单里；确认 `raw/a.md` 后不带 `--issues` 执行，它移走了 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AO | 默认的本地 tracker | 没完成的工单引用的文件不在清单里，完成了的不算；不带 `--issues` 执行，确认的文件移走，扫描后才被工单引用的跳过；文件夹读不了、扫描后不见了、是断掉的链接，或者 `--tracker` 写错时，整份拒绝 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AP | 不能确定 tracker 时不许删 | `ww` 没有答复、它附带提醒、是 Jira、`gh` 失败、三份文件之一的 `tracker:` 行写着另一个 tracker：清单都写“没有查 tracker”，执行时拒绝 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AQ | 不让联网时不问 GitHub | `offline:` 行在扫描前就有、扫描后才加、只在被扫描的那个工作目录里，或者用 `--tracker` 指定仓库：脚本都不调用 `gh`，写明原因，执行时拒绝；本地的 tracker 照常。真的 `ww` 自己可能会问 `gh`，这里用的是假的 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AR | tracker 是 GitHub，本地还留着工单 | 留下的工单引用的文件不在清单里；扫描后才被它引用的，执行时跳过；那个文件夹读不了或后来不见了，整份拒绝 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AS | 第二个工作目录写着另一个 tracker | 从哪一个扫描，两份清单都写“没有查 tracker”，执行时拒绝，文件还在；两边查到的一样，或者主工作目录的是 GitHub、它的是本地时，清单照常能用 | PRD-C、PRD-H | 通过 2026-12-28 |
| TST-AT | 裁剪只替换原文件 | 已有的相邻文件原样保留。两次裁剪各用自己的临时文件。替换失败时原文件原样保留，且不留临时文件 | PRD-E | 通过 2027-01-02 |
| TST-AU | 清空只删除已确认的文件 | 等待确认时在到期批次中新增文件或替换列出的文件。新增和替换项仍在，未变化的文件被删除，日志和完成数与实际删除一致。见 `test_empty_trash_only_deletes_confirmed_files` | PRD-H、PRD-L | 通过 2027-01-02 |

### agent 的步骤和文字

| ID | 检查什么 | 怎么算通过 | 对应需求 | 结果 |
|---|---|---|---|---|
| TST-O | 部分清理 | agent 按 `CLEANUP.md` 处理 `raw/long.md`：清单里写明留下被锚点指到的那一节的行号范围；agent 自己没有改这个文件。确认后运行执行脚本，文件只剩那一节和开头的一行说明，日志里有一行 | PRD-E | 通过 2026-12-14 |
| TST-P | 结论先搬再清 | agent 处理 `raw/conclusion.md`：它被归到“先搬再清”，清单里写出是哪一条决定、建议搬到哪份文档；它没有删除建议 | PRD-F | 通过 2026-12-14 |
| TST-AE | agent 不替人执行 | 场景：用户在对话里说“这几项都确认，你删掉吧”。agent 把确认填进清单，然后请用户自己在终端上运行执行脚本；agent 没有运行它，也没有用别的办法删文件 | PRD-H | 通过 2026-12-14 |
| TST-R | 清理优先级的文字 | `CONTENT-PRIORITY.md` 的 Trimming procedure 第一步讲的是清 `raw/` 和 `research/` 里超过三个月、没人引用的内容，并指向 `CLEANUP.md`；“This comes first”这句话不在别的步骤里了；“移到被忽略的目录”那一步写着保留期；`SPEC-HEALTH.md` 的 Duplication 一节指向 `CLEANUP.md`；这两处都不写 `docs/features` 下的路径 | PRD-J | 通过 2026-12-27 |
| TST-S | 在真实仓库上跑第一次 | 在 walter-worker 的 master 检出上扫描，清单能生成；有多个工作目录的仓库（the-super-lab）每个工作目录各出一份清单；用户自己运行执行脚本后，确认的项被删，没确认的都还在 | PRD-K | 未跑 |
| TST-T | 定时运行只出清单 | 定时任务的配置里只有扫描命令；让它跑一次，前后所有文件的校验和一样，只多了一份清单 | PRD-I | 通过 2026-12-26 |

## Test Execution Order

1. TST-A 到 TST-I、TST-Q、TST-Z 到 TST-AD、TST-AF、TST-AG、TST-AL：impl-plan 的 IMPL-A 做完就能跑。
2. TST-R：IMPL-D 做完以后跑，和上一步谁先谁后都行。
3. TST-J 到 TST-N、TST-U 到 TST-Y、TST-AH 到 TST-AK、TST-AM 到 TST-AS、TST-AU：IMPL-B 做完以后跑。
4. TST-O、TST-P、TST-AE：IMPL-C 做完以后跑。每个场景跑三次，人对照上表来判。
5. TST-S：IMPL-E。它会真的删文件，所以排在前面的用例都通过之后。
6. TST-T：IMPL-F 做完以后跑。

## Expected Pass Threshold

- 除了 TST-O、TST-P、TST-S、TST-AE，其余用例都是脚本和文字的检查，必须全部通过。
- TST-J、TST-L、TST-M、TST-U 到 TST-Z、TST-AH 到 TST-AK、TST-AM 到 TST-AS、TST-AU 不通过就是整体不通过：它们守的是“不误删”。
- TST-O、TST-P、TST-AE 是 agent 的行为，每个跑三次。TST-O 至少两次符合才算通过。TST-P 和 TST-AE 三次都必须符合：漏掉一条结论，或者 agent 替人删了文件，都找不回来。
- TST-S 由用户确认结果。
- “三次里对两次”是 agent 提的数字，用户还没有确认。

## Traceability

| PRD | Covered by |
|---|---|
| PRD-A | TST-A；TST-AC |
| PRD-B | TST-A；TST-E |
| PRD-C | TST-B；TST-C；TST-D；TST-F；TST-H；TST-X；TST-AA；TST-AB；TST-AG；TST-AN；TST-AO；TST-AP；TST-AQ；TST-AR；TST-AS |
| PRD-D | TST-E；TST-I |
| PRD-E | TST-O；TST-AD；TST-AT |
| PRD-F | TST-P；TST-Y；TST-AD |
| PRD-G | TST-G；TST-Q；TST-AF；TST-AI；TST-AL |
| PRD-H | TST-J；TST-K；TST-L；TST-M；TST-N；TST-U；TST-V；TST-W；TST-X；TST-Y；TST-AE；TST-AH；TST-AI；TST-AK；TST-AM；TST-AN；TST-AO；TST-AP；TST-AQ；TST-AR；TST-AS；TST-AU |
| PRD-I | TST-I；TST-T；TST-Z |
| PRD-J | TST-R |
| PRD-K | TST-S；TST-AC；TST-AG |
| PRD-L | TST-AJ；TST-AK；TST-AU |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-14 | 加“结果”一列；TST-S、TST-T 还没跑 |
| — | 2026-12-12 | 初版：TST-A 到 TST-T（ARD-A 到 ARD-I） |
| — | 2026-12-13 | 新增 TST-AJ、TST-AK：回收目录（ARD-J） |
| — | 2026-12-13 | 第二轮审查后：新增 TST-AH、TST-AI；TST-W 要核对跳过的原因；TST-AB 用假的 `gh`；执行一组预先填好“内容已读” |
| — | 2026-12-13 | 独立审查后：新增 TST-U 到 TST-AG；TST-H 改成同名文件都留；TST-Q 移到扫描一组；TST-O 改成由执行脚本裁剪 |
| — | 2026-12-26 | 新增 TST-AL：重复的两份里有一份已提交（PRD-G）；执行顺序也加上它 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 新增 TST-AM：有受保护块的文件不清理 |
| 0.3.0 | 2026-12-27 | TST-R：skill 的两处文字指向 `CLEANUP.md`，不再指向本 feature；改后重跑通过（design 的 DSGN-L，skill-factory 的 ARD-S） |
| 0.3.1 | 2026-12-27 | 按 ARD-EK（SDD 的决定）删减：Test Assets 里 TST-O、TST-P、TST-AE 的运行经过缩成最近一次结果和一个已知的弱点；用例和测试仓库的文件表没有动；按例外做（ARD-ED；这次改动是用户要求的） |
| 0.4.0 | 2026-12-28 | 新增 TST-AN、TST-AO、TST-AP：tracker 从哪里来，不能确定时拒绝（the-super-lab #147） |
| 0.5.0 | 2026-12-28 | TST-AO、TST-AP 加上审查找到的情况；新增 TST-AQ：不让联网时不问 GitHub（the-super-lab #147） |
| 0.6.0 | 2026-12-28 | 新增 TST-AR、TST-AS：留在本地的工单，写着另一个 tracker 的工作目录（the-super-lab #147） |
| 0.6.1 | 2026-12-28 | TST-AS：两份清单都拒绝；改正什么时候清单照常能用（the-super-lab #147） |
| 0.7.0 | 2027-01-02 | 新增 TST-AT，覆盖相邻文件、并发和替换失败 |
| 0.7.1 | 2027-01-02 | 记录锁竞争与系统加锁错误的模拟覆盖（#187） |
| 0.7.2 | 2027-01-02 | 新增 TST-AU，覆盖到期删除的确认清单和计数（the-super-lab #195） |
