---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — skill 目录、调用关系与共性问题

本篇是 [skill-factory 设计](skill-factory-design.md) 的一个分篇（part）。
13 个必备章节只在入口文件里，本篇只回答三个问题。
第一，工厂里一共有哪些 skill，各自从哪里来。
第二，这些 skill 之间谁调用谁，连成了哪几条流水线。
第三，给每个 skill 反推 spec（reverse-spec，即从现有代码和聊天记录倒推出需求和设计）时，反复出现了哪些共性问题，现在解决了没有。
本篇是汇总，细节都在各 skill 自己的 spec 里，这里只链接，不重复。
skill 的组成见 [为什么要做，一个 skill 怎么搭](skill-factory-design-why-and-anatomy.md)，验证和安装见 [怎么验证 skill，怎么安装和升级](skill-factory-design-verify-upgrade.md)。

## 证据从哪里来

仓库事实以提交 `58d6a97`（2026-12-13）为准，引用 commit 短哈希。
各 skill 的问题引用它自己 design 里 Open Questions 表的编号，例如"auto-tdd 的 QUES-A"。
QUES 是 open question（未决问题）的编号前缀。
`raw/` 路径是有效证据，即使别人打不开（SPEC-STANDARD 的 ARD-BW）。
用户原话引用会话 id 前 8 位加日期，多数转引自各 skill 的 PRD。
找不到证据的地方写 UNKNOWN，不猜。
下文的"建议"都等用户决定，不是决策。
2026-11-24 的初版逐条记了当时的断边和行号，旧文在 `git show 58d6a97:docs/features/skill-factory/design/skill-factory-design-skill-catalog.md`。

## skill 目录

**DSGN-AF 目录。**
一共有 28 份 SKILL.md：`skills/` 下 12 份，`import-skills/` 下 6 份，`personal-skills/` 下 10 份。
`skills/spec-html-standard/` 只放两份标准文件和一份 Mermaid 写法的参考文件，没有 SKILL.md，所以不算一个 skill。
"来源"一列里，"自写"指需求出自用户自己的会话；"导入"指从别人的仓库拿来。
导入的 6 个里，4 个来自 Matt Pocock 的 mattpocock/skills，另外两个是 humanizer 和 humanizer-zh。每个的 frontmatter 都写了 `source_author` 和带提交号的 `source_url`。
SDD 指 spec-driven-development（从 spec 驱动开发）这个 feature。
下表里写 SDD-owned 的 2 个是参考文件，spec 在那个 feature 里，见 [spec-driven-development 设计](../../spec-driven-development/design/spec-driven-development-design.md)。

