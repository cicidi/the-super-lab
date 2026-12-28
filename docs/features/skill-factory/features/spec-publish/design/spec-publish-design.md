---
feature: spec-publish
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-28
---

# spec-publish — 把各项目的 spec 站点部署到本机的 dashboard 网站

本篇说明 `spec-publish` 这个 skill 现在怎么工作。它是事后补写的 spec，写的是代码今天的行为。
需求见 [PRD](../prd/spec-publish-prd.md)，决策见 [decision-history](../decision-history/spec-publish-decision-history.md)。

<a id="ref-vxs"></a>

写本篇时（2026-12-25），源文件都按 commit `98ae80f` 核对：`skills/spec-publish/SKILL.md`（下称 SKILL.md，在 commit `98ae80f` 是 81 行）、`skills/spec-publish/spec_publish.py`（下称旧脚本，182 行）和 `tests/test_spec_publish.py`（下称测试）。
下文写 `SKILL.md:行号`、`spec_publish.py:行号` 和 `test_spec_publish.py:行号` 时，行号都按 commit `98ae80f`。
加入本篇的这次改动（2026-12-25）在 SKILL.md 的第 29–30 行加了一行 `Spec:` 和一个空行；改动之后，原来第 29 行起的每一行，行号都比文中引用的大 2，文件共 83 行。
SKILL.md 由 commit `545f6f8`（2026-12-06）加入，2026-12-13 改过三次：`3da0c77` 加了 linked worktree 一段，`e36934e` 把部署目标改成 `localhost:8099/specs/`，合并提交 `4f0a8ea` 把两处合在一起。
加入本篇的这次改动再给它加上 `Spec:` 一行，指向本篇。
旧脚本和测试自 `545f6f8` 以来没有改过，2026-12-25 按 [ARD-D](../decision-history/spec-publish-decision-history.md#ard-d) 删除；下文引用它们的行号时，指 commit `98ae80f` 里的文件。

本篇没有运行 SKILL.md 的五步，也没有运行旧脚本的主流程；2026-12-25 只跑了测试和 `tools/check_skills.py`。
SKILL.md 第 3 步用的链接脚本（现在是模块 `ww.dashboard.link_specs`，2026-12-25 以前是 `web/link_specs.py`）属于 walter-worker 项目，不在本仓库；2026-12-25 回答 QUES-A 时读过它（walter-worker commit `9261347`）。
源文件没有说的事写 UNKNOWN，并写明要去问什么；标"推断"的句子是写本篇的 agent 的结论，没有实测。
术语 skill、SDD 等见 [SDD 设计的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)，其余的在第一次出现时解释。
本篇说网站在"本机"，指网站由这台机器提供，也就是服务器跑在这台机器上；这不等于只有这台机器能打开它，谁能打开见 DSGN-L。

## Problem Statement

每个项目的 spec 站点都在自己的 `docs/book/html` 目录里（SKILL.md:26-27）。
SKILL.md 用其中的 `index.html` 判断一个项目有没有站点、页面是不是最新（SKILL.md:33、SKILL.md:47）。
用户想要一个固定的网址，网站由本机提供，打开就能进到任何一个项目的站点，并且不想为此搬动任何 spec 文件（PRD-A、PRD-B）。
用户原话见 PRD 的 Overview。
2026-12-06 的第一版为此另写了一个主页、另起了一个服务器；2026-12-13 改成和 walter-worker dashboard 同一个网站，原因记在 [SDD 的 ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)。
walter-worker dashboard 指 walter-worker 项目的分析面板，一个跑在本机 8099 端口上的网站。

## Solution

现在的 skill 是一份 SKILL.md，它让 agent 按顺序做五步（DSGN-C）。
skill 自己不提供网站，也不启动服务器：网站是 walter-worker dashboard 的，地址是 `http://localhost:8099/specs/`（PRD-A、PRD-C）。
agent 先确认主检出和页面是最新的，再运行 walter-worker 的链接脚本刷新项目列表，然后检查结果，把网址告诉用户。
网站只链接到各项目自己的 `docs/book/html`，什么都不复制（PRD-B）。
第一版的脚本 `spec_publish.py` 已经删掉（DSGN-J）。

## User Stories

用户故事见 [PRD](../prd/spec-publish-prd.md#user-stories)，本篇不重复。

## Implementation Decisions

skill 的目录里只有一个被 git 跟踪的文件：SKILL.md（旧脚本已按 ARD-D 删除）。
五步都由读了 SKILL.md 的 agent 执行，本仓库没有替它执行这五步的代码。
五步里写明的命令有四条：`git pull --ff-only`（SKILL.md:44）、plugin 里的 `build_sdd_site.py`（第二步，先带 `--check` 查，要重建时再不带它运行）、`ww.dashboard.link_specs`（第三步）和一条 `curl`（SKILL.md:64）。
链接脚本从哪里来、用哪个 Python 运行，见 DSGN-G。
部署目标由 SDD 的 [ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da) 决定，本 skill 只照着做。

## Design

**DSGN-A 什么时候用。** 用户要部署、发布、刷新或打开 spec 网站时用（SKILL.md:31；PRD-A）。
某个项目的站点刚建好、它的分支刚合并，或者一个新项目第一次有了 `docs/book/html/index.html` 时也用（SKILL.md:32-33）。
触发词有八个：publish spec、spec home、spec publish、deploy spec、deploy the spec site、发布 spec、spec 主页、部署 spec（SKILL.md:10-18，在 frontmatter 里，即文件开头两条 `---` 之间的元数据）。
SKILL.md 规定，说"deploy"、"publish"或"release"一个 spec 站点，指的都是本机网站的这个地址（SKILL.md:25-26）。
写或改 spec 的 markdown 用 spec-write（SKILL.md:37）。
要把站点公开到互联网上时，agent 先问用户，不自己加 GitHub Pages 的 workflow（SKILL.md:38-39；PRD-L）。
GitHub Pages 是 GitHub 提供的静态网站托管，workflow 指 GitHub Actions 的自动化脚本。

**DSGN-B 地址和归属。** 列表页是 `http://localhost:8099/specs/`，它列出每个项目；项目页是 `http://localhost:8099/specs/<project>/`（SKILL.md:24-25；PRD-A）。
这个网站和 walter-worker dashboard 是同一个（SKILL.md:23-24；PRD-C）。
网站链接到每个项目自己的 `docs/book/html`，不复制任何文件（SKILL.md:26-27；PRD-B）。
skill 不为 spec 站点另起服务器（SKILL.md:74；DSGN-I）。
链接是 walter-worker 的 `web/specs/<项目>`，一个指向那个目录的符号链接（QUES-A）。

**DSGN-C agent 的五步。** 这五步写在 SKILL.md 的 Process 一节（SKILL.md:41-67），按顺序执行。
第一步，确认主检出是最新的（DSGN-D）。
第二步，确认页面是最新的（DSGN-E）；在 linked worktree 里，做完这一步就结束（DSGN-F）。
第三步，运行链接脚本，刷新项目列表（DSGN-G）。
第四步，检查结果（DSGN-H）。
第五步，把这个项目的站点网址告诉用户（SKILL.md:67）。

**DSGN-D 第一步：主检出是不是最新。** 主检出（main checkout）指 `git clone` 得到的那个目录。
linked worktree 指用 `git worktree add` 给同一个仓库另开的工作目录，通常对应一个还没合并的分支。
网站显示每个仓库的主检出，不显示它的 linked worktree（SKILL.md:43-44；PRD-D）。
所以分支合并之后，agent 先在主检出里运行 `git pull --ff-only`（SKILL.md:44；PRD-E）。
`--ff-only` 让 git 只做快进：本地分支没有自己的新提交时才把它移到远端的位置，否则命令失败；这是 git 的一般行为。
主检出里有没提交的改动，或者它不在仓库的默认分支上时，agent 停下并告诉用户（QUES-I）。

**DSGN-E 第二步：页面是不是最新。** 这一步只对有 `docs/features/` 的仓库写了做法。建站脚本用随 plugin 安装的 `tools/build_sdd_site.py`，仓库自己不用有（[SDD 的 ARD-DU](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-du)）。
agent 在那个检出里运行 `tools/build_sdd_site.py --check`，它列出过期、缺少和多余的网页（spec-checks 的 [DSGN-Z](../../../../spec-driven-development/features/spec-checks/design/spec-checks-design-rules.md#dsgn-z--网页是不是最新)）。它点名了网页时，agent 问用户要不要先重建；用户同意，再运行同一条命令，不带 `--check`（PRD-F）。
脚本没有点名网页就失败时，agent 停下，把输出告诉用户。
已经链接上的项目重建之后，网站立刻显示新内容，不用重启任何东西（SKILL.md:49）。
用户不要重建时，agent 用旧页面继续，并在第五步说明页面是旧的。
`--check` 比较内容，不看文件时间，所以刚 clone 或 pull 之后也判断得对。链接脚本和 dashboard 仍按时间判断：markdown 比 `docs/book/html/index.html` 新 5 秒以上，就标 `(pages out of date)`。两边说法不一样时，以 `--check` 为准（DSGN-H）。

**DSGN-F linked worktree 里的做法。** 在 linked worktree 里，`/specs/` 不参与（SKILL.md:50；PRD-G）。
SKILL.md 说 walter-worker dashboard 自己提供那个 worktree 的页面，页面比 markdown 旧时它会显示"pages out of date"（SKILL.md:50-52）。
agent 在那个 worktree 里用同样的 `--check` 查。它点名了网页时，agent 问用户，同意就在那里重建，告诉用户重建了哪些页面，然后停在这里，不做后面三步（SKILL.md:52-53）。
用户不要重建时，什么都不重建，说明页面仍然是旧的，然后停下。页面本来就是最新的，就告诉用户，然后停下。
这一段由 commit `3da0c77`（2026-12-13）加入。
worktree 的页面在 dashboard 的 `/checkouts/<名字>/` 下；为什么加这一段是 UNKNOWN（QUES-G）。

**DSGN-G 第三步：刷新项目列表。** agent 用 dashboard 自己的 Python，也就是 `~/.ww/bin/python`，运行随它安装的模块 `ww.dashboard.link_specs`（PRD-H）。`~/.ww` 里没有 `.walter-worker` 这个文件时，机器还没有搬家，改用 `~/.coworker`；下文的 `~/.ww` 都这样看。
不从 `ww` 程序的第一行取 Python：安装路径里有空格时，那一行是 `#!/bin/sh`。
它默认写到 `~/.ww/web/specs`，就是 dashboard 提供页面的目录。原来用 `~/.coworker/deploy/` 下那个 clone 里的 `web/link_specs.py`：walter-worker 在 2026-12-25 移走了这个文件，留在旧 clone 里的那份写到没有人读的目录。命令失败就停下，告诉用户输出了什么。
SKILL.md 对这个脚本只有一句话：它把新项目链接上，去掉已经不存在的项目，并重写列表页（SKILL.md:59）。
它扫描哪些目录、怎么认出主检出，见 QUES-A；它不改项目目录里的文件。
到 2026-12-28 为止，SKILL.md 的 Test Scenarios 一节给了三个预期结果。这一节已经从 SKILL.md 删掉，因为它不告诉 agent 做什么；预期结果留在本篇。
第一个：只有 worktree 里有站点、主检出里没有站点的项目，不被列出（SKILL.md:79；PRD-D）。
第二个：markdown 比页面新的项目，在输出里标着 `(pages out of date)`（SKILL.md:80）。
第三个：连跑两次，第二次给出同样的链接（SKILL.md:81；PRD-K）。

**DSGN-H 第四步：检查。** 检查有两项（SKILL.md:62-65；PRD-I）。
第一项，链接脚本的输出里，这个项目标着 `linked`（后面有 `(pages out of date)` 时怎么办，见下面）；并且 `~/.ww/web/specs/<project>/index.html` 存在，因为 401 分不出项目在不在。
第二项，运行 `curl -s -o /dev/null -w "%{http_code}" http://localhost:8099/specs/<project>/`，得到 200；dashboard 设了密码时得到 401。
200 和 401 是 HTTP 状态码，分别表示"成功"和"需要登录"。
401 只证明服务器在运行，不证明页面是对的：这时 agent 请用户自己打开页面，或者如实说没有看到页面（SKILL.md:65-66）。
项目没有标着 `linked` 时，agent 停下，把输出说的告诉用户。
这个标记只比较文件时间。第二步的 `--check` 说网页都是最新的，或者用户在第二步说过不重建，就继续；其他情况停下告诉用户。
得到别的状态码，或者没有回应时，agent 停下，把状态码告诉用户，不说已经发布，也不另起服务器。
agent 不打印 dashboard 的密码，也不向用户索要（SKILL.md:73；PRD-J）。

**DSGN-I 四条必须遵守的规则。** 它们写在 SKILL.md 的 Rules 一节。

| 规则 | 出处 | 需求 |
|---|---|---|
| spec 站点只部署到 `localhost:8099/specs/`，不部署到 GitHub Pages | SKILL.md:71 | PRD-C |
| 不移动、不复制、不编辑任何项目的 spec 文件 | SKILL.md:72 | PRD-B |
| 不打印也不索要 dashboard 的密码 | SKILL.md:73 | PRD-J |
| 不为 spec 站点另起服务器 | SKILL.md:74 | PRD-C |

这四条靠 agent 读 SKILL.md 来遵守；本仓库没有检查它们的代码。

第二条的原文是"MUST: never move, copy or edit a project's spec files"（SKILL.md:72）。
commit `98ae80f` 的 SKILL.md 没有定义"spec files"指哪些文件。
它在别处说了三件相关的事。
第一件，什么都不复制，网站链接到每个项目自己的 `docs/book/html`（SKILL.md:26-27）。
第二件，写或改 spec 的 markdown 用 spec-write（SKILL.md:37）。
第三件，第一步在主检出里运行 `git pull --ff-only`，第二步问过用户之后运行建站脚本（SKILL.md:44、SKILL.md:46-48）。
这两条命令都会改动项目目录里的文件：pull 把主检出更新到合并后的提交；重建重新生成 `docs/book/html` 下的 HTML 页面，并且只在用户同意之后才做（DSGN-E）。
所以这条规则说的不可能是"项目目录里什么都不变"。
推断：它指 skill 不把项目的站点文件搬到或复制到别处，也不自己去改 spec 的 markdown；SKILL.md 自己规定的 pull 和重建不算"edit"。
用户的原话只说了位置（"不要改他们的文件位置"，PRD-B）；"copy"和"edit"两个词出自 SKILL.md。
SKILL.md 从 2026-12-25 起写明：spec files 指 spec 的 markdown 和生成的 HTML，第一步的 pull 和第二步的重建是仅有的例外（QUES-J）。

**DSGN-J 旧脚本已经删除。** `spec_publish.py` 是 2026-12-06 第一版的做法（commit `545f6f8`）。
它在 8098 端口上另起一个服务器，SDD 的 ARD-DA 停用了这套做法，五步里没有一步运行它。
脚本和它的四个测试在 2026-12-25 删除（ARD-D）；当时的代码见 commit `98ae80f` 的 `skills/spec-publish/spec_publish.py`。
本机上它的服务现在是停用的，见 QUES-B。

**DSGN-K 旧脚本被运行时会做什么（已删除）。** 这一条原来描述旧脚本的选项和四步；脚本已经删掉（[ARD-D](../decision-history/spec-publish-decision-history.md#ard-d)），描述留在本篇 commit `660a6b1` 的版本里。

**DSGN-L 谁能打开网站，靠什么保护。** 用户 2026-12-25 回答 QUES-F 时说：网站不只对本机开放，这是有意的，它靠密码保护。
所以本篇说的"本机"只表示网站放在这台机器上，不表示只有这台机器能访问。
SKILL.md 开头从 2026-12-25 起写着这条规则。
除此以外，它提到密码的地方只有两处，说的都是 dashboard 的密码：第四步说 dashboard 设了密码时 `curl` 得到 401（SKILL.md:65），Quality Gates 说不打印也不索要密码（SKILL.md:73）。
SKILL.md 把密码写成有条件的（"when the dashboard has a password"）：它没有要求密码一定设着，也没有检查这一点的步骤，第四步把没有密码时的 200 算作通过（DSGN-H）。
密码由 dashboard 自己保证：没有设密码时，它拒绝监听本机以外的地址（walter-worker commit `9261347` 的 `cli_analytics.py`）。所以没有密码时的 200 只在本机看得到（QUES-F）。
本机以外的哪些机器能连上、用什么地址，属于 UNKNOWN，这件事归 walter-worker 的 dashboard。
旧脚本的做法不同：它的服务器只绑定 `127.0.0.1`（commit `98ae80f` 的 `spec_publish.py:128`），那套做法已经停用，脚本也已删除（DSGN-J）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/spec-publish/SKILL.md` 画成（2026-12-28 改用 `--check` 的那一版）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 第 1 步和第 2 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：这个 skill 被调用"])
  s1["1. 主 checkout 是最新的吗？<br/>网站显示的是每个仓库的主 checkout，<br/>不是它的 linked worktree"]
  merged{"刚刚合并了一个分支吗？"}
  dirty{"主 checkout 里有没有未提交的改动，<br/>或者它不在默认分支上？"}
  stopDirty(["停止：告诉用户"])
  pull[["在主 checkout 里运行<br/>git pull --ff-only"]]
  s2["2. 页面是最新的吗？"]
  wt{"是在 linked worktree 里工作吗？"}
  toWt(["转到：第 2 步，在 linked worktree 里"])
  sdd{"仓库里有 docs/features/ 吗？"}
  chk[["在这个检出里运行 plugin 的<br/>tools/build_sdd_site.py --check"]]
  newer{"它点名了过期、缺少<br/>或多余的网页吗？"}
  stopChk(["停止：把输出告诉用户"])
  askRb[/"问要不要先重建"/]
  rbOk{"用户要重建吗？"}
  build[["运行同一条命令，不带 --check<br/>（已链接的项目重建后马上能看到，<br/>不需要重启）"]]
  oldPages["用旧页面继续；<br/>第 5 步说明页面是旧的"]
  to3(["转到：第 3 到 5 步"])
  start --> s1
  s1 --> merged
  merged -->|"是"| dirty
  merged -->|"否"| s2
  dirty -->|"是"| stopDirty
  dirty -->|"否"| pull
  pull --> s2
  s2 --> wt
  wt -->|"是"| toWt
  wt -->|"否"| sdd
  sdd -->|"是"| chk
  chk --> newer
  newer -->|"没有点名就失败了"| stopChk
  sdd -->|"否"| to3
  newer -->|"是"| askRb
  newer -->|"没有，都是最新的"| to3
  askRb --> rbOk
  rbOk -->|"是"| build
  rbOk -->|"否"| oldPages
  oldPages --> to3
  build --> to3
```

### 第 2 步，在 linked worktree 里

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 2 步，在 linked worktree 里"])
  wtNote["这里不涉及 specs 网站：<br/>walter-worker dashboard 提供的是<br/>这个 worktree 自己的页面"]
  wtChk[["在这个 worktree 里运行<br/>build_sdd_site.py --check"]]
  wtOld{"它点名了网页吗？"}
  wtStopChk(["停止：把输出告诉用户"])
  wtAsk[/"问要不要重建"/]
  wtOk{"用户同意吗？"}
  wtBuild[["在那里用同一条命令重建"]]
  wtStop(["停止：告诉用户重建了哪个页面，<br/>到这里为止"])
  wtCurrent(["结束：告诉用户页面是最新的"])
  wtKeep(["停止：什么都不重建，<br/>告诉用户页面仍然是旧的"])
  start --> wtNote
  wtNote --> wtChk
  wtChk --> wtOld
  wtOld -->|"没有点名就失败了"| wtStopChk
  wtOld -->|"是"| wtAsk
  wtOld -->|"否"| wtCurrent
  wtAsk --> wtOk
  wtOk -->|"是"| wtBuild
  wtOk -->|"否"| wtKeep
  wtBuild --> wtStop
```

### 第 3 到 5 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：3. 刷新项目列表"])
  s3[["3. 用 dashboard 自己的 Python 运行<br/>ww.dashboard.link_specs；不移动、<br/>不复制、不修改任何东西，也不启动别的服务器"]]
  ran{"命令成功了吗？"}
  noRun(["停止：告诉用户命令输出了什么"])
  s4["4. 检查 link 脚本的输出，<br/>并确认网站目录里有这个项目的首页"]
  linked{"项目是否显示为 linked？"}
  stale{"它标着 pages out of date 吗？"}
  declined{"第 2 步的 --check 说都是最新的，<br/>或者用户在第 2 步说过不重建吗？"}
  curl[["运行 curl，取<br/>http://localhost:8099/specs/PROJECT/<br/>的 HTTP 状态码"]]
  code{"HTTP 状态码是多少？"}
  ask401[/"401 只说明服务器在运行：请用户打开页面，<br/>或者说明没有看到页面；绝不打印<br/>也不询问 dashboard 的密码"/]
  s5(["结束：5. 把项目网站的 URL 告诉用户，<br/>它在 localhost:8099/specs/ 下，<br/>绝不是 GitHub Pages；页面是旧的也要说明"])
  stopLinked(["停止：把输出说的告诉用户"])
  stopCode(["停止：把状态码告诉用户；不说已经发布，<br/>也不另起服务器"])
  start --> s3
  s3 --> ran
  ran -->|"是"| s4
  ran -->|"否"| noRun
  s4 --> linked
  linked -->|"是"| stale
  linked -->|"否"| stopLinked
  stale -->|"否"| curl
  stale -->|"是"| declined
  declined -->|"是"| curl
  declined -->|"否"| stopLinked
  curl --> code
  code -->|"200"| s5
  code -->|"401（dashboard<br/>设了密码）"| ask401
  code -->|"其他，或者没有回应"| stopCode
  ask401 --> s5
```

### 什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：来了一个请求"])
  what{"请求的是什么？"}
  write[["用 spec-write"]]
  askPub[/"先问用户；不要自己加<br/>GitHub Pages 的 workflow"/]
  art["只在用户明说要建时才建，<br/>发到用户指定的地方"]
  done(["结束：不用这个 skill"])
  start --> what
  what -->|"写或改<br/>spec 的 markdown"| write
  what -->|"把网站公开<br/>到互联网上"| askPub
  what -->|"把 spec 做成<br/>artifact"| art
  write --> done
  askPub --> done
  art --> done
```

## Testing Decisions

现在的五步在本仓库没有自动测试。
旧脚本的四个测试（`tests/test_spec_publish.py`）随脚本一起删掉了（ARD-D）。
2026-12-25 运行 `python3 -B tools/check_skills.py skills/spec-publish`，报告 0 个问题。
PR #10 记录了第一版合并时的检查：`python3 -m unittest discover -s tests` 12 个全过，其中 4 个是本 skill 的；`tools/check_skills.py skills/spec-publish` 0 个问题。
三个预期结果见 DSGN-G。`--check` 的测试在本仓库，见 spec-checks 的 DSGN-Z。`link_specs.py` 的自动测试在 walter-worker 那边，见 QUES-D。

## Out of Scope

写 spec 的 markdown、建站脚本本身、发布到 GitHub Pages、显示 worktree 里的站点，都不在本 skill 里，理由见 [PRD 的 Out of Scope](../prd/spec-publish-prd.md#out-of-scope)。
提供 `/specs/` 网站、链接脚本、dashboard 的密码和启动方式，都属于 walter-worker 项目，本篇不描述它们的实现。

## Further Notes

本仓库的 CI 只生成和检查网站，不部署：`.github/workflows/spec-site.yml:3-5`（commit `98ae80f`）写明部署由 `/spec-publish` 放到 `localhost:8099/specs`。CI 指每次推送后自动运行的检查。
`README.md` 和 `skills/SDD-DELIVERABLES.md` 里对本 skill 的一句描述，在 commit `98ae80f` 还是旧做法（"one local home page"），2026-12-25 已改成现在的做法（QUES-E）。
skill 怎么安装到本机、整个 skill 工厂怎么组织，见 [parent design](../../../design/skill-factory-design.md)。

## Alternatives Considered

继续用 GitHub Pages，或者继续用 8098 端口上单独的主页：都被否决，理由在 SDD 的 [ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)，本篇不重复。
把 spec 放到 8099、让 walter-worker dashboard 换端口：2026-12-06 提问记录里的一个选项，用户没有选（会话 27f2734d）。
把 spec 挂在 dashboard 的 `/specs/` 路径下：2026-12-06 提问记录里的另一个选项，当时的说明是要改 walter-worker 的代码，用户没有选；2026-12-13 SDD 的 ARD-DA 改成了这个做法。
每个 worktree 都列出来：用户没有选，选了只列主检出（ARD-B）。
把各项目的站点搬到一个目录：用户明确说不要改文件位置（ARD-A）。

## Drawbacks

walter-worker dashboard 没开着时看不到网站（SDD 的 ARD-DA 的代价一段）。
skill 依赖另一个项目的脚本和 SKILL.md 里写死的模块名 `ww.dashboard.link_specs`；那边改了，SKILL.md 要跟着改。
五步没有自动测试，做得对不对全靠 agent 照着 SKILL.md 做（Testing Decisions）。
按 SKILL.md，新项目有了第一个站点后运行本 skill，链接脚本就把它链接上（SKILL.md:33、SKILL.md:59）；打开列表页时 dashboard 也会自己运行这个脚本（QUES-A）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 主检出里有用户没提交的改动，或者它不在默认分支上，更新它会打乱用户的工作 | agent 停下并告诉用户；`git pull` 带 `--ff-only`（DSGN-D） |
| 页面比 markdown 旧，用户在网站上看到过期内容 | 第二步用 `--check` 比较内容，过期就先问要不要重建；第五步说明页面是旧的（DSGN-E、DSGN-H） |
| dashboard 设了密码，`curl` 得到 401，agent 把它当成"页面正常" | 401 只算服务器在运行；agent 请用户打开页面，或者如实说没有看到（DSGN-H） |
| agent 在输出里带出 dashboard 的密码 | 规则禁止打印或索要密码（DSGN-I） |
| 网站列出没合并的草稿，被当成定稿 | 网站只显示主检出（DSGN-D） |
| 网站能从本机以外访问（DSGN-L），而 dashboard 没有设密码；第四步把这时的 200 算作通过，发现不了 | dashboard 没有设密码时拒绝监听本机以外的地址，所以这种情况不会出现（QUES-F）。用户 2026-12-25 说网站靠密码保护 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | `link_specs.py` 扫描哪些目录、怎么认出主检出、链接是什么形式、放在哪里、会不会改项目目录里的文件？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：`link_specs.py`（walter-worker commit `9261347`）扫描 `~/project` 下一层和两层的文件夹；`.git` 是文件的算 linked worktree，跳过；链接是 `web/specs/<名字>` 这个符号链接，指向项目的 `docs/book/html`；不改项目目录。打开 `/specs/` 时 dashboard 也会运行它 | cicidi | no |
| QUES-B | "now turned off"（SKILL.md:75）具体做了什么？旧脚本、它的测试、`~/project/index.html` 和 `spec-home` 的服务文件，是留着还是删掉？ | 旧脚本和它的测试按用户 2026-12-25 的回答删掉了（ARD-D）。2026-12-25 查到：本机的 `spec-home` 服务是停用的，没有在运行；它的服务文件和 `~/project/index.html` 都还在。留着：删这两个文件是删用户的数据，要用户自己决定 | cicidi | no |
| QUES-C | 用户 2026-12-06 要过开机自启（"加开机自启"，会话 27f2734d）。现在网站由 coworker dashboard 提供，电脑重启后它会不会自己起来？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：会。2026-12-25 查到，dashboard 是一个设为启用的 systemd 用户服务，这个用户也开了 linger（不登录也启动服务），所以开机会起来；没有重启电脑实测。本 skill 不用改 | cicidi | no |
| QUES-D | 五步和 SKILL.md 的三个 Test Scenarios 在本仓库没有自动测试。walter-worker 有没有测 `link_specs.py`？三个场景实际跑过吗？要不要在本仓库补测试？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：本仓库不补测试，因为脚本不在这里。walter-worker 的 `tests/python/test_web_site.py` 测了前两个场景：跳过 worktree，标出过期的页面。第三个场景（连跑两次）没有单独的测试；三个场景有没有手动跑过，UNKNOWN | cicidi | no |
| QUES-E | `README.md` 第 28 行和 `skills/SDD-DELIVERABLES.md` 第 15 行（commit `98ae80f`）还写着"one local home page"。要不要改成现在的做法？ | 已定：已改：2026-12-25 两处都改成部署到 `localhost:8099/specs/` | cicidi | no |
| QUES-F | 旧脚本只绑定 `127.0.0.1`（`spec_publish.py:128`）。现在的网站谁能访问，SKILL.md 没有规定。要不要规定？ | 已定（访问范围由用户 2026-12-25 回答；其余由 agent 按用户同日「别再问我了」定）：网站不只对本机开放，靠密码保护，这条规则已写进 SKILL.md 开头。第四步不加检查：dashboard 没有密码时拒绝监听本机以外的地址（DSGN-L） | cicidi | no |
| QUES-G | linked worktree 一段（SKILL.md:50-53）为什么加？dashboard 在哪个地址提供 worktree 的页面？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：dashboard 在 `/checkouts/<名字>/` 下提供 worktree 的页面（walter-worker commit `9261347` 的 `app.py`），做法不变。为什么加这一段仍是 UNKNOWN，不影响做法 | cicidi | no |
| QUES-H | "artifact 只在用户明说时才建"（PRD-L、ARD-C）要不要写进 SKILL.md？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要写。SKILL.md 的 When NOT to Use 一节加了一条：只在用户明说时才建 artifact，发到用户指定的地方 | cicidi | no |
| QUES-I | 第一步里主检出"在别的分支上"就停下（SKILL.md:44-45），是相对哪个分支？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：相对仓库的默认分支；SKILL.md 第一步已写明 | cicidi | no |
| QUES-J | "never move, copy or edit a project's spec files"（SKILL.md:72）里的 spec files 指哪些文件？包括生成的 HTML 吗？第一步的 `git pull` 和第二步的重建算不算 edit？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：指 spec 的 markdown 和生成的 HTML。第一步的 pull 和第二步的重建是仅有的例外；SKILL.md 的 Quality Gates 已写明 | cicidi | no |

## Reversibility

skill 本身的改动都在 git 里，用 `git revert` 撤回。
skill 不把项目的站点文件搬到或复制到别处，也不自己去改 spec 的 markdown（DSGN-I 第二条和表下的说明）。
它会改动项目目录的地方有两处：第一步的 pull 和第二步的重建。下面两句说怎么退回。
第一步的 `git pull --ff-only` 会把主检出移到新的提交；要退回，得用 git 把它移回原来的提交，SKILL.md 没有写这一步。
第二步的重建只在用户同意之后做，它重新生成 `docs/book/html` 下的页面（DSGN-E）。
在本仓库，这些页面被 git 跟踪（commit `98ae80f` 的 `docs/book/html/`），要退回可以用 git 恢复这个目录。
建站脚本只写 `docs/book/html/`，不写这个目录以外的文件。别的仓库是否也跟踪这些页面，要看那个仓库。
第三步的链接脚本再运行一次，会去掉已经不存在的项目（SKILL.md:59）；只想去掉一个项目，删掉 `web/specs/` 里的那个链接没有用：项目还在，下次运行又会链接上（QUES-A）。
回到 8098 端口上单独主页的做法已经被 SDD 的 ARD-DA 否决；旧脚本已删除（ARD-D），它在本机留下的文件怎么处理见 QUES-B。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版草稿（没有提交）：按 commit `6fd1f3c` 的 SKILL.md、脚本和测试补写 spec-publish 的 design |
| — | 2026-12-25 | 按 master 98ae80f 的代码核对后提交 |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支 |
| — | 2026-12-25 | QUES-B、QUES-E、QUES-F 记下用户的回答 |
| — | 2026-12-25 | 审查后修改：新增 DSGN-L（访问范围和密码）和 QUES-J，说明"spec 文件"规则的范围，改正行号说明和几处引用 |
| — | 2026-12-25 | 旧脚本和它的测试已删除（ARD-D）：DSGN-J 改写，DSGN-K 的描述删去，测试、风险和未决问题跟着改 |
| — | 2026-12-25 | 补上 Flow 里没有写的分支；QUES-A、C、D、G、H、I、J 和 QUES-F 剩下的两件由 agent 按用户「别再问我了」定，SKILL.md 跟着改；QUES-B 剩两个本机文件，留给用户 |
| — | 2026-12-26 | DSGN-G、DSGN-H 和 Flow：改用随 dashboard 安装的 `coworker.dashboard.link_specs`；旧 clone 里的脚本写到没有人读的目录（skill-factory 的 ARD-O） |
| — | 2026-12-26 | DSGN-E 和 Flow：建站脚本用 plugin 里的那一份，有 `docs/features/` 的仓库都能重建（SDD 的 ARD-DU） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-E 和 Flow：新 5 秒以上才算过期；DSGN-G：用 `~/.coworker/bin/python` |
| 0.1.2 | 2026-12-27 | 开头讲源文件和行号的一段加上 `REF` 锚点，供 PRD 引用；Implementation Decisions 里链接脚本的路径不再抄一遍，改成引用 DSGN-G；两处 SDD 的 ARD-DA 带上链接；DSGN-B 的「不另起服务器」注明 DSGN-I（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 Risks and Mitigations、DSGN-I：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | DSGN-A、DSGN-G、DSGN-H 和 Flow：模块改成 `ww.dashboard.link_specs`，文件夹先看 `~/.ww`（walter-worker 的 ARD-Q） |
| 0.4.0 | 2026-12-28 | DSGN-E：指出建站脚本的 `--check`，skill 下一步改用。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.5.0 | 2026-12-28 | DSGN-E、DSGN-F、DSGN-H 和 Flow：网页是不是最新改用 `--check` 判断，不再比较文件时间；链接脚本的过期标记和它不一样时，以 `--check` 为准；SKILL.md 删掉 Test Scenarios，规则合成 Rules 一节（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
