---
feature: spec-publish
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-28
---

# spec-publish — 需求

本篇整理用户对 `spec-publish` 这个 skill 的需求。skill 已经在用，本篇是事后补写的 spec（reverse spec）。
skill 指放在 `skills/<名字>/` 下、agent 按需读取的一份说明（SKILL.md）和它旁边的文件。
agent 指读这份说明并照着做事的 AI 编程助手。
实现见 [design](../design/spec-publish-design.md)，决策的来由见 [decision-history](../decision-history/spec-publish-decision-history.md)。
写本篇时（2026-12-25），事实按 commit `98ae80f` 的 `skills/spec-publish/SKILL.md`（下称 SKILL.md）和 `skills/spec-publish/spec_publish.py`（下称旧脚本）核对。
下文写 `SKILL.md:行号` 时，行号都按 commit `98ae80f`。
加入本篇的那次改动（2026-12-25）之后行号差了多少、SKILL.md 和旧脚本各改过哪几次，见 design 的 [REF-VXS](../design/spec-publish-design.md#ref-vxs)；其中的 commit `545f6f8` 是随 PR #10 合并的。
这两个文件没有说的事，本篇写 UNKNOWN，并写明要去问什么。
下文"会话 27f2734d"指 2026-12-06 建这个 skill 的会话。
会话记录的时间戳是 UTC（2026-12-07T07:27Z 起），本篇按 commit `545f6f8` 的本地日期写 2026-12-06。
术语 skill、SDD 等见 [SDD 设计的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)，其余的在第一次出现时解释。

## Overview

用户的每个项目都有自己的 spec 站点：一组由 markdown spec 文档生成的 HTML 页面，入口是 `<项目>/docs/book/html/index.html`。
用户要从一个地方进到所有项目的站点，并且不搬动这些文件。
用户原话："我的所有spec 显得文档, 都统一发布,在project 下一个主页……每一个project 网页一层 每个project 一个spec , link 到我的spec html 不要改他们的文件位置"（用户 2026-12-06，会话 27f2734d）。
现在的做法是把 spec 站点部署在本机，和 walter-worker dashboard 用同一个网站（SKILL.md:23-24）。
本篇说网站在"本机"，指网站由这台机器提供，也就是服务器跑在这台机器上；这不等于只有这台机器能打开它，谁能打开见 design 的 [DSGN-L](../design/spec-publish-design.md)。
walter-worker dashboard 指 walter-worker 项目的分析面板，一个跑在本机 8099 端口上的网站；端口是同一台机器上区分不同网络服务的编号。
walter-worker 是作者的另一个项目，不在本仓库；第 3 步用的链接脚本也属于它（SKILL.md:54-61）。
`http://localhost:8099/specs/` 列出每个项目，`http://localhost:8099/specs/<项目>/` 显示其中一个（SKILL.md:24-25；PRD-A）。
网站只链接到各项目自己的 `docs/book/html`，什么都不复制（SKILL.md:26-27；PRD-B）。
2026-12-06 的第一版做法不同：旧脚本在 `~/project/index.html` 写一个主页，再由 `127.0.0.1:8098` 上单独的服务器提供（commit `545f6f8`）。
2026-12-13 起改成现在的地址，原因记在 [SDD 的 ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)。
SDD 是 spec-driven development 的缩写，指本仓库从 spec 驱动开发的那套做法。
旧脚本在 2026-12-25 删除（decision-history 的 ARD-D）；在那以前 SKILL.md 说它和 8098 上的页面是以前的做法，已经停用（SKILL.md:74-75）。

## Goals and Success Metrics

目标一：所有项目的 spec 站点从一个网址进入，网站由本机提供（PRD-A）。
目标二：发布不搬动、不复制、不编辑任何项目的 spec 文件（PRD-B）。合并后更新主检出（PRD-E）和用户同意后重建页面（PRD-F）不算在内，理由见 PRD-B。
目标三：网站上看到的是已经合并、并且已经重建过的内容（PRD-D、PRD-E、PRD-F）。这一条是从 SKILL.md 的步骤读出来的，用户没有单独说过。
成功指标：用户没有给出可量化的指标，属于 UNKNOWN。
SKILL.md 的第 4 步给了一个可检查的完成标准（SKILL.md:62-66）：链接脚本的输出里这个项目标着 `linked`，后面没有 `(pages out of date)`；请求 `http://localhost:8099/specs/<项目>/` 得到 HTTP 状态码 200，dashboard 设了密码时得到 401。现在检查哪几项，见 design 的 [DSGN-H](../design/spec-publish-design.md)。

## User Stories

- 作为同时做几个项目的开发者，我想打开一个由本机提供的网址就看到所有项目的 spec 入口，不用记每个项目的路径。
- 作为开发者，某个项目第一次生成 spec 站点后，我想跑一次 skill 就让它出现在列表里。
- 作为开发者，我希望网站列的是已经合并的版本，而不是每个分支工作目录里的草稿。
- 作为开发者，分支合并之后，我想让网站显示合并后的内容。
- 作为在分支工作目录里写 spec 的开发者，页面比 markdown 旧时，我想先被问一句要不要重建。
- 作为开发者，我希望电脑重启后这个网址还能打开。用户 2026-12-06 为第一版的主页提过这个要求；现在由 dashboard 的系统服务做到（design 的 QUES-C）。

## Functional Requirements

**PRD-A 一个网址看所有项目。** `http://localhost:8099/specs/` 列出每个项目，`http://localhost:8099/specs/<项目>/` 打开一个项目的 spec 站点（SKILL.md:23-25）。
需求的出处是 Overview 里引用的那句用户原话（用户 2026-12-06，会话 27f2734d）。
那句话说的是"在project 下一个主页"；入口后来改到 dashboard 的网站上，见 SDD 的 ARD-DA。

**PRD-B 只链接，不搬文件。** 用户说"link 到我的spec html 不要改他们的文件位置"（同一会话）。
SKILL.md 的 Quality Gates 把它写成一条必须遵守的规则：不移动、不复制、不编辑任何项目的 spec 文件（SKILL.md:72）。
规则的原文是"MUST: never move, copy or edit a project's spec files"；SKILL.md 没有定义"spec files"指哪些文件。
同一份 SKILL.md 又规定了两件会改动项目目录的事：合并后在主检出里运行 `git pull --ff-only`（PRD-E），以及用户同意之后重新生成 `docs/book/html` 下的 HTML 页面（PRD-F）。
所以这条规则说的不可能是"项目目录里什么都不变"。
推断（写本篇的 agent 的结论）：它指不把项目的站点文件搬到或复制到别处，也不由本 skill 去改 spec 的 markdown。SKILL.md 从 2026-12-25 起写明：spec files 指 spec 的 markdown 和生成的 HTML，pull 和重建是仅有的例外（design 的 QUES-J）。

**PRD-C 部署目标是 dashboard 的网站。** spec 站点只部署到 `localhost:8099/specs/`，不部署到 GitHub Pages，也不为它另起一个服务器（SKILL.md:71、SKILL.md:74-75）。
GitHub Pages 是 GitHub 提供的静态网站托管。
用户最初说的就是"用本地host 8099 的host"（用户 2026-12-06，会话 27f2734d）。
当时 8099 已经被 coworker dashboard 占用，agent 给出三个选项，用户选了"New port 8098"（同一会话的提问记录）。
2026-12-13 起目标改成 dashboard 网站下的 `/specs/`，这个决定记在 SDD 的 ARD-DA，本篇不重复它的理由。

**PRD-D 每个项目只显示主检出。** 主检出（main checkout）指 `git clone` 得到的那个目录。
linked worktree 指用 `git worktree add` 给同一个仓库另开的工作目录，通常对应一个还没合并的分支。
网站显示每个仓库的主检出，不显示它的 linked worktree（SKILL.md:43-44）。
所以只有 worktree 里有站点、主检出里没有站点的项目，不出现在列表里（SKILL.md:79）。
出处：agent 问该链接哪些目录，用户选了"Main checkout only"（用户 2026-12-06，会话 27f2734d 的提问记录）。

**PRD-E 合并后先更新主检出。** 分支合并之后，agent 先在主检出里运行 `git pull --ff-only`（SKILL.md:44）。
主检出里有没提交的改动，或者它不在默认分支上时，agent 停下并告诉用户（design 的 QUES-I）。
SDD 的 ARD-DA 也写了"合并后先更新主检出"；"停下并告诉用户"这一句只在 SKILL.md 里，用户有没有单独要求过，属于 UNKNOWN。

**PRD-F 发布前问页面是否要重建。** 在有 `docs/features/` 的仓库里，网页和现在的 markdown 对不上，或者还没有网页时，agent 先问用户要不要重建（SKILL.md:46-48；怎样算对不上，见 design 的 [DSGN-E](../design/spec-publish-design.md)）。
这一步出自 SKILL.md；用户有没有单独要求过，属于 UNKNOWN。

**PRD-G 在 linked worktree 里只重建那里的页面。** 在 linked worktree 里运行本 skill 时，`/specs/` 不参与（SKILL.md:50）。
agent 问用户，在那个 worktree 里重建页面，告诉用户重建了哪个页面，然后结束（SKILL.md:51-53）。
这一段由 commit `3da0c77`（2026-12-13）加入；为什么加，见 design 的 [QUES-G](../design/spec-publish-design.md)。

**PRD-H 刷新项目列表。** agent 运行随 dashboard 安装的链接脚本 `ww.dashboard.link_specs`。
SKILL.md 说这个脚本把新项目链接上，去掉已经不存在的项目，并重写列表页（SKILL.md:59）。

**PRD-I 检查结果，401 不算看到页面。** 发布后按 Goals 里的完成标准检查（SKILL.md:62-65）。
401 是"需要登录"的 HTTP 状态码，它只证明服务器在运行。
得到 401 时，agent 请用户自己打开页面，或者如实说没有看到页面（SKILL.md:65-66）。

**PRD-J 不碰 dashboard 的密码。** agent 不打印 dashboard 的密码，也不向用户索要（SKILL.md:73）。

**PRD-K 重复运行结果相同。** 连跑两次，第二次给出和第一次一样的链接（SKILL.md:81）。

**PRD-L 对外公开要先问用户。** 要把站点公开到互联网上时，agent 先问用户，不自己加 GitHub Pages 的 workflow（SKILL.md:38-39）。
workflow 指 GitHub Actions 的自动化脚本。
用户说"对 publish 的话是 publish 在 local， 我只 publish 在 local"，并说要对外分享时会明说建 artifact、发到哪里（用户 2026-12-12，会话 8f2adb13）。
artifact 指 Claude 发布到网上、可以把链接发给别人的页面。
SKILL.md 从 2026-12-25 起也写了 artifact 这一条（design 的 QUES-H）。

## Out of Scope

写或改 spec 的 markdown 不归本 skill，那是 spec-write 的事（SKILL.md:37）。
生成 spec 站点的建站脚本不归本 skill：站点由随 the-super-lab 安装的 `tools/build_sdd_site.py` 生成（[SDD 的 ARD-DU](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-du)），本 skill 只在页面过期时问用户要不要运行它（PRD-F、PRD-G）。
`/specs/` 这个网站和链接脚本都属于 walter-worker 项目，不在本仓库里（SKILL.md:54-61）。
本 skill 不部署到 GitHub Pages（PRD-C），也不替用户决定把站点公开（PRD-L）。
网站不显示 linked worktree 里的站点（PRD-D）。
按 SKILL.md，新项目有了第一个站点后运行本 skill，链接脚本就把它链接上（SKILL.md:33、SKILL.md:59）。打开 `/specs/` 列表页时，dashboard 也会自己运行这个脚本（design 的 QUES-A）。

## Resources Needed

工具：一个正在运行的 walter-worker dashboard（8099 端口），以及 walter-worker 的 `ww.dashboard.link_specs`（SKILL.md:54-61）。
工具还包括 `git`、`curl` 和 Python 3，SKILL.md 的步骤用到这三样（SKILL.md:44、SKILL.md:48、SKILL.md:57、SKILL.md:64）。
资源：各项目要先有自己的站点文件 `docs/book/html/index.html`（SKILL.md:33）。
限制：不用 GitHub Pages，不另起服务器，不打印密码（PRD-C、PRD-J）。
偏好：只发布到本机上的网站，对外公开由用户明说（PRD-L）。这里的"本机"说的是网站放在哪里，不是谁能访问（design 的 DSGN-L）。
时间：用户没有给出期限，not apply。
人力上，用户要回答要不要重建页面（PRD-F），并在 `curl` 得到 401 时自己打开页面看一眼（PRD-I）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版草稿（没有提交）：按 commit `6fd1f3c` 的代码和会话 27f2734d、8f2adb13 的用户原话补写 spec-publish 的 PRD |
| — | 2026-12-25 | 按 master 98ae80f 的代码核对后提交 |
| — | 2026-12-25 | 审查后修改：说明"本机"和"spec 文件"规则的含义，补术语解释和行号说明 |
| — | 2026-12-25 | 旧脚本已删除（ARD-D），改掉"还留在目录里"一句 |
| — | 2026-12-25 | PRD-B、PRD-E、PRD-L、开机自启和发现新项目几处按 design 的 QUES-A、C、H、I、J 改写；这些答案由 agent 按用户「别再问我了」定 |
| — | 2026-12-26 | PRD-H：链接脚本改用随 dashboard 安装的模块（skill-factory 的 ARD-O） |
| — | 2026-12-26 | PRD-F：有 `docs/features/` 的仓库都问，不再要求仓库自己有建站脚本（SDD 的 ARD-DU，agent 定的） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 开头的行号差和改动历史不再抄一遍，改成引用 design 的 [REF-VXS](../design/spec-publish-design.md#ref-vxs)；Overview 的 DSGN-L 带上链接，两个网址和「只链接」注明 PRD-A、PRD-B；Goals 的完成标准注明 design 的 DSGN-H（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.1.2 | 2026-12-27 | PRD-G 里 design 的 QUES-G 带上链接（SDD 的 ARD-EF） |
| 0.2.0 | 2026-12-27 | 订正 PRD-F、PRD-B：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | PRD-H：链接脚本现在是 `ww.dashboard.link_specs`（walter-worker 的 ARD-P）；dashboard 改叫现在的名字 |
| 0.3.1 | 2026-12-28 | PRD-F：换成不提文件时间的说法，意思没有变；怎样算过期由 design 的 DSGN-E 规定（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