| skill | 目录 | 来源 | 一句话用途 | spec |
|---|---|---|---|---|
| auto-tdd | skills/ | 自写（ses_122b36d0，2026-06-19）；基本模式源自 mattpocock 的 tdd | 让 agent 按测试驱动开发写功能、修 bug | [design](../features/auto-tdd/design/auto-tdd-design.md) |
| bug | skills/ | 自写；由四个旧 skill 合成（commit `6086424`） | 记录用户对 AI 的纠正并生成预防规则；找根因在 research，提 issue 在 github-issue-reporter | [design](../features/bug/design/bug-design.md) |
| devil-advocate | skills/ | 自写（2026-06-11）；2026-08-02 并进 spec-review，2026-12-26 恢复（ARD-N） | 让反方、正方、裁判三个 agent 辩一个结论、计划或文档 | [design](../features/devil-advocate/design/devil-advocate-design.md) |
| domain-modeling | import-skills/ | 导入（commit `f6255af`） | 收紧术语，写术语表 CONTEXT.md 和 ADR | [design](../features/domain-modeling/design/domain-modeling-design.md) |
| github-issue-reporter | skills/ | 自写（2026-12-28）；接手 bug 的 Report 分支 | 把口述的问题查重、讨论清楚，写成带 PRD 和实现初稿的 GitHub issue | [design](../features/github-issue-reporter/design/github-issue-reporter-design.md) |
| humanizer | import-skills/ | 导入（2026-12-27，blader/humanizer） | 去掉英文文字里的 AI 味，不改意思 | [design](../features/humanizer/design/humanizer-design.md) |
| humanizer-zh | import-skills/ | 导入（2026-12-27，op7418/Humanizer-zh） | 去掉中文文字里的 AI 味，不添加事实 | 还没有，第一次修改前补（ARD-J） |
| implement | import-skills/ | 导入（commit `12c7dce`） | 按 spec 或 ticket 写代码，测试先行 | [design](../features/implement/design/implement-design.md) |
| prototype | import-skills/ | 导入（commit `78242fa`） | 做一个用完就扔的原型来回答设计问题 | [design](../features/prototype/design/prototype-design.md) |
| research | skills/ | 自写；先由 find-my-unknown 和 brainstorming 合成（commit `6086424`），2026-12-12 又并入导入的 grilling、grill-with-docs 和 bug 的找根因部分 | 查清楚一件事的唯一入口：访谈、比较方案、找根因、查资料、小测验，自己选方法 | [design](../features/research/design/research-design.md) |
| skill-builder | skills/ | 自写（ses_14b5b4b7，2026-06-10）；由四个旧 skill 合成（commit `6086424`）；2026-12-25 由 `skill` 改名（ARD-K） | 在本仓库创建、修改、导入、更新、列出 skill | [design](../features/skill-builder/design/skill-builder-design.md) |
| spec-ingest | skills/ | 自写（2026-11-24）；取代导入的 to-spec | 把对话或本地文件分拣成各类 spec 条目，交给 spec-write | [design](../features/spec-ingest/design/spec-ingest-design.md) |
| spec-publish | skills/ | 自写（commit `545f6f8`，2026-12-06） | 把每个项目的 spec 网站部署到本机 `localhost:8099/specs/`（ARD-DA） | [design](../features/spec-publish/design/spec-publish-design.md) |
| spec-ticket | skills/ | 自写（2026-11-24）；取代导入的 to-tickets | 按 impl-plan 开工单，管认领、完成和交接 | [design](../features/spec-ticket/design/spec-ticket-design.md) |
| wayfinder | import-skills/ | 导入并改造（commit `7c11a7b`） | 规划一个会话装不下的大任务，逐个定下决策 | [design](../features/wayfinder/design/wayfinder-design.md) |
| spec-write | skills/ | 自写 | 写和改 spec 文档 | [design](../features/spec-write/design/spec-write-design.md) |
| spec-review | skills/ | 自写 | 审查 spec，或验收做完的工作 | [design](../features/spec-review/design/spec-review-design.md) |
| spec-organize | skills/ | 自写 | spec 标准的参考文件，不是入口 | SDD-owned |
| spec-pipeline | skills/ | 自写 | 一页指路：什么事用哪个 skill；不是入口 | SDD-owned |
| create-video-workflow | personal-skills/ | 自写；最早来自 hackathon-video-gen 项目 | 把研究文档变成面向某类听众的演示或视频 | [design](../features/create-video-workflow/design/create-video-workflow-design.md) |
| doc-protect | personal-skills/ | 自写；最早是 walter-worker 的 doc-protection | 给文档段落加上或去掉"AI 不得改动"的标记 | [design](../features/doc-protect/design/doc-protect-design.md) |
| import-media | personal-skills/ | 自写（2026-12-25 提交进仓库） | 把 GoPro 和 Google Takeout 里的新照片视频复制到照片盘，逐个核对并记清单 | [design](../features/import-media/design/import-media-design.md) |
| luma-event-scout | personal-skills/ | 自写（ses_0b3308c4，2026-07-10） | 在 Luma 上按用户标准找湾区 AI 活动 | [design](../features/luma-event-scout/design/luma-event-scout-design.md) |
| pic-to-txt | personal-skills/ | 自写（b1cdd2d6，2026-07-18） | 对一个文件夹的截图做文字识别，再用 LLM 修正 | [design](../features/pic-to-txt/design/pic-to-txt-design.md) |
| tmux-status-bar | personal-skills/ | 自写（commit `5cc3d4b`） | 改 tmux 底部状态栏显示的内容 | [design](../features/tmux-status-bar/design/tmux-status-bar-design.md) |
| transcribe-audio | personal-skills/ | 自写；借鉴本机 openclaw 项目的 openai-whisper skill | 用本机显卡上的 Whisper 把音频转成文字稿 | [design](../features/transcribe-audio/design/transcribe-audio-design.md) |
| video-production-pip-style | personal-skills/ | 自写，由 agent 一次写成（commit `9e4fb21`） | 一份画中画风格视频的手工制作指南 | [design](../features/video-production-pip-style/design/video-production-pip-style-design.md) |
| youtube-research-pipeline | personal-skills/ | 自写（commit `d7723a2`，2026-07-18） | 把一个话题做成带图表和文字稿的视频 HTML 页 | [design](../features/youtube-research/design/youtube-research-design.md) |
| youtube-summarize | personal-skills/ | 自写（commit `db0261d`） | 下载 YouTube 视频的文字稿并写总结 | [design](../features/youtube-summarize/design/youtube-summarize-design.md) |

