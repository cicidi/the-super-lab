---
feature: spec-publish
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# spec-publish — 把各项目的 spec 站点部署到本机的 dashboard 网站

本篇说明 `spec-publish` 这个 skill 现在怎么工作。它是事后补写的规格，写的是代码今天的行为。
需求见 [PRD](../prd/spec-publish-prd.md)，决策见 [decision-history](../decision-history/spec-publish-decision-history.md)。
写本篇时（2026-12-25），源文件都按 commit `98ae80f` 核对：`skills/spec-publish/SKILL.md`（下称 SKILL.md，在 commit `98ae80f` 是 81 行）、`skills/spec-publish/spec_publish.py`（下称旧脚本，182 行）和 `tests/test_spec_publish.py`（下称测试）。
下文写 `SKILL.md:行号`、`spec_publish.py:行号` 和 `test_spec_publish.py:行号` 时，行号都按 commit `98ae80f`。
加入本篇的这次改动（2026-12-25）在 SKILL.md 的第 29–30 行加了一行 `Spec:` 和一个空行；改动之后，原来第 29 行起的每一行，行号都比文中引用的大 2，文件共 83 行。
SKILL.md 由 commit `545f6f8`（2026-12-06）加入，2026-12-13 改过三次：`3da0c77` 加了 linked worktree 一段，`e36934e` 把部署目标改成 `localhost:8099/specs/`，合并提交 `4f0a8ea` 把两处合在一起。
加入本篇的这次改动再给它加上 `Spec:` 一行，指向本篇。
旧脚本和测试自 `545f6f8` 以来没有改过。
本篇没有运行 SKILL.md 的五步，也没有运行旧脚本的主流程；2026-12-25 只跑了测试和 `tools/check_skills.py`。
SKILL.md 第 3 步用的链接脚本 `web/link_specs.py` 属于 walter-worker 项目，不在本仓库，本篇没有读它的代码。
源文件没有说的事写 UNKNOWN，并写明要去问什么；标"推断"的句子是写本篇的 agent 的结论，没有实测。
术语 skill、SDD 等见 [SDD 设计的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)，其余的在第一次出现时解释。
本篇说网站在"本机"，指网站由这台机器提供，也就是服务器跑在这台机器上；这不等于只有这台机器能打开它，谁能打开见 DSGN-L。

## Problem Statement

每个项目的 spec 站点都在自己的 `docs/book/html` 目录里（SKILL.md:26-27）。
SKILL.md 用其中的 `index.html` 判断一个项目有没有站点、页面是不是最新（SKILL.md:33、SKILL.md:47）；旧脚本的卡片链接也指向这个文件（`spec_publish.py:23`、`spec_publish.py:48`）。
用户想要一个固定的网址，网站由本机提供，打开就能进到任何一个项目的站点，并且不想为此搬动任何 spec 文件（PRD-A、PRD-B）。
用户原话见 PRD 的 Overview。
2026-12-06 的第一版为此另写了一个主页、另起了一个服务器；2026-12-13 改成和 coworker dashboard 同一个网站，原因记在 [SDD 的 ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)。
coworker dashboard 指 walter-worker 项目的分析面板，一个跑在本机 8099 端口上的网站。

## Solution

现在的 skill 是一份 SKILL.md，它让 agent 按顺序做五步（DSGN-C）。
skill 自己不提供网站，也不启动服务器：网站是 coworker dashboard 的，地址是 `http://localhost:8099/specs/`（PRD-A、PRD-C）。
agent 先确认主检出和页面是最新的，再运行 walter-worker 的链接脚本刷新项目列表，然后检查结果，把网址告诉用户。
网站只链接到各项目自己的 `docs/book/html`，什么都不复制（PRD-B）。
目录里还留着第一版的脚本 `spec_publish.py`，这五步不再运行它（DSGN-J）。

## User Stories

