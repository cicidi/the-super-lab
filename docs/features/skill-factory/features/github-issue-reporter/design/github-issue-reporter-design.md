---
feature: github-issue-reporter
type: design
state: draft
owner: cicidi
last_verified: 2026-12-28
---

# github-issue-reporter — Design

本篇说明 `github-issue-reporter` 这个 skill 怎么工作。skill 指 agent（AI 编程助手）按需读取的一份说明，源文件是 `skills/github-issue-reporter/SKILL.md`。

## Problem Statement

用户口述的一件事往往只有一两句话。直接提成 issue，领取它的会话看不懂要做什么，也不知道怎样算做完（PRD-A、PRD-B）。
原来的 Report 分支不查重，同一件事可能提两次（PRD-C）。

## Solution

收到一件事后依次做七步：听懂、查重、讨论、起草、检查能不能公开、请用户确认、提交。
提交之后就停。实现由另一个会话领取 issue 去做（PRD-D）。

## Design

**DSGN-A 听懂并选仓库。** 先用一两句话复述。口述会有错字，说出自己怎么理解的就继续；只有不同理解会得出不同的 issue 时才问。
目标仓库是要改的代码所在的仓库，从用户的话、项目目录（walter-worker 记录本机各项目的文件）或当前文件夹得出。同时查出它是公开还是私有，以及有没有开 issue 功能（PRD-F、PRD-G）。
一段话里有几件事，就分成几个 issue，一件一件来。

**DSGN-B 查重在讨论之前。** 这样不会花时间讨论已经写下来的事（PRD-C）。查三个范围：开着的 issue、关掉的 issue、开着的 PR（pull request，等待合并的代码改动）。
先读标题清单，再用两三种说法搜索，仓库里用到的每种语言都搜。只靠搜索会漏掉换了说法或换了语言的同一件事。
tracker（用户登记工单的地方）是另一个 GitHub 仓库时，也查一遍。每个疑似重复的都要打开正文和评论再判断，是不是同一件事由用户定。
命令失败不等于没有重复，要告诉用户少查了哪一项。

**DSGN-C 用 wayfinder 讨论。** 先读代码和文档，能查到的不问用户，但只读不改。然后照 `wayfinder` 的 Chart the map 第 1、2 步做：先定目标，再把没定的事铺开，一次问一个，每个问题附上建议的答案（PRD-A）。
复现步骤清楚的小 bug 不用讨论，缺什么问什么。
都定下来了就不建 map（`wayfinder` 用来跟踪未定问题的总 issue），也不走 `spec-ticket`，直接起草。有问题当场定不了，就问用户要不要建 map；建了，等 map 里的问题都定了再提 issue。
用户交给 agent 决定的事，在 issue 里写明是 agent 定的。

**DSGN-D issue 的内容。** 领取的会话看不到讨论过程，所以 issue 要自成一体（PRD-B）。
功能的正文有八节：Problem、Goal、Requirements（PRD 初稿，含 Out of scope）、Implementation（实现初稿）、Acceptance criteria、Decisions、Open questions、Related。
bug 的正文有九节：What happened、What should happen、Steps to reproduce、Affected part、Cause、Suggested fix、Acceptance criteria、Open questions、Related。没有证实的原因写 suspected。
标题以 `fix:` 或 `feat:` 开头。一件事要拆成几个 PR 才能做完时，每个能单独合并的部分提一个 issue，后面的用 `--blocked-by` 标明先后。
会改变做法的问题没定之前不提 issue，因为监控仓库的会话可能一看到新 issue 就动手。

**DSGN-E 检查能不能公开。** 公开仓库里的 issue 谁都能看。密钥、客户数据、个人数据、本机路径、私有仓库和其他项目的内容都不写进去。实现时非用不可的私有内容，建议改提到私有的 tracker（PRD-F）。

