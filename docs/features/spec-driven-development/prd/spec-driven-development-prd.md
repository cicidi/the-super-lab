---
feature: spec-driven-development
type: prd
state: draft
health: active
owner: cicidi
version: "1.0.68"
last_verified: 2026-12-27
---

# Spec-Driven Development — PRD

## Overview

这份 PRD 说明我们要做什么：一套「先写清楚 spec，再让 AI 去做」的方法，叫 spec-driven development（下文简称 SDD）。

SDD 用五篇文档把一个有门槛的问题分析清楚：PRD（要做什么）、decision-history（做过哪些决定）、design（怎么做）、impl-plan（按什么顺序做）、test-plan（怎么验证做对了）。写文档由 spec-write 这个 skill 负责，检查文档由 spec-review 负责（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)）。

文中的缩写和术语，例如 skill、ARD、gold，在 [parent design 附录：术语表](../design/spec-driven-development-design.md#glossary) 里有解释。

## Problem Statement

今天，AI 模型的能力已经非常强大。它们可以阅读、搜索最新、最前沿的技术，帮助我们解决问题。

但是，问题是什么？

### 1. Problem 经常没有被定义清楚，更何谈解决

比如这样一个问题：

> 嘿，AI，我买 iPhone 18 Duo 还是 iPhone 18 基础版？

看似是一个简单的问题，但实际上，我们并没有告诉 AI 我们的真实需求。

比如：我们买新的 iPhone 是用来做什么的？我们的 budget 是多少？我们之前是否一直使用 iPhone？我们喜欢 iPhone 的哪些优点，又有哪些缺点？

这些 context，AI 并不知道，因此 AI 的推荐肯定不会准确。

这正是很多人抱怨 AI 不好用的原因。事实上，对于我们自己来说，这看似是一个清楚的问题，但实际上，可能不是 AI 不好用，而是人没有把 problem 定义好。

### 2. AI 真正赋予我们的 superpower，是帮助我们发现 unknown

在我们把问题问清楚以后，AI 也提供了一些思路，甚至 solution。

但是，由于人的能力有限，我们可能根本没有见过某些解决方法或方案。

我们利用已知的信息，找到我们不知道自己知道的信息，同时学习我们知道自己不知道的知识，最后把我们不知道、甚至不知道自己不知道的 blind spot 发掘出来。

这才是 AI 真正赋予我们超能力的地方。

### 3. Decision 不断变化，AI 需要理解、记录并同步这些变化

经常，我们做了一段时间，或者和 team 里的其他人讨论后，会发现一些 decision 一直在改变。

比如：我们买 iPhone 的 budget，和父母、妻子商量未果。我们之前说买 iPhone 的 budget 是 2,000 美金，现在突然变成了 1,000 美金，那么 AI 整个 decision 的方向就会发生彻底的转变。

紧接着，一系列新的问题又会被引入：去哪里买？是不是能够接受二手 iPhone 18 Duo？

当然，随之而来的，去哪里买、如何找 deal 等具体实现方式都会发生改变。

今天的例子比较简单，以后可能会有更复杂的例子：多个人做出多个 decision，到底谁是真理？而这个真理，可能还需要 impact、覆盖其他一些之前的 decision。

比如：爸爸的 budget 是 1,800 美金，妈妈说 1,500 美金；爸爸说下个月可以买，妈妈说这个月可以买。

到底谁是真理？根据这个真理，我们又要如何修改之前的 decision？

这里真正的问题是：当多个参与者做出不同的 decision 时，AI 如何理解这些 decision 之间的关系，判断哪些 decision 是有效的，并根据最新的 decision 更新整个 decision-making process？

### 4. 即使 problem、solution、update、sync 都做好了，人依旧是整个 AI 世界最大的 bottleneck

首先是阅读。

怎么让文件好读、好懂？文件怎么好查找？如何清晰地知道每个文件是做什么的？如何做好 file management？

大的项目不可能只有一个 spec，那么如何切分 spec？如何让不同的 spec 之间保持清晰的关系？以后 AI 和人又该怎么读、怎么查找？

当项目越来越大，文件越来越多，spec 越来越复杂时，我们如何让人和 AI 都能够快速理解整个项目，并准确找到自己需要的信息？

这些都是 AI 真正落地到实际工作中，需要解决的问题。

### 5. 有门槛的难题不只在软件里

盖一个 shed、去北京旅游、看懂一道著名数学题、不靠猜地分析一只股票——人往往从没做过，不知道怎么拆、盲区在哪、哪些要自己拍板。

AI 要把大问题拆成小的：能查的 AI 自己查（合规、财报、交通），要选的人来选（预算、偏好、风险），人想不到的 AI 主动问。spec 既是学习笔记，也是决策记录，最后交给 AI 执行。

## Goals and Success Metrics

**目标：** 任何有门槛的难题，都能拆成三类小问题：AI 能查的、人要决定的、可以交给 AI 执行的。拆完写成一套本科生读得懂、前后一致、结论有依据的 spec。

**验收方式：** 看 test-plan 的测试结果，包括机械检查、对 iPhone 案例的评测分数、可读性测试（[test-plan](../test-plan/spec-driven-development-test-plan.md)）。这些是评测指标，用来判断 skill 好不好用。

**产品级成功指标：** 例如「用了 SDD 的人，决策是否真的更好」。怎么量、基线是多少，目前还定不下来，延后处理（PRD-G，[ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)）。

## User Stories

- 作为写 spec 的人，我希望 AI 先追问我，把我已知的、未知的和没想到的盲区都问出来。
- 作为审 spec 的人，我希望格式错误和内容问题都能被找出来，而且每条修改建议都能直接照着做。
- 作为执行的人，我希望 spec 能一路落到 design 和 impl-plan，执行时先用 mock 演练，每个结论都能查到来源。

## Solution

我们不重新解释什么是 spec-driven。这里要做的是一组配合使用的 skill，让 AI 按固定的方法把一个具体问题分析清楚。

**PRD、decision-history、design 三篇是反复打磨的循环**，不是只写一遍的直线。三篇打磨到足够稳定之后，再从 design 分别总结出 impl-plan 和 test-plan。这两篇互不依赖，可以同时写。

1. **PRD**：要做什么、解决什么问题；有哪些限制、偏好、时间要求、可用的资源和工具。design 或某个决定暴露出缺口时，回到 PRD 修改需求。
2. **Decision-history**：根据 PRD 做出的决定。凡是影响方向的决定，先记进 decision-history。这一步大约一半靠 AI 整理、一半靠人拍板。新决定可能改变 PRD 的范围；design 里的取舍也可能需要补一条决定。
3. **Design**：和 PRD、decision-history 一起迭代，写技术方案、接口约定、要用的工具等。写 design 时发现问题没想清楚、或决定不够，就回到第 1 步或第 2 步继续打磨。
4. **Impl-plan**：从 design 总结出实现步骤，包括先做什么、后做什么、每个任务的细节和准备工作。不需要等 test-plan 写完。
5. **Test-plan**：从 design 总结出验证方法，包括每个任务怎么算完成、可用性检查、防止改坏旧功能的回归检查。不需要等 impl-plan 写完。

## Functional Requirements

**PRD-A**：写 spec 的流程沿用现有流程并加以改进，不另造一套。流程分哪几个阶段、每个阶段做什么，写在 [pipeline design](../features/pipeline/design/pipeline-design.md)。

**PRD-B**：提供一组 skill。skill 本质上是写得好的 prompt，引导 AI 完成 spec 的四件事：书写、命名、检查、更新。

**PRD-C**：AI 每次改 `docs/` 下的文档，必须同时满足两条：不超过 10 行，并且不超过 200 字符；新建一个文件不算在内（[ARD-CE](../decision-history/spec-driven-development-decision-history.md#ard-ce)）。更大的改动拆成多次；AI 认为需要一次大改时，说明改哪里、大约多少行、为什么不拆，申请例外，人同意后一次改完，并记在 Change Log 里（[ARD-ED](../decision-history/spec-driven-development-decision-history.md#ard-ed)）。

**PRD-D**：每篇文档有行数上限，最长不超过 1,000 行，因为太长的文档几乎没法维护。decision-history 例外，不设上限：它只增不减（[ARD-E](../decision-history/spec-driven-development-decision-history.md#ard-e)）。Mermaid 流程图代码块里的行不计入（[ARD-DH](../decision-history/spec-driven-development-decision-history.md#ard-dh)）。`## Open Questions` 一节里那张未决问题表的行也不计入（[ARD-DJ](../decision-history/spec-driven-development-decision-history.md#ard-dj)）。各类文档的具体上限见 document-standard 的 [DSGN-B](../features/document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分)。

**PRD-E**：规定文档放在哪个目录、文件叫什么名字、目录之间是什么关系（parent、sub-feature、peer）。具体规则见 document-standard 的 [DSGN-B](../features/document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分)。

**PRD-F**：多个人的决定互相冲突时，以 decision-history 里时间较晚的那条为准；看不出先后，就问用户。AI 不猜测谁说了算。

**PRD-G**（延后）：产品级成功指标和基线，暂时定不下来，见 [ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)。test-plan 里的分数是评测指标，不是产品成功指标。

**PRD-H**：流程里的每一步，优先使用已经流行的 skill，不重新发明。

**PRD-I**：每项改动都要能验证。实在验证不了的，在 spec 里标为 `Unverified` 并写明原因；标了的项不作为 test-plan 的通过条件。

**PRD-J**：写或改 feature spec 时，从 spec-write 开始：它先告诉用户现在在哪一步，再按标准判断要新建哪篇、或要改哪几篇；提交前，由它询问是否先跑 spec-review，用户同意就由它调用（PIPE-A-D、[ARD-EI](../decision-history/spec-driven-development-decision-history.md#ard-ei)）。写作进度和交接记在私有 tracker 的 issue 里。没有 feature 的检出不能改文件（ARD-DB）；会话关闭时由 hook 补写交接（ARD-DC）。新会话一开始就拿到交接和固定信息，不用问用户背景（ARD-DD）。细则见 pipeline design 的 [PIPE-H](../features/pipeline/design/pipeline-design.md#pipe-h--进度记录)（ARD-CT、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

**PRD-K**：适用范围不限于软件，任何有门槛的难题都用同一套 spec。四个例子：盖 shed（合规、成本、施工）、北京旅游（行程、住宿、风险、预算）、看懂一道著名数学题（零基础一步步学）、分析一只股票（基本面、财报、新闻，每个结论有依据）。这四个例子不在本仓库建 gold（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。

**PRD-L**：每个子问题都标明由谁处理：AI 查、人决定、或 AI 查完后人决定。人没有问到的盲区和风险，AI 必须主动提出来。

**PRD-M**：文档要让人读懂，这是硬需求，而且是通过条件。交付前，由一个 LLM（大语言模型）扮演本科水平的程序员，只读这一篇文档和术语表，回答从文档里抽出的问题；答错太多，或者有文档里没解释、术语表里也没有的术语，就不算交付（[ARD-BO](../decision-history/spec-driven-development-decision-history.md#ard-bo)）。具体门槛见 test-plan 的 [TST-V](../test-plan/spec-driven-development-test-plan.md#tst-v--本科生读得懂)。

**PRD-N**：正式 spec 里的每个结论，都要能追溯到查到的事实，例如法规条文、财报、新闻、定义，不靠猜。查不到的写 `UNKNOWN`。评测时，AI 回答问题只能用 context 包里给的信息。

**PRD-O**：执行阶段不真下单、不真订票。所有例子共用一个 mock MCP 服务器，提供几个固定的工具；客户端调用后打印出调用记录，就算交付成功。

**PRD-P**：最终交付物是 spec-write、spec-review，以及负责进度规则的 wayfinder 三个 skill（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。用它们写出来的 spec，要满足 PRD-K 到 PRD-O。

**PRD-Q**：书写、命名、检查、更新，以及 PRD-K 到 PRD-O，都是需求；spec-write 和 spec-review 能做的事不限于这几件。两个 skill 的正文里都要写出四个例子：盖 shed、北京旅游、数学题、股票。skill 好不好用，只看测试结果。

**PRD-R**：改了外部能看到的行为、一个决定、一个任务或一个测试，就在同一个 PR 里一起改 design、impl-plan 和 test-plan 里说到它的地方。只重构、行为不变的改动不用改 spec（ARD-CZ）；design 里写了的名字改了，design 跟着改（[ARD-EG](../decision-history/spec-driven-development-decision-history.md#ard-eg)）。

**PRD-S**：design 的 `## Flow` 一节里，流程图就是正文。这一节可以只有图；图里画过的步骤和分支，不用再用文字写一遍（ARD-DI）。

**PRD-T**：一个 feature 只有一份未决问题清单，放在入口 design 里（研究类 feature 放在入口 synthesis），不放在分篇或别的文档里。这样开工前检查有没有阻塞的问题时不会漏看（ARD-AO、ARD-DJ）。

**PRD-U**：新建 feature 目录之前，必须先由用户确认 feature 的名字和拆法。确认之前只用暂定名，不建目录（ARD-CH）。

**PRD-V**：整理 spec（spec-organize）时发现文档里的死链，也就是指向不存在的文件的链接，只报告，不自己改。由 spec-write 来改，因为该指向哪里要由写文档的人判断（design 的 QUES-G）。

**PRD-AA**：每份文档的 Change Log 都有 Version 一列，每次修改记一个三段版本号 `MAJOR.MINOR.PATCH`，让人从号码看出：照旧版做出来的东西还符不符合。升号规则见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)（[ARD-DN](../decision-history/spec-driven-development-decision-history.md#ard-dn)）。

**PRD-AB**：每条新决定写明它依赖哪几条决定。被依赖的决定被推翻或改过，提交时就点名依赖它的每一条，由人决定保留、改还是作废；只提醒，不拦提交（[ARD-DO](../decision-history/spec-driven-development-decision-history.md#ard-do)）。

**PRD-AC**：这套文档一律叫 spec，不用它的中文译名；检查脚本发现就报错（[ARD-DN](../decision-history/spec-driven-development-decision-history.md#ard-dn)）。

**PRD-AD**：spec 和 skill 里被脚本或 skill 读取的关键字，中文和英文都要支持；例外见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)（[ARD-EA](../decision-history/spec-driven-development-decision-history.md#ard-ea)）。

**PRD-AE**：spec 要精简，新旧文字都管（ARD-EB）：没有内容的可省章节不写，一个事实只写一次，不影响维护者做法的句子不写。skill 的流程图不算冗余，每一步和每个分支都画（[ARD-EE](../decision-history/spec-driven-development-decision-history.md#ard-ee)）。行为、约束、错误处理、决定和未决问题不能因此丢掉（[ARD-DY](../decision-history/spec-driven-development-decision-history.md#ard-dy)）。

**PRD-AF**：已经带理由定下的事，AI 有证据认为定错了，要请人再定一次；人答保留的，把双方的理由记在那条决定下面，同一个理由不问第二次；人答改的，写一条新决定（[ARD-EC](../decision-history/spec-driven-development-decision-history.md#ard-ec)）。

**PRD-AG**：一句话只写一处，别处引用它，人点一下就能跳到出处；写法和例外见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)「引用」（[ARD-EF](../decision-history/spec-driven-development-decision-history.md#ard-ef)）。

**PRD-AH**：design 里的代码细节，写到不读代码也能看懂这个设计为止：接口、数据模型和 schema、接口上的方法名、错误码、API 约定可以写，再细的不写。分界见 document-standard 的 [DSGN-H](../features/document-standard/design/document-standard-design.md#dsgn-h--design-写什么不写什么)（[ARD-EG](../decision-history/spec-driven-development-decision-history.md#ard-eg)）。

**PRD-AI**：做完的事留在正文，不因为做完了就删掉；它后面带一个状态标记，读的人看到标记就可以跳过。任务、用例、未决问题和决定各用已有的标记，写法见 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式)「做完的留在正文」（[ARD-EH](../decision-history/spec-driven-development-decision-history.md#ard-eh)）。

## Out of Scope

- 真实下单、订票、交易。执行只做到 mock MCP 的调用记录（PRD-O）。
- 多人决定的细致仲裁规则，例如两个决定时间相同怎么办。目前互相冲突的决定以哪条为准，见 PRD-F。
- 在本仓库为四个非软件例子建 gold。例子写进 skill 正文，gold 放在别处（PRD-K、PRD-Q）。
- 把已有的不合规文档批量迁移到新标准。
- skill 和 spec 的迁移策略。skill 的版本只做来源标记，和 PRD-AA 的文档版本号是两回事：每次 build 把 PRD 的 `version` 末位加 1 再印进 skill（[ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)）。
- 把决定之间的依赖画成决策树图。PRD-AB 先记下依赖、做提醒；图以后再做。

## Resources Needed

- spec-write、spec-review、wayfinder 三个 skill，前两个要读的三份标准文件（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)），和一份 test-plan。不需要数据库。外部服务：评测用的 `claude` CLI（ARD-DG），以及检查网站用的 GitHub Actions；网站部署在本机（[ARD-DA](../decision-history/spec-driven-development-decision-history.md#ard-da)）。
- 评测需要登录好的 `claude` CLI（Claude Haiku，ARD-DG），以及生成 gold 跑 3 次、复核跑 5 次的费用。跑分结果和报告不提交，复核结论文件 `judgments/` 要提交（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。

进入下游前，PRD 要写清的五项（pipeline design 的 PIPE-E-B）：

| 项 | 本 PRD |
|---|---|
| 限制 | 每次改动的大小有上限（PRD-C）；文档行数有上限（PRD-D） |
| 偏好 | not apply |
| 时间 | not apply |
| 资源 | 上面列出的 `claude` CLI 和评测费用 |
| 工具 | spec-write、spec-review、`run_spec_checks.py` 检查脚本、mock MCP 服务器（PRD-O）、检查网站的 GitHub Actions |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-04 | 新增 Problem 5：有门槛的非软件难题（shed、北京旅游、数学题、股票）要拆成可查/可决策的小问题，spec 兼学习、决策与执行 |
| — | 2026-11-04 | 新增 PRD-K：范围覆盖非软件难题，四个 gold example |
| — | 2026-11-04 | 新增 PRD-L：子问题归属（AI 查 / 人决定 / 查完再决定）；AI 主动暴露盲区与风险 |
| — | 2026-11-04 | 新增 PRD-M：可读性硬需求，LLM 以本科程序员真人身份按「能不能看懂」打分 |
| — | 2026-11-04 | 新增 PRD-N：结论必须追溯到查到的事实；查不到标未知 |
| — | 2026-11-04 | 新增 PRD-O：执行用 mock MCP client/server，call 打出 log 即成功 |
| — | 2026-11-04 | 新增 PRD-P：交付是 spec-organize / spec-review / spec-write / spec-pipeline，写出的 spec 满足 PRD-K 到 PRD-O |
| — | 2026-11-04 | 新增 PRD-Q：skill 不绑定具体题目，以后的新题也要能做；正文是否点名例子未定，验收只看测试 |
| — | 2026-11-04 | PRD-F 关闭延期：按 decision history 时间较晚者；看不出先后则问用户；AI 不猜测 |
| — | 2026-11-04 | 选择题：G/H/J 维持；I 验不了的不进测试；K 的 gold 放到别处；M 测不了；N 评测只用 context；O 共用一个 mock server；Q 正文写出四个例子 |
| — | 2026-11-04 | 补 frontmatter、Overview、Goals and Success Metrics、User Stories、Out of Scope；Requirements → Functional Requirements |
| — | 2026-11-04 | PRD-C 改为硬上限 10 行或 200 字符；PRD-G 区分 eval 分数与产品 metric；Solution 术语改 design 篇 |
| — | 2026-11-07 | PRD-J/P/Q 与 Resources：入口为 spec-write 与 spec-review（ARD-AJ） |
| — | 2026-11-07 | Overview 与 Goals 验收改为 spec-write 与 spec-review（ARD-AJ） |
| — | 2026-11-18 | PRD-P：交付只有 spec-write 与 spec-review（ARD-BH） |
| — | 2026-11-20 | PRD-M 改为通过条件（ARD-BO）；PRD-A、B、D、E 改写成可检查的句子，PRD-D 与 DSGN-B 的行数上限对齐；PRD-P 去掉删除线（ARD-BM）；Overview、Goals、Solution 改为完整句子并链到术语表（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：PRD-C 改为两条都要满足（ARD-BP）；PRD-D 写明 decision-history 例外；PRD-M 与 TST-V 对齐，允许查术语表；PRD-J 链到 ARD-BT；Problem Statement 保留原话（ARD-BS） |
| — | 2026-11-20 | 第 2、3 轮审查后：Resources 写明三份标准文件；PRD-P 改链 ARD-BX（ARD-BH 已被它取代） |
| — | 2026-11-20 | Resources Needed 加上 PIPE-E-B 要求的五项；偏好、时间写 not apply |
| — | 2026-11-24 | Out of Scope：版本只做来源标记（ARD-CC） |
| — | 2026-11-24 | Resources：列出外部服务 deepseek API、GitHub Actions 和 Pages（ARD-CD） |
| — | 2026-11-24 | PRD-C：新建文件不算在改动上限内（ARD-CE） |
| — | 2026-11-24 | 第 8 轮审查后：PRD-J、PRD-P、Resources 跟上 ARD-CH；复核次数跟上 ARD-CJ；改链 ARD-CE、ARD-CK |
| — | 2026-11-24 | 第 9 轮审查后：PRD-K 的链接改到重述它的 ARD-CJ |
| — | 2026-11-24 | 第 13 轮审查后：写明复核结论文件 judgments/ 要提交 |
| — | 2026-11-24 | 第 15 轮审查后：PRD-J 写明由 wayfinder 询问审查 |
| — | 2026-12-07 | PRD-J：进度和交接改记在私有 tracker（ARD-CT） |
| — | 2026-12-13 | Resources：去掉 GitHub Pages，网站部署在本机（ARD-DA） |
| — | 2026-12-14 | PRD-J：没有 feature 不能改文件，交接由 hook 补写（ARD-DB、ARD-DC） |
| — | 2026-12-14 | PRD-J：新会话一开始就拿到交接和固定信息（ARD-DD） |
| — | 2026-12-16 | 限制和资源：评测改用 `claude` CLI 的 Claude Haiku，不再用 DeepSeek 的 API（ARD-DG） |
| — | 2026-12-25 | PRD-D：Mermaid 流程图代码块不计入行数上限（ARD-DH） |
| — | 2026-12-25 | PRD-D：未决问题清单的表不计入行数上限（ARD-DJ） |
| — | 2026-12-26 | 新增 PRD-R 到 PRD-V：把已经在执行、但 PRD 没写的五条要求补上（tracker #156）；Resources：GitHub Actions 只检查网站，不发布（ARD-DA） |
| — | 2026-12-26 | 新增 PRD-AA（三段版本号）、PRD-AB（决定之间的依赖）、PRD-AC（一律叫 spec）；Out of Scope 加决策树图（ARD-DN、ARD-DO） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 新增 PRD-AD：关键字用英文（ARD-DX） |
| 0.3.0 | 2026-12-26 | 新增 PRD-AE：新写的 spec 要精简（ARD-DY） |
| 0.4.0 | 2026-12-27 | PRD-AD：关键字中英文都要支持（ARD-EA） |
| 0.5.0 | 2026-12-27 | PRD-C：大改可以申请例外（ARD-ED）；PRD-AE：精简不分新旧（ARD-EB）；新增 PRD-AF：复议（ARD-EC） |
| 0.6.0 | 2026-12-27 | PRD-AE：去掉「分支复杂才画流程图」，流程图都画全（ARD-EE） |
| 0.7.0 | 2026-12-27 | 新增 PRD-AG：一句话只写一处，别处引用（ARD-EF） |
| 0.7.1 | 2026-12-27 | PRD-D、PRD-E、PRD-J、PRD-M、PRD-AA、PRD-AD 里「见某条」的编号带上链接；Out of Scope 和 Resources 的「限制」一格不再抄 PRD-F、PRD-C 的内容，并注明 PRD-K、PRD-O、PRD-Q（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.7.2 | 2026-12-27 | PRD-AG 里的编号带上链接或锚点 |
| 0.8.0 | 2026-12-27 | 新增 PRD-AH：design 的代码细节写到不读代码也能看懂设计为止；PRD-R：design 里写了的名字改了，design 跟着改（ARD-EG） |
| 0.9.0 | 2026-12-27 | 新增 PRD-AI：做完的事留在正文，带状态标记（ARD-EH） |
| 0.10.0 | 2026-12-27 | PRD-J：做 spec 的事从 spec-write 开始，它先说明现在在哪一步；提交前由它询问，用户同意就由它调用 spec-review（ARD-EI） |