已经移除、spec 留作记录的 skill 有五个：

| 移除的 skill | 什么时候 | 由谁取代 |
|---|---|---|
| [to-spec](../features/to-spec/design/to-spec-design.md) | 2026-11-24（`5370f61`） | spec-ingest 和 spec-write |
| [to-tickets](../features/to-tickets/design/to-tickets-design.md) | 2026-11-24（`5370f61`） | spec-ticket |
| [grill-with-docs](../features/grill-with-docs/design/grill-with-docs-design.md)，连同 grilling | 2026-12-12（`a202117`） | research 的访谈方法 |
| [multi-model-team](../features/multi-model-team/design/multi-model-team-design.md) | 2026-12-25（ARD-L） | 没有取代者 |
| [english-grammar-fix](../features/english-grammar-fix/design/english-grammar-fix-design.md) | 2026-12-26（ARD-O） | 没有取代者，模型自己就能做 |

有一份 spec 的目录名和 skill 名不同：`youtube-research` 是 youtube-research-pipeline 的 spec，因为原名和 SDD 的 `pipeline` 子 feature 撞车。
research 的 spec 目录以前叫 `find-unknowns`，2026-12-26 改成和 skill 同名（research 的 ARD-X）。

## 调用关系

**DSGN-AG 怎么数一条调用。**
本篇把"一个 SKILL.md 让 agent 去用另一个 skill"记作一条调用边。
写法有三种：`/名字` 这样的斜杠命令，正文里点名"调用某 skill"，以及"配套 skill"这类列表。
只在 When NOT to Use 里说"改用某 skill"的，算作转介，不算调用。
被调用的 skill 在本仓库和 `~/.claude/skills/` 下都找不到，就记为断边。
被调用的名字后来改了，SKILL.md 没跟着改，也记为断边。
下面的边是从 26 份 SKILL.md 和 research 的 6 份方法文件里找出来的，后来导入的 humanizer 和 humanizer-zh 还没有数进来。

**DSGN-AH 规划侧的调用。**
每次交接交什么、落在哪里，见[写 spec 之前的 skill 链](skill-factory-design-chain-before-spec.md)。
wayfinder 是调用最多的 skill。
它把待定的问题写成一张张 brief（问题卡片），按类型分给别的 skill 解决：

- 查资料的 brief 交给 research 的查资料方法，由子 agent 无人值守地做。
- 访谈的 brief 用 research 的访谈方法和 domain-modeling，和用户对话。
- 原型的 brief 交给 prototype。
- 交付前审查时，spec 文档交给 spec-review，代码交给 matt-code-review。

research 自己也会调用别人：访谈时可以加上 domain-modeling；比较完方案，交给 spec-write 写；找到要报告的 bug，转给 github-issue-reporter。
github-issue-reporter 用 wayfinder 讨论，AI 犯的错再转给 bug 记录。
matt-code-review 只在 `~/.claude/skills/` 下有一份部署副本，本仓库和 walter-worker 的 `skills/` 下都没有它的源，出处是 UNKNOWN。

```mermaid
flowchart LR
  WF[wayfinder] --> RS[research]
  WF --> DM[domain-modeling]
  WF --> PT[prototype]
  WF --> SR[spec-review]
  WF --> MCR["matt-code-review（源不在本仓库）"]
  RS --> DM
  RS --> SW[spec-write]
  RS --> BG[bug]
  RS --> GI[github-issue-reporter]
  GI --> WF
  GI --> BG
```

**DSGN-AI 交付侧的调用。**
每次交接交什么、落在哪里，见[从 spec 到代码的 skill 链](skill-factory-design-chain-delivery.md)。
地图上的决策定完以后，按这个顺序交付：spec-ingest 分拣，spec-write 写 spec，spec-review 审查，spec-ticket 开工单，implement 按工单实现。
spec-review 是一道关口，通过了才能开工单。
spec-write 是起点：手里有现成的材料时它调用 spec-ingest，提交前用户同意就调用 spec-review（SDD 的 ARD-EI）。
implement 管读工单、写代码、最后审查，写代码这一步转给 auto-tdd（[implement 的 ARD-F](../features/implement/decision-history/implement-decision-history.md)）。

