---
feature: research-standard
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# Research Standard — 研究类题目的文档需求

## Overview

parent PRD 的 PRD-K 规定，这套 spec 方法不只用于软件，也用于股票分析这类有门槛的难题。实际写股票研究（`~/project/stock` 里的英伟达研究）时发现，prd、design、impl-plan 这些名字是为写软件起的。研究类题目套用它们，读者看不出每篇文档在研究里扮演什么角色；证据也没有可以提交的位置，只能塞进 decision-history 的分篇。

本篇整理用户在 2026-11-25 到 11-27 的讨论，列出研究类题目对文档的需求。具体做法写在 [research-standard design](../design/research-standard-design.md)，对应的决定是 parent decision-history 的 [ARD-CM](../../../decision-history/spec-driven-development-decision-history.md#ard-cm)。

这里的「研究」指的是这样一类题目：最后交付的是对一个问题的认识和判断，而不是一个做出来的系统。股票分析只是其中一种。

## Goals and Success Metrics

- 研究类题目的读者打开文档目录，就能从文档名看出每篇的角色。衡量方式：每种文档的名字都来自学术研究或情报分析的常用说法（PRD-A）。
- 每个判断都能追到证据，证据在提交的文档里，而不是只在本地草稿里。衡量方式：每条判断至少链到一条证据，或者写明 `UNKNOWN`（PRD-B、PRD-C）。
- 写下的预测到期后有人回来核对，核对结果会改回判断和结论。衡量方式：每条预测都有验证日期，到期后有验证记录（PRD-E）。

## User Stories

- 作为研究者，我想把研究问题、范围和目标写在一处，这样研究不会越做越散。
- 作为研究者，我想把每一个判断单独记下来，写清依据、反面证据和信心，这样以后能知道当时为什么这样判断。
- 作为读者，我想读一篇从头到尾讲清推理过程的综合文档，不用自己把二十条判断拼起来。
- 作为研究者，我想在 9 月写下「11 月会怎样」的预测，12 月回来核对准不准，并且把结果记下来，这样我的判断会越来越准。
- 作为读者，我想核对每条证据的出处，即使原文因为版权不能放进仓库。

## Functional Requirements

| ID | 需求 | 来源 |
|---|---|---|
| PRD-A | 研究类题目使用研究行业的文档名和编号。五篇文档的分工和软件题目大体相同，名字不同；内容上的差别见 design 的 DSGN-C。 | 用户 2026-11-26；ARD-CM |
| PRD-B | 证据要提交进仓库：写摘要、网址、抓取日期，可以有短摘录，但不放整篇原文，因为原文可能有版权。原始资料仍放在不提交的 `raw/` 里。 | 用户 2026-11-26 |
| PRD-C | 每个判断单独记一条，写清依据、反面证据、局限、信心高低，以及什么情况下推翻它。 | 用户 2026-11-26 |
| PRD-D | 有一篇综合文档，按研究问题逐条回答，讲清前因后果和一步步的推理，链到每条判断。它还写本研究用的方法。这篇文档是结论的权威出处。 | 用户 2026-11-26 |
| PRD-E | 预测和接下来要做的事，写明日期或触发条件。到期后验证，结果记录下来。预测错了，要用一条新判断取代旧判断，并改写综合结论。 | 用户 2026-11-25 |
| PRD-F | 怎么做研究、怎么审查内容，交给外部 skill。spec-review 检查格式、前后是否一致、结论有没有依据，不判断研究结论对不对。 | 用户 2026-11-26 |
| PRD-G | 适用于各种研究：探索一个领域、解释一件事为什么发生、预测接下来会怎样、比较几个选项、学懂一样东西。不只适用于股票。 | 用户 2026-11-26；parent PRD-K |
| PRD-H | AI 写下、人还没确认的判断，要能一眼看出来。还有这样的判断时，研究不能定稿（`state` 不能写 `final`）。 | 用户 2026-11-27；ARD-CO |
| PRD-I | 预测的到期日和判错条件，要写成到期时能客观核对的样子，并且有一条监测项盯着它。 | 用户 2026-11-27；ARD-CO |
| PRD-J | 每条证据标明来源是原文、转述还是百科。证据错了，改的时候留下痕迹。审查报告不混进正文。 | 用户 2026-11-27；ARD-CO |

## Out of Scope

- 检查脚本和 skill 怎么支持这套文档。那是 parent impl-plan 的 IMPL-AC 和 IMPL-AD。
- 给 `~/project/stock` 里已有的英伟达研究补上 ARD-CO 的新字段。什么时候补由人决定，见 design 的 [QUES-E](../design/research-standard-design.md#open-questions)。
- 给出投资建议。这是具体研究自己的约束，写在各研究的 proposal 里。

## Resources Needed

- 外部 skill：academic-research-skills plugin（https://github.com/Imbad0202/academic-research-skills ，许可证 CC BY-NC 4.0：署名后可以非商业使用，禁止商用），2026-11-26 已按用户级装好。2026-12-12 起只用于个人课题（parent ARD-CV）。
- 现有的文档标准：[document-standard design](../../document-standard/design/document-standard-design.md)。

## Change Log

| 版本 | 日期 | 改了什么 |
|------|---|---|
| — | 2026-11-26 | 新建：整理研究类题目的文档需求 PRD-A 到 PRD-G（ARD-CM） |
| — | 2026-11-27 | 新增 PRD-H、PRD-I、PRD-J：判断的确认、预测的写法、证据的来源级别和更正（ARD-CO） |
| — | 2026-11-27 | 审查后：Overview 和 Out of Scope 改成现在的情况（ARD-CO、IMPL-AD、QUES-E） |
| — | 2026-12-12 | Resources Needed：academic-research-skills 只用于个人课题（parent ARD-CV） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | Out of Scope 里「见 design 的 QUES-E」加上链接（SDD 的 ARD-EF） |
| 0.1.2 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