**DSGN-F 确认后提交。** 给用户看标题、仓库、是否公开、标签和全文，并提醒 issue 一建就可能有会话开始做；用户同意才提交，改过的草稿要重新看（PRD-F）。
提交前再读一次开着的 issue 标题，因为别的会话也在提。不存在的标签不带，并告诉用户。标题和正文先写进文件，再交给 `gh`，否则 shell 会把反引号里的内容当命令运行。
`--blocked-by` 要 gh 2.94.0 以上。更旧的 `gh` 回答 `unknown flag`，不建 issue；这时不带它建一次，再用 GitHub 的 mutation（接口里写数据的请求）`addBlockedBy` 连上。
没连上时 issue 已经建好了，新的 `gh` 却只报错，不给地址。所以按标题找到它，告诉用户缺哪条连接，不再建一次。
提交后给出地址就停，不领取，不动手（PRD-D）。如果是 AI 犯的错，再用 `bug` 记下这次纠正。

**DSGN-G 修改已有的 issue。** 新增的内容同样先讨论，再检查能不能公开，再确认（PRD-E）。
issue 已被领取、已关闭或是别人写的，就建议加一条评论，不改正文：做这件事的人已经读过旧正文。其他情况只改相关的部分，其余一字不动。

**DSGN-H 离线。** 离线开关打开时不运行 `gh`，不查重，不建 map，也不提交。仓库、标题、标签和正文写进 `docs/state/issue-drafts/` 下的一个文件，先确认 git 忽略它，再告诉用户完整路径，以及没有查重、没有提交（PRD-H）。

### 子问题归属

| 子问题 | 归属 | 依据 |
|---|---|---|
| skill 的名字和要做的事 | 人决定 | ARD-A |
| `bug` 的 Heal 留在哪 | 人决定 | ARD-A |
| 公开仓库会泄露什么 | AI 查 | `gh repo view`：2026-12-28 查到 walter-worker 和 the-super-lab 都是公开的 |
| 只靠搜索会不会漏 | AI 查 | 2026-12-28 在三个仓库上试过 `gh issue list --search`，有没有漏掉的没有系统测过：UNKNOWN |

## Flow

本节的图按 `skills/github-issue-reporter/SKILL.md`（2026-12-28）画成，画出每一步和每一个分支。要改流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。