```mermaid
flowchart LR
  WF[wayfinder] --> SI[spec-ingest]
  SI <--> SW[spec-write]
  SW --> SR[spec-review]
  SR --> ST[spec-ticket]
  ST --> IM[implement]
  IM --> AT[auto-tdd]
  IM --> MCR[matt-code-review]
```

**DSGN-AJ 断边。**
现在没有断边。2026-11-24 初版列出的 11 种断掉的引用，都已经修好，或者随 skill 一起移除。
以后由 `tools/check_skills.py` 在 pull request 上检查（[verify-upgrade 篇](skill-factory-design-verify-upgrade.md)的 DSGN-W；什么时候跑见同一篇的 DSGN-X）。

## 流水线

**DSGN-AK wayfinder 交付流水线。**
这是本仓库最完整的一条流水线，从模糊的想法一直走到代码，顺序见 DSGN-AI。
wayfinder 什么时候建地图、spec-ticket 开的工单挂在地图下还是母工单下，规则归 SDD 管，见 SDD pipeline 设计的 [PIPE-H-B](../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签) 和 [PIPE-H-C](../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-c--什么时候建地图)。
用户要求所有代码都要审查；原型本身跳过审查关口，并进正式代码的部分走正常审查（agent 定，prototype 的 QUES-B）。

**DSGN-AL 视频流水线。**
视频相关的 6 个 skill 都在 `personal-skills/`，它们没有一个总入口来串联。
create-video-workflow 把研究文档变成演示、视频或网站，分 8 个阶段。
素材里有音频时，它在第 1 阶段调用 transcribe-audio。
youtube-summarize 自带一套 Whisper 转写和 easyocr 截图识别，不调用 transcribe-audio 和 pic-to-txt，所以功能重复（DSGN-AS）。
youtube-research-pipeline 的第 0 步调用 pic-to-txt 的 `ocr.py`。它的第 1 步派 3 个子 agent 查资料，这些是它自己的，不是 research。
video-production-pip-style 是一份手工指南，只在配套资源里列出 youtube-research-pipeline 和 pic-to-txt。
create-video-workflow 用的脚本在另一个仓库里，接到新的项目目录时用一个运行文件夹，两个仓库都不改（create-video-workflow 的 QUES-G 已定）。
把 youtube-summarize 和 youtube-research-pipeline 合成一个 `/youtube` 的提议，2026-08-02 被推迟（youtube-summarize 的 QUES-B）。

```mermaid
flowchart LR
  CVW[create-video-workflow] --> TA[transcribe-audio]
  YRP[youtube-research-pipeline] --> PTT[pic-to-txt]
  VPP[video-production-pip-style] --> YRP
  VPP --> PTT
  YS[youtube-summarize] -. 功能重复 .-> TA
```

图中虚线不是调用，只表示功能重复。

**DSGN-AM 自愈和 bug 循环。**
自愈（self-heal）指 AI 记下用户对它的纠正，同类纠正重复出现后，自动写成预防规则。
bug 现在只做 Heal：把纠正写进 `.self-healing/traces/`，同类纠正出现 2 次以上，就生成规则写进项目的 `AGENTS.md`（旧名字见 [DSGN-BV](skill-factory-design.md)）。

找根因归 research 的 `DEBUG.md`，修好以后再问用户要不要跑 Heal。
Heal 要由用户发起。记录和生成规则现在没有接上：

- 本机注册了 walter-worker 的 `on-correction.py`，它会把疑似的纠正记成草稿，写在 `~/.ww/analytics/traces/`。它会误报，例如把子 agent 的报告当成用户的纠正。
- Heal 读的是 `.self-healing/traces/`，检查的是旧的 `on-self-heal.sh`，这个脚本在本机已经不存在。2026-12-26 起，它也数出上面那些草稿有几条并告诉用户，但不读它们（bug 的 DSGN-G）。
- Heal 只检查并告诉用户，不替用户注册 hook（bug 的 ARD-M）。


github-issue-reporter 和 walter-worker-fix 都处理 walter-worker 自身的问题：github-issue-reporter 只提 issue，walter-worker-fix 现在就修（agent 定，bug 的 QUES-F）。