用户故事见 [PRD](../prd/spec-publish-prd.md#user-stories)，本篇不重复。

## Implementation Decisions

skill 的目录里有两个被 git 跟踪的文件：SKILL.md 和旧脚本（commit `98ae80f` 的 `skills/spec-publish/`）。
五步都由读了 SKILL.md 的 agent 执行，本仓库没有替它执行这五步的代码。
五步里写明的命令有四条：`git pull --ff-only`（SKILL.md:44）、`python3 tools/build_sdd_site.py`（SKILL.md:48）、`python3 ~/.coworker/deploy/walter-worker/web/link_specs.py`（SKILL.md:57）和一条 `curl`（SKILL.md:64）。
链接脚本的路径写在 SKILL.md 里：先用 dashboard 运行所在的那个 walter-worker 克隆，它不存在时用 dashboard 安装来源的 walter-worker 检出（SKILL.md:54-61）。
部署目标由 SDD 的 ARD-DA 决定，本 skill 只照着做。

## Design

**DSGN-A 什么时候用。** 用户要部署、发布、刷新或打开 spec 网站时用（SKILL.md:31；PRD-A）。
某个项目的站点刚建好、它的分支刚合并，或者一个新项目第一次有了 `docs/book/html/index.html` 时也用（SKILL.md:32-33）。
触发词有八个：publish spec、spec home、spec publish、deploy spec、deploy the spec site、发布 spec、spec 主页、部署 spec（SKILL.md:10-18，在 frontmatter 里，即文件开头两条 `---` 之间的元数据）。
SKILL.md 规定，说"deploy"、"publish"或"release"一个 spec 站点，指的都是本机网站的这个地址（SKILL.md:25-26）。
写或改 spec 的 markdown 用 spec-write（SKILL.md:37）。
要把站点公开到互联网上时，agent 先问用户，不自己加 GitHub Pages 的 workflow（SKILL.md:38-39；PRD-L）。
GitHub Pages 是 GitHub 提供的静态网站托管，workflow 指 GitHub Actions 的自动化脚本。

**DSGN-B 地址和归属。** 列表页是 `http://localhost:8099/specs/`，它列出每个项目；项目页是 `http://localhost:8099/specs/<project>/`（SKILL.md:24-25；PRD-A）。
这个网站和 coworker dashboard 是同一个（SKILL.md:23-24；PRD-C）。
网站链接到每个项目自己的 `docs/book/html`，不复制任何文件（SKILL.md:26-27；PRD-B）。
skill 不为 spec 站点另起服务器（SKILL.md:74）。
"链接"在磁盘上具体是什么、链接放在哪里，SKILL.md 没有写，属于 UNKNOWN，见 QUES-A。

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
主检出里有没提交的改动，或者它在别的分支上时，agent 停下并告诉用户（SKILL.md:44-45）。
"别的分支"是相对哪个分支说的，SKILL.md 没有写，见 QUES-I。

**DSGN-E 第二步：页面是不是最新。** 这一步只对 SDD 仓库写了做法；SDD 仓库指有 `tools/build_sdd_site.py` 这个建站脚本的仓库（SKILL.md:46）。
`docs/features/` 下的 markdown 比 `docs/book/html/index.html` 新时，agent 问用户要不要先重建，命令是 `python3 tools/build_sdd_site.py`（SKILL.md:46-48；PRD-F）。
已经链接上的项目重建之后，网站立刻显示新内容，不用重启任何东西（SKILL.md:49）。
agent 用什么办法比较新旧，SKILL.md 没有规定。

**DSGN-F linked worktree 里的做法。** 在 linked worktree 里，`/specs/` 不参与（SKILL.md:50；PRD-G）。
SKILL.md 说 coworker dashboard 自己提供那个 worktree 的页面，页面比 markdown 旧时它会显示"pages out of date"（SKILL.md:50-52）。
这时 agent 问用户，在那个 worktree 里用同一条命令重建，告诉用户重建了哪个页面，然后停在这里，不做后面三步（SKILL.md:52-53）。
这一段由 commit `3da0c77`（2026-12-13）加入。
为什么加这一段、dashboard 在哪个地址提供 worktree 的页面，源文件没有写，属于 UNKNOWN，见 QUES-G。

**DSGN-G 第三步：刷新项目列表。** agent 运行 `python3 ~/.coworker/deploy/walter-worker/web/link_specs.py`（SKILL.md:56-58；PRD-H）。
SKILL.md 对这个脚本只有一句话：它把新项目链接上，去掉已经不存在的项目，并重写列表页（SKILL.md:59）。
它扫描哪些目录、怎么认出主检出、会不会改项目目录里的文件，本仓库看不到，属于 UNKNOWN，见 QUES-A。
SKILL.md 的 Test Scenarios 给了三个预期结果。
第一个：只有 worktree 里有站点、主检出里没有站点的项目，不被列出（SKILL.md:79；PRD-D）。
第二个：markdown 比页面新的项目，在输出里标着 `(pages out of date)`（SKILL.md:80）。
第三个：连跑两次，第二次给出同样的链接（SKILL.md:81；PRD-K）。

**DSGN-H 第四步：检查。** 检查有两项（SKILL.md:62-65；PRD-I）。
第一项，链接脚本的输出里，这个项目标着 `linked`，后面没有 `(pages out of date)`。
第二项，运行 `curl -s -o /dev/null -w "%{http_code}" http://localhost:8099/specs/<project>/`，得到 200；dashboard 设了密码时得到 401。
200 和 401 是 HTTP 状态码，分别表示"成功"和"需要登录"。
401 只证明服务器在运行，不证明页面是对的：这时 agent 请用户自己打开页面，或者如实说没有看到页面（SKILL.md:65-66）。
agent 不打印 dashboard 的密码，也不向用户索要（SKILL.md:73；PRD-J）。

**DSGN-I 四条必须遵守的规则。** 它们写在 SKILL.md 的 Quality Gates 一节。

| 规则 | 出处 | 需求 |
|---|---|---|
| spec 站点只部署到 `localhost:8099/specs/`，不部署到 GitHub Pages | SKILL.md:71 | PRD-C |
| 不移动、不复制、不编辑任何项目的 spec 文件 | SKILL.md:72 | PRD-B |
| 不打印也不索要 dashboard 的密码 | SKILL.md:73 | PRD-J |
| 不为 spec 站点另起服务器；`spec_publish.py` 和它在 8098 端口上的页面是以前的做法，已经停用 | SKILL.md:74-75 | PRD-C |

这四条靠 agent 读 SKILL.md 来遵守；SKILL.md 和旧脚本里都没有检查它们的代码。

第二条的原文是"MUST: never move, copy or edit a project's spec files"（SKILL.md:72）。
SKILL.md 没有定义"spec files"指哪些文件。
它在别处说了三件相关的事。
第一件，什么都不复制，网站链接到每个项目自己的 `docs/book/html`（SKILL.md:26-27）。
第二件，写或改 spec 的 markdown 用 spec-write（SKILL.md:37）。
第三件，第一步在主检出里运行 `git pull --ff-only`，第二步问过用户之后运行建站脚本（SKILL.md:44、SKILL.md:46-48）。
这两条命令都会改动项目目录里的文件：pull 把主检出更新到合并后的提交；重建重新生成 `docs/book/html` 下的 HTML 页面，并且只在用户同意之后才做（DSGN-E）。
所以这条规则说的不可能是"项目目录里什么都不变"。
推断：它指 skill 不把项目的站点文件搬到或复制到别处，也不自己去改 spec 的 markdown；SKILL.md 自己规定的 pull 和重建不算"edit"。
用户的原话只说了位置（"不要改他们的文件位置"，PRD-B）；"copy"和"edit"两个词出自 SKILL.md。
规则的原意要问用户，见 QUES-J。

**DSGN-J 留在目录里的旧脚本。** `spec_publish.py` 是 2026-12-06 第一版的做法（commit `545f6f8`）。
SKILL.md 说它和它在 8098 端口上的页面是"the earlier way, now turned off"（SKILL.md:74-75），五步里没有一步运行它。
脚本文件和它的四个测试仍然在仓库里（Testing Decisions）。
"turned off"具体做了什么、停用后为什么没有删掉脚本和测试，SKILL.md 没有写，属于 UNKNOWN，见 QUES-B。

**DSGN-K 旧脚本被运行时会做什么。** 这一条只描述留在仓库里的代码，好让人知道这个文件的作用；它不是现在的发布流程。
脚本有四个选项，都可以不写（`spec_publish.py:162-166`）。

| 选项 | 默认值 | 作用 |
|---|---|---|
| `--root DIR` | `~/project` | 项目总目录 |
| `--port N` | 8098 | 服务器的端口 |
| `--no-serve` | 不带 | 只写主页，不检查也不启动服务器 |
| `--install-service` | 不带 | 另外安装一个开机自启的服务 |

一次运行按固定顺序做四件事：扫描项目，写主页，带了 `--install-service` 时安装服务，没带 `--no-serve` 时确保服务器在运行（`spec_publish.py:169-178`）。
扫描只看两层：`<总目录>/<仓库>` 和 `<总目录>/<分组>/<仓库>`，目录下有 `docs/book/html/index.html` 才算一个项目（`spec_publish.py:40`）。
`.git` 是一个普通文件的目录被跳过，这是 git 给 linked worktree 的记号；没有 `.git` 的目录保留（`spec_publish.py:27-28`、`spec_publish.py:42-43`；`test_spec_publish.py:29-41`）。
主页写到 `<总目录>/index.html`，每个项目一张卡片，卡片是指向那个项目站点的相对链接（`spec_publish.py:48`、`spec_publish.py:57-66`、`spec_publish.py:99-104`）。
主页的第二行是一句注释 `<!-- generated by spec-publish -->`，下称标记（`spec_publish.py:24`、`spec_publish.py:68-69`）。
`index.html` 已经存在而里面没有标记时，脚本不覆盖它，打印"refusing to overwrite"并以退出码 1 结束（`spec_publish.py:101-102`；`test_spec_publish.py:54-60`）。
端口上已经有程序在监听时，脚本请求 `/index.html`：返回内容里有标记就复用这个服务器，没有就提示换 `--port` 并退出（`spec_publish.py:120-124`）。
端口上没有程序时，脚本启动 Python 自带的静态文件服务器 `http.server`，它只绑定 `127.0.0.1`，提供的是整个总目录（`spec_publish.py:125-130`）。
`127.0.0.1` 是只有这台机器自己能连上的回环地址；静态文件服务器指只把磁盘上的文件原样发给浏览器的程序。
`--install-service` 写文件 `~/.config/systemd/user/spec-home.service`，再运行 `systemctl --user daemon-reload` 和 `systemctl --user enable --now spec-home.service`（`spec_publish.py:151-157`）。
systemd 是 Linux 上管理后台服务的程序，这里用的是属于单个用户的"用户服务"。
所以不带 `--no-serve` 运行旧脚本，就会在 8098 端口上启动一个服务器，这正是 DSGN-I 第四条禁止的事。

**DSGN-L 谁能打开网站，靠什么保护。** 用户 2026-12-25 回答 QUES-F 时说：网站不只对本机开放，这是有意的，它靠密码保护。
所以本篇说的"本机"只表示网站放在这台机器上，不表示只有这台机器能访问。
SKILL.md 还没有写这条规则。
它提到密码的地方只有两处，说的都是 dashboard 的密码：第四步说 dashboard 设了密码时 `curl` 得到 401（SKILL.md:65），Quality Gates 说不打印也不索要密码（SKILL.md:73）。
SKILL.md 把密码写成有条件的（"when the dashboard has a password"）：它没有要求密码一定设着，也没有检查这一点的步骤，第四步把没有密码时的 200 算作通过（DSGN-H）。
本机以外的哪些机器能连上、它们用什么地址（SKILL.md 里的地址都写作 `localhost`）、密码在哪里设、由谁保证它一直设着，源文件都没有写，属于 UNKNOWN；这些事归 walter-worker 的 dashboard，要查 walter-worker 或问用户（QUES-F）。
旧脚本的做法不同：它的服务器只绑定 `127.0.0.1`（DSGN-K），那套做法已经停用（DSGN-J）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/spec-publish/SKILL.md` 画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 第 1 步和第 2 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：这个 skill 被调用"])
  s1["1. 主 checkout 是最新的吗？<br/>网站显示的是每个仓库的主 checkout，<br/>不是它的 linked worktree"]
  merged{"刚刚合并了一个分支吗？"}
  dirty{"主 checkout 里有没有未提交的改动，<br/>或者它在别的分支上？"}
  stopDirty(["停止：告诉用户"])
  pull[["在主 checkout 里运行<br/>git pull --ff-only"]]
  s2["2. 页面是最新的吗？"]
  wt{"是在 linked worktree 里工作吗？"}
  toWt(["转到：第 2 步，在 linked worktree 里"])
  sdd{"是 SDD 仓库吗<br/>（它有 tools/build_sdd_site.py）？"}
  newer{"docs/features/ 下的 markdown 是否比<br/>docs/book/html/index.html 新？"}
  askRb[/"问要不要先重建"/]
  rbOk{"用户要重建吗？"}
  build[["运行 python3 tools/build_sdd_site.py<br/>（已链接的项目重建后马上能看到，<br/>不需要重启）"]]
  open(["SKILL.md 没有写"])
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
  sdd -->|"是"| newer
  sdd -->|"否"| to3
  newer -->|"是"| askRb
  newer -->|"否"| to3
  askRb --> rbOk
  rbOk -->|"是"| build
  rbOk -->|"否（没有写）"| open
  build --> to3
```

### 第 2 步，在 linked worktree 里

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 2 步，在 linked worktree 里"])
  wtNote["这里不涉及 specs 网站：<br/>coworker dashboard 提供的是<br/>这个 worktree 自己的页面"]
  wtOld{"dashboard 是否显示 pages out of date<br/>（页面比 markdown 旧）？"}
  wtAsk[/"问要不要重建"/]
  wtOk{"用户同意吗？"}
  wtBuild[["在那里用同一条命令重建：<br/>python3 tools/build_sdd_site.py"]]
  wtStop(["停止：告诉用户重建了哪个页面，<br/>到这里为止"])
  openOld(["SKILL.md 没有写"])
  openOk(["SKILL.md 没有写"])
  start --> wtNote
  wtNote --> wtOld
  wtOld -->|"是"| wtAsk
  wtOld -->|"否（没有写）"| openOld
  wtAsk --> wtOk
  wtOk -->|"是"| wtBuild
  wtOk -->|"否（没有写）"| openOk
  wtBuild --> wtStop
```

### 第 3 到 5 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：3. 刷新项目列表"])
  s3["3. 运行 dashboard 所用的那个 walter-worker<br/>clone 里的 link 脚本；不移动、不复制、<br/>不修改任何东西，也不启动别的服务器"]
  clone{"~/.coworker/deploy/ 下的<br/>walter-worker clone 存在吗？"}
  link1[["运行 python3 ~/.coworker/deploy/<br/>walter-worker/web/link_specs.py"]]
  link2[["运行安装 dashboard 所用的那个<br/>walter-worker checkout 里的<br/>web/link_specs.py"]]
  s4["4. 检查 link 脚本的输出"]
  linked{"项目是否显示为 linked，<br/>并且没有 pages out of date？"}
  curl[["运行 curl，取<br/>http://localhost:8099/specs/PROJECT/<br/>的 HTTP 状态码"]]
  code{"HTTP 状态码是多少？"}
  ask401[/"401 只说明服务器在运行：请用户打开页面，<br/>或者说明没有看到页面；绝不打印<br/>也不询问 dashboard 的密码"/]
  s5(["结束：5. 把项目网站的 URL 告诉用户，<br/>它在 localhost:8099/specs/ 下，<br/>绝不是 GitHub Pages"])
  openLinked(["SKILL.md 没有写"])
  openCode(["SKILL.md 没有写"])
  start --> s3
  s3 --> clone
  clone -->|"是"| link1
  clone -->|"否"| link2
  link1 --> s4
  link2 --> s4
  s4 --> linked
  linked -->|"是"| curl
  linked -->|"否（没有写）"| openLinked
  curl --> code
  code -->|"200"| s5
  code -->|"401（dashboard<br/>设了密码）"| ask401
  code -->|"其他（没有写）"| openCode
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
  done(["结束：不用这个 skill"])
  open(["SKILL.md 没有写"])
  start --> what
  what -->|"写或改<br/>spec 的 markdown"| write
  what -->|"把网站公开<br/>到互联网上"| askPub
  write --> done
  askPub --> open
```

## Testing Decisions

现在的五步在本仓库没有自动测试。
`tests/test_spec_publish.py` 的四个测试只测旧脚本的三个函数 `discover`、`render` 和 `write_home`（`test_spec_publish.py:14`）。
它们用临时目录，覆盖四件事：只保留主检出，分组目录下的仓库也能找到，没有 `.git` 的目录保留（`test_spec_publish.py:29-41`）；主页里有标记、有项目的链接和 feature 数（`test_spec_publish.py:43-50`）；不带标记的 `index.html` 不被覆盖并且内容不变（`test_spec_publish.py:54-60`）；带标记的可以重写（`test_spec_publish.py:62-67`）。
2026-12-25 在 commit `98ae80f` 上运行 `python3 -B -m unittest tests.test_spec_publish`，4 个全过；运行 `python3 -B tools/check_skills.py skills/spec-publish`，报告 0 个问题。
旧脚本的服务器启动和复用、端口被占、`--install-service` 没有自动测试。
PR #10 记录了第一版合并时的检查：`python3 -m unittest discover -s tests` 12 个全过，其中 4 个是本 skill 的；`tools/check_skills.py skills/spec-publish` 0 个问题。
SKILL.md 的三个 Test Scenarios 见 DSGN-G。它们有没有被实际跑过，walter-worker 那边有没有 `link_specs.py` 的自动测试，属于 UNKNOWN，见 QUES-D。

## Out of Scope

写 spec 的 markdown、建站脚本本身、发布到 GitHub Pages、显示 worktree 里的站点，都不在本 skill 里，理由见 [PRD 的 Out of Scope](../prd/spec-publish-prd.md#out-of-scope)。
提供 `/specs/` 网站、链接脚本、dashboard 的密码和启动方式，都属于 walter-worker 项目，本篇不描述它们的实现。

## Further Notes

本仓库的 CI 只生成和检查网站，不部署：`.github/workflows/spec-site.yml:3-5`（commit `98ae80f`）写明部署由 `/spec-publish` 放到 `localhost:8099/specs`。CI 指每次推送后自动运行的检查。
`README.md` 和 `skills/SDD-DELIVERABLES.md` 里对本 skill 的一句描述，在 commit `98ae80f` 还是旧做法（"one local home page"），2026-12-25 已改成现在的做法（QUES-E）。
skill 怎么安装到本机、整个 skill 工厂怎么组织，见 [parent design](../../../design/skill-factory-design.md)。

## Alternatives Considered

继续用 GitHub Pages，或者继续用 8098 端口上单独的主页：都被否决，理由在 SDD 的 ARD-DA，本篇不重复。
把 spec 放到 8099、让 coworker dashboard 换端口：2026-12-06 提问记录里的一个选项，用户没有选（会话 27f2734d）。
把 spec 挂在 dashboard 的 `/specs/` 路径下：2026-12-06 提问记录里的另一个选项，当时的说明是要改 walter-worker 的代码，用户没有选；2026-12-13 SDD 的 ARD-DA 改成了这个做法。
每个 worktree 都列出来：用户没有选，选了只列主检出（ARD-B）。
把各项目的站点搬到一个目录：用户明确说不要改文件位置（ARD-A）。

## Drawbacks

coworker dashboard 没开着时看不到网站（SDD 的 ARD-DA 的代价一段）。
skill 依赖另一个项目的脚本和 SKILL.md 里写死的路径 `~/.coworker/deploy/walter-worker/`；那边改了，SKILL.md 要跟着改。
五步没有自动测试，做得对不对全靠 agent 照着 SKILL.md 做（Testing Decisions）。
按 SKILL.md，新项目有了第一个站点后运行本 skill，链接脚本就把它链接上（SKILL.md:33、SKILL.md:59）；网站会不会自己发现新项目属于 UNKNOWN，见 [PRD 的 Out of Scope](../prd/spec-publish-prd.md#out-of-scope)。
目录里留着一个已经停用、但一运行就会起服务器的脚本（DSGN-K）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 主检出里有用户没提交的改动，或者它在别的分支上，更新它会打乱用户的工作 | agent 停下并告诉用户；`git pull` 带 `--ff-only`（DSGN-D） |
| 页面比 markdown 旧，用户在网站上看到过期内容 | 第二步先问要不要重建；第四步要求输出里没有 `(pages out of date)`（DSGN-E、DSGN-H） |
| dashboard 设了密码，`curl` 得到 401，agent 把它当成"页面正常" | 401 只算服务器在运行；agent 请用户打开页面，或者如实说没有看到（DSGN-H） |
| agent 在输出里带出 dashboard 的密码 | 规则禁止打印或索要密码（DSGN-I） |
| 网站列出没合并的草稿，被当成定稿 | 网站只显示主检出（DSGN-D） |
| 有人照旧的描述运行 `spec_publish.py`，8098 上又多出一个服务器 | 规则禁止另起服务器（DSGN-I）；旧描述见 QUES-E |
| 网站能从本机以外访问（DSGN-L），而 dashboard 没有设密码；第四步把这时的 200 算作通过，发现不了 | UNKNOWN：SKILL.md 没有要求先确认设了密码，也没有检查它的步骤。用户 2026-12-25 说网站靠密码保护；谁保证密码一直设着，要查 walter-worker 或问用户（QUES-F） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | `link_specs.py` 扫描哪些目录、怎么认出主检出、链接是什么形式、放在哪里、会不会改项目目录里的文件？ | UNKNOWN：SKILL.md 只有一句话（SKILL.md:59），脚本不在本仓库。要读 walter-worker 的 `web/link_specs.py` 和 `web/README.md` | cicidi | no |
| QUES-B | "now turned off"（SKILL.md:75）具体做了什么？旧脚本、它的测试、`~/project/index.html` 和 `spec-home` 的服务文件，是留着还是删掉？ | 用户 2026-12-25 回答：旧脚本和它的测试删掉，另开一个 PR 做。"turned off"当时具体做了什么、另外两个文件怎么处理，仍是 UNKNOWN | cicidi | no |
| QUES-C | 用户 2026-12-06 要过开机自启（"加开机自启"，会话 27f2734d）。现在网站由 coworker dashboard 提供，电脑重启后它会不会自己起来？ | UNKNOWN：SKILL.md 和旧脚本都没有说。要查 walter-worker 怎么启动 dashboard | cicidi | no |
| QUES-D | 五步和 SKILL.md 的三个 Test Scenarios 在本仓库没有自动测试。walter-worker 有没有测 `link_specs.py`？三个场景实际跑过吗？要不要在本仓库补测试？ | UNKNOWN：本仓库只有旧脚本的四个测试 | cicidi | no |
| QUES-E | `README.md` 第 28 行和 `skills/SDD-DELIVERABLES.md` 第 15 行（commit `98ae80f`）还写着"one local home page"。要不要改成现在的做法？ | 已改：2026-12-25 两处都改成部署到 `localhost:8099/specs/` | cicidi | no |
| QUES-F | 旧脚本只绑定 `127.0.0.1`（`spec_publish.py:128`）。现在的网站谁能访问，SKILL.md 没有规定。要不要规定？ | 用户 2026-12-25 回答：网站不只对本机开放，是有意的，靠密码保护；规则写在 DSGN-L。还没定的有两件：SKILL.md 现在没有这条规则，要不要写进去；没设密码时第四步照样通过，要不要加检查（Risks and Mitigations 最后一行） | cicidi | no |
| QUES-G | linked worktree 一段（SKILL.md:50-53）为什么加？dashboard 在哪个地址提供 worktree 的页面？ | UNKNOWN：commit `3da0c77` 的说明只说 spec-publish 跟随 SDD 的 ARD-CY 和 ARD-CZ。要问用户，或查 walter-worker | cicidi | no |
| QUES-H | "artifact 只在用户明说时才建"（PRD-L、ARD-C）要不要写进 SKILL.md？ | SKILL.md 现在只有"公开到互联网前先问用户"（SKILL.md:38-39），没有提 artifact | cicidi | no |
| QUES-I | 第一步里主检出"在别的分支上"就停下（SKILL.md:44-45），是相对哪个分支？ | SKILL.md 没有写。推断是仓库的默认分支，本仓库是 master；要问用户 | cicidi | no |
| QUES-J | "never move, copy or edit a project's spec files"（SKILL.md:72）里的 spec files 指哪些文件？包括生成的 HTML 吗？第一步的 `git pull` 和第二步的重建算不算 edit？ | SKILL.md 没有定义。推断：规则不包括 SKILL.md 自己规定的 pull 和重建，理由见 DSGN-I 表下的说明；要问用户 | cicidi | no |

## Reversibility

skill 本身的改动都在 git 里，用 `git revert` 撤回。
skill 不把项目的站点文件搬到或复制到别处，也不自己去改 spec 的 markdown（DSGN-I 第二条和表下的说明）。
它会改动项目目录的地方有两处：第一步的 pull 和第二步的重建。下面两句说怎么退回。
第一步的 `git pull --ff-only` 会把主检出移到新的提交；要退回，得用 git 把它移回原来的提交，SKILL.md 没有写这一步。
第二步的重建只在用户同意之后做，它重新生成 `docs/book/html` 下的页面（DSGN-E）。
在本仓库，这些页面被 git 跟踪（commit `98ae80f` 的 `docs/book/html/`），要退回可以用 git 恢复这个目录。
别的仓库是否也跟踪这些页面、建站脚本会不会写这个目录以外的文件，SKILL.md 没有写，属于 UNKNOWN；要读各仓库的 `tools/build_sdd_site.py`。
第三步的链接脚本再运行一次，会去掉已经不存在的项目（SKILL.md:59）；手动去掉某一个项目的链接要怎么做，属于 UNKNOWN，见 QUES-A。
回到 8098 端口上单独主页的做法已经被 SDD 的 ARD-DA 否决；旧脚本还在，它留下的文件怎么处理见 QUES-B。

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按 commit `6fd1f3c` 的 SKILL.md、脚本和测试补写 spec-publish 的 design |
| 2026-12-25 | 按 master 98ae80f 的代码核对后提交 |
| 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支 |
| 2026-12-25 | QUES-B、QUES-E、QUES-F 记下用户的回答 |
| 2026-12-25 | 审查后修改：新增 DSGN-L（访问范围和密码）和 QUES-J，说明"spec 文件"规则的范围，改正行号说明和几处引用 |
