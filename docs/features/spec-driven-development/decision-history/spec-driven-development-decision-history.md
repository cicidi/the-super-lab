---
feature: spec-driven-development
type: decision-history
state: final
final_date: 2026-09-25
health: active
owner: cicidi
last_verified: 2026-12-27
---

# Spec-Driven Development — Decision History

本文件记录这套方法里所有已经生效的决定。每条决定有一个编号，格式是 `ARD-` 加字母，例如 `ARD-A`、`ARD-BK`。编号一旦写下就不再改，也不再给别的决定用。

怎么读这份文件：

- **Decision Log** 是一张总表，一行一条决定，最新的在最上面。
- **Evidence Appendix** 按同样的顺序，逐条写这条决定的原因、放弃了哪些方案。
- 一条决定被新决定推翻时，旧行不删，而是用删除线划掉，后面链到新决定。除了研究类题目的 judgment-log 和它目录下的 evidence 文件（[ARD-CO](#ard-co)），整套 spec 只有这里使用删除线（[ARD-BM](#ard-bm)）。

术语见 [parent design 附录：术语表](../design/spec-driven-development-design.md#glossary)。

## Decision Log

| ID | Date | Decision |
|---|------|----------|
| ARD-EM | 2026-12-28 | 能由脚本做的事由脚本做：skill 里每次做法都一样的步骤换成命令，skill 只写什么时候运行、结果怎么处理；要判断的事留给模型，名字、原因和要不要做由人定，脚本缺了就停下 |
| ARD-EL | 2026-12-27 | 文档标准只写一份：规则写在 document-standard 的 `design/SPEC-STANDARD.md`，脚本把它原样复制进 skill，没有人改副本；中文 design 留编号、理由和放弃的方案 |
| ARD-EK | 2026-12-27 | 删减 SDD 的 spec：流水账和脚本内部的做法删掉，重复的话改成引用编号；准确第一，可读第二，字数最后 |
| ARD-EJ | 2026-12-27 | 模型写的、模型判的用例跑 3 次，至少 2 次通过算通过；一套这样的用例通过 85% 算整套通过；复核的 5 次 4 票、TST-V 每篇都要通过、干净范例的条件和机械用例不变 |
| ARD-EI | 2026-12-27 | 做 spec 的事都从 spec-write 开始：它先用最多三行说明现在在哪一步、这次做什么、做完以后是什么；提交前由它问要不要审查，用户同意就由它调用 spec-review |
| ARD-EH | 2026-12-27 | 做完的事留在正文，后面带状态标记；任务、用例、未决问题和决定各用已有的标记，不因为做完了就删掉 |
| ARD-EG | 2026-12-27 | design 的代码细节写到不读代码也能看懂设计为止：接口、数据模型和 schema、接口上的方法名、错误码、API 约定可以写；私有方法、类的层级、算法的正文、整段代码不写 |
| ARD-EF | 2026-12-27 | 一句话只写一处，别处引用：有编号的写编号，没编号的给 `REF` 加三个字母，后面带相对路径的链接；只在会放在一起的文件之间引用，spec 和 skill 之间各写一遍 |
| ARD-EE | 2026-12-27 | 流程图不算冗余：每个 skill 的 design 都画出每一步和每个分支，新旧一样；撤回 ARD-DY 的「分支复杂才画图」 |
| ARD-ED | 2026-12-27 | AI 认为需要一次超过 10 行或 200 字符的大改时，说明理由，申请例外；人同意后一次改完，记在 Change Log 里，不再为此记 ARD |
| ARD-EC | 2026-12-27 | 已经带理由定下的事，AI 有证据认为定错了，就请人再定一次（复议）；结果记在那条决定的附录里，同一个理由不问第二次 |
| ARD-EB | 2026-12-27 | 精简和「各解释一次」这两条规则管所有文字，不分新旧；旧文字审查到了照样报 |
| ARD-EA | 2026-12-27 | 脚本或 skill 读取的关键字，中文和英文都算对，新旧文档一样；新写时默认用英文；只有 `Blocking` 表头仍须用英文 |
| ARD-DZ | 2026-12-26 | 自己起的名字和照搬的行话，在每一篇用到它的文档里各解释一次；没有 parent 的 feature 不必有术语表 |
| ARD-DY | 2026-12-26 | 新写的 spec 要精简：四条规则；design 的必需章节由 13 个减到 5 个，其余没内容就不写（范围后来由 ARD-EB 改） |
| ~~ARD-DX~~ | 2026-12-26 | ~~脚本或 skill 读取的关键字，新写和改到的一律用英文；旧文档不迁移，只有 `Blocking` 表头例外~~ → [ARD-EA](#ard-ea) |
| ARD-DW | 2026-12-26 | spec-review 审干净的范例时，报出来的较重问题只要是真的就不算失败，误报才算 |
| ARD-DV | 2026-12-26 | 没解释的词，指读者要用到、但从文档、术语表和常识都查不到意思的词；编号、文件名、命令、品牌和一般编程词汇不算 |
| ARD-DU | 2026-12-26 | 脚本留在 `tools/`，随 plugin 安装，默认对着运行时所在的仓库工作；别的仓库的提交钩子由用户运行一条命令打开 |
| ARD-DO | 2026-12-26 | 决定写明依赖哪几条决定；被依赖的决定变了，脚本点名依赖它的每一条，只提醒，不拦提交 |
| ARD-DN | 2026-12-26 | 每篇文档的 Change Log 都有 Version 列，用三段版本号，按改动的性质升哪一段；文档一律叫 spec |
| ARD-DM | 2026-12-26 | 网站左侧目录打开页面时全部收起，读者点开才展开 |
| ARD-DL | 2026-12-26 | quality-automation 移到 SDD 下，改名 spec-checks；spec-write 和 spec-review 的契约搬到 skill-factory 下各自的 spec，skill 契约只留链接 |
| ARD-DK | 2026-12-25 | spec-review 验收：所有 MUST 标准都过就算 ACCEPTED；没过的 SHOULD、NICE 标准列在报告里，不挡验收 |
| ARD-DJ | 2026-12-25 | 未决问题清单放在入口 design 里，不放分篇；清单那张表的行不计入行数上限 |
| ARD-DI | 2026-12-25 | design 的 `## Flow` 一节里，Mermaid 流程图就是正文：这一节可以只有图 |
| ARD-DH | 2026-12-25 | 算行数上限时，Mermaid 流程图（flowchart）代码块里的行不计入；流程图可以直接画在 design 里 |
| ARD-DG | 2026-12-16 | 复核、生成 gold 和可读性判分改用 Claude Haiku（`claude-haiku-5-5`），经 `claude` CLI 调用，不需要另外的 API 密钥；不再用 DeepSeek |
| ARD-DF | 2026-12-16 | 新加的行为和每个 skill 都有开关，在 coworker dashboard 的 Flags 页开关；关掉的 skill 由 hook 拦下 |
| ARD-DE | 2026-12-14 | 只改任务状态和测试结果的提交，不用 `Spec-Review:` 一行；`Tracker:` 一行照样要有；只改 ARD-CY 和 ARD-CQ 各一句 |
| ARD-DD | 2026-12-14 | 会话开始时再给出固定信息：代码在哪、涉及谁、依赖什么、文档和最近的决定；笔记按仓库搜 |
| ARD-DC | 2026-12-14 | 交接要写还没做的、重要决定和原因、文件在哪、容易踩的坑；会话开始时由 hook 读，关闭时由 hook 补写 |
| ARD-DB | 2026-12-14 | 检出没有 feature 时，hook 拦住 Claude 改文件和提交，不再只提醒 |
| ARD-DA | 2026-12-13 | 网站部署到本机 `http://localhost:8099/specs/`，和 coworker dashboard 同一个网站，用 `/spec-publish`；不再用 GitHub Pages；取代 ARD-CD |
| ARD-CZ | 2026-12-13 | 改了行为、决定、任务或测试，design、impl-plan、test-plan 在同一个 PR 里一起改；test-plan 是交付的一部分 |
| ARD-CY | 2026-12-13 | impl-plan 的每个任务有一行状态，test-plan 的每个用例有一个结果；做完任务、跑完测试的 skill 负责写 |
| ARD-CX | 2026-12-13 | build 号只印在首页上，其他生成的页面不再印；只改 ARD-CN 的一句 |
| ARD-CW | 2026-12-12 | 新增 sub-feature spec-cleanup：`raw/` 和 `research/` 里超过三个月、没人引用的内容定期清理，人确认后才删 |
| ARD-CV | 2026-12-12 | academic-research-skills 只用于个人课题；工作课题不用，没有标明时按工作课题处理 |
| ARD-CU | 2026-12-12 | 新增第七种文档类型 `report`：写一件已经发生的事的起因、经过、结果，一个问题一个文件 |
| ARD-CT | 2026-12-07 | 进度和交接放在 feature 一层：所有项目共用私有 GitHub 仓库 `cicidi/agent-job-tracker` 做 tracker；spec-ticket 负责 tracker 读写和交接；有要定的事才用 wayfinder |
| ARD-CS | 2026-12-06 | 左侧目录每行同一字体、字号、字重，序号也一样；每行左边留同一列放展开符号，不展开的行留空 |
| ARD-CR | 2026-12-05 | 新决定只改旧决定里一两句时，不划掉旧决定：新决定写明改了哪一句，旧决定的附录加一行指向新决定 |
| ARD-CQ | 2026-12-05 | 提交前的两条规则由 git 钩子检查：改了 spec 文档要有地图，提交说明要有 `Spec-Review:` 一行 |
| ARD-CP | 2026-11-27 | 检查脚本和建站脚本随 skill 安装；别的仓库运行安装目录里的那一份，不再复制 |
| ARD-CO | 2026-11-27 | 研究类文档补六条规则：判断标「确认」、预测固定写到期日和判错条件、证据加「来源级别」、证据出错划掉重记、「支持的判断」可以不写、审查报告不进正文 |
| ARD-CN | 2026-11-26 | 每次生成给人看的页面都升版本号：spec 网站和 reader、spec-to-demo 的页面、发布的 Artifact 页面。HTML 用每个仓库自己的 build 号 |
| ARD-CM | 2026-11-26 | 研究类题目用另一套文档名：proposal、synthesis、judgment-log、monitoring-plan、verification，编号 RQ-、SYN-、KJ-、MON-、VER-；证据写进 evidence 辅助文件 |
| ARD-CL | 2026-11-24 | 划掉的 ARD 行一律保留；某篇超过行数上限要压缩时，先压缩已划掉的内容 |
| ARD-CK | 2026-11-24 | 每次运行 `build_spec_skills.py` 都把 parent PRD 的 `version` 末位加 1，再印进 `SKILL.md`；`--check` 不升版本 |
| ARD-CJ | 2026-11-24 | DeepSeek 复核跑 5 次，至少 4 次一致才算定论；Claude 再逐条核对没通过或有分歧的结论，记下同意还是不同意 |
| ARD-CI | 2026-11-24 | spec-review 除三份标准文件外，还读三份审查参考：`CONTENT-PRIORITY.md`、`AUTHORITY-BY-CONCERN.md`、`SPEC-SCOPE.md` |
| ARD-CH | 2026-11-24 | wayfinder 负责进度规则（pipeline design 的 PIPE-A-D、PIPE-A-E、PIPE-A-F、PIPE-H、PIPE-E-A），轻量改写后成为第三个交付物 |
| ARD-CG | 2026-11-24 | CLAUDE 层按顺序找：项目里有 `CLAUDE.local.md` 就写它，没有就写 `CLAUDE.md`，两个都没有就问用户要不要新建 |
| ARD-CF | 2026-11-24 | spec-write 改完 markdown 要告诉用户网页还没更新，问要不要重建；commit 前必须重建，提交的网页和 markdown 一致（TST-R） |
| ARD-CE | 2026-11-24 | 改动上限只管修改已有文件；新建一个文件不算在内 |
| ~~ARD-CD~~ | 2026-11-24 | ~~网站用 GitHub Pages 发布：推送 master 后由 GitHub Actions 从 markdown 重新生成并部署；每一页都要能从 `index.html` 点到~~ → [ARD-DA](#ard-da) |
| ~~ARD-CC~~ | 2026-11-24 | ~~parent PRD 的 `version` 是 spec bundle（整套 SDD spec）的版本；`tools/build_spec_skills.py` 把它印进四个 SDD `SKILL.md`，只标来源，不做迁移~~ → [ARD-CK](#ard-ck) |
| ARD-CB | 2026-11-20 | 网页离线可读指正文与已提交的 SVG 插图；字体与 Mermaid 可联网加载（reader PRD 的 PRD-O） |
| ARD-CA | 2026-11-20 | 插图用 diagram-design 画，SVG 与 citing md 同目录；全站配色与 diagram-design 默认一致；spec-review 查图文一致 |
| ARD-BZ | 2026-11-20 | 补记两次编号迁移：parent design 的 §4 到 §8 改为 DSGN-A 到 DSGN-E；reader design 里重号的 DSGN-N-H、DSGN-N-I 改为 DSGN-N-M、DSGN-N-N |
| ARD-BY | 2026-11-20 | reader PRD 的 PRD-L（全站样式统一）降为 NICE，和 reader design 的 DSGN-N-D 一致 |
| ~~ARD-BX~~ | 2026-11-20 | ~~交付物只有 spec-write 和 spec-review 两个 skill。它们读三份标准文件：SPEC-STANDARD.md、SPEC-PRESENTATION.md，以及讲 HTML 页面的 SPEC-HTML-STANDARD.md；标准文件不算交付物~~ → [ARD-CH](#ard-ch) |
| ARD-BW | 2026-11-20 | `raw/` 里的文件可以单独作为证据，即使其他读者打不开；链接检查不把指向 `raw/` 的链接算作死链 |
| ARD-BV | 2026-11-20 | 内容改动由 spec-write 做；格式类 MUST 可以由整理工具的 Lint 模式直接修，同样受 ARD-BP 的改动上限约束 |
| ~~ARD-BU~~ | 2026-11-20 | ~~feature 目录要等人在 Map 阶段确认后才建；Create 阶段只把暂定名记在 CLAUDE.local.md~~ → [ARD-CH](#ard-ch) |
| ~~ARD-BT~~ | 2026-11-20 | ~~重申 ARD-U、ARD-V 里仍然有效的部分：Map 阶段以访谈为主；进度在 feature 名字定之前记在 CLAUDE.local.md，定了以后记在 raw/state/；非软件难题留在本 PRD，用同样五篇文档~~ → [ARD-CH](#ard-ch) |
| ARD-BS | 2026-11-20 | 正文可以中英文混合，只要读着通顺；英文术语第一次出现时要解释，或者收进术语表。Problem Statement 可以保留作者原话，包括原来的编号标题（ARD-AW 的例外，ARD-AW 在本条重述） |
| ARD-BR | 2026-11-20 | pipeline design 的子条款改用字母：PIPE-A1 改为 PIPE-A-A，PIPE-E1 改为 PIPE-E-A，依此类推；pipeline design 里留新旧对照表 |
| ARD-BQ | 2026-11-20 | 六种文档都可以拆分篇；有分篇时必须有入口文件 `<f>-<type>.md`，入口链到各分篇 |
| ~~ARD-BP~~ | 2026-11-20 | ~~AI 每次改 docs/ 下的 .md，必须同时满足：不超过 10 行，并且不超过 200 字符；更大的改动拆成多次，或经人授权后一次大改~~ → [ARD-CE](#ard-ce) |
| ARD-BO | 2026-11-20 | 可读性是通过条件：由 LLM 扮演本科程序员，只读一篇文档和术语表，回答从该篇需求和规则条目里抽出的问题；答错太多，或有第一次出现时没解释的术语，这篇就不通过 |
| ARD-BN | 2026-11-20 | 规则分两级：MUST 是违反后 spec 会出错或丢信息的规则；NICE 是格式偏好。八条纯格式规则降为 NICE |
| ARD-BM | 2026-11-20 | 删除线只用在 decision-history。正文只写现行规则，并链到推翻旧说法的 ARD；正文的旧版本交给 git |
| ARD-BL | 2026-11-20 | 用来打分的 gold 是 iPhone 购买案例。这套 SDD spec 是写法样板，由 spec-review 审查，不用来打分 |
| ~~ARD-BK~~ | 2026-11-20 | ~~本次整理是人明确授权的大改：正文统一为中文，可以大段重写，术语表放在 parent design 附录；单次改动上限在这一批暂停~~ → [ARD-BS](#ard-bs) |
| ~~ARD-BJ~~ | 2026-11-18 | ~~gold spec 就是这套 spec-driven-development，iPhone gold/v1 不是 gold~~ → [ARD-BL](#ard-bl) |
| ARD-BI | 2026-11-18 | 左侧栏显示层级和序号：1 prd、2 decision-history、3 design、4 impl plan、5 test plan、6 how to、10 sub-feature |
| ~~ARD-BH~~ | 2026-11-18 | ~~交付物只有 spec-write 和 spec-review 两个 skill。两份标准文件是这两个 skill 要读的文档，不算交付物~~ → [ARD-BX](#ard-bx) |
| ARD-BG | 2026-11-07 | 全站只有一个网站，入口是 docs/book/html/index.html。进入一个 feature 后，左边是这个 feature 的目录，右边是正文 |
| ARD-BF | 2026-11-07 | spec 的 HTML 放在 docs/book/html/，目录结构和 docs/features/ 一样；markdown 留在 feature 目录 |
| ~~ARD-BE~~ | 2026-11-07 | ~~图只用来画文字说不清的流程，一个流程一张图~~ → [ARD-CA](#ard-ca) |
| ARD-BD | 2026-11-07 | 外部仓库的 gold 只记一份清单（commit 和应找出的问题），不把别人的 spec 原文复制进本仓库 |
| ARD-BC | 2026-11-07 | 引用一个未决问题时写的状态，必须和问题清单里的状态一致 |
| ARD-BB | 2026-11-07 | 问题清单里写的总数和各状态的数量，必须等于实际行数 |
| ARD-BA | 2026-11-07 | 手工维护的 HTML 更新记录，要覆盖 markdown Change Log 里的每个日期 |
| ARD-AZ | 2026-11-07 | 写成「§N」的链接要落在第 N 节或它的上下级；同一文档里的步骤范围不能重叠 |
| ARD-AY | 2026-11-07 | 如果问题清单的每一行都写了负责人和依据，design 可以链到清单，不必再抄一张子问题归属表 |
| ARD-AX | 2026-11-07 | Decision Log 可以多加一列 Ready；Status 列和 Supersedes 列仍然禁止 |
| ~~ARD-AW~~ | 2026-11-07 | ~~必需章节的标题用英文、不编号；专门写有序步骤的章节可以编号~~ → [ARD-BS](#ard-bs) |
| ARD-AV | 2026-11-07 | design 拆成多篇时，13 个必需章节只要求写在入口文件；其他分篇链回入口，只写自己那部分 |
| ARD-AU | 2026-11-07 | 本地翻译副本不提交；副本开头写明以原文为准 |
| ARD-AT | 2026-11-07 | 每个 IMPL 任务写明完成标准；先做读的一侧，再做写的一侧；对方接口还没上线时写一个 mock |
| ARD-AS | 2026-11-07 | 正文推翻旧说法时，链到新的 ARD；删除线只留给 decision-history；错别字可以直接改 |
| ARD-AR | 2026-11-07 | 不变量写成表格，不写成口号 |
| ARD-AQ | 2026-11-07 | design 或 impl-plan 里引用「文件:行号」时，写明是哪个 commit 的 |
| ARD-AP | 2026-11-07 | 编号迁移时保留新旧对照表；标题改名时保留旧锚点 |
| ARD-AO | 2026-11-07 | 每个 feature 只有一份未决问题清单，其他文档链过去；条目编号是 QUES 加字母，写明问题、目前答案、负责人 |
| ARD-AN | 2026-11-07 | 决定的就绪程度可以写在决定正文里；同一行可以原地修订；未决事项按负责人分组 |
| ARD-AM | 2026-11-07 | 步骤编号表示位置，不是永久编号；impl 和 test 引用同一个步骤范围 |
| ARD-AL | 2026-11-07 | frontmatter 可选字段 audience 只能是 internal 或 external |
| ARD-AK | 2026-11-07 | markdown 是全文。手工维护的 HTML 记录源文件和它的 sha256，不一致就算过期；脚本生成的 HTML 直接重新生成 |
| ARD-AJ | 2026-11-07 | 入口 skill 是 spec-write 和 spec-review；标准写在 SPEC-STANDARD.md 和 SPEC-PRESENTATION.md；spec-organize 和 spec-pipeline 不再是入口 |
| ARD-AI | 2026-11-04 | 那一次的 spec 合并是人明确授权的大改，那一批允许超过 10 行的改动 |
| ~~ARD-AH~~ | 2026-11-04 | ~~给人读的 reader 是唯一的 HTML 交付物；旧的摘要 HTML 删除~~ → [ARD-BG](#ard-bg) |
| ARD-AG | 2026-11-04 | 是否收敛由规则自动判断（pipeline design 的 PIPE-E-A 到 PIPE-E-C）：每个未决事项都标明是否阻塞；AI 不能自己宣布「已经够稳」 |
| ~~ARD-AF~~ | 2026-11-04 | ~~故意不定义的事项：失败处理、skill 和 spec 的版本管理、信息来源可信度分级、数据清理；不迁移旧文档~~ → [ARD-CC](#ard-cc) |
| ARD-AE | 2026-11-04 | 非软件问题也用同样的五篇文档；design 里写子问题归属表；结论必须有依据，查不到写 UNKNOWN |
| ~~ARD-AD~~ | 2026-11-04 | ~~评测用 deepseek-flash 独立跑 3 次；gold 由案例、版本、范例、标注四部分组成；跑分结果和报告不提交；四个非软件例子写进 skill 正文，不在本仓库建 gold~~ → [ARD-CJ](#ard-cj) |
| ARD-AC | 2026-11-04 | PRD 的必需章节去掉非功能需求；编号在「feature 加文档类型」内唯一，跨 feature 引用写成 feature/编号；how-to 暂不检查 |
| ~~ARD-AB~~ | 2026-11-04 | ~~交付物是四个 skill：spec-pipeline、spec-organize、spec-review、spec-write~~ → [ARD-AJ](#ard-aj) |
| ARD-AA | 2026-11-04 | 多人的决定互相冲突时，以 decision-history 里时间较晚的为准；看不出先后就问用户；AI 不猜 |
| ARD-Z | 2026-11-04 | PRD 写清限制、偏好、时间、资源、工具五项（没有的写 not apply），并且 design 和 decision-history 都已存在，才能进入下游 |
| ARD-Y | 2026-11-04 | 拆分问题时，AI 给出几种拆法；一个人 20 小时内能搞清楚的算一个 feature spec，超过就拆；估算和判断都由 AI 做 |
| ARD-X | 2026-11-04 | 执行只做到 mock：mock MCP 客户端调用 mock 服务器，打印出调用记录就算成功；不真下单、不真订票 |
| ARD-W | 2026-11-04 | 可读性由 LLM 扮演本科程序员来判断，它读懂了才算通过 |
| ~~ARD-V~~ | 2026-11-04 | ~~非软件难题留在本 PRD，用同样五篇文档，并建四个 gold 例子~~ → [ARD-AD](#ard-ad) |
| ~~ARD-U~~ | 2026-11-03 | ~~交付物是 spec-pipeline 编排 skill；Map 阶段以访谈为主；state 先记在 CLAUDE.local，再记到 raw/state/~~ → [ARD-AJ](#ard-aj) |
| ARD-T | 2026-11-03 | wayfinder-import 不是 SDD 的 sub-feature，它在 features/wayfinder-import/ 下的目录删除 |
| ARD-S | 2026-11-03 | gold 集合可以增长，并且有版本号；分数只在同一版本内比较 |
| ARD-R | 2026-11-03 | 评测有两个分数：MUST 合规分必须满分；对标 gold 的分数不能比上一次低 |
| ARD-Q | 2026-11-03 | 测试放在 skills/<skill>/tests/；跨 skill 的检查器、gold、报告放在 spec-organize 下 |
| ARD-P | 2026-11-03 | spec-review 也要找出机械规则的违反；它只给修改建议，不直接改 |
| ~~ARD-O~~ | 2026-11-03 | ~~skill 是 spec-organize（主）、spec-review、spec-write；标准文件是 spec-organize/SPEC-STANDARD.md~~ → [ARD-AB](#ard-ab) |
| ARD-N | 2026-10-30 | 产品级成功指标的测量方法和基线延后，记在 PRD-G |
| ~~ARD-M~~ | 2026-10-30 | ~~多人决定以谁为准延后，记在 PRD-F~~ → [ARD-AA](#ard-aa) |
| ARD-L | 2026-10-30 | 盲区由现有 skill 来发现，不另造新机制 |
| ~~ARD-K~~ | 2026-10-30 | ~~AI 每次改 docs/ 下的 .md，不超过 10 行或 200 字符；更大的改动拆成多次~~ → [ARD-BP](#ard-bp) |
| ARD-J | 2026-10-30 | 五种必需的文档，外加一种可选的 how-to；how-to 不是每个 feature 都要写 |
| ARD-I | 2026-09-25 | 当时这个 feature 有两份 spec 文档，是对「每种类型一份」规则的有意例外（已成历史，见 ARD-T） |
| ARD-H | 2026-09-25 | 内容分四个优先级；L1 永远不删 |
| ARD-G | 2026-09-25 | design 分篇用名词命名，impl-plan 分篇用「序号加阶段」命名 |
| ~~ARD-F~~ | 2026-09-25 | ~~一个 feature 目录可以有多份 design 或 impl-plan~~ → [ARD-BQ](#ard-bq) |
| ARD-E | 2026-09-25 | design 和 impl-plan 最多 1,000 行；decision-history 不设上限 |
| ARD-D | 2026-09-25 | 文档健康状况的字段叫 health，不叫 status |
| ARD-C | 2026-09-25 | 细节写在 skill 目录里的其他文件，不全部塞进 SKILL.md |
| ARD-B | 2026-09-25 | 标准放在已有的 skill 里（当时叫 doc-organize，后改名 spec-organize，见 ARD-O），不新建 skill |
| ARD-A | 2026-09-25 | 按关注点分权威，取代「全局只有一个真相来源」 |

## Evidence Appendix

<a id="ard-em"></a>

### ARD-EM — 能由脚本做的事由脚本做

**Depends on:** [ARD-DU](#ard-du), [ARD-CT](#ard-ct), [ARD-ED](#ard-ed), [ARD-BN](#ard-bn)

**原因。** 用户 2026-12-27 说：「另外sdd skill 里面能用代码做的部分都用代码做」，又说：「skill 也太长了, 这么长的skill 没法用啊」。当天数过，做 spec 要用的 10 个 skill 一共约 37,000 个英文词，其中很多在教固定的步骤：编号怎么取，版本号怎么加，工单怎么认领，交接要写哪几项。模型照着文字做这些会漏：12-25 以来关掉的 98 张工单和 brief（地图里一个要定的问题）里，30 张还留着「有人在做」的标签；86 条交接里只有 33 条写全。脚本每次做得一样，skill 里也不用再写一遍。

**证据。** 逐条清单在 `raw/research/2026-12-27-code-first/`：`list.md` 是核对后的清单，`plan.md` 是更早的计划，三份 `inventory-*.md` 是每个 skill 里能换成脚本的步骤。

**规则。**

- 一个步骤每次做法都一样，对不对也能由程序判断，就由脚本做。skill 只写什么时候运行哪条命令，结果怎么处理。
- 要判断的事留给模型，要由人定的事留给人，见下表。脚本缺了这些内容就停下，说明缺什么，不代填。
- 顺序是：先改 spec，再写脚本和测试，在真的环境里跑通，最后才删 skill 里的文字。没跑通之前，那段文字不删。

| 谁来做 | 哪些事 |
|---|---|
| 脚本 | 建文件、取编号、写链接、算版本号、填日期和状态；认领、完成、建工单、交接的格式；查格式、数条数、比较网页 |
| 模型 | 写什么内容；两句话是不是同一个意思；读的人看不看得懂；一个问题有多严重；这次改动算哪一种；design 写得够不够开始做；测试是不是真的跑过 |
| 人 | feature 叫什么名字；要不要记一条决定，原因和放弃的方案是什么；旧决定变了，靠它成立的决定是保留、改还是作废；提交前要不要审查；工单清单能不能开；一次改动能不能超过上限 |

**命令写在哪里。** 每条命令只在一篇里写全，分工见 parent design 的 [DSGN-D](../design/spec-driven-development-design.md#dsgn-d)。

**放弃的方案。**

- 加一个钩子，数每次改动的大小，超过上限就拦下。钩子只看得到用 Edit 和 Write 工具做的改动，看不到用 shell 命令改的文件，而用命令改 spec 很常见：12-13 以来有 975 条命令提到 spec 文档并写了文件，抽查 14 条，9 条确实改了 spec（`list.md`）。拦得越严，模型越可能改用命令，那样更看不到。上限仍由 skill 的文字规定（[ARD-ED](#ard-ed)）。
- 做成一条大命令，用参数选做什么。写文件、管 tracker 和检查是三件事，用的时候不一样，需要的东西也不一样：只有管 tracker 的要用 `gh`。合在一起，改一处就要重测全部。
- 让脚本替人做决定，例如自己起名字、写原因、定严重程度。这些没有固定答案；脚本填进去的原因，读的人会以为是用户说的。
- 只把 skill 的文字改短，不写脚本。步骤还是要模型自己记，照样会漏。
- 给 Jira、发布网站和验收报告也各写一个脚本。本机没有 Jira，写了没法测；发布网站的 skill 两周里只用过 5 次；验收报告用得多不多没有数过，先不做。

**代价。** 多了要维护和测试的代码；标准里的格式一改，脚本要在同一个 PR 里改。步骤不在 skill 的文字里了，出错时模型只能靠脚本打印的说明，所以每条拒绝都要写明原因和怎么修。

**skill 怎么跟上。** 2026-12-28 skill 已经改成调用这些脚本（[IMPL-BU](../impl-plan/spec-driven-development-impl-plan.md#impl-bu--skill-改用脚本)）。用缩短后的 skill 跑过评测，每一项都不比缩短之前差（SDD test-plan 的 TST-E、TST-F、TST-H、TST-I），已经合并（PR #128）。

**谁定的。** 用户 2026-12-27 定的是上面引的两句话；2026-12-28 用户放行了剩下的全部工作，不用再逐项批准。

agent 定的，用户还没看过：

- 上面三条规则的写法、谁做什么的分工表和放弃的方案，包括不做数改动大小的钩子。
- 分成 `tools/spec.py`、`tools/sdd_tracker.py` 和对三个已有工具的扩充；命令和参数的名字。
- `spec.py` 写在 document-standard 的 DSGN-P，不写在 parent design 或 skill 契约里：它写的格式都是那一篇定的。`build_sdd_site.py --check` 写在 spec-checks 的 DSGN-Z，因为它只查不写。
- 哪些检查算问题、哪些只提醒（spec-checks 的 [DSGN-D](../features/spec-checks/design/spec-checks-design-rules.md#dsgn-d--哪些检查对哪个目标运行)）。需求没有测试用例只提醒，因为标准没有这条规则。
- `--ready` 遇到写着 `UNKNOWN` 的资源项只列出来，不算缺。开工单的命令只看有没有阻塞的问题，不查那五项。
- `spec.py`：建文档时名字太像就拒绝，要加 `--clash-accepted` 才继续；10 行、200 字符的上限也管 `log`、`mark` 和 `decide`；问题标成已定时，Blocking 一起改成 `no`；INDEX 只更新，不重建；分拣表和审查报告没有被 git 忽略时，写进本机的 `.git/info/exclude`。
- `sdd_tracker.py` 里 agent 定的，见 spec-ticket 的[决定记录](../../skill-factory/features/spec-ticket/decision-history/spec-ticket-decision-history.md) ARD-Y。
- 新增 PRD-AJ，把用户的要求写成一条需求。

skill 改用脚本时（IMPL-BU），agent 又定了下面几条，用户也还没看过：

- tracker 的脚本不在或者不能运行时，告诉用户并停下，不手工改 tracker；Jira 没有脚本，照 spec-ticket 的 `JIRA.md` 手工做。`spec.py` 不在时可以照 `SPEC-STANDARD.md` 手工写，因为写错了检查脚本和审查还能发现。
- spec-write 不再每次把 `SPEC-STANDARD.md` 整份读完，改成按这次的工作查表读几节，拿不准才读整份。
- wayfinder 删掉安装时四个接口的设置，要换 skill 就写在地图的 Notes 里（wayfinder design 的 QUES-K，等用户确认）。
- 不是 SDD 的 GitHub 仓库里，wayfinder 认领时也由脚本加标签和评论，不再把 issue 指派给自己。
- spec-pipeline 只剩一页指路，七个方法文件删掉；它们的内容已经在 pipeline design、wayfinder、spec-write 和 spec-ticket 里。
- spec-review 的验收部分搬到 `ACCEPTANCE.md`，验收时才读；审一个 parent feature 时总是分几个审查者一起审。
- gold 评测里的模型不能用工具，所以提示词里附上 `spec.py new` 会写出的模板（spec-checks 的 DSGN-K）。

<a id="ard-el"></a>

### ARD-EL — 文档标准只写一份

**Depends on:** [ARD-EF](#ard-ef), [ARD-EK](#ard-ek), [ARD-AJ](#ard-aj), [ARD-BN](#ard-bn), skill-factory/ARD-S

**原因。** 同一套规则原来有两份：document-standard 的 design（中文）和 `skills/spec-organize/SPEC-STANDARD.md`（英文摘要），两份都靠手改。用户 2026-12-27 说：「SPEC-STANDARD 维护一套」，又说：「spec standard 这个规则其实就一份就够了。然后的话，skill 的话是 copy 这一份过来」。同一天逐条对照，两份大多一样，也找到几处说法不同：可读性的读者有没有术语表，划掉的内容能不能压缩，L1 里有没有「约束」，网页在提交前还是推送前重新生成。

**规则。**

- 规则的准确说法只写在一个文件里：document-standard 的 `design/` 目录下的英文 [SPEC-STANDARD.md](../features/document-standard/design/SPEC-STANDARD.md)。
- `tools/build_spec_skills.py` 把它原样复制成 `skills/spec-organize/SPEC-STANDARD.md`。两份一个字节都不差。没有人改 skill 里的那一份。
- 两份不一样时，`build_spec_skills.py --check` 失败，机械闸门和 CI 都会跑它。提交前的钩子 `pre-commit` 另外比对这次要提交的两份，不一样就不让提交。
- 改了一条规则，在 `document-standard-design.md` 的 Change Log 加一行；`SPEC-STANDARD.md` 自己没有 Change Log。
- 这个文件自己就完整：不链到别的文件，所以放在哪个目录里都能用。
- `document-standard-design.md` 留着编号、标题、来源、理由、放弃的方案和帮人看懂的表；准确的条件和取值链到 `SPEC-STANDARD.md`。两边说法不一样时，以 `SPEC-STANDARD.md` 为准。

**放弃的方案。**

- 以中文 design 为准，英文摘要继续手改：就是现在的做法，两份已经说得不一样。
- 由脚本或模型把中文翻成英文：每次结果可能不同，没法比对，规则会在翻译里变。
- skill 直接读 `docs/` 里的那一份：spec 和 skill 以后不在一处，文件一搬走规则就拿不到（skill-factory 的 ARD-S）。
- 在复制出来的文件开头加一句「这是副本」：两份就不能逐字节比对。改为在原文开头写明哪一份能改，这句话在两处都成立。
- 把整篇中文 design 换成英文文件：会丢掉理由和放弃的方案。

**改了哪几句。** [ARD-EF](#ard-ef) 的「spec 和 skill 之间各写一遍」加一个例外：两边都要用整个文件时，写在 spec 里，由脚本复制。[ARD-AJ](#ard-aj) 的「写在 `skills/spec-organize/SPEC-STANDARD.md`」改成写在 spec 里，skill 里的是副本。[ARD-CI](#ard-ci) 放弃过「并进 SPEC-STANDARD.md」；现在哪类事实以谁为准的表和 L1 到 L4 的定义写进了标准，三份审查参考照旧。[ARD-EG](#ard-eg) 和 [ARD-EH](#ard-eh) 说的两处写法，现在是一处。[ARD-H](#ard-h) 的 L1 加了几项，放弃的方案在删减时多一个例外，见下面 agent 定的几条。

**MUST 清单的编号对照（[ARD-AP](#ard-ap)）。** 清单里有 46 条出自 `document-standard-design.md`，其中 40 条换了出处和文字，编号不变。另外 6 条是 DSGN-M 里重复别处的一行，规则都还在，编号停用，不再给别的规则用：

| 停用的编号 | 原来的一行 | 规则现在在哪一条 |
|---|---|---|
| MUST-X | DSGN-A 契约全部满足，包括编号永不改 | MUST-Q（编号永不改）和各节自己的条目 |
| MUST-AE | 新名字已经检查过撞车 | MUST-W |
| MUST-AF | 正文改动遵守「改已有正文」 | MUST-U |
| MUST-AI | 翻译副本不提交；留对照表和旧锚点；每条 ARD 都有说明 | MUST-F、MUST-R、MUST-V |
| MUST-BB | 图不写正文没有的事实 | MUST-BA |
| MUST-BJ | DSGN-E 里标了 MUST 的条目都满足 | MUST-CC、MUST-L、MUST-BR、MUST-N 和 DSGN-E 的其他条目 |

document-standard-design 里带 MUST 的句子因此变少，它们搬进了 `SPEC-STANDARD.md`，不是删掉。

**还有两份的。** 这次只管 document-standard 的规则。研究类题目的规则由 [IMPL-BP](../impl-plan/spec-driven-development-impl-plan.md#impl-bp--研究类的规则也只写一份) 照同样的办法做：准确说法只写在 `SPEC-STANDARD.md` 的 Research topics 一节，`research-standard-design.md` 留理由、例子和对应关系。另外几处的出处仍是别的 design：子问题归属、资源五项、什么问题挡住 Downstream 在 pipeline design；一次改动的大小、什么时候加一条决定、计划要包含 CLAUDE 层在 parent design。`SPEC-PRESENTATION.md` 和 `SPEC-HTML-STANDARD.md` 也仍是手写的摘要。

**代价。** 规则的准确说法只有英文；读中文 design 的人要多点一次链接。

**谁定的。** 用户 2026-12-27 定的：标准只维护一份，skill 用的那一份是复制过去的。

agent 定的，用户还没看过：

- 这一份用英文，放在 document-standard 的 `design/` 目录，由已有的 build 脚本复制，不另写脚本。
- 中文 design 留什么、换成链接的是什么。
- 两份说法不一样的几处按哪一份：读者有术语表（[ARD-BO](#ard-bo)）；划掉的内容留着，要压缩时先压它（[ARD-CL](#ard-cl)）；L1 包括约束（[ARD-H](#ard-h)）；提交前重新生成网页（[ARD-CF](#ard-cf)）；只有有预测的研究才要 verification（research-standard 的 DSGN-I）。
- 停用 6 个重复的 MUST 编号，不把它们挂到别的文字上。
- 本地的 `report` 照样写 frontmatter；原来 DSGN-C 笼统地说不提交的文件都不需要。
- 辅助文件（被 feature 文档引用、自己没有 `type:` 的文件）不需要 Change Log，改动记在引用它的文档里。`SPEC-STANDARD.md` 就是这样的文件；原来没有写明这一点。
- 两个没定的问题记进 document-standard 的 [Open Questions](../features/document-standard/design/document-standard-design.md#open-questions)（QUES-K、QUES-L），不在这里定。
- 不在任何别处写着的被放弃方案，删减时也留着；L1 加上原来只在 `CONTENT-PRIORITY.md` 里写着的几项：需求、业务规则、状态变化、和外部的交互、授权和权限规则、迁移约束，还有明确写出的性能保证。
- 「说法变了就起一个新编号」只管决定。需求、规则小节、任务和用例原地改写，编号不变：标准的另外两条（正文直接改写；用例变了就改回 `not run`）本来就这样要求。
- 去掉「子条款的编号只在本篇内使用」：`PIPE-E-A` 这样的编号早就被别的文档引用。

<a id="ard-ek"></a>

### ARD-EK — 删减 SDD 的 spec

**Depends on:** [ARD-DY](#ard-dy), [ARD-EB](#ard-eb), [ARD-EE](#ard-ee), [ARD-EF](#ard-ef), [ARD-EG](#ard-eg), [ARD-EH](#ard-eh), [ARD-H](#ard-h)

**原因。** 用户 2026-12-27 说：「sdd 写成这样 人怎么看」。当天不算 decision-history 和 Change Log，SDD 的 spec 约有 105,000 个汉字。查下来，多出来的主要是三种：测试和任务的流水账，脚本内部怎么运作，同一件事在几篇里各说一遍。

**证据。** 逐条清单在 `raw/research/2026-12-27-trim/`：`list.md` 是全部提议，`approved.json` 是用户同意的那些。

**规则。** 准确第一，可读第二，字数最后。为了少写字而变得不准确或不好读，就不删。

| 怎么处理 | 哪些内容 |
|---|---|
| 删 | 流水账：第几次运行、报了几条、当时改了哪些文件。做完的条目、它的标记和最近一次结果留着（[ARD-EH](#ard-eh)） |
| 删 | 脚本内部怎么运作，看代码就知道的。命令、参数、数据格式、错误码和设下的规则留着（[ARD-EG](#ard-eg)） |
| 改成引用编号 | 同一套 spec 里别处已经写全的话（[ARD-EF](#ard-ef)） |
| 不动 | 流程图（[ARD-EE](#ard-ee)）；帮助理解的例子；理由和放弃的方案；测试用例的步骤，尤其是手工做的；隐私规则和填表要求；写给 AI 读的内容，例如 INDEX 和 book 一节 |
| 不动 | 绕口但准确的句子。用户说「改短了不好读」 |

**规则没有少。** 下面两篇里少了几句提到 MUST 或「必须」的话，都是说明和流水账，不是规则：`document-standard-design.md` 和 `spec-driven-development-impl-plan.md`。

**放弃的方案。** 全部按清单删，约剩 47,000 个汉字：会丢掉手工测试的步骤、只在一处写过的理由和一条隐私规则。

**谁定的。** 上表每一行都是用户 2026-12-27 逐项说的。哪一段属于哪一行，是 agent 判的。

**Dependency review:** ARD-EH、ARD-EG、ARD-EF、ARD-CI 2026-12-28 keep: 这四条只改了规则写在哪一处，删减的原则没有变（agent 判的，用户还没看过）。

**Dependency review:** ARD-H 2026-12-28 keep: 这次只给 L1 加了几项、给放弃的方案加了一个删减例外，L1 永远不删和删减的顺序没有变；本条的删减照旧（agent 判的，用户还没看过）。

<a id="ard-ej"></a>

### ARD-EJ — 模型判的用例跑 3 次，整套过 85%

**Depends on:** [ARD-CJ](#ard-cj), [ARD-R](#ard-r), [ARD-BO](#ard-bo), [ARD-DW](#ard-dw)

**原因。** 由 Claude Haiku 写、由它判的用例，结果带运气。TST-F 的「中途改主意」同一个输入生成三次，通过票是 0 票、4 票、3 票（test-plan 的 TST-F）。以前跑用例的各个脚本（执行器）各算各的：语义案例默认只跑一次，有一次没找到整套就失败；TST-F 每种输入只生成一次；只有 TST-V 写了「3 次里 2 次」。用户 2026-12-27 先说（会话 3dad7f41）：Haiku 判的测试靠运气，没过的可以再试，「一般来说，只要通过率90%或者85%，然后比如说3次重试，通过率超过80%就可以」。agent 随后提出：「每个案例跑 3 次，过 2 次算过；整套过 85% 算过」。用户 2026-12-27 答：「可以」。这两段话没有记在仓库的文件里，出处是那次会话。

**证据。** 调查记录 `raw/research/2026-12-27-decisions/retry-rule.md`：哪些执行器调用模型，各自跑几次、怎样算通过，哪些测试钉住了现在的写法，逐处列出。

**规则。** 现行写法见 test-plan 的 [REF-AZT](../test-plan/spec-driven-development-test-plan.md#ref-azt)。定下的是两句：每个用例跑 3 次，过 2 次算过；整套过 85% 算过。

**谁用它。** TST-H 的语义案例，TST-F 的每种输入，TST-I 数一条建议对不对，TST-V 的每篇文档。TST-V 本来就是 3 次里 2 次，现在改成引用这一条。

**没有变的。** 四处，各有一个理由：

- 复核（TST-L；push 前自动运行的 git 钩子重跑的也是它）仍是 5 次里至少 4 次一致，每条 MUST 规则都要通过。[ARD-CJ](#ard-cj) 把 3 次改成 5 次，正是因为 3 次出过 2 比 1 的翻转；分数 1 必须满分（[ARD-R](#ard-r)）。
- TST-V 仍然每篇都要通过，不用 85%：读不懂的那一篇不算交付（PRD-M，[ARD-BO](#ard-bo)）。
- TST-H 的干净范例当时没有改；2026-12-28 用户定成三轮里至少两轮没有误报（[ARD-DW](#ard-dw)）。
- 机械用例由脚本判，没有模型，同样的输入每次结果一样，仍要全部通过。

**代价。** 模型调用变多。语义案例有 7 个，从 7 次审查加 7 次判分，变成各 21 次。TST-F 有四种输入，生成从 4 次变成 12 次（每次最多再交回去改两轮），判分从 20 票变成 60 票。一个三次都没过的用例，在整套过了 85% 时挡不住整套，所以规则写明没通过的用例照样写进结果。

**放弃的方案。** 没过才重跑：通过的那一次也可能是运气，所以每个用例都跑满 3 次。复核也改成 3 次里 2 次、整套 85%：见「没有变的」。TST-V 整套也用 85%：记下的 15 篇里过了 14 篇，会由失败变成通过，而没过的那一篇三次都报同一个词，不是运气（test-plan 的 TST-V）。

**谁定的。** 用户 2026-12-27 同意的是这一句：「每个案例跑 3 次，过 2 次算过；整套过 85% 算过」。

agent 定的，用户还没看过：

- 规则只写一处，在 test-plan 的 Scoring 一节；用它的用例各自写明。
- 用它的是上面四个。TST-I 只按它数一条建议对不对，不用 85%，因为 TST-I 是和上一次比。
- 不变的几处和各自的理由（TST-H 的干净范例除外，见上面）。TST-S、TST-P 判的是固定的文字，没有重新生成这一步，仍按复核的票数算，每一项都要通过。
- 一次运行出错算这一次没通过；少于 3 次是试跑，不算结果；执行器的次数改成别的数时，要三分之二的运行通过，向上取整。
- 少于 7 个用例时 85% 就是全部通过，所以 TST-F 的四种输入仍要全部通过。
- TST-I、TST-BJ、TST-BK 的判法变了，结果改回未跑。
- research 和 spec-cleanup 两份 test-plan 里由人判的「三次里对两次」，这次不改，那里仍写着用户还没有确认。

**Dependency review:** ARD-DW 2026-12-28 change: 「没有变的」里 TST-H 一条改成新条件

<a id="ard-ei"></a>

### ARD-EI — 做 spec 的事从 spec-write 开始

**Depends on:** [ARD-AJ](#ard-aj), [ARD-CH](#ard-ch), [ARD-CQ](#ard-cq), [ARD-CT](#ard-ct), [ARD-DB](#ard-db), [ARD-DE](#ard-de)

**原因。** 新用户不知道先叫哪一个 skill。SDD 的 skill 表（`skills/SDD-DELIVERABLES.md`）列了十行，README 的 skill 表没有一句说从哪里开始。[ARD-AJ](#ard-aj) 留了两个入口，wayfinder 的 description 又写着每件 spec 的事都用它。用户 2026-12-27 说（会话 3dad7f41）：「新用户上手的skill spec write 自己能不能承担? 就是开始就是spec write . 甚至spec write 可以调用spec review 的skill , 如果已经到了review 的阶段」。

**证据。** 调查记录 `raw/research/2026-12-27-decisions/spec-write-entry.md`：spec-write 一开始做什么，现在谁在提交前问要不要审查，一个 skill 能不能调用另一个，哪些测试钉住了现在的写法，逐处列出。

**规则。** 做 spec 的事从 spec-write 开始，不用先知道别的 skill。它动笔前先用最多三行告诉用户：现在在哪一步，这次它做什么，做完以后是什么。说完就接着做，不等用户回话。几种情况各怎么走，见 [spec-write design](../../skill-factory/features/spec-write/design/spec-write-design.md) 的 DSGN-G。提交前由 spec-write 问要不要跑 spec-review；用户说要，它就在同一个会话里自己调用 spec-review。用户在别的时候要求审查，它直接调用，不再问。spec-review 仍然可以单独叫。

**没有变的。** 提交前仍然先问：pipeline design 的 PIPE-A-D 原文没有改，用户说不跑怎么记、git 钩子怎么查也没有改（[ARD-CQ](#ard-cq)）。只改进度标记的提交仍然不用问（[ARD-DE](#ard-de)）。地图、回顾和交接仍归 wayfinder 和 spec-ticket（[ARD-CT](#ard-ct)）。检出没有 feature 时怎么补，仍按 [ARD-DB](#ard-db)。

**改了哪几句。** [ARD-AJ](#ard-aj) 的「使用者从 spec-write 和 spec-review 进入」：起点只有 spec-write 一个，spec-review 仍可单独叫。[ARD-CH](#ard-ch) 的「提交前问要不要跑 spec-review」：问的人从 wayfinder 改成 spec-write。两条都不划掉，各加一行「后来的修改」（[ARD-CR](#ard-cr)）。PRD-J 和 pipeline design 里写着「由 wayfinder 询问」的句子跟着改。

**代价。** spec-write 的正文多一步。写和审在同一个会话里，审的时候写的想法还在上下文里。spec-review 审母 spec 和 skill 契约时派两个互不通气的审查者，审别的文档时只做快速检查（`skills/spec-review/SKILL.md` 的 Branch A）。

**放弃的方案。** 另写一页起步说明，或者另加一个只管分流的 skill：都多一样东西要维护，用户问的是 spec-write 自己能不能承担。到了审查这一步不问就跑：PIPE-A-D 是一条写着「询问」的 MUST，而且每次改母 spec 都会启动一次两个审查者的完整审查。

**谁定的。** 用户 2026-12-27 定的：新用户从 spec-write 开始；到了审查这一步，spec-write 可以调用 spec-review。

agent 定的，用户还没看过：

- 开头的说明最多三行，分五种情况：还没有 feature；手里有材料、还没有文档；有草稿；要改已有的文档；写完了等审查。说完不等回话。
- 「调用」是先问、再跑：提交前照 PIPE-A-D 问，用户同意才调用；用户自己要求审查时直接调用。PIPE-A-D 的原文、提交钩子和它们的测试都不改。
- 手里有材料、还没有文档时，spec-write 也用 Skill 工具调用 spec-ingest 来分拣；用户的话里只说了调用 spec-review。
- 用 Skill 工具（agent 用来加载另一个 skill 的工具）调用，在同一个会话里，不另开一个没看过写作过程的 agent。
- spec-write 的 description 写上「做 spec 的事从这里开始」。
- impl-plan 审查并提交以后，spec-write 只告诉用户下一步是 spec-ticket，不自己运行。
- wayfinder 的 description 和正文这次不改：description 仍写着每件 spec 的事都用它，正文仍有提交前问审查这一条。改不改留给用户定。
- 仓库里第一个 feature 目录由谁建（spec-write 自己建，还是 walter-worker 的 feature create 命令），这次不改，留给用户定（`raw/review/2026-12-27-drift-triage.md` 的 D-104）。

**Dependency review:** ARD-AJ 2026-12-28 keep: 只改了标准写在哪个目录，spec-write 仍是入口，仍读 skill 里的那一份（agent 判的，用户还没看过）。

<a id="ard-eh"></a>

### ARD-EH — 做完的事留在正文，带状态标记

**Depends on:** [ARD-CY](#ard-cy), [ARD-AO](#ard-ao), [ARD-BC](#ard-bc), [ARD-CR](#ard-cr), [ARD-AX](#ard-ax), [ARD-DY](#ard-dy), [ARD-EB](#ard-eb), [ARD-H](#ard-h)

**原因。** 用户 2026-12-27 说（口述）：「做完的事情要留在正文,后面加上一个状态标签」。转写稿上开头是「昨晚的事情」，按「做完的事情」读。同一天自查 SDD 时，做完的东西留在正文里被报成了问题：parent impl-plan 的任务大多已完成；六张未决问题表 49 行里 42 行已经定了，标准却写着这一节放「还没解决的问题」（`raw/review/2026-12-27-sdd-self-review.md` 的 T12）。精简的规则（ARD-DY、ARD-EB）没有把做完的条目列进不能省的内容，照着它审查，就会建议删掉或搬走。可是看板数的正是留在文档里的这些标记（ARD-CY）：删掉一个做完的任务，总数和完成数一起少一个。

**证据。** 调查记录 `raw/research/2026-12-27-decisions/done-stays-tagged.md`：任务、用例、未决问题、决定这四类条目现在各用什么标记，哪些规则会被读成「做完就删」，看板怎么数，逐处列出。

**规则。** 见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)「做完的留在正文」。

**改了哪几句。** DSGN-E「几个章节的意思」里 Open Questions 一行，原来写「还没解决的问题」，改成定了的问题也留在表里。DSGN-E「精简」不能省的内容加一项：做完的条目和它的标记（ARD-DY）。DSGN-I 的删减顺序加一句：做完的条目不在删减之列（ARD-H）。问题定了以后回答以「已定」开头，原来只有检查脚本和看板认，现在写进标准。任务状态、测试结果（ARD-CY）和决定的写法（ARD-CR、ARD-AX）都不变。

**代价。** impl-plan 和问题表只会变长。超过行数上限时按 document-standard 的 DSGN-B 拆分篇。

**放弃的方案。** 做完就删，要找去翻 git：读的人看不出哪些做过，看板的总数和完成数一起变少。搬进 `raw/`：`raw/` 不提交，别人看不到。另造一套标签，例如图标或 frontmatter 的 `status`：已有的四种写法脚本和看板都认，再加一套就有两个说法。

**谁定的。** 用户 2026-12-27 定的：做完的事留在正文，后面加状态标签。

agent 定的，用户还没看过：

- 规则只管这四类条目，标记沿用它们已有的写法，不另造一套。impl-plan 以外的待办表（例如一张建议表）里做完的行不归这条规则管，也不另定写法。
- 未决问题定了以后，回答以「已定」（`decided`）开头，后面括号里的谁定的和日期可以不写；已有的以「已解决」开头的行不用改。
- 任务或用例里面的做法记录和历次运行的数字不算做完的条目，这次不删也不改。
- 以前因为做完而删掉的行不补回来。
- skill-factory 里 12 行已经回答、却没有以「已定」开头的问题，补上「已定」，行里别的字不动。
- 这条规则定为 MUST，由 spec-write 执行，由 spec-review 检查；检查脚本不改。
- skill 一侧写在 `SPEC-STANDARD.md` 的「Finished items stay」一节，同一个文件夹里的文件引用它，别的 skill 各写一句。

**后来的修改。** 2026-12-28：准确的规则只写在 `SPEC-STANDARD.md` 的「Finished items stay」一节，DSGN-E 链过去，见 [ARD-EL](#ard-el)。规则没有变。

**Dependency review:** ARD-H 2026-12-28 keep: 这次只给 L1 加了几项、给放弃的方案加了一个删减例外，L1 永远不删和删减的顺序没有变；做完的条目照旧不删（agent 判的，用户还没看过）。

<a id="ard-eg"></a>

### ARD-EG — design 的代码细节写到哪一层

**Depends on:** [ARD-A](#ard-a), [ARD-H](#ard-h), [ARD-CI](#ard-ci), [ARD-CZ](#ard-cz), [ARD-EF](#ard-ef)

**原因。** 原来的分界是「实现可以改、而外部看到的行为不变，就不写」。照这一条，接口上的方法名和数据模型的字段都不该写。没有它们，读的人看不懂各部分怎么接在一起；这半句是 agent 的推断。用户 2026-12-27 先说：「spec 不应该写太多代码细节，但是可以写一些 design 相关的 data model 这样的东西…或者是一些 keyword 是可以写的」。同一天又说：「spec 代码细节保留到设计能看懂, interface ,datamodel schema , method name error code api contract 这个阶段就可以了」。这两句出自会话 3dad7f41。

**证据。** 调查记录 `raw/research/2026-12-27-decisions/design-detail-level.md`：改之前有哪些地方说了 design 写什么，逐处列出；已有的 spec 里比这一层写得更深的地方有多少，也数过。

**规则。** 现行写法见 document-standard 的 [DSGN-H](../features/document-standard/design/document-standard-design.md#dsgn-h--design-写什么不写什么)。定下的是六条：

- design 写到不读代码也能看懂这个设计为止。
- 可以写六样：接口、数据模型和 schema、接口上的方法名、错误码、API 约定、脚本或 skill 读取的关键字。
- 不写：私有方法、类的层级结构、算法的正文、整段的代码、框架内部的细节。
- design 里写了的名字是设计的一部分：它改了，design 跟着改。别的名字改了，不用改 spec。
- 这条规则管 design 和 PRD。impl-plan 可以点名要改的文件和函数，test-plan 写测试函数名；这两种也不贴整段代码。
- 已有机器可读的定义文件时，design 仍然写到这一层，链到那份文件，不整份抄。

**改了哪几句。** DSGN-H 的判断方法，从「实现可以改而外部行为不变就不写」改成「去掉以后还看得懂设计就不写」。[ARD-CZ](#ard-cz) 的「只重构、改名、内部优化，行为不变的，不用改 spec」加一个例外：design 里写了的名字改了，design 跟着改。[ARD-H](#ard-h) 的 L1 加上数据模型。[ARD-A](#ard-a) 的分工不变：已有机器可读的定义文件时，每个字段的完整定义仍然以它为准。[ARD-CI](#ard-ci) 的三份审查参考照旧；其中 `SPEC-SCOPE.md` 里「design 不写什么」的清单搬到了 `SPEC-STANDARD.md` 的第 2 章，因为 spec-write 不必读审查参考。

**代价。** design 里写了方法名和字段，改名时要多改一处。

**放弃的方案。** 保持原来的分界：design 讲不清各部分怎么接。写到私有方法：代码一重构，design 就过期。已有定义文件时 design 只放链接（`AUTHORITY-BY-CONCERN.md` 原来的写法）：读的人要打开另一份文件才看得懂设计。

**谁定的。** 用户 2026-12-27 定的：写到「设计能看懂」这一层；可以写 interface、data model 和 schema、method name、error code、API contract，还有 keyword。

agent 定的，用户还没看过：

- 「方法名」只指接口上的方法，也就是别的部分会调用的那些，连同参数和返回什么。私有方法仍然不写。
- 不写的清单，和判断方法的措辞。
- design 里写了的名字改了，要在同一个 PR 里改 design。
- 范围是 design 和 PRD；impl-plan 和 test-plan 可以点名文件、函数和测试函数，不贴整段代码。
- 已有机器可读的定义文件时，照样写到这一层，链过去，不整份抄。这一条最没有把握，用户还没有确认。
- 这条规则不定为 MUST，由 spec-review 判断，和改之前一样。
- 已有的 spec 这次不为这条规则删改。调查记录第 8 节列出的比这一层更深的地方，这次不动。
- skill 一侧写在 `SPEC-STANDARD.md` 第 2 章，别的 skill 文件引用它。

**Dependency review:** ARD-EF 2026-12-27 keep: ARD-EF 这次只加了一行，说 spec 和 skill 分开放现在是一条决定；本条用到的「spec 和 skill 两边各写一遍」没有变（agent 判的，用户还没看过）

**后来的修改。** 2026-12-28：准确的规则只写在 `SPEC-STANDARD.md` 的第 2 章，DSGN-H 链过去，见 [ARD-EL](#ard-el)。六条规则没有变。

**Dependency review:** ARD-EF、ARD-CI 2026-12-28 keep: 引用的规则没有变，只加了「由脚本复制」这个例外；design 写到哪一层不受影响（agent 判的，用户还没看过）。

**Dependency review:** ARD-H 2026-12-28 keep: 这次只给 L1 加了几项、给放弃的方案加了一个删减例外，L1 永远不删和删减的顺序没有变；数据模型仍在 L1（agent 判的，用户还没看过）。

<a id="ard-ef"></a>

### ARD-EF — 一句话只写一处，别处引用

**Depends on:** [ARD-DY](#ard-dy), [ARD-EB](#ard-eb), [ARD-AC](#ard-ac), skill-factory/ARD-J

**原因。** 同一条规则在几篇文档里各写一遍，改的时候容易漏掉一处；2026-12-27 摸底时已经找到几处抄本和出处说法不一样的。「一个事实只写一次，别处放链接」早就是规则（ARD-DY），但没说链接怎么写，也没说哪些文件之间能链，抄本一直留着。用户担心的是：只写编号和地址，AI 会不会不去读（会话 3dad7f41）。spec 和 skill 以后分开放是用户说的打算，还不是一条单独的决定；今天 plugin 仍然带着 `docs/`。

**证据。** 408 次实验，见 [reference-following-experiment.md](reference-following-experiment.md)。引用写在 agent 被指到的那篇文档里时，三个模型都会去读，六层也读到底（第一轮的六种写法只跑了 Opus 和 Fable）。引用只写在文件夹的 README 里，Haiku 8 次只对 1 次。被引用的文件不在时，24 次没有一次写对。

**规则。** 现行写法见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md)「引用」和 [DSGN-F](../features/document-standard/design/document-standard-design.md)。定下的是七条：

- 一句话在它的出处写一次；别处写出处那一条的编号，后面带一个相对路径的链接，人点一下就能跳过去。
- 出处那段话没有编号时，给它一个 `REF` 加三个大写字母的编号，字母随便取。
- 引用旁边可以留一句话，说这条规则管什么，方便人读。
- 上面几种写法可以混着用，不必只用一种；出处自己也可以再引用别处。
- 引用写在用到它的那篇文档里。
- 只在以后会放在一起的文件之间引用。spec 和 skill 以后不在一处，它们之间不引用，各写一遍。
- spec 和 skill 都这样写；同一个 skill 文件夹里的文件之间，也是写一处，别处用相对链接引用。

**改了哪几句。** ARD-DY 的「一个事实只写一次，别处放链接」：「放链接」改成「引用它」，并加一个例外，spec 和 skill 都要用的规则两边各写一遍。ARD-AC 的「编号在 feature 加文档类型内唯一」加 `REF` 这个例外。落在正文里：DSGN-F 的编号表加 `REF`，「编号的范围」加 `REF` 的范围；DSGN-E 引用的写法另起一段；DSGN-I 的 L4 一行不再用「引用」这个词。

**放弃的方案。** 每处都写全：改的时候会漏。只写编号不带链接：人要自己去找文件。spec 和 skill 互相引用：以后不在一处，链接会断，断了规则就拿不到。按顺序编号（`REF-A`、`REF-B`）：两个分支同时加会撞号，随机三个字母几乎不会。在出处显示编号：正文里多出一串随机字母，人读着被打断；实验里显示（K）和不显示（K2）结果一样，但 K2 只各跑了 8 次。

**谁定的。** 用户 2026-12-27 定的（会话 3dad7f41）：用引用，spec 和 skill 都改；有编号的写编号，没编号的给 `REF` 加三个字母；带能点的链接；写法混着用，正文可以留一句；用相对路径；skill 不引用 spec，以后不会在一处的文件之间不引用，各写一遍。

agent 定的，用户还没看过：这条规则定为 MUST，格式由 `refs` 检查；`REF` 的三个字母用大写，在整个 `docs/features/` 里唯一，引用时不带 feature；出处用单独一行的锚点，不显示编号；链接带上锚点；编号代替规则时才必须带链接；引用要写在用到它的那篇文档里（按实验的 M2），只管本 feature 或本篇特有的规则，没引用的报 3 级；`docs/features/` 里的文档都算会放在一起；「skill 不引用 spec」只指拿引用代替规则，`Spec:` 这类给维护者看的一行和括号里的 spec 编号不算，照旧；skill 文件夹内用相对链接引用，跨文件夹的写法不变，IMPL-BJ 不改跨 skill 文件夹的重复。

**后来的修改。** 上面这一段原来还有一项，是 agent 定的：「旁边那句话不写数值、条件、例外和清单（实验里 E 的那一句带着规则的内容，按这一条会被报成重复）」。agent 2026-12-27 问：「引用旁边的概括句能不能带一个数值？规则原文说数值只在出处，迁移时我放宽了。」用户 2026-12-27 答：「可以  准确率>效率  按照这个原则」。这一项因此从上面一段拿掉，改为：引用旁边那句话可以带出处的一个值，原则是准确比省字重要。

这次 agent 定的，用户没有逐条看过：原则写成「准确比省字重要」，只写在「引用」这一条，是它的理由，不扩到「精简」；「一个值」按每处引用算，是一个数连同单位、一个日期、一个名字或一个门槛，写得和出处一样；让句子成立的白话条件可以一起写；第二个值、例外和清单只写在出处，少了它们会让人读错时只引用；`refs` 检查不改；迁移时留了一个值的句子是对的，不改；记成这一行，不新开 ARD。起因是 IMPL-BJ 的试点：「超过三个月」这类值被换成了「过了期限」，后来又改了回来（提交 `6ffb705c` 的说明，`raw/review/2026-12-27-repeats-pilot.md`）。现行写法见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)「引用」。

**后来的修改。** 2026-12-27：skill 这一侧的规则现在写在 `CONVENTIONS.md` 的 Citing 一节，所有 skill 共用的规则也只写在 `CONVENTIONS.md` 里，skill 引用它；`CONVENTIONS.md` 和 skill 一起部署。用户 2026-12-27 定的，见 skill-factory 的 [ARD-R](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-r)。「skill 不引用 spec」和文件夹内用相对链接这两条没有变。

**后来的修改。** 2026-12-27：「原因」里说 spec 和 skill 以后分开放「还不是一条单独的决定」，现在是了：skill 不靠 spec 也完整，要用的规则、取值和格式都写在 skill 自己的文件里。用户 2026-12-27 定的（会话 3dad7f41），见 skill-factory 的 [ARD-S](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-s)；「不靠 spec 也完整」这个说法是 agent 对用户原话的理解。`Spec:` 这类一行怎么办还没定，留着问用户。

**Dependency review:** ARD-DY 2026-12-27 keep: ARD-EH 只给不能省的内容加了一项，做完的条目和它的标记；本条用到的「一个事实只写一次」没有变（agent 判的）

**后来的修改。** 2026-12-28：「spec 和 skill 之间各写一遍」加一个例外：两边都要用整个文件时，写在 spec 里，由脚本原样复制进 skill，见 [ARD-EL](#ard-el)。现在只有 `SPEC-STANDARD.md` 这样做。

<a id="ard-ee"></a>

### ARD-EE — 流程图都画全

**Depends on:** [ARD-DY](#ard-dy), [ARD-DI](#ard-di), [ARD-EB](#ard-eb)

**原因。** 用户看了精简的结果后说「flow 流程图本来就是要得」（2026-12-27，会话 c6dbb676）。`pic-to-txt` 少掉的字有一半以上是流程图，它们被当成重复删掉了。

**规则。** 每个 skill 的 design，`## Flow` 都画全。精简只管文字。

**改了哪几句。** ARD-DY 的「分支复杂才画图」作废，其余不变；ARD-EB 只保住已有的流程图，现在新写的也要画全。

**Dependency review:** ARD-DY 2026-12-27 keep: ARD-EH 只给不能省的内容加了一项，流程图都画全这一条不受影响（agent 判的）

<a id="ard-ed"></a>

### ARD-ED — 改动大时申请例外

**Depends on:** [ARD-CE](#ard-ce)

**原因。** 上限让每次修改都看得清（ARD-CE）。但 agent 为了不超上限，会把该做的大改缩成小补丁，或者拆得很碎。2026-12-27 自查 SDD 时，审查给的建议大多被压成一两句话的补丁。

**规则。** 见 PRD-C 和 parent design 的 DSGN-A。上限不变。AI 认为需要一次大改时（例如拆开反而看不清），说明改哪里、大约多少行、为什么不拆，申请例外；人同意了才改。审查提建议时，不按上限缩小。

**改了哪几句。** PRD-C 的「必须有人明确授权，并记一条 ARD」：授权改叫例外（旧称 restructure），记在被改文档 Change Log 的那一行，不再为此记 ARD。document-standard 的 DSGN-G「人明确授权并记成 ARD 的大改除外」跟着改成例外。

**放弃的方案。** 取消上限：小改动看得清的好处就没了。每次例外仍记一条 ARD：例外不是方向，decision-history 只记方向（parent design 的 DSGN-B）。

**谁定的。** 用户 2026-12-27 定的：上限保留，需要大改时可以申请例外。记在 Change Log、不再记 ARD，「restructure」改叫例外，申请时要说明的三项，审查的建议不按上限缩小，是 agent 定的。

<a id="ard-ec"></a>

### ARD-EC — 认为定错了，就请人再定一次

**Depends on:** [ARD-CR](#ard-cr), [ARD-DW](#ard-dw), [ARD-EA](#ard-ea)

**原因。** spec-review 原来的规则是：文档已经带理由定下的事，不当问题报。这样，定错的事永远报不出来。2026-12-27 自查 SDD 时，审查的 agent 多次用这一句把问题驳回。

**规则。** 见 document-standard 的 DSGN-J「复议」。AI 要拿出证据，说明哪里定错了；人答保留还是改；答保留的，把 AI 的理由和人的理由记在那条决定的附录里。

**改了哪几句。** spec-review design 的 DSGN-E「文档已经写明决定和理由的，不再当作问题报」，加了这个例外。

**放弃的方案。** 定过的事一律不报：定错的改不回来。定过的事每次都可以再报：同一件事会问很多遍，所以同一个理由只问一次。

**谁定的。** 用户 2026-12-27 定的：认为定错了就再问一次，答完写明 AI 为什么认为错、人为什么保留；AI 说得对就改。「要有证据」「同一个理由不问第二次」和那一行的写法，报 3 级，定为 MUST，是 agent 定的。

**Dependency review:** ARD-DW 2026-12-28 keep: 误报的定义没有变，只改了三轮里要几轮没有误报

<a id="ard-eb"></a>

### ARD-EB — 精简不分新旧

**Depends on:** [ARD-DY](#ard-dy), [ARD-DZ](#ard-dz)

**原因。** 用户 2026-12-26 要查的是所有 spec 有没有冗余（会话 c6dbb676）。「只管新写的」是 agent 当时为了少动旧内容加的。用户 2026-12-27 说不记得定过，不要这一句。

有了新旧之分，审查的人要先分清哪一句是新的，分错过几次（test-plan 的 TST-H）；旧文字里的重复也一直报不出来。

**规则。** 见 document-standard 的 DSGN-E「精简」和「可读性」，两处都不再分新旧。

**改了哪几句。** ARD-DY 的「新写的」和「旧内容不因为这一条去改」；ARD-DZ 的「只管新写的内容，旧文档不用改」。两条的其余部分不变。「分支多才画流程图」那一条没有动，已有的 `## Flow` 不因为精简删减。

**放弃的方案。** 保留新旧之分，只让审查多报一种：审查的人仍然要分新旧。

**谁定的。** 用户 2026-12-27 定的：这一句不要。ARD-DZ 也跟着不分新旧，是 agent 定的，因为它的「新」借的是 ARD-DY 的定义。已有的流程图不因此删减，也是 agent 定的：用户 2026-12-27 说过流程图本来就是要的（会话 c6dbb676）。

**后来的修改。** 「分支多才画流程图」那一条已撤回，新写的 `## Flow` 也要画全（[ARD-EE](#ard-ee)）。

**Dependency review:** ARD-DY 2026-12-27 keep: 精简仍然不分新旧，撤回流程图那一条不影响它。用户 2026-12-27 同意（会话 c6dbb676）。

**Dependency review:** ARD-DY 2026-12-27 keep: ARD-EF 只把「放链接」改成「引用它」，加了 spec 和 skill 各写一遍的例外，不分新旧这一条不受影响（agent 判的）

**Dependency review:** ARD-DY 2026-12-27 keep: ARD-EH 加的这一项同样不分新旧，本条不受影响（agent 判的）

<a id="ard-ea"></a>

### ARD-EA — 关键字中英文都算对

**Depends on:** [ARD-BS](#ard-bs)

**原因。** 只要求新写的内容用英文，审查的人就得先分清哪一句是新的。spec-review 写明了不要拿这条查旧文档，还是几次查错（test-plan 的 TST-H）。

检查脚本本来就两种都认，只差 `Blocking` 这个表头。

**规则。** 见 document-standard 的 DSGN-E「可读性」，那里有中英文对照表。

**例外。** `ww lead`（walter-worker 的命令，开工前读未决问题表）只认 `Blocking`，写成「阻塞」它就拒绝启动，所以这个表头暂时只能用英文。`ww lead` 两种都认以后，取消这个例外。

**放弃的方案。** 只提醒 spec-review 不要查旧文档：已经写过，没有用。把旧文档都改成英文：改动大，用户要的是两种都支持。

**谁定的。** 用户 2026-12-27 定的：以后的文档中英文都要支持。新写时默认用英文、保留 `Blocking` 这个例外，是 agent 定的。

<a id="ard-dz"></a>

### ARD-DZ — 自己起的名字和照搬的行话，每篇各解释一次

**Depends on:** [ARD-BO](#ard-bo), [ARD-DV](#ard-dv), [ARD-DY](#ard-dy)

**原因。** TST-V 2026-12-26 没有通过：spec-write 写的三篇文档各有一个没解释的词。三个词都是写文档的模型自己起的短名，同一个 feature 的另一篇解释过，这一篇没有；读者手上只有这一篇。
只管自己起的名字时重跑，15 篇里过了 10 篇；没过的多数是从用户材料里照搬的行话，第一次就出现在表格里。
另外，TST-H 有一条误报，是因为标准只写了「术语表在 parent design 的附录」，没写没有 parent 的 feature 怎么办。

**规则。** 给一条规则、一组东西或一份材料起的短名，在每一篇用到它的文档里，第一次出现时就写出意思，例如「夜间名单（晚上 10 点以后还能打的电话）」。从用户材料里照搬、只有内行才懂的词也一样。第一次出现在表格、列表或图里时，在它前面写一句解释。parent 术语表里已有的不用再解释；别的文档解释过不算；这样的重复不违反 ARD-DY。
没有 parent 的 feature 不必有术语表，也可以在自己的 design 里放一份，一般的术语链过去就行；有 parent 时，几篇共用的词收进 parent design 的附录。
「各解释一次」只管新写的内容，「新」和 ARD-DY 是同一个意思，旧文档不用改。

**放弃的方案。** 让每个 feature 都建一份术语表：读者还是要翻到另一篇。让 TST-V 把同一个 feature 的几篇一起给读者：就不再是「只读这一篇」（ARD-BO）。

**出处。** agent 2026-12-26 定的，用户还没有看过。

**后来的修改。** 「只管新写的内容，旧文档不用改」一句已由 [ARD-EB](#ard-eb) 去掉：旧文字审查到了也报。

**Dependency review:** ARD-DY 2026-12-27 keep: 本条只用到「一个事实只写一次」，撤回的是流程图那一条。用户 2026-12-27 同意（会话 c6dbb676）。

**Dependency review:** ARD-DY 2026-12-27 keep: 每篇各解释一次的名字仍然是允许的重复，ARD-EF 的规则里照样列着（agent 判的）

**Dependency review:** ARD-DY 2026-12-27 keep: ARD-EH 只给不能省的内容加了一项，每篇各解释一次的名字照旧是允许的重复（agent 判的）

<a id="ard-dy"></a>

### ARD-DY — 新写的 spec 要精简

**Depends on:** [ARD-BO](#ard-bo), [ARD-DI](#ard-di)

**原因。** 用户 2026-12-26 觉得 spec 冗余（会话 c6dbb676）。原来的标准只查漏写，不查多写。同一份材料让 Claude 写 design，每种两份，平均字数（汉字加英文词）：

| 材料 | 不带标准 | 原标准 | 规则初稿 | 规则定稿 |
|---|---|---|---|---|
| `transcribe-audio` | 1,284 | 2,780 | 1,577 | 没测 |
| `pic-to-txt` | 没测 | 4,010 | 1,723 | 2,719 |

初稿那两份 `pic-to-txt` 都没写要测什么，也没问「没有图片或全部读不出来时怎么办」。定稿补了保护条款，两样都回来了，比原标准少 32%。样本很小，只说明方向。

**规则。** 见 document-standard 的 DSGN-E「精简」和「必需章节」。

**改了哪几句。** ARD-AV 的「13 个必需章节」改为 5 个；skill-factory 的 ARD-J 要流程图画出每一步，新写的 skill 改为只画分支多的步骤。

**放弃的方案。** 设字数上限：会逼着人删掉该写的内容。

**后来的修改。** 「新写的」这个范围已由 [ARD-EB](#ard-eb) 去掉：事实只写一次、没用的句子不写、空的可省章节不写，这三条管所有文字。必需章节减到 5 个不变。流程图那一条已由 [ARD-EE](#ard-ee) 撤回，skill-factory 的 ARD-J 恢复原样；上表的定稿字数是没画流程图时量的。「别处放链接」已由 [ARD-EF](#ard-ef) 改成「别处引用它」，并加了一个例外：spec 和 skill 都要用的规则两边各写一遍。2026-12-27：不能省的内容加一项，做完的条目和它的标记；一个条目不因为做完了就被删掉（[ARD-EH](#ard-eh)）。

<a id="ard-dx"></a>

### ARD-DX — 关键字用英文

**Depends on:** [ARD-BS](#ard-bs)

**原因。** 2026-12-26 `ww lead start` 读不懂列名「阻塞」，拒绝启动。中英文都允许时，每个工具都要认两套写法，漏一个就出错。

**规则。** 见 document-standard 的 DSGN-E「可读性」。`open_questions` 检查未决问题表的表头和 `Blocking` 一列的取值，其余关键字由 spec-write 执行。旧文档的表头也要改，因为 `ww lead` 只认 `Blocking`。

**改了哪几句。** ARD-AG 的「阻塞」列改名 `Blocking`；ARD-DO 的「依赖复核」改写 `Dependency review`；[ARD-BS](#ard-bs) 的「正文可以中英文混合」不再包括关键字。

**放弃的方案。** 一次改完所有旧文档：改动大，除 `Blocking` 表头外，旧写法脚本都认。

**谁定的。** 用户 2026-12-26 要求关键字以后都用英文。只管新写和改到的、研究类标签暂缓，是 agent 定的。

<a id="ard-dw"></a>

### ARD-DW — 干净的范例上，误报才算失败

**原因。** TST-H 原来要求审干净的范例时，一个严重度 3 以上的问题都不报。审了四轮，依次报了 11、7、5、4 个，多数是范例真有的问题。范例由模型写成，总有细节能再挑，这个条件可能一直达不到；而报出真问题正是 spec-review 该做的事。

**规则。** 严重度 3 以上的每一条都和范例原文、`context.md` 对照，条件写在 test-plan 的 TST-H。真问题记下来，不算失败；误报一条就失败。

**代价。** 是不是误报要有人或 agent 逐条对照，脚本判不了。

**放弃的方案。** 允许每轮有几个：几个误报也会混在里面放过去。一直改范例，改到一个都不报：每改一次又要用户重新认可。

**谁定的。** 用户 2026-12-26 同意放宽成「没有误报」。跑三轮、三轮都算，是 agent 定的。

**后来的修改。** 2026-12-28：三轮里至少两轮没有误报就算通过，不再要求三轮都没有。用户同意了 agent 的建议。理由：审查由模型做，每轮结果不一样，和其他由模型判的用例一样按 3 次里 2 次算（[ARD-EJ](#ard-ej)）。误报的定义没有变。

<a id="ard-dv"></a>

### ARD-DV — 什么算没解释的词

**依赖：** [ARD-BO](#ard-bo)

**原因。** [ARD-BO](#ard-bo) 要求文档里没有未解释的词，却没说哪些词算。2026-12-26 第一次对生成的文档跑 TST-V，每篇列出 17 到 30 个词，其中很多是 `ARD-A` 这样的编号和品牌名。这样没有一篇能通过，真正要补的词也被埋在里面。

**规则。** 定义写在 test-plan 的 TST-V。词在文档任何地方解释过都算解释过，和 PRD-M 的说法一致；写文档时仍要在第一次出现的地方解释（document-standard 的 DSGN-E）。模型要给每个词附上原句，脚本据此去掉不算的词。

**代价。** 脚本只认几种简单的解释句式，也会认错：括号里写的不是意思，例如「回潮（月底做）」，它也当作解释过。模型每次列的词不完全一样，一遍是 0 个不保证下一遍也是 0 个。

**放弃的方案。** 允许每篇有几个没解释的词：放过的可能正好是要紧的那个。把编号和品牌名都写进术语表：表会变得很长，读者并不需要。

**谁定的。** agent 定的，用户 2026-12-26 看过概要后同意。

<a id="ard-du"></a>

### ARD-DU — 别的仓库直接运行安装好的脚本，提交钩子由用户打开

**原因。** [ARD-CP](#ard-cp) 定了脚本随 skill 安装、不复制，留下两件事：脚本放在安装目录的哪里，别的仓库怎么启用钩子。2026-12-25 起整个仓库作为一个 Claude Code plugin 安装（skill-factory 的 ARD-I），`tools/` 已经跟着装了。缺的只有一点：脚本把自己所在的仓库当成检查对象，在别的仓库里运行时，查的是安装目录里的文档，网站也会生成到安装目录里。

**规则。** 第一，脚本不搬，仍在 `tools/`，skill 里写成 `${CLAUDE_PLUGIN_ROOT}/tools/<文件名>`。检查脚本 `run_spec_checks.py`、建站脚本 `build_sdd_site.py` 和 `check_site_reachable.py` 默认对着当前目录所在的 git 仓库工作；给了路径或 `--root` 时，以给的为准。改 the-super-lab 自己时，运行那个检出里的 `tools/`，不用安装的那一份。

第二，别的仓库要打开提交钩子时，用户在那个仓库里运行一次 `bash <plugin 目录>/tools/enable_commit_hook.sh`。它只新写一个 `commit-msg` 钩子文件，删掉这个文件就关掉了。那个仓库已经有 `commit-msg` 钩子，或者设了 `core.hooksPath`（git 改用另一个钩子目录的设置）时，它什么都不改，只打印一行命令，由用户加进自己的钩子。skill 可以说出这条命令，不能自己运行它。

第三，只打开 `commit-msg`。`pre-commit` 查的是本仓库的 skill 文件，`pre-push` 管的是本仓库的复核结论，都不给别的仓库装。

**代价。** 写进去的钩子每次提交时去找最新装的那一版；the-super-lab 卸载以后，提交照样能过，钩子只打印一行提醒。没有装 the-super-lab 的机器，例如 CI，要先克隆本仓库才能运行这些脚本。

**放弃的方案。** 把脚本搬进某个 skill 的目录：`tools/` 已经随 plugin 安装，搬动要改所有引用它们的地方，没有好处。让别的仓库把 `core.hooksPath` 指到安装目录：那个仓库原有的钩子会全部失效；安装目录的名字带版本号，旧版本被删掉以后，git 找不到钩子也不报错。

**出处。** 用户 2026-11-27 确认了 ARD-CP；本条的三点规则是 agent 定的，用户 2026-12-26 看过概要后同意。

<a id="ard-do"></a>

### ARD-DO — 决定写明依赖，被依赖的变了就点名

**依赖：** [ARD-BN](#ard-bn)、[ARD-CQ](#ard-cq)、[ARD-CR](#ard-cr)

**原因。** 所有者 2026-12-26 要求：每条决定写明它严格依赖哪几条；被依赖的变了，马上提醒人，依赖它的那几条是保留、改，还是作废（tracker #145）。原来一条决定只写「被哪条取代」，不写依赖哪条，所以推翻一条决定时，没有办法找出哪些决定的前提也没了。

**规则。** 见 document-standard 的 [DSGN-J](../features/document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)。漏写依赖、没有处理结果，都只是提醒（NICE，[ARD-BN](#ard-bn)）。提交时由 [ARD-CQ](#ard-cq) 的那个 `commit-msg` 钩子打印警告，提交照常通过。

**代价。** 依赖靠写的人填，漏写的依赖提醒不到。「改过」按文字比较，改一个错字也会点名。改过的决定只在提交它的那一次提醒，提交以后就不再提醒；被划掉的决定一直提醒，直到记下处理结果。

**放弃的方案。** 拦住提交：处理结果常常要先问人，拦住会逼写的人随便填一个。给所有旧决定补依赖：旧决定有一百多条，补的时候只能猜。只看被划掉的决定：只改一两句的旧决定不划掉（[ARD-CR](#ard-cr)），那样的改动也会动到别的决定的前提。

**谁定的。** 要求是所有者提的。「只提醒，不拦提交」「只管新决定」「跨 feature 的依赖也算」、哪一天起算新决定，以及「依赖复核」一行的写法，是 agent 定的，用户 2026-12-26 看过概要后同意。所有者还要一张决策树图，这次没做，见 PRD 的 Out of Scope。

**后来的修改。** 这两行也可以写成 `Depends on:` 和 `Dependency review:`，中文或英文都算对（[ARD-EA](#ard-ea)）。

<a id="ard-dn"></a>

### ARD-DN — 三段版本号；一律叫 spec

**依赖：** [ARD-CK](#ard-ck)

**原因。** 所有者 2026-12-26 要求：spec 用三段的语义化版本号，每次修改按规范升号；统一叫 spec（tracker #146）。原来的两段号每改一次第二段就加一，从号码看不出改动大不大。

**规则。** 升号规则见 document-standard 的 DSGN-E 的「版本号」，意思取自语义化版本的规范（semver.org）。这个号和 frontmatter 的 `version` 无关：parent PRD 的那个 `version` 是 skill 的版本，由 build 脚本自动加 1（[ARD-CK](#ard-ck)）。不用 spec 的中文译名，由检查脚本 `wording` 查，只查 the-super-lab 自己。

**代价。** 2026-12-26 那时，132 篇文档里只有 11 篇有 Version 列，所以用脚本一次给其余的都加了这一列：旧的行写「—」，末尾加一行 `0.1.0`（已定稿的加 `1.0.0`）。用词检查不看场合：在本仓库里写商品参数时也不能用那个词，改写成「参数」。别的仓库可能真的在写商品参数，所以不查。

**放弃的方案。** 一个 feature 的几篇文档共用一个号：改一篇，其他几篇也跟着升，看不出改的是哪一篇。把旧的两段号改写成三段：Change Log 只追加，不改旧行。唯一的例外是 2026-12-26 统一用词的那次提交：它把旧行里的中文译名也换成了 spec，意思没变。

**谁定的。** 要求是所有者提的，升号规则是工单里写着「待所有者确认」的草案。一篇文档一个号、旧号当作 `X.Y.0`、定稿时记 `1.0.0`、给没有这一列的 Change Log 一次加齐、从哪一天起查、用词只查本仓库、旧行也统一用词，是 agent 按工单的建议定的，用户 2026-12-26 看过概要后同意。

<a id="ard-dm"></a>

### ARD-DM — 左侧目录默认全部收起

**原因。** 用户 2026-12-26 在会话 fc763524 里要求：「HTML 的那些 spec 默认全部都是collapsed 的，不要 expand」。原来每一层都展开，文档多的 feature 一打开就是很长的一列。

**规则。** 每次打开一个页面，左侧目录里能展开的行都是收起的，正在看的页面所在的那一层也一样。点展开符号就展开。

**代价。** 换一页后目录又全部收起，在下层的页面里看不到当前页在目录中的位置。

**不划掉的决定。** ARD-BI 和 [ARD-CS](#ard-cs) 不变：序号、层级和样式都不改。

<a id="ard-dl"></a>

### ARD-DL — spec-checks 归到 SDD 下，spec-write 和 spec-review 各有 spec

**原因。** 用户 2026-12-25 在会话 bec6e8cd 里要求重新整理 skill 和 spec，并要求「每一个skill单独一个spec」，也问了 quality-automation 是干什么的、还有没有用。查下来：它写的检查脚本、git 钩子和 CI 都在用，这些工具本来就是在 SDD 的任务下做的；名字却看不出这一点，PRD 里还重复写着 auto-tdd、bug 和 spec-review 三个 skill 的需求。

**规则。** 第一，`docs/features/quality-automation/` 移到 `docs/features/spec-driven-development/features/spec-checks/`。编号不变，只删掉重复的 PRD-A、PRD-F1、PRD-F2、PRD-F3。第二，spec-write 和 spec-review 的契约和流程图搬到 [spec-write](../../skill-factory/features/spec-write/design/spec-write-design.md) 和 [spec-review](../../skill-factory/features/spec-review/design/spec-review-design.md) 的 design。它们仍然是 SDD 交付的 skill。第三，spec-organize 和 spec-pipeline 不单独建 spec，因为它们是参考文件，不是入口（[ARD-AJ](#ard-aj)）。

**代价。** 旧文档和旧提交里的 quality-automation 指的就是现在的 spec-checks。判分的语料原来不含 quality-automation，现在仍然排除 spec-checks，并另外加进那两篇 design，所以判分看到的内容基本不变。

**放弃的方案。** 把 quality-automation 并进 auto-tdd 和 bug：那两个 skill 和检查脚本没有关系。

**出处。** 用户 2026-12-25 同意整张整理方案的原话：「可以，按这张表做，两个目录都删掉」。判分语料的做法是 agent 定的。

<a id="ard-dk"></a>

### ARD-DK — 验收时 MUST 全过就通过，没过的 SHOULD、NICE 只列出来

**原因。** spec-review 验收做完的工作时，每条验收标准分 MUST（必须）、SHOULD（应该）、NICE（最好）三级。`skills/spec-review/SKILL.md` 的 Sign-Off 一步有两句话对不上：一句说任何一条标准 FAIL（没过）或 MISSING（没做）就 REJECTED（拒收），另一句说所有 MUST 标准都过就 ACCEPTED（通过）。MUST 全过、但有一条 SHOULD 或 NICE 没过时，两句给出相反的结果（tracker #94，parent design 的 QUES-H）。

**规则。** 只有 MUST 标准 FAIL 或 MISSING 才 REJECTED。所有 MUST 标准都过就 ACCEPTED；没过的 SHOULD、NICE 标准在报告里另列一张表，写状态和原因。`[SIGNED]` 标记只加在通过的标准上。

**代价。** SHOULD 级的标准没有东西强制，可能一直不做；报告里那张表是唯一的提醒。

**放弃的方案。** 任何一条不过就拒收：和术语表里「SHOULD 等同 NICE，做不到不算失败」矛盾，也和设计审查只讨论 3 级以上问题的做法不一致。

**出处。** 用户 2026-12-25 在会话 3614a260 里的原话：「算通过，没过的应该和最好列在报告里」。「`[SIGNED]` 只加在通过的标准上」是 agent 按同一文件的「SIGNED needs file:line and test result」补的，用户没有逐字说。

<a id="ard-dj"></a>

### ARD-DJ — 未决问题清单放在入口 design，表不计入行数上限

**原因。** design 超过行数上限时，会拆成一个入口文件和几个分篇。spec-ticket 开 ticket 之前检查有没有阻塞的未决问题，这道检查只读入口文件（`skills/spec-ticket/SKILL.md` 的 Inputs 一节和 Process 第 2 步）。2026-12-25 补写 quality-automation、discovery-research、downstream-delivery 这三个 feature 的 spec 时，清单被放进了分篇，入口文件只留一句链接：以后分篇里出现阻塞的问题，这道检查看不到。用户要这道检查挡住「依赖没好、问题没答就开工」。

**规则。** 一个 feature 的未决问题清单放在入口 design（`<f>-design.md`）的 `## Open Questions` 一节；研究类 feature 放在入口 synthesis。design 的分篇、同目录的辅助文件、别的类型的文档里出现这张表，检查脚本 `open_questions` 报错。算行数上限时，每篇文档第一个 `## Open Questions` 一节里表格的行不计入，各类文档都一样；这一节里别的文字照常计入。

**改了哪一句。** [ARD-DH](#ard-dh) 写「别的 Mermaid 图、别的代码块和正文照常计入」，本条给它加一个例外，ARD-DH 其余不变。[ARD-AO](#ard-ao) 写清单「只在一处列出」，本条写明这一处是入口 design。

**代价。** 问题多的 feature，入口 design 会多出一张长表；表不计入上限，所以入口文件不会因为它再被拆开。表有多少行没有上限，和流程图代码一样（document-standard 的 QUES-I）。

**放弃的方案。** 让 spec-ticket 把分篇也读一遍：agent 2026-12-25 提出过，用户选了把清单放在入口文件。清单留在分篇、入口只留链接：就是出问题的做法。

**出处。** 用户 2026-12-25 在会话 3614a260 里的原话：「那确实应该指那个 dependency 和 open question 那东西确实都应该在主文档里。 然后这个表不算在那1000行文字里」。原话里的 dependency，agent 读成 impl-plan 里每个任务的「依赖」「挡住」两行：spec-ticket 读 `impl-plan/` 下的每个文件（同一文件的 Process 第 1 步），分篇里的也读得到，所以没有改动（这是 agent 的理解，还没有问用户）。把三个 feature 的清单搬进入口文件超过 PRD-C 的改动上限（每次不超过 10 行），这句话也是那次搬动的授权。

<a id="ard-di"></a>

### ARD-DI — Flow 一节里，流程图就是正文

**原因。** skill-factory 的 ARD-J 让每个 skill 的 design 有 `## Flow` 一节，用流程图画出每一步和每个分支。按 [ARD-CA](#ard-ca)，图里的事实正文都要再写一遍，同一件事就要改两处。

**规则。** design 的 `## Flow` 一节里，Mermaid 流程图就是正文：这一节可以只有图，图可以写正文没有重复的步骤和分支，「一张图不超过 9 个节点」的建议不适用。图和别处的正文矛盾，仍然算错。别的章节和别的图，ARD-CA 的规则不变。

**代价。** 网页上的 Mermaid 图要联网加载才画得出来，断网时这一节只显示图的代码。图里标「没有写」的分支是 skill 没有说明的地方，它们不在 Open Questions 表里。

**放弃的方案。** 每张图下面用文字把步骤再写一遍：两处要一起改，容易改漏。

**出处。** 用户 2026-12-25 在会话 3614a260 里的原话：「Flow 只有图就行」，回答的是 skill-factory design 的 QUES-I。

<a id="ard-dh"></a>

### ARD-DH — 流程图代码不计入行数上限

**原因。** 一个 skill 的流程图有几百行 Mermaid 代码，画进 design 就会超过 1,000 行，只能另开分篇，读的人要多找一个文件。

**规则。** 算行数上限时，Mermaid 流程图代码块里的行（连同开头和结尾的围栏）不计入，各种文档类型都一样。流程图代码块的认法见 document-standard 的 DSGN-B。别的 Mermaid 图、别的代码块和正文照常计入。数字和检查见 document-standard 的 DSGN-B。

**放弃的方案。** 流程图单独放一个分篇：当天先这样做了，用户问为什么不放在 design 的 md 里。把 design 的上限调高：正文也会跟着变长。

**出处。** 用户 2026-12-25 在会话 3614a260 里的原话：「不超过1000行，把这个 flow chart 的代码除外」。按这句话，各 skill 的流程图当天并进了各自的 design（一次 restructure）。agent 先做成所有 Mermaid 图都不计入，用户当天改回：「只算 flow chart 就行，其他 Mermaid 图照常计入」。各种文档类型都适用，是 agent 的理解。`graph` 也算流程图，依据是 Mermaid 的文档：`graph` 可以代替 `flowchart`（mermaid.js.org/syntax/flowchart.html）。流程图的行数没有另设上限，因为用户的原话没有给；要不要设，见 document-standard 的 QUES-I。

**后来的修改。** [ARD-DJ](#ard-dj)（2026-12-25）在「不计入」的东西里加了一项：`## Open Questions` 一节里表格的行。

<a id="ard-dg"></a>

### ARD-DG — 判分改用 Claude Haiku

**原因。** 用户 2026-12-16 要求 the-super-lab 不再用 DeepSeek。原来 push 前的钩子要用用户的 DeepSeek API 密钥把仓库内容发给 DeepSeek，Claude 不替用户往第三方发内容，只能等用户自己跑。

**规则。** `judge_claude.py`（原 `judge_deepseek.py`）、`run_gold_eval.py`、`run_readability.py` 经 `tools/claude_cli.py` 调 `claude -p`，用跑它的人自己的 Claude Code 登录。结论文件改名为 `judgments/*-claude-haiku.yaml`。

**规则（续）。** 每次调用在空目录里跑，不带工具、设置、插件和 MCP，用户的 CLAUDE.md、hook 和 skill 影响不了结论。

**规则（补）。** 只统计问到的条目，模型多答的编号不算；语料里每个文件标出行数。pre-push hook 遇到没通过的条目，把新结论留在工作区，等 Claude 核对后再提交。

**代价。** 写文档和判分的都是 Claude，换一家模型复核的好处没有了。`claude -p` 不能设温度，5 次投票可能更分散（推断）。Claude 核对 `claude_audit` 时，同一家模型的偏差标为 Unverified。

**放弃的方案。** 换 Gemini 等别家：仍要 key，仍把语料发给第三方。去掉判分：TST-L 就没了。

**出处。** 用户 2026-12-16 在会话 40f68833 里说：「the supper lab 也改成不要用 deepseek」。

<a id="ard-df"></a>

### ARD-DF — 新功能和 skill 都有开关

**原因。** 用户 2026-12-16 要求：新加的功能即使都是 skill，也要能在 dashboard 上打开和关掉。新做法不一定比旧的好，能关掉才敢先用起来。

**规则。** 开关存在本机一个文件里，hook 和工具直接读。skill 关掉后，Claude 调用它时被 hook 拦下。细节见 pipeline feature-context 分篇的 PIPE-H-N。

**放弃的方案。** 把关掉的 skill 移出 `~/.claude/skills`：安装程序下次又会装回来。在 settings.json 里加禁止规则：每次开关都要改用户的设置文件。

**出处。** 用户 2026-12-16 在会话 7797aca8 里要求。

<a id="ard-de"></a>

### ARD-DE — 只改进度标记不用审查

**原因。** 标记是事实：任务做完了，测试跑过了。它没有设计可审，每次都问一遍审不审，只是多一步。用户 2026-12-14 的原话：“可以跳过 review”。

**规则。** 一次提交里的 spec 文档如果都只改了任务状态和测试结果，提交说明可以没有 `Spec-Review:` 一行。git 钩子自己判断：拿掉标记以后，新旧两版一样，而且新标记是 DSGN-E 列出的写法。第一次写上标记也算。只要还改了别的一个字，或者同一次提交里还有别的 spec 文档改了内容，就照旧要这一行。给用例表新加一列「结果」不算只改标记，因为表头也变了。`Tracker:` 一行照样要有，这样还能查到标记属于哪件工作。

**放弃的方案。** 写一行 `Spec-Review: marks only`，由写的人自己说：说错了没人知道，钩子能直接看出来。

**不划掉的决定。** ARD-CQ 和 ARD-CY 的其余部分仍然有效，所以不划掉，各加一行「后来的修改」（[ARD-CR](#ard-cr)）。

**出处。** 用户 2026-12-14 在会话 7e0f5b0a 里要求；tracker cicidi/agent-job-tracker #16。

<a id="ard-dd"></a>

### ARD-DD — 会话开始时给出固定信息

**原因。** 2026-12-14 让五个新会话只凭开场内容答题。有交接的说得清做到哪里，但都不知道项目的绝对路径、有哪些人、依赖什么；没有交接的连最近的决定也不知道。

从 worktree 里搜以前的笔记，只搜到这个文件夹名下的 6 条，搜不到同一仓库的 1277 条。

**规则。** 见 [PIPE-H-M](../features/pipeline/design/pipeline-design-feature-context.md)。

一个 feature 还没有总 issue 时，自动交接先开一个。不开的话，它永远不会有交接，新会话也就不知道做到哪里。

**代价。** 开场内容变长。总长限制在 Claude Code 允许的一万字以内，交接和固定信息各有上限。

**放弃的方案。** 每次交接都重写这些：内容很少变，重写会写漏，也会互相对不上。另写一个说明文件：没有人更新，很快过时。

本条补充 [ARD-DC](#ard-dc)：交接里命令写完整，路径写绝对路径。

<a id="ard-dc"></a>

### ARD-DC — 交接写得更全，由 hook 读和补写

**原因。** 用户 2026-12-14 指出，交接只写做了什么不够，还要写没做的和接下来做的。同一天查到 tracker 里的交接大多过时：PR 合并以后没有人补写。

**规则。** 格式见 [PIPE-H-E](../features/pipeline/design/pipeline-design-tracker.md)，时机见 [PIPE-H-L](../features/pipeline/design/pipeline-design-feature-context.md)。

一个 feature 只有一个总 issue：有地图时是地图，否则是母工单。它定了就不换，feature 结束才关。每次交接是它下面的一条评论。用户同意关闭会话时自动往私有 tracker 发评论，并标明是自动生成。

**代价。** 自动交接由 LLM 根据会话记录写，可能漏掉或写错。发出前过滤密钥，但不能保证没有遗漏。

**放弃的方案。** 另存一个状态文件：和 tracker 里的记录会对不上。每次回复后都写：一个会话会留下几十条，没人看得完。

本条改的是 [ARD-CT](#ard-ct)：交接加了四项，「本次做了」和「下一步」写得更细，没合并的 PR 也要写。

**后来的修改。** [ARD-DD](#ard-dd) 补充：会话开始时除了交接，还给出固定信息。用户 2026-12-14 又定：被强行关掉的会话，进程不在了就马上补写，不再等 24 小时；否则当天重开读不到交接。

有地图的 feature 不再开母工单，ticket 挂在地图下；skill-factory 的 spec-ticket ARD-O 和 wayfinder ARD-L 跟着改。

<a id="ard-db"></a>

### ARD-DB — 没有 feature 不能改文件

**原因。** 2026-12-14 查了 84 个检出，66 个没有 `CLAUDE.local.md`，4 个有文件但没写 feature。会话开始时的 hook 只是提醒先问用户，会话可以不理。用户当天定：要强制，直接拦住。

**规则。** 见 pipeline design 的 [PIPE-H-I 到 PIPE-H-K](../features/pipeline/design/pipeline-design-feature-context.md)。检查被改的文件所在的检出，不看会话的启动目录。feature 一律写在 `CLAUDE.local.md`，没有就新建；这改了 [ARD-CG](#ard-cg)。

**代价。** 每次改文件多跑一次检查。用 shell 命令写文件认不全，只能在提交时再查。

**放弃的方案。** 在会话开始时拦：Claude Code 的 SessionStart hook 不能拦住会话。给旧检出批量补 feature：很多检出早就不用了，脚本也不知道该填哪个。

<a id="ard-da"></a>

### ARD-DA — 部署到本机，不用 GitHub Pages

**原因。** coworker dashboard 的网站已经在 `/specs/` 下列出每个项目的网页（walter-worker 的 `web/README.md`），一个地址就能看全部。私有仓库没有开 Pages，合并后部署那一步会报失败。

**规则。** 部署指运行 `/spec-publish`，地址是 `http://localhost:8099/specs/<项目>/`。网站链接到每个仓库的主检出，所以合并后先更新主检出。CI 只生成网站和检查，不部署；ARD-CD 里每页都能从首页点到、删掉点不到的旧页面这两条继续有效（TST-Z）。

**代价。** dashboard 没开着时看不到网站。

**放弃的方案。** 继续用 GitHub Pages。8098 端口上单独的主页（`spec_publish.py`）：和 dashboard 分成两个地址。

**出处。** 用户 2026-12-13 在会话 521bd8c8 里提出。编号 ARD-CY、ARD-CZ 已被分支 `feat/sdd-progress-marks` 用掉。

<a id="ard-cz"></a>

### ARD-CZ — 代码和 spec 一起交付

**原因。** 用户 2026-12-13 的原话：“每次我在改 code 的时候或者做 decision 的时候，design 要改，implementation 要改，其实 test plan 也要改”，“test plan 应该也是 code delivery 的一部分”。原来 `implement` 只在行为改变时要求改 spec，没有点名 impl-plan 和 test-plan，于是功能上线了，测试计划还是旧的。

**规则。** 一次改动改了外部能看到的行为、一个决定、一个任务或一个测试，就在同一个 PR 里改这三篇里说到它的地方：design 写新的行为，impl-plan 写做这件事的任务，test-plan 写验证它的用例。每个新行为至少有一个用例，用例写明跑它的自动测试；没法自动跑的写“人工”和步骤。内容用 `/spec-write` 改。只重构、改名、内部优化，行为不变的，不用改 spec。

**代价。** 小的行为改动也要多改三处。

**放弃的方案。** 合并后再补文档：补之前文档是错的，也没有东西提醒去补。每次提交都改三篇：一个任务常有很多小提交，中途的文档没有人看，所以按 PR 算。

**出处。** 用户 2026-12-13 在会话 7e0f5b0a 里要求；tracker cicidi/agent-job-tracker #16。

**后来的修改。** 2026-12-27：「只重构、改名、内部优化，行为不变的，不用改 spec」加一个例外：design 里写了的名字改了，design 跟着改，见 [ARD-EG](#ard-eg)。

<a id="ard-cy"></a>

### ARD-CY — 任务有状态，测试有结果

**原因。** 用户同时开着很多会话，要在 walter-worker 的看板上看到每个 feature 做到哪一步：多少任务做完，多少测试通过。原来 impl-plan 和 test-plan 都不写这些，看板没有东西可数。

**规则。** impl-plan 的每个 `IMPL-*` 有一行状态，test-plan 的每个 `TST-*` 有一个结果，写法见 document-standard 的 DSGN-E。`implement` 开始和做完一个任务时改状态；谁跑了测试，谁写结果。标记只说本分支的情况。合并时两边不同，以合并后的代码为准，拿不准就重跑。

**范围。** 对新写的和这次动到的任务、用例是 MUST。旧的不要求一次补齐：没有标记的，看板显示“没有标记”，不算没做。研究类 feature 的 `MON-*` 和 `VER-*` 不用标记。

**和工单的关系。** 工单说谁在做，impl-plan 说做没做完。spec-ticket 的 PRD-F 和 ARD-D 仍然有效：工单不自动写回 spec，这行状态由做任务的 skill 写。两处不一致时，先查提交和测试，再把两处都改对。

**代价。** 一个任务做没做完要写在两处。改标记也算改 spec 文档，提交说明照样要有 `Tracker:` 和 `Spec-Review:` 两行（ARD-CQ、ARD-CT），所以标记在任务做完时合成一次提交。

**后来的修改。** 「提交说明照样要有 `Tracker:` 和 `Spec-Review:` 两行」一句已由 [ARD-DE](#ard-de) 改为：只改标记的提交只要 `Tracker:` 一行。

**放弃的方案。** 只看工单：一个工单不一定对应一个任务，而且看板要联网才能读到。由 skill 通知看板：多一份会过时的副本；看板直接读文档就够了。

**出处。** 用户 2026-12-13 在会话 7e0f5b0a 里要求；walter-worker 的 analytics-dashboard design 的 DSGN-CL；tracker cicidi/agent-job-tracker #16。

<a id="ard-cx"></a>

### ARD-CX — build 号只印在首页上

**原因。** build 号印在每个页面上，重建一次，104 个提交了的网页全部变化。两个都重建过的分支合并时，每一页都冲突，差别只有页脚这一行。

**规则。** 本条只改 [ARD-CN](#ard-cn) 里“印在每个页面上”这一句：build 号记在 `build-version.txt`，只印在首页上。每次生成加 1、spec-to-demo 和 Artifact 页面的规则都不变。

**代价。** 单看一个内页，看不出它是第几次生成的，要回首页看。

**放弃的方案。** 不再提交网页，改为生成到仓库以外：冲突彻底消失，但要等生成脚本支持写到别处，改动更大。保持原样，每次合并后重建一次来解决冲突。

**出处。** 用户 2026-12-13 在会话 8f2adb13 里选定；tracker cicidi/agent-job-tracker #50。编号 ARD-CW 已被分支 `feat/spec-cleanup` 用掉，所以这里跳过它。

<a id="ard-cw"></a>

### ARD-CW — 新增 sub-feature spec-cleanup：给 raw 和 research 加保留期

**原因。** 用户 2026-12-12 说 `raw/` 和 `research/` 下的材料只增不减，占地方，看不过来；只该留能当证据的东西，结论和决定应该在 spec 里。walter-worker 仓库也要清。

**规则。** 超过三个月、没有被引用的内容定期清掉；删之前出清单，人确认后才删。九条细则是 sub-feature 自己的 ARD-A 到 ARD-I，见 [spec-cleanup decision-history](../features/spec-cleanup/decision-history/spec-cleanup-decision-history.md)。

它有自己的 impl-plan 和 test-plan。design 原来写“test-plan 只有 parent 一份，sub-feature 不另写”，那一行已改成允许这个例外。

**放弃的方案。** 不设保留期，照旧只移不删；把规则并进 document-standard，不单设 sub-feature（agent 考虑过，没有推荐：清理有自己的脚本和测试）。

<a id="ard-cv"></a>

### ARD-CV — academic-research-skills 只用于个人课题

**原因。** 用户 2026-12-12 说试过几次这个 plugin，觉得不特别好，而且学术调研和工作里的调研是两回事；工作里的调研和值班不用它，个人课题（例如股票）可以用。

**规则。** 本条只改 [ARD-CM](#ard-cm) 里的一句：“做研究和挑战结论交给 academic-research-skills”只在个人课题且装了这个 plugin 时适用。

工作课题用别的办法收集资料和挑战结论，并在 synthesis 的 Method 里写明用了什么。没有标明是个人课题时按工作课题处理。探索型的公开搜索用 last30days；稳定的事实查官方文档。

怎么判断是不是个人课题，见 skill-factory 下 find-unknowns 的 PRD-AE。spec-write 正文里那一句的改动是 impl-plan 的 IMPL-AP。

**放弃的方案。** 只用 last30days、任何情况都不用它（这是 agent 的推荐，用户改了）；两个都不用。

**出处。** 会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #25。

<a id="ard-cu"></a>

### ARD-CU — 新增 `report` 文档类型

**原因。** 查 bug 和线上问题得到的是一件事的起因、经过和结果，不是一个研究课题。用研究类的 `synthesis` 来写，小问题也要配 proposal 和 judgment-log。用户 2026-12-12 把这种文档定名为 `report`。

**规则。** `report` 放在 `docs/features/<f>/report/`，文件名 `<f>-report-<日期>-<简称>.md`，一件事一个文件，一个文件就完整；默认只留本地，用户明说要提交的才提交。必需章节是 Summary、Timeline、Hypotheses、Root Cause、Fix、Prevention、Unknowns、Evidence Appendix。

假设编号 `HYP-A`，证据编号 `EV-A`。细则见 [document-standard design](../features/document-standard/design/document-standard-design.md) 的 DSGN-O。

图用 Mermaid 画。用户的原话是“尽量都用 mermaid 包括 html 还有 artifact 渲染”，所以方向是所有文档的图尽量用 Mermaid，不再是 [ARD-CA](#ard-ca) 的“只能用静态 SVG”。`report` 先照做；已有的 SVG 图怎么迁还没定（document-standard 的 QUES-E）。

检查脚本的改动是 impl-plan 的 IMPL-AO，2026-12-14 做完。

**后来的修改。** 2026-12-25 起，design 的 `## Flow` 一节也用 Mermaid 流程图（[ARD-DH](#ard-dh)、[ARD-DI](#ard-di)）。

**放弃的方案。** 直接用 `synthesis`。报告不放进 SDD，另放在私人的调研目录里：用户先提过，后来改为留在 SDD 里。审查后又放弃四个：默认提交；每件事建一个子 feature；只用静态 SVG；构建时把 Mermaid 转成 SVG。

**出处。** 会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #21。

<a id="ard-ct"></a>

### ARD-CT — 进度和交接放在 feature 一层，tracker 用私有 GitHub 仓库

**原因。** 一个 feature 会跨好几个会话（session）、好几个分支（branch）和工作目录（worktree）。原来的地图放在 `raw/state/` 下，不提交，只有当前工作目录看得到。2026-12-07 查到，本仓库的两个工作目录各有一份 spec-driven-development 的地图，互相看不到。

[ARD-CQ](#ard-cq) 也记下了这个漏洞：新建的工作目录里没有地图。本仓库是公开的：issue 写在这里会公开半成品，陌生人写的评论也会被 AI 当成进度读进来，所以 tracker 放在单独的私有仓库。用户 2026-12-07 确认。

**规则。** feature、会话、分支是三个概念：一个 feature 有多个分支，一个分支有多个会话。进度和交接属于 feature，存在各项目共用的私有仓库 `cicidi/agent-job-tracker`。细则见 [pipeline design](../features/pipeline/design/pipeline-design.md) 的 PIPE-H。

地图是一个带 `wayfinder:map` 标签的 issue，brief 是它的子 issue（sub-issue），ticket 也是 issue。每个 issue 都带 `feature:<f>` 标签，读的时候按这个标签过滤。交接清单写成地图 issue 或 parent ticket 下的评论。

spec-ticket 负责 tracker 配置、认领、交接和工单，地图和 brief 由 wayfinder 直接写进同一个仓库。wayfinder 仍负责进度规则，但只在有要定的事时才建地图；需求清楚的小改动直接开一个 ticket。提交说明要有一行 `Tracker:`，指向地图 issue 或 ticket，钩子检查时不用联网。

本地 markdown 布局只留给测试和离线时用。旧的本地地图搬成 issue。本条的地图 issue（agent-job-tracker#1）在本条提交之前就建了，这是唯一的例外。

**放弃的方案。** 地图提交进 `docs/features/<f>/`：别的分支要等合并以后才看得到，半成品也会混进 spec。放在 `~/.coworker/` 下：只在一台机器上有。用数据库：人和 AI 都不能直接读，也没法审查。用 Jira：markdown 要先转格式，wayfinder 上游也不支持。

用代码仓库自己的 issue：公开仓库会泄露信息，还会读进陌生人写的内容。每个项目各开一个 tracker：跨项目的 feature 会散在好几处。

本条改的是 [ARD-CH](#ard-ch) 里三处：地图目录放在 `raw/state/wayfinder/`、任务再小也建地图、CLAUDE 层只记地图路径；还有 ARD-CQ 的第一项检查，查地图改为查 `Tracker:` 一行。两条都不划掉（[ARD-CR](#ard-cr)）。

**后来的修改。** [ARD-DC](#ard-dc) 改了「交接清单写成地图 issue 或 parent ticket 下的评论」：加了几项内容，hook 也会写；有地图就不再开母工单。

**后来的修改。** walter-worker install-and-uninstall 的 ARD-G（DSGN-E，2026-12-16）改了三处：tracker 先由 `coworker tracker resolve` 决定；GitHub 上每个 issue 带 `host:<机器名>` 标签，所以同一个 feature 在每台机器上各有一个总 issue，同一台机器上的各个工作目录仍然互相看得到；「本地 markdown 布局」放在仓库外的 `~/.coworker/tracker/<f>/`。

<a id="ard-cs"></a>

### ARD-CS — 左侧目录对齐，字体一致

**原因。** 序号是 12px，能展开的行用衬线字体，和标题不一样；展开符号排在标题前面，把能展开的行往右推了 24px，同一层对不齐。用户 2026-12-06 指出这两点，要求参考 Google 的做法。

**规则。** 左侧目录每一行用同一字体、字号、字重，标题前的序号也一样。每行左边留同一宽度的一列放展开符号，不展开的行这一列留空，所以同一层的序号和标题从同一位置开始。Google Material 的树和 Google Drive 的目录都这样做。

**放弃的方案。** 展开符号放到行的右边：标题前没有提示，不容易看出这行能展开。不展开的行也画一个淡的符号：多一个记号，读者会以为能点。

**不划掉的决定。** ARD-BI 不划掉：本条只给左侧目录加了样式规则，序号和层级不变。依据是 [ARD-CR](#ard-cr)。

<a id="ard-cr"></a>

### ARD-CR — 只改一两句时不划掉旧决定

**原因。** 按 document-standard design 的 DSGN-J，只推翻旧决定的一部分也要整行划掉，并在新决定里重述仍然有效的部分；正文又不能链到划掉的决定。ARD-CM 改 ARD-AE、ARD-CO 改 ARD-BM、ARD-CQ 改 ARD-CH，都只改了一句，或者只加了一个例外。照规则划掉的话，每次都要重述整条旧决定，还要改掉 spec 和 skill 里几十处指向旧决定的链接。这三次用户都选了不划掉，2026-12-05 确认把这个做法写成规则。

**规则。** 新决定只改旧决定里的一两句，或者只给它加一个例外，其余仍然有效时，不划掉旧决定。新决定的附录写明改的是哪一句。旧决定的附录在最后加一行「后来的修改」，写明哪一句已由哪条 ARD 改成什么。旧决定的大部分或者全部不再成立时，仍然整行划掉，并在新决定里重述仍然有效的部分。

**放弃的方案。** 一律整行划掉：改动面太大，三次都没有照做。一律不划掉：旧决定大部分失效时，读者分不清哪些还有效。

本条改的是 DSGN-J 里「只推翻旧决定的一部分时，也划掉整行」这一句，没有哪条旧决定因此划掉。本条从 ARD-CM 起适用。更早的决定不专门回头清查，改到或者审查到的时候，再补「后来的修改」一行。

<a id="ard-cq"></a>

### ARD-CQ — 提交前的两条规则由 git 钩子检查

**原因。** 两条规则写进 skill 以后，执行得不稳定。「每个 SDD 任务都建地图」（[ARD-CH](#ard-ch)）：到 2026-12-05，本仓库的三个工作目录里都没有地图目录；2026-11-26、27 改 spec 的那个会话自己也说，进度没有记进地图。「提交前询问是否跑 spec-review」（pipeline design 的 PIPE-A-D）：同一个会话的 4 次实质提交里有 2 次没问。那个会话用的是 Claude Fable 5.2，当时两条规则都已经写在 skill 里。只靠文字不能保证每次都做到，所以加上钩子；文字仍然保留，用来说明该做什么。用户 2026-12-05 确认改成钩子。核对记录在 `raw/review/2026-12-05-skill-audit/`（本地，不提交）。

**规则。** git 钩子是 git 在提交时自动运行的脚本。一次提交里有 `docs/features/` 下的 spec 文档时（新增、修改、改名、删除都算；`raw/` 下的不算；只改了开头 `version:` 一行的也不算，重建 skill 时脚本会改这一行），钩子检查两件事，缺一件就拦下这次提交。第一，这篇文档所在的 feature 或它的上级 feature 有地图（`raw/state/wayfinder/map.md`，开头有 `phase:` 一行）。`docs/state/` 下的地图不算：feature 目录建好以后，地图应该已经移进去。第二，提交说明里有一行 `Spec-Review:`，后面写审查报告的路径（报告在某个 `raw/review/` 目录下），或者写 `skipped by user`。用户说不跑审查时，记录写在这一行，不再记进地图：地图不提交，事后看不到，换工作目录也会丢。合并、cherry-pick、rebase 进行中的提交不查，它们重放的是已经查过的提交。只有用户明确说可以时，才用 `git commit --no-verify` 绕过钩子；AI 不能自己决定绕过。另外，spec-write 动笔前先启动 wayfinder，建或读地图。

现状：钩子只在本仓库生效，见 impl-plan 的 IMPL-AG。每个克隆要先运行一次 `git config core.hooksPath tools/git-hooks`。别的仓库怎么启用，见 [ARD-DU](#ard-du)。

已知的漏洞：钩子只查地图和审查记录在不在，不查内容；`git commit --amend` 不带新改动时不会再查；新建的工作目录里没有地图，要重新建。

**后来的修改。** 第一项检查（地图）已由 [ARD-CT](#ard-ct) 改为：提交说明要有一行 `Tracker:`。「新建的工作目录里没有地图」这个漏洞因此没有了。只改任务状态和测试结果的提交，由 [ARD-DE](#ard-de) 免去 `Spec-Review:` 一行。

**放弃的方案。** 钩子只提醒不拦：效果和现在的文字提醒一样。把地图改成可选：等于收回 ARD-CH 里「任务再小也建地图」这句，用户没有选。

**不划掉的决定。** ARD-CH 不划掉：wayfinder 仍然负责进度规则，本条只改了「不跑审查」记在哪里，并加了钩子。依据是 [ARD-CR](#ard-cr)。

<a id="ard-cp"></a>

### ARD-CP — 脚本随 skill 安装，不复制

**原因。** 作者的另一个仓库 `~/project/stock`（放英伟达研究，下面叫 stock 仓库）里没有检查脚本，2026-11-26 是用本仓库的脚本去查的。建站脚本（`tools/build_sdd_site.py`，把 markdown 生成 spec 网站）是复制过去再手工改的，两份已经不一样。用户 2026-11-27 确认改掉这种做法。

**规则。** 检查脚本、建站脚本和它们依赖的文件，随 SDD 的 skill 一起安装。别的仓库直接运行 skill 安装目录里的那一份（目录的位置见 [ARD-DU](#ard-du)），对着自己的 `docs/` 检查和生成，不把脚本复制进自己的仓库。

现状：已经能这样用（IMPL-AF）。目录在哪里、钩子怎么启用，由 [ARD-DU](#ard-du) 定。stock 仓库里复制的那几份脚本还没有删，要在那个仓库里删。

**放弃的方案。** 每个仓库各放一份脚本：改一处要同步很多处，而且已经出现了不一致。

<a id="ard-co"></a>

### ARD-CO — 研究类文档的六条补充规则

**原因。** 2026-11-26 把 stock 仓库的英伟达研究改成研究类文档、再做反方质疑时，碰到六处标准没有规定的地方，当时只能临时处理。用户 2026-11-27 逐条确认了下面的做法。

**规则。** 细则写在 [research-standard design](../features/research-standard/design/research-standard-design.md) 的 DSGN-D、DSGN-F、DSGN-G、DSGN-H。

1. 每条判断写「确认」：人确认过的写确认的人和日期，没确认的写「待确认」。还有待确认的判断时，judgment-log 和 synthesis 的 `state` 不能写 `final`（定稿）。research-standard design 的 DSGN-C 原来沿用 parent design 的 DSGN-B（先问人再记），现在改成这一条。
2. 预测固定写「到期日」和「什么结果算错」两行，每条预测有一条监测项指向它。
3. evidence 表加「来源级别」一列，只写原文、转述、百科三种。
4. 证据和原文不一致时，划掉旧的一行并写明被哪条取代，再加新的一行。ARD-BM 说删除线只用在 decision-history；对研究类题目，judgment-log 和它目录下的 evidence 文件也可以用。
5. 哪条判断用了哪条证据，以判断的「依据」为准；evidence 表的「支持的判断」一列可以不写。
6. devil's advocate 挑战结论的报告和其他审查内容的报告放 `raw/review/`；采纳的内容直接写进判断，正文不写带日期的批注。

**放弃的方案。** 把没确认的判断全放在不提交的 `raw/` 里：换一台机器就丢了，而且已提交的判断里照样混着 AI 评的信心。把「来源级别」交给外部 skill：证据表记哪些信息属于格式，应当由标准规定。

**不划掉的决定。** ARD-BM 不划掉：它对其他文档仍然有效，本条只给研究类题目的 judgment-log 目录加了例外。用户 2026-12-05 确认，依据是 [ARD-CR](#ard-cr)。

**后来的修改。** 2026-12-28：六条细则的准确说法只写在 `SPEC-STANDARD.md` 的 Research topics 一节，见 [ARD-EL](#ard-el)。规则没有变。

<a id="ard-cn"></a>

### ARD-CN — 每次生成页面都升版本号

**原因。** ARD-CK 只管 skill 的版本。网页只印 git 短 sha，读者看不出手上这份是不是最新生成的。用户 2026-11-26 要求页面也升版本。

**规则。** 每次生成 spec 网站或 reader，本仓库的 build 号加 1，印在每个页面上。build 号记在 `docs/book/html/build-version.txt`，和 skill 的版本号分开。

spec-to-demo 生成的页面、用 Artifact 工具发布的页面同样处理：每次生成或重新发布，页面上的版本号加 1。只做比对的检查和 CI 里的重建不加号。

**放弃的方案。** 和 skill 共用一个版本号：没有 SDD PRD 的仓库（例如 stock）用不了，而且生成一次网页就要重新给 skill 盖戳。

**后来的修改。** “印在每个页面上”这一句已由 [ARD-CX](#ard-cx) 改为：只印在首页上。

<a id="ard-cm"></a>

### ARD-CM — 研究类题目用另一套文档名和编号

**原因。** 研究类题目用 prd、design 这些软件名字不专业，读者看不出每篇的角色。用户 2026-11-26 决定研究题目改用研究行业的名字。

**规则。** 分工大体不变，名字和编号换成 proposal（RQ-）、synthesis（SYN-）、judgment-log（KJ-）、monitoring-plan（MON-）、verification（VER-）。由 `type` 判断用哪一套。

证据写进 judgment-log 目录下的 evidence 辅助文件（EV-），只写摘要、网址、抓取日期，不放整篇原文；`raw/` 仍不提交。

一条预测只写在一条 KJ 里；MON 写触发条件，VER 写验证结果，都链到那条 KJ。synthesis 有一小节写本研究的方法。

做研究和挑战结论交给 academic-research-skills 这个 plugin（一次安装一组 skill 的插件）。spec-review 对研究类文档不判断结论对不对，其余检查照旧。具体规则写在 sub-feature [research-standard](../features/research-standard/design/research-standard-design.md) 的 design 里。

**不划掉的决定。** ARD-AE 不划掉（用户 2026-11-26 确认）。对研究类题目，它的「决定放 decision-history、调研放 raw/research」改为 judgment-log 和 evidence 文件。pipeline design 的 PIPE-K 链到本条。

**后来的修改。** “做研究和挑战结论交给 academic-research-skills”这一句已由 [ARD-CV](#ard-cv) 改为只适用于个人课题。2026-12-28：规则的准确说法只写在 `SPEC-STANDARD.md` 的 Research topics 一节，`research-standard-design.md` 留理由和例子，见 [ARD-EL](#ard-el)。规则没有变。

**放弃的方案。** 沿用软件名字：不专业。把 academic-research-skills 复制进本仓库：它禁止商用，而且更新频繁。

<a id="ard-cl"></a>

### ARD-CL — 划掉的内容保留，压缩时先压它

**原因。** 划掉的 ARD 行说明一条规则为什么变了，删掉就查不到来龙去脉。ARD-BE 划掉后剩下的两句也一样保留。

**规则。** 划掉的行和它的 Evidence Appendix 一律保留。某篇文档超过行数上限、必须压缩时，先压缩已划掉的内容（例如合成一行并链到新 ARD），再动别的；L1 内容仍不能删。

**放弃的方案。** 定期清理划掉的行：会丢掉历史。

<a id="ard-ck"></a>

### ARD-CK — 每次 build 升版本号

**原因。** ARD-CC 只说印版本号，没说什么时候升。印戳的是五个 `SKILL.md`：spec-write、spec-review、wayfinder、spec-organize、spec-pipeline。版本不升，两次不同的 build 印出同一个号，起不到标来源的作用。

**规则。** 每次运行 `build_spec_skills.py`（不带 `--check`），先把 parent PRD 的 `version` 末位加 1，例如 `1.0.0` 变成 `1.0.1`，再印进 `SKILL.md`。`--check` 只比对，不升版本。

**重述。** 本条推翻 ARD-CC 里放弃「自动升版」的部分，ARD-CC 因此划掉。其余仍有效：版本号只写在 parent PRD 的 `version`；脚本写入版本、日期、git 短 sha，拒绝重复键（TST-Y）；失败处理、信息来源可信度分级、数据清理、迁移策略故意不定义，旧文档不迁移（ARD-AF 经 ARD-CC 的重述）。

**放弃的方案。** 每次由人决定升哪一位：每次都要人判断，容易忘。

<a id="ard-cj"></a>

### ARD-CJ — 复核跑 5 次，Claude 再核对

**原因。** 2026-11-24 夜里，MUST-B 在相关内容没变的情况下出现过一次 2 比 1 的翻转，说明 3 次太少。DeepSeek 的结论本身也可能错。

**规则。** `judge_deepseek.py` 默认跑 5 次：至少 4 次通过算通过，至少 4 次不通过算不通过，其余算有分歧，按不通过计。

**规则（续）。** Claude 逐条核对不通过和有分歧的结论，把同意或不同意及理由写进 `claude_audit`。Claude 不同意时报告用户，不自己改判；Python 检查的结果仍不能推翻。

**范围。** 本条管 `judge_deepseek.py` 的复核（TST-L）。TST-V 的可读性判分另有门槛，不变。Claude 不同意的条目在用户决定前仍算没通过。

**重述。** 本条推翻 ARD-AD「复核跑 3 次」的部分，ARD-AD 因此划掉。其余仍有效：生成 gold 跑 3 次；gold 由案例、版本、范例、标注组成；跑分结果和报告不提交（复核结论文件 `judgments/` 例外，要提交，测试靠它判断结论过没过期）；四个非软件例子写进 skill 正文，不在本仓库建 gold；只有 DeepSeek 的 API，不同模型之间的偏差标为 Unverified。

**规则（补）。** 重跑时，题目、结论、票数分布和语料 sha 都没变的条目，保留上次的 `claude_audit`；有任何一项变了就清空，等 Claude 重新核对。

**放弃的方案。** 5 次都一致才通过：次数越多越容易因一次波动失败。换更贵的模型：仍是一个模型说了算。

**后来的修改。** 判分模型由 [ARD-DG](#ard-dg) 改为 Claude Haiku，脚本改名为 `judge_claude.py`；5 次 4 票和 `claude_audit` 的规则不变。「只有 DeepSeek 的 API」一句改为：只用 Claude Haiku。

<a id="ard-ci"></a>

### ARD-CI — spec-review 的三份审查参考

**原因。** 契约说 skill 只读三份标准文件，spec-review 的正文却还加载另外三份，两处说法不一致。

**规则。** spec-review 另读三份审查参考：`CONTENT-PRIORITY.md`（哪些是 L1 必有内容）、`AUTHORITY-BY-CONCERN.md`（每件事以哪篇为准）、`SPEC-SCOPE.md`（design 不写实现细节）。

它们支撑审查里的具体检查，不是写作标准，spec-write 不必读。

**放弃的方案。** 并进 SPEC-STANDARD.md：标准文件变长，写作时又用不到。

**后来的修改。** 2026-12-27：`SPEC-SCOPE.md` 里「design 不写什么」的清单搬到了 `SPEC-STANDARD.md` 的第 2 章，`SPEC-SCOPE.md` 改成引用它；三份审查参考照旧，见 [ARD-EG](#ard-eg)。

**后来的修改。** 2026-12-28：哪类事实以谁为准的表和 L1 到 L4 的定义写进了 `SPEC-STANDARD.md`，写作时也用得到；三份审查参考照旧，和标准不一样时以标准为准，见 [ARD-EL](#ard-el)。

<a id="ard-ch"></a>

### ARD-CH — wayfinder 负责进度规则

**原因。** spec-pipeline 不再是入口 skill 以后，pipeline design 的 PIPE-A-D、PIPE-A-E、PIPE-A-F、PIPE-H、PIPE-E-A 没有 skill 负责。

另外，名字没定时进度全记在 `CLAUDE.local.md` 一处，几个 feature 同时进行就会互相覆盖。名字没定时的暂定名、粗略 PRD 和背景也一起移进地图文件。

**规则。** wayfinder 的地图目录就是进度记录：`map.md` 加 `issues/` 下每个 brief 一个文件。名字没定时放在 `docs/state/wayfinder-<暂定名>/`，定了以后整个移到 `docs/features/<f>/raw/state/wayfinder/`，都不提交。

每个 feature 一个地图目录，互不覆盖；任务再小也建地图。CLAUDE 层只记当前地图的路径（ARD-CG）。

**规则（续）。** 重新开始时读地图给出回顾。阻塞与否以 design 的问题清单（QUES-*）为准，有标「是」的没解决就不进入 Downstream；处理它的 brief 写明 QUES 编号。提交前问要不要跑 spec-review，用户说不跑就记进地图。

**重述。** 本条推翻 ARD-BX「交付物只有两个」，以及 ARD-BT、ARD-BU「进度记在 CLAUDE.local.md」的部分，三条因此划掉。

仍有效的部分：spec-write、spec-review 读三份标准文件，标准文件不算交付物；Map 以访谈为主；非软件难题留在本 PRD；人在 Map 确认名字后才建 feature 目录；spec-organize 和 spec-pipeline 不是交付物。

**放弃的方案。** 交给 spec-write：正文变重，名字没定时的冲突还要另想办法。先标 Unverified：规则一直没人执行。改写 wayfinder 会和上游 mattpocock/skills 分叉，接受这个代价。

**后来的修改。** 「用户说不跑就记进地图」一句已由 [ARD-CQ](#ard-cq) 改为：写进提交说明的 `Spec-Review:` 一行。

**后来的修改。** 地图的位置、「任务再小也建地图」和「CLAUDE 层只记地图路径」已由 [ARD-CT](#ard-ct) 改为：地图是私有 tracker 里的 issue，有要定的事才建，CLAUDE 层记 tracker 和地图 issue。

**后来的修改。** 2026-12-27：「提交前问要不要跑 spec-review」由谁来问，已由 [ARD-EI](#ard-ei) 改为 spec-write，用户同意就由它调用 spec-review；wayfinder 的正文仍写着这一条。「放弃的方案」里的「交给 spec-write」只对这一条不再成立，回顾和进度记录仍归 wayfinder。

<a id="ard-cg"></a>

### ARD-CG — CLAUDE 层写在哪个文件

**原因。** DSGN-C 要求规范也写进 CLAUDE 层，但本仓库没有 `CLAUDE.md`，只有不提交的 `CLAUDE.local.md`。

**规则。** 按顺序找：项目里有 `CLAUDE.local.md` 就写它；没有就写 `CLAUDE.md`；两个都没有，问用户要不要新建，不自己建。

**放弃的方案。** 一律新建 `CLAUDE.md`：会把个人设置提交进仓库。

**后来的修改。** [ARD-DB](#ard-db) 改了「两个都没有，问用户要不要新建」：当前 feature 一律写在 `CLAUDE.local.md`，没有就新建。

<a id="ard-cf"></a>

### ARD-CF — 网页什么时候重建

**原因。** TST-R 要求提交的网页和 markdown 一致，spec-write 却规定用户要求时才重建，两条冲突。

**规则。** spec-write 改完 markdown，告诉用户哪些网页还没更新，问要不要现在重建。commit 前必须重建，让提交的网页和 markdown 一致；推送 master 后 CI 再重建并部署（ARD-CD）。

**放弃的方案。** 不再提交 HTML、只靠 CI 生成：在本地分支上就看不到网页。

<a id="ard-ce"></a>

### ARD-CE — 新建文件不受改动上限限制

**原因。** 上限是为了让每次修改都看得清（ARD-BP）。新建的文件没有旧内容可对比，拆成十几次只多出步骤。

**规则。** 上限只管修改已有文件。新建一个文件可以一次写完，但仍要符合行数上限（PRD-D）。从已有文件挪出内容另建分篇，算修改，不算新建。

**重述。** 本条推翻 ARD-BP 没区分新建和修改的部分，ARD-BP 因此划掉。其余仍有效：修改 `docs/` 下已有的 markdown，每次不超过 10 行并且不超过 200 字符；更大的改动拆开，或经人授权。

**放弃的方案。** 新建文件也按 10 行拆：步骤多，看不出好处。

**后来的修改。** 「或经人授权」的做法由 [ARD-ED](#ard-ed) 写明：AI 申请例外，记在 Change Log 里，不再记 ARD。

<a id="ard-cd"></a>

### ARD-CD — 用 GitHub Pages 发布网站

**原因。** 网站只在本地能看；还有 6 个旧页面从首页点不到，读者找不到也不知道它们过期了。

**规则。** 只从 master 部署。CI 先运行 `build_sdd_site.py` 和 `build_sdd_reader.py`，再用 `check_site_reachable.py` 确认每页都能从首页点到（TST-Z）。从首页点不到的旧页面删掉。

**放弃的方案。** 直接发布已提交的 HTML（忘了重建就发布旧页面）；工作分支也部署（会互相覆盖线上版本）。

<a id="ard-cc"></a>

### ARD-CC — spec bundle 版本戳

**原因。** skill 正文由 spec 提炼；spec 改了以后，看不出手上的 skill 对应哪一版 spec。

**规则。** 版本号只写在 parent PRD 的 `version`。脚本把版本、日期、git 短 sha 写进 `SKILL.md`；`--check` 比对版本、拒绝重复键（TST-Y）。迁移策略仍不定义。

本条推翻 ARD-AF 里「不定义版本」的部分，ARD-AF 因此划掉，其余在此重述：失败处理、信息来源可信度分级、数据清理、迁移策略故意不定义；不迁移旧文档。

**放弃的方案。** 每个 `SKILL.md` 手写版本号；按 semver 自动升版。

<a id="ard-cb"></a>

### ARD-CB — 离线可读范围

**原因。** 插图内嵌进网页后，如果 reader PRD 的 PRD-O「直接打开就能读」要求完全不联网，字体和 Mermaid（把文字描述画成流程图的脚本）就加载不了。

**规则。** MUST：断网时正文和 SVG 插图能读；字体和 Mermaid 可以从网上加载。

**放弃的方案。** 全站严格零联网（与 Mermaid、字体策略冲突）。

<a id="ard-ca"></a>

### ARD-CA — 插图与站点样式

**原因。** 只有文字的 spec 难读；Mermaid 自动排的版不像人精心画的图；构建网页时再让 AI 画图，每次结果都不一样。

**规则。** 写 spec 时用 diagram-design 画 SVG，文件名 `<文档名>-fig-<主题>.svg`，放在引用它的 md 旁边；网页配色用 diagram-design 的默认颜色；图里有正文没有的内容或与正文矛盾，spec-review 报 severity 3。

**重述。** 本条推翻 ARD-BE「图只画流程、状态用表格不用图」的部分，SPEC-PRESENTATION 列的形状都可以画图。其余仍有效：图不能出现正文里没写的事实（MUST，见上面的规则）；步骤数和所在章节一致（NICE，ARD-BN）。另加 NICE：一张图不超过 9 个节点、12 条边。

**放弃的方案。** 仅在 build 时让 AI 重画；只把配色套在 Mermaid 上。
**后来的修改。** 用户 2026-12-12 定了新方向：图尽量都用 Mermaid（[ARD-CU](#ard-cu)）。`report` 先照做，已有的 SVG 图怎么迁还没定。
用户 2026-12-25：design 的 `## Flow` 一节里，流程图就是正文，可以只有图（[ARD-DI](#ard-di)）。

<a id="ard-bz"></a>

### ARD-BZ — 补记两次编号迁移

**原因。** document-standard 的 DSGN-F 规定：确实要改编号时，要记一条 ARD。2026-11-20 有两次改编号只引用了通用规则 ARD-AP，没有自己的 ARD。

**规则。** parent design 的规则小节 §4 到 §8 改为 DSGN-A 到 DSGN-E，因为编号不能用纯数字。reader design 里 Implementation Decisions 表的 DSGN-N-H、DSGN-N-I 和同名小节重号，表里的改为 DSGN-N-M、DSGN-N-N。两处的对照表都留在原文件里。

<a id="ard-by"></a>

### ARD-BY — 全站样式统一降为 NICE

**原因。** reader PRD 的 PRD-L 把全站样式统一写成功能需求，reader design 的 DSGN-N-D 却标为 NICE，两处不一致。

**规则。** 人选择降级：PRD-L 改为 NICE。样式不统一时只提醒，不算失败。页面能不能读懂由其他 MUST 保证（编号可见、标题层级可分、不在运行时读 `.md`）。

**放弃的方案。** 改回 MUST：样式统一很难用脚本判定，容易误报。

<a id="ard-bx"></a>

### ARD-BX — 标准文件是三份

**原因。** parent design、skill 契约和 PRD 只列了两份标准文件，但 reader design 和 spec-write 的 SKILL.md 还读第三份 `skills/spec-html-standard/SPEC-HTML-STANDARD.md`。spec-review 要审 HTML 页面，也需要这一份。

**规则。** 两个 skill 读三份标准文件：`SPEC-STANDARD.md` 讲路径、权限、写什么和证据；`SPEC-PRESENTATION.md` 讲文字、格式和表格；`SPEC-HTML-STANDARD.md` 讲 HTML 页面。ARD-AJ 说标准写在 SPEC-STANDARD.md 和 SPEC-PRESENTATION.md，这仍然成立，本条只是加上第三份，不推翻 ARD-AJ。推翻 ARD-BH 里「两份标准文件」的说法；ARD-BH 其余部分仍然有效，在此重述：交付物只有 spec-write 和 spec-review 两个 skill；三份标准文件是它们的输入，不算交付物；spec-organize 和 spec-pipeline 也不是交付物。

**放弃的方案。** 把 HTML 规则并进 SPEC-PRESENTATION.md：要改非 spec 文件，而且 markdown 和 HTML 的规则混在一起不好找。

<a id="ard-bw"></a>

### ARD-BW — raw/ 文件可以单独作为证据

**原因。** `raw/` 不提交，别人点开是死链；但 pipeline design 的 PIPE-L、SPEC-STANDARD 和 ARD-AE 都接受 `raw/` 路径作证据。规则互相矛盾。

**规则。** 人选择接受：结论写进正式文档，证据可以只是一个 `raw/` 路径，即使其他读者打不开。链接检查不把指向 `raw/` 的链接算作死链。

**放弃的方案。** 证据必须有 URL、ARD 或 commit，`raw/` 只能作额外指引：更严谨，但调研阶段的大量笔记就没法引用。

<a id="ard-bv"></a>

### ARD-BV — 格式修正可以由 Lint 直接做

**原因。** pipeline design 的 PIPE-A-C 说所有修改都由 spec-write 做；但 document-standard 的 DSGN-L、skill 契约和 ARD-P 都允许整理工具直接修格式问题。

**规则。** 内容的增删改由 spec-write 做。格式类 MUST（例如标题写法、frontmatter 字段）可以由整理工具的 Lint 模式直接修。两者都受 ARD-BP 的改动上限约束。

**放弃的方案。** Lint 只报告不改：每个小格式问题都要绕一次 spec-write，太慢。

<a id="ard-bu"></a>

### ARD-BU — 人确认后才建 feature 目录

**原因。** pipeline design 里，Create 阶段（PIPE-C、PIPE-G）说要用 feature create 命令建目录，但 PIPE-D 和 Implementation Decisions 说人在 Map 阶段确认后才建。Map 在 Create 之后，两者矛盾。

**规则。** Create 阶段只把暂定的 feature 名字和进度记在 `CLAUDE.local.md`（ARD-BT）。人在 Map 阶段确认拆法和名字之后，才用 feature create 命令建 `docs/features/<f>/`。

**放弃的方案。** Create 就建目录：名字还没定就建，事后改名会留下死链。

<a id="ard-bt"></a>

### ARD-BT — 重申 ARD-U、ARD-V 仍然有效的部分

**原因。** ARD-U 和 ARD-V 在日志里整行被划掉，但它们只有一部分被推翻：ARD-U 被推翻的是「spec-pipeline 是入口」，ARD-V 被推翻的是「为四个例子建 gold」。剩下的部分仍是现行规则（PRD-J、pipeline design 的 PIPE-D、PIPE-H、PRD-K），却挂在已划掉的决定上，读者会以为这些规则也作废了。

**规则。** 下面三条仍然有效，以本条为准：Map 阶段以访谈为主，产出由 AI 判断；进度在 feature 名字定之前记在 `CLAUDE.local.md`，定了以后记在 `docs/features/<f>/raw/state/`；非软件难题留在本 PRD，用同样五篇文档。

<a id="ard-bs"></a>

### ARD-BS — 可以中英文混合；Problem Statement 保留原话

**原因。** ARD-BK 要求正文统一为中文。审查时发现 PRD 的 Problem Statement 是作者原话，中英文混写，标题带 1 到 5 的编号。人决定保留原样：读着通顺比形式统一更重要。

**规则。** 正文可以中英文混合，只要读着通顺。英文术语第一次出现时要解释，或者收进术语表。Problem Statement 可以保留作者原话，包括原来的编号标题。推翻 ARD-BK 里「正文统一为中文」的说法。ARD-BK 其余部分仍然有效，在此重述：2026-11-20 这次整理是人明确授权的大改，可以大段重写；术语表放在 parent design 附录；单次改动上限在这一批暂停。

本条也给 ARD-AW 加了一个例外，ARD-AW 因此划掉，在此重述：必需章节（`##` 级）的标题用英文、不编号；其他章节只有写有序步骤时才编号；例外是 Problem Statement 下面作者原话的小标题可以保留编号。

**后来的修改。** 脚本或 skill 读取的关键字中英文都算对（[ARD-EA](#ard-ea)）。

<a id="ard-br"></a>

### ARD-BR — pipeline 子条款改用字母

**原因。** document-standard 的 DSGN-F 规定编号后面只用字母，但 pipeline design 的子条款用了数字（PIPE-A1、PIPE-E1）。人选择改名，不开例外。

**规则。** PIPE-A1 到 PIPE-A6 改为 PIPE-A-A 到 PIPE-A-F；PIPE-E1 到 PIPE-E3 改为 PIPE-E-A 到 PIPE-E-C；PIPE-F1、PIPE-F2 改为 PIPE-F-A、PIPE-F-B。新旧对照表在 pipeline design 的 Further Notes（ARD-AP）。

**放弃的方案。** 记一条例外，允许子条款用数字：改动最小，但标准里就多了一条特例。

<a id="ard-bq"></a>

### ARD-BQ — 六种文档都可以拆分篇

**原因。** ARD-F 只允许 design 和 impl-plan 拆分篇，理由是其他四种不会无限变长。但后来 document-standard 的 DSGN-B 给六种文档都定了分篇的命名规则，DSGN-J 也允许 decision-history 拆分篇，document-standard 还已经有一个 PRD 分篇（reader PRD）。规则和实际做法都已经超出了 ARD-F。

**规则。** 六种文档都可以拆分篇。有分篇时，必须有入口文件 `<f>-<type>.md`，入口文件链到各分篇。document-standard 因此补上入口文件 `document-standard-prd.md`。推翻 ARD-F。

**放弃的方案。** 维持 ARD-F、收紧 DSGN-B：reader PRD 会变成违规文件，又不能随意改名。允许只有分篇、没有入口：读者不知道从哪篇开始读。

<a id="ard-bp"></a>

### ARD-BP — 改动上限两条都要满足

**原因。** ARD-K 写的是「10 行或 200 字符，满足其一即可」。按字面理解，一行 5,000 个字符的改动也算合规，这违背了「小步改、每步能看清」的本意。

**规则。** AI 每次改 `docs/` 下的 markdown，必须同时满足两条：不超过 10 行，并且不超过 200 字符。更大的改动拆成多次；确实需要一次大改，要人明确授权并记一条 ARD。推翻 ARD-K 里「满足其一即可」的部分，ARD-K 其余内容由本条完整重述。

<a id="ard-bo"></a>

### ARD-BO — 可读性是通过条件

**原因。** PRD-M 把可读性定为硬需求，却又写「不作为通过条件」，等于没有要求。这套方法要解决的问题之一就是「人读不过来」（PRD Problem Statement 第 4 点），可读性必须能挡住交付。

**怎么判。** 一个 LLM 扮演本科程序员，只读被测的那一篇和 parent design 的术语表（本行在 2026-11-20 原地修订，加上术语表，和 PRD-M、TST-V 一致；ARD-AN 允许原地修订）。脚本从这篇的编号条目（`PRD-*`、`DSGN-*`、`PIPE-*`、`IMPL-*`、`TST-*`、`ARD-*`）各出一道题，例如「PRD-F 规定多人决定冲突时怎么办」。再出一组对照题：不给文档直接问，能答对的题说明太容易，作废。答对率不足，或者有第一次出现时没有解释、术语表里也没有的词，这篇就不通过。具体门槛写在 test-plan 的 TST-V。

**放弃的方案。** 只让 LLM 打一个「好不好读」的分：主观，同一篇文档两次打分可能差很多。用句长、词频这类可读性公式打分：看不出术语有没有解释。ISO 24495-1（简明语言标准）讲的是原则和真实读者测试，不是公式；TST-V 让模型扮演读者答题，借的正是这个思路。

**影响。** 修改 PRD-M；ARD-W 的「读懂才算通过」保留，并补上具体做法。

<a id="ard-bn"></a>

### ARD-BN — 规则分 MUST 和 NICE 两级

**原因。** 2026-11-07 一天加了二十多条格式规则。作者为了逐条满足，只好把句子压成关键词和编号，文档越来越像给机器读的。规则越多，越没人读得完。

**怎么分。** MUST 是违反后 spec 会写错、会丢信息、会互相矛盾的规则。NICE 是格式上的偏好，spec-review 可以提，但不算失败。下面八条降为 NICE：

| 决定 | 内容 | 为什么只是偏好 |
|---|---|---|
| ARD-AL 的后半句 | 每节写明哪份文档对这些事实有权威 | 「一个事实只写一处」已经是 MUST，这句是额外的标注 |
| ARD-AM | 步骤编号是位置，不是永久编号 | 只影响引用方式 |
| ARD-AN | 就绪程度、原地修订、按负责人分组 | 都是允许怎么写，不是必须怎么写 |
| ARD-AR | 不变量写成表格 | 写成清楚的句子也不会错 |
| ARD-AZ | §N 链接落点、步骤范围不重叠 | 链接打不开已经由 ARD-AP 管 |
| ARD-BA | HTML 更新记录覆盖每个日期 | HTML 是派生物 |
| ARD-BB | 问题清单的数量统计 | 数错一个数不影响规则本身 |
| ARD-BE | 图的规则 | 画法偏好 |

ARD-AX 和 ARD-AY 本来就是「允许」，不是要求，不受影响。其他规则保持 MUST。

**放弃的方案。** 全部保留、只改写法：规则数量不变，作者负担不变。全部删掉：会丢掉其中有用的写法建议。

<a id="ard-bm"></a>

### ARD-BM — 删除线只用在 decision-history

**原因。** 2026-11-18 在 document-standard 的 DSGN-F 加了一条「改正文时不删旧句，划掉后在旁边写新句」。几轮下来，test-plan 的资产表一个格子里有三处删除线，读者分不清哪句是现行规则。这条规则还和 ARD-AS（删除线只留给 decision-history）直接矛盾。

**规则。** 正文只写现行规则。推翻旧说法时，在新句后面链到对应的 ARD。旧版本可以从 git 历史和 decision-history 里找到。错别字直接改。本决定重申 ARD-AS，撤销 2026-11-18 那条规则。

**放弃的方案。** 保留正文删除线：历史已经有 decision-history 和 git 两处记录，正文再记一次是重复，而且越积越难读。

**后来的修改。** 研究类题目的 judgment-log 和它目录下的 evidence 文件也可以用删除线（[ARD-CO](#ard-co)）。

<a id="ard-bl"></a>

### ARD-BL — 打分用的 gold 是 iPhone 案例

**原因。** 评测的做法是：给 skill 同一份需求和背景资料，看它写出的 spec 和 gold 有多接近。ARD-BJ 把这套 SDD spec 定为 gold，但它没有对应的「输入需求」，skill 无从生成它，所以没法打分。如果拿 skill 去审 gold 本身，又成了自己考自己：改 gold 就能提高分数。

**规则。** 打分用的 gold 是 iPhone 购买案例 `skills/spec-organize/tests/gold/v1/`：有需求 `requirement.md`、背景资料 `context.md`、范例 `exemplar/` 和标注 `annotations.yaml`。这套 SDD spec 是写法样板：spec-review 拿它当审查对象，找出它不满足自己标准的地方，但它不参与打分。推翻 ARD-BJ。

**放弃的方案。** 保留 ARD-BJ 并补写一份输入需求：需求是事后补的，等于按答案出题。四个非软件例子各建一个 gold：ARD-AD 已决定这四个例子不在本仓库建 gold。

<a id="ard-bk"></a>

### ARD-BK — 本次整理是授权的大改

人在 2026-11-20 明确授权这一批整理：正文统一改成中文（必需章节标题和编号仍是英文，见 document-standard 的 DSGN-E；后来 [ARD-BS](#ard-bs) 放宽为允许中英文混合）；可以大段重写，但要保留原意；缩写和术语集中解释在 [parent design 附录](../design/spec-driven-development-design.md#glossary)。这一批暂停「每次不超过 10 行或 200 字符」的上限（ARD-K），这一批结束后恢复。做法和 ARD-AI 相同。

<a id="ard-bj"></a>

### ARD-BJ — gold spec 就是这套 spec（已被 ARD-BL 推翻）

当时的想法是：这套 spec 本身就是写得最好的样板，评测通过就意味着写出了这样的 spec。后来发现它没有输入需求，无法用来打分，见 [ARD-BL](#ard-bl)。

<a id="ard-bi"></a><a id="ard-bi--left-sidebar-numbers-and-hierarchy"></a>

### ARD-BI — 左侧栏的序号和层级

左侧栏按层级排列，序号可见：1 prd、2 decision-history、3 design、4 impl plan、5 test plan、6 how to。sub-feature 不放在 design 下面，而是单独一组，编号 10，每个 sub-feature 在这组下展开。design 的分篇和 reader 放在 3 design 下面。pipeline 在左侧目录里没有单独的页面，它的内容收在 reader 汇编页里。原因：读者先按顺序读 prd、决定、design，序号让顺序一眼可见。

**后来的修改。** 每行的字体和展开符号的位置由 [ARD-CS](#ard-cs) 规定：序号和标题同一字体，展开符号占同一列。

<a id="ard-bh"></a><a id="ard-bh--deliverable-is-only-spec-write-and-spec-review"></a>

### ARD-BH — 交付物只有 spec-write 和 spec-review

对外交付的只有两个 skill：spec-write 负责写，spec-review 负责审。`SPEC-STANDARD.md` 和 `SPEC-PRESENTATION.md` 是这两个 skill 要读的文件，不单独算交付物。spec-organize 和 spec-pipeline 也不在交付物里。ARD-AJ 只说了标准写在哪里，没说它们算不算交付物；本条补上这一点。标准文件后来增加到三份，见 [ARD-BX](#ard-bx)。原因：使用者只调用 skill；标准文件单独交付没有用处。

<a id="ard-bg"></a>

### ARD-BG — 全站一个网站，左边是目录

`docs/book/html/index.html` 列出所有 feature。每篇 spec 的 HTML 是目录里的一行。打开一个 feature，左边是这个 feature 的目录，右边是正文。原因：读者要在多篇文档之间来回跳，一个网站比一堆独立的 HTML 文件好找。推翻 ARD-AH 的「reader 是唯一的 HTML 交付物」：现在 reader 是网站里的一页。ARD-AH 里「旧的摘要页删除」已经执行，仍然有效。

<a id="ard-bf"></a>

### ARD-BF — spec 的 HTML 放在 book 下

`docs/book/html/` 的目录结构和 `docs/features/` 一样。parent 的汇编页是 `docs/book/html/<parent>/<parent>-reader.html`；其他 spec 的 HTML 用相同的相对路径，只把扩展名换成 `.html`。markdown 留在 `docs/features/`。原因：HTML 和 markdown 混在一起，容易被误当成权威文件。

<a id="ard-be"></a>

### ARD-BE — 图只画流程

一个流程一张图。图里的步骤数要和它所在章节写的步骤范围一致。状态用表格写，不用图。图不能出现文字里没写的事实。原因：图里多出来的事实没人维护，很快就和文字不一致。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-bd"></a>

### ARD-BD — 外部 gold 只留清单

清单记录：源仓库路径、有问题的那个 commit、修好后的 commit、应该找出的问题、允许漏掉的问题。别人的 spec 原文不复制进本仓库。原因：那些 spec 不是公开的。

<a id="ard-bc"></a>

### ARD-BC — 引用处的状态与问题清单一致

在正文里提到某个 QUES 时，旁边写的「未决」或「已决」必须和问题清单里一致。原因：清单里已经关闭的问题，正文还说它未决，读者会被误导。

<a id="ard-bb"></a>

### ARD-BB — 问题清单的数量要对得上

清单里写「共 N 个问题」，N 必须等于实际行数；按状态统计的数量也一样。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-ba"></a>

### ARD-BA — HTML 更新记录覆盖每个日期

手工维护的 reader 页面，它的更新记录要包含 markdown Change Log 里的每一个日期。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-az"></a>

### ARD-AZ — 章节链接和步骤范围

写成「§N」的链接要落在第 N 节，或它的上一级、下一级。同一文档里的步骤范围不能重叠。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-ay"></a>

### ARD-AY — 问题清单可以代替子问题归属表

如果每个子问题都已经是问题清单里的一行，并且每行都写了负责人和依据，design 可以只放一个链接，不必再抄一张归属表。原因：同一件事记两处，迟早不一致。

<a id="ard-ax"></a>

### ARD-AX — 可以加 Ready 列

Decision Log 可以加第四列 Ready，表示这条决定是否已经可以执行。仍然不能加 Status 列和 Supersedes 列：状态写在正文里，推翻关系用删除线加链接表示。

<a id="ard-aw"></a>

### ARD-AW — 只有步骤类章节可以编号

必需章节的标题用标准规定的英文原文，不加编号。专门写一串有序步骤的章节可以编号。原因：检查脚本按标题原文找必需章节；编号会让标题对不上。

<a id="ard-av"></a>

### ARD-AV — 必需章节只写在入口文件

design 拆成多篇时，13 个必需章节只要求写在入口文件 `<f>-design.md`。其他分篇在开头链回入口，只写自己负责的那部分。原因：每个分篇都写 13 节，大部分会是空话。

**后来的修改。** 必需章节减到 5 个（[ARD-DY](#ard-dy)）。

<a id="ard-au"></a>

### ARD-AU — 翻译副本只放本地

`<name>.<lang>.md` 这样的翻译副本不提交。副本开头写明以 `<name>.md` 为准。副本里的标题可以翻译。原因：提交的翻译副本会和原文慢慢不一致，又没人负责同步。

<a id="ard-at"></a>

### ARD-AT — 完成标准、顺序、mock

每个 `IMPL-*` 写明完成标准。先做只读的部分，再做会写入的部分。对方的接口还没上线时，先写一个 mock 代替。原因：没有完成标准的任务不知道什么时候算做完；先写后读容易把数据写坏。

<a id="ard-as"></a>

### ARD-AS — 正文推翻旧说法时链到新 ARD

正文不再成立的句子直接改写，并链到推翻它的 ARD。删除线只留给 decision-history。错别字直接改。[ARD-BM](#ard-bm) 重申了这条。

<a id="ard-ar"></a>

### ARD-AR — 不变量写成表格

不变量是「任何时候都必须成立的事」。把它写成表格：哪些记录必须存在，或者哪些状态绝不能出现，各由谁来保证。原因：一句口号没法检查。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-aq"></a>

### ARD-AQ — 引用代码时写明 commit

design 或 impl-plan 里写「某文件第几行」时，同时写明是哪个 commit 的。原因：代码会变，行号会移动；不写 commit，以后没人知道当时指的是哪一行。

<a id="ard-ap"></a>

### ARD-AP — 保留旧锚点

编号迁移时，保留一张新旧编号对照表。标题改名时，把旧的锚点留在新标题上方。原因：其他文档里的旧链接不会因此失效。

<a id="ard-ao"></a>

### ARD-AO — 每个 feature 一份问题清单

很多文档都提到同一批问题时，只在一处列出，其他文档链过去。每个条目编号是 `QUES-` 加字母，写明问题、目前答案、负责人。原因：同一个问题记在三处，关掉一处另外两处还开着。

<a id="ard-an"></a>

### ARD-AN — 就绪程度和原地修订

一条决定可以写「这边已经定了，在等另一个团队」。同一行的措辞可以原地修订。未决事项按负责人分组。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-am"></a>

### ARD-AM — 步骤编号只是位置

步骤编号表示它在流程里的位置，不是永久编号。插入一步时，这一节和引用它的地方一起重新编号。按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-al"></a>

### ARD-AL — audience 字段

frontmatter 的 `audience` 可以是 `internal` 或 `external`。不写不算错，所以已有文档不受影响；写了其他值就算错。原来的后半句「每节写明哪份文档对这些事实有权威」按 [ARD-BN](#ard-bn) 降为 NICE。

<a id="ard-ak"></a>

### ARD-AK — markdown 是全文

脚本生成的 reader 每次从 markdown 重新生成。手工维护的 HTML 要在页面里写明源文件路径和源文件的 sha256；源文件变了而 HTML 没变，检查就会报「过期」。原因：HTML 是给人读的副本，不能比 markdown 旧。

<a id="ard-aj"></a><a id="ard-aj--entry-skills-are-spec-write-and-spec-review"></a>

### ARD-AJ — 入口 skill 是 spec-write 和 spec-review

使用者从 spec-write 和 spec-review 进入。路径、权限、写什么、证据这些规则写在 `skills/spec-organize/SPEC-STANDARD.md`；文字、格式、表格这些表达规则写在 `skills/spec-html-standard/SPEC-PRESENTATION.md`。spec-organize 和 spec-pipeline 不再是入口。推翻 ARD-AB。原因：四个 skill 让使用者不知道该从哪个开始；写和审两个动作已经覆盖全部场景。

**后来的修改。** 标准文件现在是三份：加了讲 HTML 页面的 `SPEC-HTML-STANDARD.md`（见 [ARD-CH](#ard-ch) 的重述）。

**后来的修改。** 2026-12-27：「使用者从 spec-write 和 spec-review 进入」一句已由 [ARD-EI](#ard-ei) 改为：做 spec 的事从 spec-write 开始，提交前由它问要不要审查，用户同意就由它调用 spec-review；spec-review 仍可单独叫。

**后来的修改。** 2026-12-28：`SPEC-STANDARD.md` 写在 document-standard 的 `design/` 目录，`skills/spec-organize/` 下的是脚本复制的副本，见 [ARD-EL](#ard-el)。

<a id="ard-ai"></a>

### ARD-AI — 那一次合并是授权的大改

人明确授权了一次性合并 SDD 的 spec 文档。那一批允许超过 10 行或 200 字符的改动，之后恢复上限。

<a id="ard-ah"></a>

### ARD-AH — reader 是唯一的 HTML 交付物（已被 ARD-BG 推翻）

`spec-driven-development-reader.html` 是给人读的交付物。旧的摘要页 `spec-driven-development.html` 删除，原来指向它的链接改指 reader。后来改成全站一个网站，reader 是其中一页，见 [ARD-BG](#ard-bg)。

<a id="ard-ag"></a>

### ARD-AG — 收敛由规则判断

pipeline design 的 PIPE-E-A 到 PIPE-E-C（收敛条件）自动检查。每个未决事项都要标明是否阻塞（写在问题清单的「阻塞」列）。只要还有阻塞的事项，就不能进入下游。原因：让 AI 自己判断「够稳了」，它总会说够稳了。

**后来的修改。** 这一列现在叫 `Blocking`（[ARD-EA](#ard-ea)）。

<a id="ard-af"></a>

### ARD-AF — 故意不定义的事项

失败处理、skill 和 spec 的版本管理、信息来源可信度分级、数据清理，都故意不定义。已有的不合规 feature 不迁移，只修 SDD 自己这套文档。原因：先把核心流程做对，这些事项等有真实需求再定。

<a id="ard-ae"></a>

### ARD-AE — 非软件问题的对应关系、归属和证据

非软件问题也用同样五篇文档：调研笔记放 `raw/research/`，决定放 decision-history，方案和执行步骤放 design 和 impl-plan，验证放 test-plan。每个有子问题的 design 都有一张子问题归属表，每个子问题标明「AI 查」「人决定」或「AI 查完人决定」。每个结论都有来源；查不到的写 `UNKNOWN`。测不了的项写成 `Unverified: <原因>（<什么条件下能测>）`。

**后来的修改。** 对研究类题目，决定和调研改记在 judgment-log 和 evidence 文件里（[ARD-CM](#ard-cm)）。

<a id="ard-ad"></a><a id="ard-ad--eval-uses-deepseek-flash-with-3-independent-runs"></a>

### ARD-AD — 评测用 deepseek-flash 跑 3 次

目前只有 DeepSeek 的 API 可用，所以生成 gold 和判分都用 `deepseek-flash` 独立跑 3 次。不同模型之间的偏差暂时测不了，标为 Unverified。gold 由四部分组成：案例、版本、范例、标注。跑分结果 `runs/` 和报告 `reports/` 不提交。四个非软件例子（盖 shed、北京旅游、数学题、股票）写进 skill 正文作说明，不在本仓库建 gold。推翻 ARD-V 里建 gold 的部分。

<a id="ard-ac"></a>

### ARD-AC — PRD 和文档标准的调整

PRD 的必需章节去掉「非功能需求」；parent PRD 补齐 Overview、Goals and Success Metrics、User Stories、Functional Requirements、Out of Scope。编号在「feature 加文档类型」内唯一，跨 feature 引用写成 `<feature>/<编号>`。HLD 的架构章节不要求 DSGN 编号。how-to 有定义，但暂不检查。

**后来的修改。** 「编号在 feature 加文档类型内唯一」已由 [ARD-EF](#ard-ef) 加了一个例外：`REF` 编号在整个 `docs/features/` 里唯一。

<a id="ard-ab"></a><a id="ard-ab--four-skills-including-spec-pipeline"></a>

### ARD-AB — 四个 skill（已被 ARD-AJ 推翻）

当时的交付物是四个 skill：spec-pipeline 负责编排，spec-organize 负责标准和检查，spec-review 负责找问题，spec-write 负责改文档。推翻了只列三个 skill 的 ARD-O。

<a id="ard-aa"></a><a id="ard-aa--multi-participant-decisions-use-the-latest-history-entry-otherwise-ask"></a>

### ARD-AA — 多人决定以较晚的为准，否则问

PRD-F 关闭。两个决定冲突时，decision-history 里时间较晚的那条为准；看不出先后，就问用户。AI 不猜谁说了算。推翻 ARD-M。

<a id="ard-z"></a>

### ARD-Z — PRD 写清五项，再进入下游

取代 pipeline design 的 PIPE-E-B（当时编号 PIPE-E2）里原来没定义的「六项输入」。PRD 要写清限制、偏好、时间、资源、工具五项；不适用的写 not apply，不能留空。PRD、design、decision-history 三篇都存在后，才能开始写 impl-plan 和 test-plan。放弃的方案：用「building」这个词，以及让 PIPE-E-B 指向一个并没有这个定义的 PIPE-F。

<a id="ard-y"></a>

### ARD-Y — 按 20 小时估算来拆分

暂行规则（pipeline design 的 PIPE-D 第 6 步）。AI 先给出几种拆法。一个人 20 小时内能搞清楚的，算一个 feature spec；AI 估算超过 20 小时的，拆成 peer 或 sub-feature。估算和判断都由 AI 做。建目录仍要等人确认（PIPE-D 第 5 步）。

<a id="ard-x"></a>

### ARD-X — 执行只做到 mock 调用记录

不真订票，不真交易。mock MCP 客户端调用 mock MCP 服务器，打印出调用记录就算交付成功（PRD-O）。放弃的方案：真实执行，有不可撤回的副作用。

<a id="ard-w"></a>

### ARD-W — 可读性由本科程序员判断

另一个 LLM 扮演本科程序员。它读懂了才算通过，读不懂就不算交付（PRD-M）。调研时找到过 ISO 24495-1（简明语言标准），但没有拿它来打分。[ARD-BO](#ard-bo) 补上了具体判法。

<a id="ard-v"></a>

### ARD-V — 难题用同样五篇文档（建 gold 的部分已被 ARD-AD 推翻）

盖 shed、北京旅游、一道著名数学题、分析一只股票，都留在本 PRD（PRD-K），用同样五篇文档。每个子问题写明由谁处理，每个结论引用查到的事实（PRD-L、PRD-N）。放弃的方案：为它们另开一个 feature。仍然有效的部分由 [ARD-BT](#ard-bt) 重述。

<a id="ard-u"></a>

### ARD-U — spec-pipeline 编排和 Map、state 模型（已被 ARD-AJ 推翻）

当时 SDD 加了 spec-pipeline 作为入口 skill：它调用 spec-organize 和 spec-write，并在提交前提示跑 spec-review。Map 阶段靠和人访谈，产出（怎么拆、记什么决定、草稿）由 AI 判断，没有固定模板。进度先记在 CLAUDE.local，feature 建好后记到 `docs/features/<f>/raw/state/`。放弃的方案：Map 阶段强制产出固定文件，以及 BMAD 风格的仓库根目录状态树。spec-pipeline 作为入口已被 ARD-AJ 推翻；Create、Map、Converge、Downstream 四个阶段作为参考步骤保留在 pipeline design。仍然有效的部分（访谈、进度记录的位置）由 [ARD-BT](#ard-bt) 重述。

<a id="ard-t"></a>

### ARD-T — wayfinder-import 不是 SDD 的 sub-feature

wayfinder 导入是另一项工作，属于 skill-factory，不属于 SDD 交付物。`spec-driven-development/features/wayfinder-import/` 下的目录删除；需要的话在别处继续。ARD-I 的两份 spec 例外从此只是历史。

<a id="ard-s"></a>

### ARD-S — gold 可以增长，并有版本号

每次跑分发现的新好例子、新坏例子，追加到 `annotations.yaml`，同时 gold 版本号加一。分数只在同一个版本内比较。放弃的方案：gold 冻结不变，那样评审中发现的问题就积累不下来。

<a id="ard-r"></a>

### ARD-R — 两个分数和门槛

MUST 合规分是硬底线，必须满分。对标 gold 的分数按「(加分 − 减分) × 10 / 标注总数」计算，在同一 gold 版本内不能退步。放弃的方案：给对标分设一个固定及格线，因为 gold 升版后分母会变，固定线没有意义。

<a id="ard-q"></a>

### ARD-Q — 测试放在 skill 目录下

skill 会被装到任意项目里，测试也要跟着走。跨 skill 的检查器、gold、报告放在 spec-organize 下（当时它是主 skill）。放弃的方案：放在仓库根目录 `tests/sdd/`，那样测试不会跟着 skill 一起部署。

<a id="ard-p"></a>

### ARD-P — spec-review 也查机械规则

review 输出修改建议，不直接改。机械规则的违反也必须出现在建议里，否则使用者拿到的审查不完整。负责整理的工具可以直接修；review 只找问题、给建议。放弃的方案：review 只看语义，那样就没法用同一套 MUST 来给 review 打分。

<a id="ard-o"></a><a id="ard-o--skills-are-spec-organize-main-spec-review-spec-write-the-standard-file-is-spec-organizespec-standardmd"></a>

### ARD-O — skill 是 spec-organize（主）、spec-review、spec-write（已被 ARD-AB 推翻）

交付的 skill 统一用 `spec-` 前缀，因为它们服务于 spec-driven development，而不是一般的文档编辑。标准文件放在主 skill 里，叫 `SPEC-STANDARD.md`，延续 ARD-B 的做法。放弃的方案：单独建一个 `spec-standard` skill，三个使用方多一份要同步的副本。

<a id="ard-n"></a>

### ARD-N — 产品级成功指标延后

产品级成功指标怎么量、基线是多少，目前没有数据来定，延后到 PRD-G。test-plan 里的分数是评测指标，不是产品成功指标。

<a id="ard-m"></a>

### ARD-M — 多人决定以谁为准（已被 ARD-AA 推翻）

当时还没想清楚多人决定冲突时以谁为准，先延后到 PRD-F。后来由 ARD-AA 定下规则。

<a id="ard-l"></a>

### ARD-L — 盲区由现有 skill 发现

`research` skill 已经有「发现未知」的分支，`grill-with-docs` 已经会做追问式访谈。PRD-H 要求优先用现有工具。放弃的方案：专门新建一个 skill；在现有做法够用之前不做。以后可以换成新 skill，但「这一步必须跑」的要求不变。
**后来的修改。** grill-with-docs 已并入 research 的访谈方法；发现盲区改由 research 承担（skill-factory 下 find-unknowns 的 ARD-Q）。

<a id="ard-k"></a>

### ARD-K — AI 每次只改一小段（「满足其一即可」已被 ARD-BP 推翻）

一次大改动没人细看就进去了，出了问题也难找原因。当时的上限是 10 行或 200 字符，满足其中一条即可；[ARD-BP](#ard-bp) 改为两条都要满足。更大的改动拆成多次。真要大改（restructure）需要人明确同意，ARD-AI 和 ARD-BK 就是这样的授权。放弃的方案：超出上限直接拒绝，会挡住正当的大改；只警告不拦，等于没有限制。

<a id="ard-j"></a>

### ARD-J — 五种必需文档加一种可选的 how-to

PRD 当时写的是六种必需文档，`pipeline-design.md` 和文档标准写的是五种。五种是对的：how-to 只在需要人去操作结果时才写，不是每个 feature 都要有。当时把这五种文档叫作「阶段」；现在「阶段」专指 pipeline design 里的 Create、Map、Converge、Downstream 四步，所以这里改称「文档」。放弃的方案：为了和 PRD 一致保留六种必需文档，那样会多出一种大多数 feature 用不到的文档。

<a id="ard-i"></a>

### ARD-I — 当时有两份 spec 文档（已成历史）

这是对 ARD-F 的「每种类型默认一份」的有意例外，按规则要写明原因，不能悄悄违反。当时这个 feature 以标准本身命名，所以标准的 spec 放在这里；而 `wayfinder-import-design.md` 已经占了 `spec-driven-development/design/`，它是另一项有自己生命周期的工作。两份文件按 ARD-G 用名称区分。放弃的方案：给 feature 改名（这个名字已在项目里用开了）；把标准单独放一个 feature（标准和导入当时属于同一项工作）；把两份合成一份（两件不相关的事写在一个文件里）。ARD-T 删除 wayfinder-import 后，这个例外不再存在。

<a id="ard-h"></a>

### ARD-H — 内容分四个优先级，L1 永远不删

L1 是决定性内容：行为、接口约定、不变量、约束、错误处理、安全规则、架构边界、不在范围内的事项、前提假设、兼容性约束、未决问题。L2 是理由，L3 是放弃的方案，L4 是参考资料。文档需要瘦身时，先删 L4，再删 L3，再压缩 L2，L1 永远不删。

「不在范围内」「前提假设」「兼容性约束」「未决问题」归在 L1 而不是 L2，因为丢掉其中任何一项，实现会和丢掉一条需求一样出错。如果一个事实的权威出处在别的文档，这里只能放链接（L4），不能复述一遍。

**后来的修改。** 2026-12-27：L1 加上数据模型，见 [ARD-EG](#ard-eg)。2026-12-27：删减顺序加一个例外，做完的条目和它的标记不删，见 [ARD-EH](#ard-eh)。2026-12-28：L1 加上原来只在 `CONTENT-PRIORITY.md` 里写着的几项，例如需求、业务规则和状态变化；没有在别处写着的放弃方案，删减时也留着，见 [ARD-EL](#ard-el)。

<a id="ard-g"></a>

### ARD-G — 分篇的命名

```
payment-design-authorization.md        design 分篇：名词，没有顺序
payment-impl-plan-01-schema.md         impl-plan 分篇：序号加阶段，有顺序
```

放弃的方案：两者都用序号（`payment-design-01.md`）。序号说明不了内容，插入一篇还要全部重新编号。impl-plan 本身有先后顺序，所以序号有意义；design 按业务边界拆，所以用名词。

<a id="ard-f"></a>

### ARD-F — 一个 feature 可以有多份 design 或 impl-plan（已被 ARD-BQ 推翻）

后来六种文档都允许拆分篇，见 [ARD-BQ](#ard-bq)。当时的内容：取代原来「每个 feature 每种类型只有一份文件」的规则，只对这两种类型放开，并删掉禁止第二份 spec 的反例。`prd`、`test-plan`、`decision-history`、`how-to` 仍是一份：它们不会无限变长。design 和 impl-plan 会，既然限制了 1,000 行，就必须允许拆成多份。

<a id="ard-e"></a>

### ARD-E — 行数上限

旧的指引说 feature spec 一般 500 到 1,500 行，和 1,000 行上限矛盾。以上限为准，删掉旧指引。decision-history 不设上限：它只增不减，删减它就毁掉了它存在的意义；不设上限也就不会有删旧决定的压力。

<a id="ard-d"></a>

### ARD-D — 字段叫 health，不叫 status

`state` 字段已经表示写作状态（`draft` 或 `final`）。再加一个叫 `status` 的字段，读者会以为是同一件事，而且它的取值（`draft`、`active`、`stale`、`deprecated`）和 `state` 有重叠。放弃的方案：把 `state` 的取值改成 `draft | active | stale | deprecated`，那样所有已有文档都要改。

<a id="ard-c"></a>

### ARD-C — 细节放在 skill 目录的其他文件里

标准有十七节，全部写进 `SKILL.md` 会超过 700 行，而 skill 需要一次读完。沿用已有做法，例如 `domain-modeling/ADR-FORMAT.md` 和 `domain-modeling/CONTEXT-FORMAT.md`。这些文件和 skill 放在同一目录，跟着 skill 一起走，skill 才能装到别的项目；skill 不能指向本仓库的 `docs/`，因为别的项目里没有这个目录。

<a id="ard-b"></a>

### ARD-B — 标准放在已有的 skill 里

文档的放置、检查和合并本来就由 `doc-organize`（后改名 spec-organize）负责，它的 Sync 模式也负责发现不一致。新建一个 skill 就得把文档标准再抄一份。放弃的方案：新建 `spec-driven-development` skill，`doc-organize` 只留一个指针；两者会共用类型列表、frontmatter 约定和必需章节，副本迟早会不一致。

<a id="ard-a"></a>

### ARD-A — 按关注点分权威

原来的规则是「代码是唯一真相」，在 `doc-organize` 里写了三处。它把所有冲突都判给代码，spec 就保护不了「本来想要的行为」。比如 spec 规定重试 3 次，代码重试了 5 次：按旧规则 spec 是错的，即使 3 次才是需求。

放弃的方案：

- 继续「代码是唯一真相」：spec 在最需要约束的地方失效，而且通过的测试会被当成需求。
- 改成「spec 是唯一真相」：反过来也不行，spec 回答不了代码现在实际在做什么，每次重构都得改 spec。
- 「唯一真相加例外清单」：很难维护，而且默认仍有一方说了算。

采用的做法：按关注点分。想要的行为以 spec 为准，当前实现以代码为准，接口约定以机器可读的定义文件为准，数据库结构以 migration 为准，可执行的验证以测试为准。

## Path Update — 2026-10-30

2026-10-30 这个 feature 拆成了几个 sub-feature，历史记录里的路径对应如下：

| 旧路径 | 新路径 |
|---|---|
| 2026-10-30 之前的 `design/spec-driven-development-design.md`（流程设计） | `features/pipeline/design/pipeline-design.md` |

2026-10-31 起，`design/spec-driven-development-design.md` 这个路径重新使用，现在放的是 parent 的整体设计。历史记录保持原样，这张表只是现在的指路。没有改任何决定。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-09-25 | Initial creation; records the SDD standard's adoption and the two-spec exception |
| — | 2026-10-30 | Added a path-update note after the feature was split into sub-features |
| — | 2026-10-30 | Added decisions ARD-J–ARD-N from the PRD revision: five stages, small edits, existing-skill blind spots, two deferrals |
| — | 2026-11-03 | 旧数字 ID → `ARD-A`–`ARD-N`; Log 倒序；格式对齐 document-standard **DSGN-E**/**DSGN-J** |
| — | 2026-11-03 | ARD-O–ARD-S：skill 命名、review 边界、测试位置、eval 评分与门槛、gold 版本化 |
| — | 2026-11-03 | ARD-T：移除 wayfinder-import sub-feature 树 |
| — | 2026-11-03 | ARD-U：spec-pipeline 编排；Map interview；state 两阶段 |
| — | 2026-11-04 | ARD-V–ARD-X：非软件难题留在本 PRD；可读性由本科程序员 LLM 打分；执行以 mock MCP log 为交付 |
| — | 2026-11-04 | ARD-Y：Map 拆分以一人 20 小时为界，估算和评判由 AI 做 |
| — | 2026-11-04 | ARD-Z：PRD 五项写明或 not apply；design 与 decision history 都在才进 Downstream |
| — | 2026-11-04 | PRD-F 关闭 ARD-M 的延期：按 history 时间，否则问用户。无新 ARD（A–Z 已用完） |
| — | 2026-11-04 | ARD-AA–AI：PRD-F 关闭、4 skill、文档标准、eval、非软件映射、未定义项、自动收敛、reader、restructure 授权 |
| — | 2026-11-07 | ARD-AJ：入口改为 spec-write 与 spec-review；标准两份文档；organize 与 pipeline 不再是入口 |
| — | 2026-11-07 | ARD-U 划掉并链到 ARD-AJ；四阶段名称留在 pipeline-design 作参考 |
| — | 2026-11-07 | ARD-AK：手写 HTML 用 spec-source 与 sha256；不一致则 paired_html_stale |
| — | 2026-11-07 | ARD-AL：audience 只允许 internal 或 external；缺省不算失败 |
| — | 2026-11-07 | ARD-AM–BE：步骤号、tracker、锚点、commit、图、外部 gold（逐字稿） |
| — | 2026-11-07 | 保留 ARD-O 旧锚点（ARD-AP） |
| — | 2026-11-07 | ARD-BF：spec HTML 统一放 docs/book/html/，目录与 features 同构 |
| — | 2026-11-07 | ARD-BG：全站一份目录；feature 页左目录右正文 |
| — | 2026-11-18 | ARD-BH：交付只有 spec-write 与 spec-review |
| — | 2026-11-18 | ARD-BI：左侧栏 1–6 加 10 sub-feature |
| — | 2026-11-18 | ARD-BJ：gold spec 就是这套 spec-driven-development |
| — | 2026-11-20 | ARD-BK–BO：授权本次大改；gold 改回 iPhone 案例（推翻 ARD-BJ）；删除线只在 decision-history；规则分 MUST 与 NICE；可读性成为通过条件 |
| — | 2026-11-20 | 全文改为中文；Evidence Appendix 改为与 Log 同序，补齐 ARD-M、ARD-N 与 ARD-AM 之后各条的原因；每条加短锚点，旧英文锚点保留（ARD-AP）；Path Update 说明旧路径已重新使用（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：ARD-BP–BT（改动上限两条都要满足、六种文档都可拆分篇、PIPE 子条款改字母、允许中英文混合、重申 ARD-U/V 仍有效的部分）；划掉 ARD-AH、ARD-F、ARD-K；ARD-J 的「阶段」改称「文档」；跨 feature 的编号补上 feature 名 |
| — | 2026-11-24 | ARD-CC：spec bundle 版本戳（审查 F7 选方案一） |
| — | 2026-11-24 | Evidence Appendix 的 ARD-CB 移到 ARD-CA 前，与 Log 同序；ARD-CA、ARD-CB 改写成完整句子 |
| — | 2026-11-24 | 划掉 ARD-AF，由 ARD-CC 重述仍有效的部分 |
| — | 2026-11-24 | ARD-CD：GitHub Pages 发布，删除 6 个从首页点不到的旧页面 |
| — | 2026-11-24 | ARD-BO 的放弃方案改正对 ISO 24495-1 的描述（审查 F16） |
| — | 2026-11-24 | 补记 2026-11-20 的 Log 变化：新增 ARD-BU 到 ARD-CB；划掉 ARD-BH、ARD-BE、ARD-AW、ARD-BK（各自链到推翻它的 ARD） |
| — | 2026-11-24 | 新增 ARD-CE 到 ARD-CL；划掉 ARD-CC、ARD-BX、ARD-BP、ARD-BT、ARD-BU（各自链到推翻它的 ARD） |
| — | 2026-11-24 | 第 8 轮审查后：划掉 ARD-AD，由 ARD-CJ 重述并写明范围；ARD-CE 写明挪出内容算修改；ARD-CH 地图改为目录、阻塞以 QUES 为准；ARD-CK 写明五个 SKILL.md |
| — | 2026-11-24 | 第 9 轮审查后：ARD-CK、ARD-CJ、ARD-CH 补全被划掉条目里仍有效的部分；ARD-CJ 写明 claude_audit 何时保留 |
| — | 2026-11-24 | 第 10 轮审查后：ARD-CA 补上对 ARD-BE 的重述 |
| — | 2026-11-24 | 第 11 轮审查后：ARD-CA 的重述分清 MUST 和 NICE，补上节点和连线上限 |
| — | 2026-11-24 | 第 13 轮审查后：ARD-CJ 写明 judgments/ 是「结果不提交」的例外 |
| — | 2026-11-26 | 新增 ARD-CM：研究类题目的文档名、编号和证据文件 |
| — | 2026-11-26 | 审查后：ARD-CM 写明对研究类题目改了 ARD-AE 的哪一部分，改正 spec-review 的说法 |
| — | 2026-11-26 | 新增 ARD-CN：每次生成页面都升版本号 |
| — | 2026-11-27 | 新增 ARD-CO：研究类文档的六条补充规则 |
| — | 2026-11-27 | 新增 ARD-CP：检查脚本和建站脚本随 skill 安装，不复制 |
| — | 2026-11-27 | 审查后：ARD-CO 写明不划掉 ARD-BM、改的是 DSGN-C 的哪一句；ARD-CP 解释 stock 仓库、建站脚本和安装目录；删除线的例外写进开头 |
| — | 2026-12-05 | 新增 ARD-CQ：提交前的两条规则由 git 钩子检查 |
| — | 2026-12-05 | 审查后：ARD-CQ 的原因只写核对到的事实；规则写明删除也算、地图和报告的要求、谁能绕过；补上已知的漏洞 |
| — | 2026-12-05 | 新增 ARD-CR：只改一两句时不划掉旧决定；ARD-CH、ARD-BM、ARD-AE 各加一行「后来的修改」；ARD-CQ 写明只改版本号的提交不查 |
| — | 2026-12-05 | 第二轮审查后：ARD-CR 写明从 ARD-CM 起适用，ARD-AJ 补「后来的修改」；ARD-CQ 写明合并、cherry-pick、rebase 进行中不查 |
| — | 2026-12-06 | 新增 ARD-CS：左侧目录对齐、字体一致；ARD-BI 加一行「后来的修改」；SPEC-HTML-STANDARD 加一条 |
| — | 2026-12-12 | 新增 ARD-CU（`report` 文档类型）和 ARD-CV（academic-research-skills 只用于个人课题）；ARD-CM 加一行「后来的修改」 |
| — | 2026-12-12 | spec-review 后：ARD-CU 改文件名规则、默认只留本地、图用 Mermaid；ARD-CV 改正放弃的方案；ARD-CA 加一行「后来的修改」 |
| — | 2026-12-12 | 复审后：ARD-CU 按用户原话改写 Mermaid 一句、补放弃的方案；ARD-CV 改正公开搜索一句；ARD-CA、ARD-L 的「后来的修改」 |
| — | 2026-12-13 | 新增 ARD-CX：build 号只印在首页上；ARD-CN 加一行「后来的修改」 |
| — | 2026-12-13 | 新增 ARD-DA：网站部署到本机，取代 ARD-CD |
| — | 2026-12-13 | 新增 ARD-CY（任务有状态，测试有结果）和 ARD-CZ（代码和 design、impl-plan、test-plan 一起交付） |
| — | 2026-12-12 | 新增 ARD-CW（sub-feature spec-cleanup） |
| — | 2026-12-14 | 新增 ARD-DB（没有 feature 不能改文件）和 ARD-DC（交接写得更全，由 hook 读和补写）；ARD-CG、ARD-CT 加「后来的修改」 |
| — | 2026-12-14 | 新增 ARD-DD（会话开始时给出固定信息，笔记按仓库搜）；ARD-DC 加「后来的修改」 |
| — | 2026-12-14 | 新增 ARD-DE（只改进度标记不用审查）；ARD-CQ、ARD-CY 加「后来的修改」 |
| — | 2026-12-16 | 新增 ARD-DF（新功能和 skill 都有开关） |
| — | 2026-12-16 | ARD-CT 加「后来的修改」：tracker 先问 `coworker tracker resolve`，issue 带 `host:` 标签，本地 tracker 搬到 `~/.coworker/tracker/`（walter-worker install-and-uninstall 的 ARD-G） |
| — | 2026-12-16 | 新增 ARD-DG（判分改用 Claude Haiku，不再用 DeepSeek）；ARD-CJ 加「后来的修改」 |
| — | 2026-12-16 | ARD-DG 加「规则（补）」：只统计问到的条目，文件标行数，hook 留下没通过的结论 |
| — | 2026-12-25 | 新增 ARD-DH（流程图代码不计入行数上限）和 ARD-DI（Flow 一节里流程图就是正文）；ARD-CA、ARD-CU 加「后来的修改」 |
| — | 2026-12-25 | 新增 ARD-DJ：未决问题清单放入口 design，表不计入行数上限；ARD-DH 加「后来的修改」一行 |
| — | 2026-12-25 | 新增 ARD-DK：spec-review 验收时 MUST 全过就通过，没过的 SHOULD、NICE 列在报告里 |
| — | 2026-12-26 | 新增 ARD-DL：spec-checks 归到 SDD 下，spec-write、spec-review 各有 spec |
| — | 2026-12-26 | 新增 ARD-DM：左侧目录默认全部收起 |
| — | 2026-12-26 | 新增 ARD-DU：脚本留在 `tools/` 随 plugin 安装，对着当前仓库工作，提交钩子由用户打开（agent 定的）；ARD-CP、ARD-CQ 的现状跟着改 |
| — | 2026-12-26 | 新增 ARD-DN（三段版本号，一律叫 spec）和 ARD-DO（决定写明依赖，被依赖的变了就点名） |
| — | 2026-12-26 | 新增 ARD-DV：什么算没解释的词（agent 定的） |
| 1.0.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 1.1.0 | 2026-12-26 | 新增 ARD-DW（干净的范例上误报才算失败）；ARD-DN、ARD-DO、ARD-DU、ARD-DV 记下用户已同意 |
| 1.2.0 | 2026-12-26 | 新增 ARD-DX |
| 1.3.0 | 2026-12-26 | 新增 ARD-DY |
| 1.4.0 | 2026-12-26 | 新增 ARD-DZ（agent 定的） |
| 2.0.0 | 2026-12-27 | 新增 ARD-EA，取代 ARD-DX：关键字中英文都算对 |
| 3.0.0 | 2026-12-27 | 新增 ARD-EB（精简不分新旧）、ARD-EC（复议）、ARD-ED（申请例外）；改了 ARD-DY、ARD-DZ、ARD-CE 各一句 |
| 4.0.0 | 2026-12-27 | 新增 ARD-EE：流程图都画全；改了 ARD-DY、ARD-EB 各一句 |
| 4.0.1 | 2026-12-27 | ARD-DZ、ARD-EB：ARD-DY 改过，复核后保留 |
| 4.1.0 | 2026-12-27 | 新增 ARD-EF（一句话只写一处，别处引用）和它的实验记录；改了 ARD-DY、ARD-AC 各一句。用户说这次是大规模改动，按例外做（ARD-ED） |
| 4.2.0 | 2026-12-27 | ARD-EF 加「后来的修改」：引用旁边那句话可以带出处的一个值，原则是准确比省字重要（用户 2026-12-27）；「用户还没看过」的一段去掉这一项 |
| 4.3.0 | 2026-12-27 | 新增 ARD-EG：design 的代码细节写到不读代码也能看懂设计为止；ARD-CZ、ARD-H、ARD-CI 各加一行「后来的修改」 |
| 4.4.0 | 2026-12-27 | 新增 ARD-EH：做完的事留在正文，带状态标记（用户 2026-12-27）；ARD-DY、ARD-H 各加一句「后来的修改」；ARD-DZ、ARD-EB、ARD-EE、ARD-EF 复核后保留（agent 判的） |
| 4.5.0 | 2026-12-27 | ARD-EF 加「后来的修改」：skill 这一侧的规则写在 `CONVENTIONS.md` 的 Citing 一节，它和 skill 一起部署（skill-factory/ARD-R，用户 2026-12-27） |
| 4.6.0 | 2026-12-27 | ARD-EF 加「后来的修改」：spec 和 skill 分开放现在是一条决定，skill 不靠 spec 也完整（skill-factory/ARD-S，用户 2026-12-27；说法是 agent 的理解）。ARD-EG 复核后保留（agent 判的）。这一行超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 4.7.0 | 2026-12-27 | 新增 ARD-EI：做 spec 的事从 spec-write 开始，提交前由它问、用户同意就由它调用 spec-review（用户 2026-12-27；细则是 agent 定的）；ARD-AJ、ARD-CH 各加一行「后来的修改」。新写的一条超过 10 行，按例外做（ARD-ED；这次改动是用户要求的） |
| 4.8.0 | 2026-12-27 | 新增 ARD-EJ：模型写的、模型判的用例跑 3 次、过 2 次算过，整套过 85% 算过（用户 2026-12-27；谁用它、哪四处不变和细则是 agent 定的）。新写的一条超过 10 行，按例外做（ARD-ED；这次改动是用户要求的） |
| 4.9.0 | 2026-12-27 | 新增 ARD-EK：删减 SDD 的 spec，准确第一，可读第二，字数最后（用户 2026-12-27）；复核后保留 ARD-DY、ARD-EB、ARD-EE、ARD-EF、ARD-EG、ARD-EH、ARD-H（agent 判的）。新写的一条超过 10 行，按例外做（ARD-ED；这次改动是用户要求的） |
| 4.10.0 | 2026-12-28 | 新增 ARD-EL：文档标准只写一份；ARD-EF、ARD-EG、ARD-EH、ARD-CI、ARD-AJ、ARD-H 各加「后来的修改」；复核后保留 ARD-EG、ARD-EH、ARD-EI、ARD-EK（agent 判的）。新写的一条按例外整段写（ARD-ED；这次改动是用户要求的） |
| 4.11.0 | 2026-12-28 | 新增 ARD-EM：能由脚本做的事由脚本做（用户 2026-12-27；细则是 agent 定的）。新写的一条按例外整段写（ARD-ED；这次改动是用户要求的） |
| 4.12.0 | 2026-12-28 | ARD-EM：skill 已经改成调用脚本，评测不比以前差，还差合并；补上这一步里 agent 定的七条。按例外做（ARD-ED；这次改动是用户要求的） |
| 4.12.1 | 2026-12-28 | ARD-EM：skill 改用脚本已经合并 |
| 4.12.2 | 2026-12-28 | ARD-EL：研究类的规则也只写一处；ARD-CM、ARD-CO 各加「后来的修改」（IMPL-BP） |
| 4.13.0 | 2026-12-28 | ARD-DW：三轮里至少两轮没有误报就算通过；ARD-EJ 跟上（用户 2026-12-28 定） |