### 新建一个 issue

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户说了一件事"])
  many{"一段话里有几件事吗？"}
  split["列出来，一次做一件"]
  off{"离线开关打开了吗？"}
  toOff(["转到：离线"])
  s1["1. 用一两句话复述；<br/>说出可疑的词怎么理解"]
  amb{"不同理解会得出<br/>不同的 issue 吗？"}
  askAmb[/"问用户是哪一种"/]
  named{"用户说的是改一个<br/>已有的 issue 吗？"}
  toEdit(["转到：修改已有的 issue"])
  repoKnown{"看得出要改哪个仓库吗？"}
  askRepo[/"问用户是哪个仓库"/]
  vis[["gh repo view：公开还是私有，<br/>有没有开 issue 功能"]]
  hasIss{"开了 issue 功能吗？"}
  s2[["2. 读标题：开着的、关掉的 issue，<br/>开着的 PR；再换说法搜索；<br/>tracker 是另一个仓库时也查"]]
  fail{"有命令失败吗？"}
  tellFail["告诉用户少查了哪一项"]
  cand["打开每个疑似重复的，<br/>读正文和评论"]
  found{"找到什么？"}
  showOpen[/"给用户看：在它上面补充，<br/>还是另提一个？"/]
  same{"用户怎么选？"}
  closed["说明它当时怎么结束的"]
  how{"是又出现了，<br/>还是当时被否决了？"}
  askChanged[/"问用户现在有什么不同"/]
  still{"还要提吗？"}
  showPr[/"给用户看，问还有没有<br/>要提成 issue 的部分"/]
  left{"还有剩下的吗？"}
  stopDup(["结束：不提 issue"])
  link["记下链接，写进草稿"]
  none["用一句话说查过哪里"]
  s3["3. 读代码和文档，只读不改"]
  small{"是复现步骤清楚的<br/>小 bug 吗？"}
  askMiss[/"只问缺的内容"/]
  wf[["wayfinder：先定目标，再铺开没定的事；<br/>一次问一个，附上建议的答案"]]
  clear{"都定下来了吗？"}
  askMap[/"说出定不了的是哪个问题，<br/>问要不要建 map"/]
  wantMap{"用户要建吗？"}
  map[["wayfinder 在 tracker 里建 map"]]
  wait(["停下：map 里的问题都定了，<br/>再从第 4 步继续"])
  open["写成草稿里的未定问题"]
  s4["4. 起草：bug 和功能各用一种格式；<br/>要几个 PR 的，拆成几个 issue"]
  q{"还有会改变做法的<br/>未定问题吗？"}
  backQ{"现在继续讨论吗？"}
  notYet(["结束：先不提"])
  s5{"5. 仓库公开，而草稿里<br/>有私有内容吗？"}
  need{"实现时非用不可吗？"}
  remove["删掉"]
  askPriv[/"建议改提到私有 tracker，<br/>问用户"/]
  privYes{"用户同意吗？"}
  switch["目标改成私有 tracker"]
  s6[/"6. 给用户看标题、仓库、是否公开、<br/>标签、全文；提醒可能马上有会话开始做；<br/>问要不要提"/]
  yes{"用户怎么答？"}
  fix["照用户说的改草稿"]
  no(["结束：不提"])
  gate{"MUST 门槛都过了吗？"}
  blocked(["挡住：通过之前不提"])
  again[["7. 再读一次开着的 issue 标题"]]
  newDup{"刚出现了同一件事吗？"}
  lab[["gh label list：不存在的标签不带，<br/>并告诉用户"]]
  create[["标题和正文写进文件，<br/>再运行 gh issue create"]]
  oldGh{"gh 对 --blocked-by 回答<br/>unknown flag，没有建 issue 吗？"}
  bare[["不带它建一次，<br/>再用 addBlockedBy 连上"]]
  lost{"有没连上的吗？"}
  tellLost["按标题找到 issue，<br/>告诉用户缺哪条连接；不再建一次"]
  addr["给出 issue 的地址；<br/>不领取，不写代码，不开 PR"]
  ai{"这是 AI 犯的错吗？"}
  heal[["bug：记下这次纠正"]]
  more{"还有下一件事吗？"}
  done(["结束"])
  start --> off
  off -->|"是"| toOff
  off -->|"否"| many
  many -->|"是"| split
  many -->|"否"| s1
  split --> s1
  s1 --> amb
  amb -->|"是"| askAmb
  amb -->|"否"| named
  askAmb --> named
  named -->|"是"| toEdit
  named -->|"否"| repoKnown
  repoKnown -->|"是"| vis
  repoKnown -->|"否"| askRepo
  askRepo --> vis
  vis --> hasIss
  hasIss -->|"否"| askRepo
  hasIss -->|"是"| s2
  s2 --> fail
  fail -->|"是"| tellFail
  fail -->|"否"| cand
  tellFail --> cand
  cand --> found
  found -->|"开着的，同一件事"| showOpen
  showOpen --> same
  same -->|"在它上面补充"| toEdit
  same -->|"另提一个"| link
  found -->|"关掉的，同一件事"| closed
  closed --> how
  how -->|"又出现了"| link
  how -->|"当时被否决"| askChanged
  askChanged --> still
  still -->|"是"| link
  still -->|"否"| stopDup
  found -->|"有 PR 正在做"| showPr
  showPr --> left
  left -->|"有"| link
  left -->|"没有"| stopDup
  found -->|"相关，但不是同一件"| link
  found -->|"没有"| none
  link --> s3
  none --> s3
  s3 --> small
  small -->|"是"| askMiss
  small -->|"否"| wf
  askMiss --> s4
  wf --> clear
  clear -->|"是"| s4
  clear -->|"否"| askMap
  askMap --> wantMap
  wantMap -->|"是"| map
  map --> wait
  wantMap -->|"否"| open
  open --> s4
  s4 --> q
  q -->|"有"| backQ
  backQ -->|"是"| wf
  backQ -->|"否"| notYet
  q -->|"没有"| s5
  s5 -->|"否"| s6
  s5 -->|"是"| need
  need -->|"否"| remove
  need -->|"是"| askPriv
  askPriv --> privYes
  privYes -->|"是"| switch
  privYes -->|"否"| remove
  remove --> s6
  switch --> s6
  s6 --> yes
  yes -->|"要改"| fix
  fix --> s5
  yes -->|"不提"| no
  yes -->|"提"| gate
  gate -->|"否"| blocked
  gate -->|"是"| again
  again --> newDup
  newDup -->|"是"| showOpen
  newDup -->|"否"| lab
  lab --> create
  create --> oldGh
  oldGh -->|"是"| bare
  oldGh -->|"否"| lost
  bare --> lost
  lost -->|"是"| tellLost
  lost -->|"否"| addr
  tellLost --> addr
  addr --> ai
  ai -->|"是"| heal
  ai -->|"否"| more
  heal --> more
  more -->|"有"| s1
  more -->|"没有"| done
