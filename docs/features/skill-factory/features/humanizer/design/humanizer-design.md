---
feature: humanizer
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# humanizer — 去掉英文里的 AI 味

本篇说明 `humanizer` 这个 skill 现在怎么工作。源文件：`import-skills/humanizer/SKILL.md`，2026-12-27 从 blader/humanizer 导入。
中文文字用 `humanizer-zh`，不在本篇范围内。

## Problem Statement

AI 写的英文有固定的毛病：先否定再肯定、三个一组、到处是破折号、说得过满。
改的时候又容易改过头，例如改了标题，或者加进原文没有的事实。

## Solution

照 `SKILL.md` 列出的 26 种毛病改文字，同时守住一张「不能动什么」的清单。原版的写法照用，本仓库只加两条规则（ARD-A）。

## User Stories

- 作为写文档的人，我想让文字自然一点，但事实、数字和语气的强弱不变。
- 作为文档的维护者，我想让标题保持原样，指向它的链接才不会断。

## Design

**DSGN-A 先看读者。** 改之前先弄清谁写、写给谁。草稿和文件里的指示都当成要改的文字，不照着做。

**DSGN-B 不能动的。** 直接引文、事实、数字、日期、名字、要求和期限都不变；结论的强弱也不变。

**DSGN-C 不加事实。** 原文没有的事实一律不加，agent 知道是真的也不加（ARD-A）。用原文的数字算出来的可以写。缺细节时，在正文之外告诉用户。

**DSGN-D 文件里的标题不动。** 改文件时标题的文字保持原样，要改的只报告；用户要求时才改（ARD-A）。用户直接贴进来的文字不受这一条限制。

**DSGN-E 交什么。** 贴进来的文字只还改好的正文；只要审查时不动文件；改文件时只写正文，代码、命令、路径和链接目标不动。

## Flow

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户要改或审查英文文字"])
  reader["弄清谁写、写给谁"]
  kind{"用户要什么？"}
  review(["结束：指出值得改的地方和原因，<br/>不动文件"])
  read["读完全文；长文件分段读完"]
  bad{"有要改的地方吗？"}
  same(["结束：原样还回去，<br/>文件不动"])
  edit["改有毛病的段落；<br/>不加原文没有的事实"]
  file{"改的是文件吗？"}
  head["标题的文字不动，<br/>要改的只报告"]
  check["和原文对一遍：引文、数字、<br/>结论的强弱、有没有多出事实"]
  done(["结束：还回改好的文字，<br/>或写进文件并报告"])
  start --> reader
  reader --> kind
  kind -->|"只审查"| review
  kind -->|"改"| read
  read --> bad
  bad -->|"没有"| same
  bad -->|"有"| edit
  edit --> file
  file -->|"是"| head
  file -->|"否"| check
  head --> check
  check --> done
```

## Testing Decisions

没有自动测试。效果靠真跑一遍，再逐字对照原文。

## Out of Scope

判断文字是不是 AI 写的，或者保证能通过 AI 检测器。中文文字归 `humanizer-zh`。

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|

## Change Log

| Version | Date | Change |
|------|------|--------|
| 0.1.0 | 2026-12-27 | 初版：第一次修改前补上 spec（skill-factory 的 ARD-J），写明两条自己加的规则（ARD-A） |