## 共性问题

下面每一条都在至少两个 skill 里出现过。前半句讲发生过什么，后半句讲现在怎样。

| 编号 | 发生过什么 | 现在 |
|---|---|---|
| DSGN-AN | 2026-08-02 的合并（[ARD-A](../decision-history/skill-factory-decision-history.md#ard-a)）删掉了用户要过的功能，例如 auto-tdd 的每步提交、bug 的先收集证据、research 的小测验 | 大部分已恢复（auto-tdd 的 ARD-K，bug 的 ARD-K，research 的 ARD-M）。research 的“实现中再访谈”也已恢复（research 的 QUES-C）。没恢复的：`skill-builder` 创建时的“至少找 10 个仓库再三选一”和“收紧边界、配例子”，修改时的“目标不存在或接近重写就转去创建”（impl-plan 的 IMPL-F） |
| DSGN-AO | 从 mattpocock/skills 导入时只拿了 SKILL.md，漏了它依赖的文件和 skill | 缺的文件已补；导入步骤加了检查依赖（skill-builder 的 ARD-J）。只在用户要求时才和上游比较（agent 定，domain-modeling 的 QUES-D） |
| DSGN-AP | 改名以后留下死引用，`c44e983` 一次改名断了 7 个 skill | 已解决：`check_skills.py` 会报错 |
| DSGN-AQ | skill 写死了别的仓库或旧目录的路径，那边一搬家就跑不起来 | 路径已改。create-video-workflow 改用一个运行文件夹（它的 QUES-G）；另一处随 multi-model-team 一起移除（ARD-L） |
| DSGN-AR | 用户改了要求，SKILL.md 没跟上 | tmux-status-bar、implement、工单由谁建都已改。另外两处也已定下：wayfinder 的 QUES-A，luma-event-scout 的 QUES-A |
| DSGN-AS | 几对 skill 做同一件事，没有写明分工 | 写 spec、写代码、找根因三处已分清。另外四对也已写明，见下面的建议第 2 条 |
| DSGN-AT | agent 写得比用户要的多，或者改文件前不问 | 改文件前不问的两处已改（tmux-status-bar 的 ARD-M，doc-protect 的 ARD-G）。research 的 QUES-E 由 agent 定下保留；multi-model-team 的三条随它一起移除（ARD-L） |
| DSGN-AU | 原作者出处丢了 | 导入步骤已规定要记，research 已补上。auto-tdd 和 research 的 `COMPARE.md` 2026-12-14 也补上了原作者的版权声明 |
| DSGN-AV | 仓库里的说明和实际不一致 | `.scratch/` 已加进 `.gitignore`。`docs/book/imported-skills.md` 的导入日期已照 git 改成 2026-08-02；它用的是当时的名字，页首注明了现在的名字。README 的 skill 表已改对，由脚本比对；domain-modeling 在 SDD 仓库里已改为写进 decision-history（domain-modeling 的 QUES-A） |
| DSGN-AW | 三份 spec 写完当天就部分过时，因为被引用的 SKILL.md 同一天又改了 | 三份已改。教训留下：总文档写的事实要注明以哪个提交为准 |

## 建议的修复

下表是初版以后留下的建议，不是决策。第 4、5 条还没做，等用户决定；其余四条已经做完或定下。
2026-11-24 初版有 16 条建议：11 条已经做完；第 10 条（自愈 hook 和选仓库）按 bug 的 ARD-L、ARD-M 换了做法；第 9、13、14、15 条没做完的部分并进下表。

| 顺序 | 建议 | 不修会怎样 | 工作量 | 依据 |
|---|---|---|---|---|
| 1 | 定下 create-video-workflow 的脚本怎么接到新的项目目录 | 这个 skill 跑不通 | 中 | create-video-workflow 的 QUES-G；2026-12-25 已定 |
| 2 | 给四对重叠的 skill 写明分工：transcribe-audio 和 youtube-summarize 的转写；english-grammar-fix 和 commit 的提交信息格式；github-issue-reporter 和 walter-worker-fix；research 和 prototype 的触发词 | 选错 skill，或者两处规则不一致 | 中 | transcribe-audio 的 QUES-B；english-grammar-fix 的 QUES-C；bug 的 QUES-F；research 的 QUES-H；2026-12-25 都已写明 |
| 3 | 核对 `docs/book/imported-skills.md` 的导入日期 | 日期和 git 记录不一致 | 小 | DSGN-AV；已改 |
| 4 | 恢复 `skill-builder` 在合并时丢掉的几步 | 创建和修改 skill 时少了查重和把关 | 小 | impl-plan 的 IMPL-F |
| 5 | 让 `bug` 的 Heal 读 walter-worker 现在记录纠正的位置 | 记下来的纠正没有人用 | 小 | DSGN-AM |
| 6 | 决定要不要恢复 research 的“实现中遇到偏差时再访谈” | 用户要过的一步一直缺着 | 小 | research 的 QUES-C；2026-12-25 已恢复 |

## 未知项

- matt-code-review 和 commit 两个 skill 的源在哪个仓库：只在 `~/.claude/skills/` 下找到部署副本，UNKNOWN。
- 08-02 合并删掉那些功能是有意还是遗漏：各 skill 的 decision-history 都写 UNKNOWN。
- youtube-research-pipeline 是否被实际用过、效果如何：本篇没有查会话记录，UNKNOWN。
- create-video-workflow v3 是否完整跑通过：UNKNOWN（create-video-workflow 的 design）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：skill 目录、调用关系与断边、三条流水线、共性问题和建议修复 |
| — | 2026-11-24 | 目录表后和 DSGN-AK 加注：to-spec、to-tickets 已移除并被取代；建议表第 7、16 条标为已完成 |
| — | 2026-11-24 | research、youtube-research-pipeline 的 spec 已提交，去掉 parked；建议表第 11 条标为已完成 |
| — | 2026-12-12 | grill-with-docs 并入 research 后改掉把它当现状的句子（find-unknowns 的 IMPL-F） |
| — | 2026-12-13 | 目录、调用关系、流水线更新到提交 `58d6a97`；共性问题改成一张表并标明现状；建议表只留没做完的（ARD-F） |
| — | 2026-12-13 | spec-publish 一行：部署到 `localhost:8099/specs/`（ARD-DA） |
| — | 2026-12-14 | 导入的 4 个 skill 搬到 `import-skills/`（ARD-G） |
| — | 2026-12-25 | spec-publish 一行链到它的 design；加 import-media 一行 |
| — | 2026-12-25 | `skill` 一行改名为 skill-builder（ARD-K） |
| — | 2026-12-25 | multi-model-team 从目录表移到「已移除」表；DSGN-AQ、DSGN-AT 去掉它的未决项（ARD-L） |
| — | 2026-12-25 | DSGN-AI：交付的最后一步写成 implement，写代码转给 auto-tdd（agent 定，downstream-delivery 的 QUES-A） |
| — | 2026-12-25 | 几处「还没有定」的说法跟上各 skill 已定的回答（agent 定） |
| — | 2026-12-26 | spec-write、spec-review 链到各自的 spec；DSGN-AH、DSGN-AI 链到两条 skill 链；research 的 spec 目录改名（ARD-M） |
| — | 2026-12-26 | 目录加 devil-advocate（ARD-N），移除 english-grammar-fix（ARD-O），仍是 26 个 |
| — | 2026-12-26 | create-video-workflow 的 QUES-G 已定，正文跟上 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-AM：Heal 会报告 walter-worker 记下的草稿有几条 |
| 0.2.0 | 2026-12-27 | 目录加 humanizer 和 humanizer-zh，现在是 28 个 |
| 0.2.1 | 2026-12-27 | humanizer 有了自己的 spec |
| 0.2.2 | 2026-12-27 | DSGN-AK 的建地图和挂工单规则改成引用 SDD 的 PIPE-H-B、PIPE-H-C；DSGN-AJ 的检查时机引用 DSGN-X（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.3 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变；已经定下的几处不再写成未决（DSGN-AN、AQ、AR、AS、AV 和建议表） |
| 0.3.0 | 2026-12-27 | 订正 DSGN-AG、DSGN-AF、DSGN-AL：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | DSGN-AI：spec-write 是起点，它调用 spec-ingest 和 spec-review；图里 spec-ingest 和 spec-write 之间改成双向（SDD 的 ARD-EI） |
| 0.5.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.5.1 | 2026-12-28 | spec-pipeline 只剩一页指路（SDD 的 ARD-EM） |
| 0.6.0 | 2026-12-28 | 目录加 github-issue-reporter，现在是 29 个；bug 只留 Heal，调用图和 DSGN-AM 跟着改 |
| 0.7.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