```

### 修改已有的 issue

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：修改已有的 issue"])
  e1[["1. 读正文和评论：gh issue view"]]
  talk["照新建的第 3 步，讨论新增的内容"]
  e2{"2. 已被领取、已关闭，<br/>或是别人写的吗？"}
  comment["建议加一条评论，不改正文"]
  body["3. 只改相关的部分，<br/>其余一字不动"]
  pub["4. 照新建的第 5 步，<br/>检查能不能公开"]
  ask[/"给用户看去掉什么、加上什么，<br/>问要不要写"/]
  yes{"用户同意吗？"}
  no(["结束：什么都不改"])
  write[["5. 从文件写入：gh issue edit<br/>或 gh issue comment"]]
  done(["结束：给出地址"])
  start --> e1
  e1 --> talk
  talk --> e2
  e2 -->|"是"| comment
  e2 -->|"否"| body
  comment --> pub
  body --> pub
  pub --> ask
  ask --> yes
  yes -->|"否"| no
  yes -->|"是"| write
  write --> done
```

### 离线

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：离线"])
  o1["不运行 gh；仓库从<br/>git remote get-url origin 取"]
  o2["跳过第 2 步；照第 3 到 5 步做，<br/>不建 map"]
  o3["把仓库、标题、标签和正文写进<br/>docs/state/issue-drafts/ 下的一个文件"]
  ign{"git 忽略这个文件吗？"}
  excl["把路径加进 info/exclude"]
  done(["结束：给出完整路径，<br/>说明没有查重、没有提交"])
  start --> o1
  o1 --> o2
  o2 --> o3
  o3 --> ign
  ign -->|"否"| excl
  ign -->|"是"| done
  excl --> done
```

## Testing Decisions

`tests/test_github_issue_reporter_commands.py` 用假的 `gh` 运行 SKILL.md 里的 `gh` 命令，确认标题和正文里的反引号不会被 shell 执行。
假的 `gh` 只认识 gh 2.93.0 的参数。参数表抄自它的 `--help`，固定写在测试里，和运行测试的机器无关；命令用了别的参数，测试就失败。
讨论得好不好、查重准不准没有自动测试，只能在真实使用中由人判断。

## Out of Scope

领取 issue 并实现它，不归本 skill（PRD-D）。相邻的 skill 怎么分工，见 PRD 的 Out of Scope。

## Alternatives Considered

把 `bug` 整个改名，或保留 Report 再另建一个入口：都被否决，理由见 [ARD-A](../decision-history/github-issue-reporter-decision-history.md#ard-a)。
每个 issue 都建一张 map：没有采用。`wayfinder` 自己规定，没有未定的问题就不建 map。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 没想清楚的 issue 被监控仓库的会话立刻拿去做 | 会改变做法的问题没定就不提，确认时再提醒一次（DSGN-D、DSGN-F） |
| 口述里的私有内容进了公开仓库 | 提交前检查，确认时写明仓库是否公开（DSGN-E、DSGN-F） |
| 两个会话同时提同一件事 | 提交前再读一次标题（DSGN-F）；同一分钟内仍可能撞上 |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 领取 issue 的任务只看某个标签吗？ | 未定：用户只说另有一个任务领取 issue，没有说标签。现在只带 `bug` 或 `enhancement`，以及用户自己的说明里写的标签 | cicidi | no |

## Reversibility

提错的 issue 可以关掉，但公开仓库里发出去的内容可能已被别人看到或抓取，关掉也收不回来。
撤回这个 skill：用 `git revert` 撤回加入它的提交，`bug` 的 Report 分支随之恢复。

## Change Log

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-28 | first version |
| 0.2.0 | 2026-12-28 | DSGN-F、Flow 和 Testing Decisions：gh 早于 2.94.0 时怎样连上先后关系，没连上时怎么办（issue #142） |
