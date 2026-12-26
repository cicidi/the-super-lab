---
feature: spec-publish
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# spec-publish — 决策记录

本篇按时间倒序记录 `spec-publish` 这个 skill 现在还生效的决策。
需求见 [PRD](../prd/spec-publish-prd.md)，设计见 [design](../design/spec-publish-design.md)。
写本篇时（2026-12-25）按 commit `98ae80f` 核对了 `skills/spec-publish/SKILL.md`（下称 SKILL.md）；下表的决策都写了出处。
ARD-A 和 ARD-B 能在 SKILL.md 里找到对应的规则。
ARD-C 只有一部分能找到：SKILL.md 写了只部署到本机的网站、公开到互联网前先问用户，没有提 artifact；用户那句话也没有点名 spec-publish（见 ARD-C 的证据）。
下文写 `SKILL.md:行号` 时，行号都按 commit `98ae80f`。
加入本篇的这次改动（2026-12-25）在 SKILL.md 的第 29–30 行加了一行 `Spec:` 和一个空行；改动之后，原来第 29 行起的每一行，行号都比文中引用的大 2，文件共 83 行（commit `98ae80f` 是 81 行）。
部署到哪里这一条不记在本篇：它是 [SDD 的 ARD-DA](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)（2026-12-13），本篇只链接，不重复。
SDD 是 spec-driven development 的缩写，指本仓库从 spec 驱动开发的那套做法。
术语 skill、SDD 等见 [SDD 设计的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)，其余的在第一次出现时解释。
coworker dashboard 指 walter-worker 项目的分析面板，一个跑在本机 8099 端口上的网站；SDD 的 ARD-DA 把 spec 站点放到了这个网站上。
本篇说网站在"本机"，指网站由这台机器提供，也就是服务器跑在这台机器上；这不等于只有这台机器能打开它，谁能打开见 design 的 DSGN-L。
2026-12-06 建 skill 时还定过三件事：主页用 8098 端口，旧脚本 `spec_publish.py` 的三条保护，用 systemd 用户服务开机自启（systemd 是 Linux 上管理后台服务的程序）。
三条保护是：不覆盖不是它自己写的 `index.html`（`spec_publish.py:101-102`）；端口被别的程序占着时不抢，提示换端口并退出（`spec_publish.py:121-123`）；服务器只绑定 `127.0.0.1`，也就是只有这台机器自己能连上的地址（`spec_publish.py:128`）。
这三条是写本篇的 agent（读说明并照着做事的 AI 编程助手）对照旧脚本和 design 的 DSGN-K 列出的，行号按 commit `98ae80f`。
SDD 的 ARD-DA 把 8098 端口上单独的主页列为放弃的方案，SKILL.md 说那套做法已经停用（SKILL.md:74-75），所以这三件事不在下表里；当时的代码见 commit `545f6f8`。
"会话 27f2734d"指建这个 skill 的会话；会话记录的时间戳是 UTC（建 skill 的那一段是 2026-12-07T07:27Z 到 07:42Z），本篇按 commit `545f6f8` 的本地日期写 2026-12-06。
"提问记录"指同一会话里 agent 用选择题问用户、用户选了其中一项的那次问答（2026-12-07T07:27Z 提问，07:29Z 回答）。
证据里没有出现的事写 UNKNOWN，不补。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-D | 2026-12-25 | 删掉第一版的脚本 `spec_publish.py` 和它的四个测试 |
| ARD-C | 2026-12-12 | spec 的 HTML 只在本机发布；artifact 只在用户明说时才建，发到用户指定的地方 |
| ARD-B | 2026-12-06 | 每个项目只显示主检出，跳过 linked worktree |
| ARD-A | 2026-12-06 | 新建 skill `spec-publish`：一个本机入口链接各项目的 spec 站点，只链接，不搬文件 |

## Evidence Appendix

### ARD-D

理由：这个脚本是 2026-12-06 第一版的做法，在 8098 端口上另起一个服务器；SDD 的 ARD-DA（2026-12-13）把 spec 站点放到 coworker dashboard 的网站上以后，它不再被任何一步运行。留着它，一运行就会起一个规则禁止的服务器（SKILL.md 的 Rules 一节）。
删掉的是 `skills/spec-publish/spec_publish.py` 和 `tests/test_spec_publish.py`；design 里描述它的 DSGN-K 一并删去，SKILL.md 那条规则里提到这个文件的半句也删去。
被否决的方案：留着脚本，只在 spec 里说明它已停用（2026-12-25 以前的做法）。
出处：用户 2026-12-25（会话 3614a260）。agent 问"删掉旧的 8098 脚本和它的测试，另开一个小 PR"，用户回答"ok"；design 的 QUES-B 记了同一个回答。
要看当时的代码：commit `98ae80f` 里的这两个文件。
脚本在本机留下的 `~/project/index.html` 和 `spec-home` 服务文件不在这条决策里，见 design 的 QUES-B。

### ARD-C

理由：用户说发布只发在本机，对外分享是另一步，由用户明说。
按下面这句原话，"本机"说的是发布到哪里，和建 artifact 相对；原话没有说谁能访问这个网站。用户 2026-12-25 说明，网站有意对本机以外开放，靠密码保护（design 的 DSGN-L）。
用户原话："对 publish 的话是 publish 在 local， 我只 publish 在 local。然后还有一个就是，当然我也可以说那个 create artifact， 那时候就是 create artifact 了。然后artifact 我会具体说要 publish 到什么地方的。"
artifact 指 Claude 发布到网上、可以把链接发给别人的页面。
被否决的方案：agent 不等用户说就把 spec 发成 artifact。
出处：用户 2026-12-12（会话 8f2adb13，2026-12-12T21:18Z）。
用户这句话说的是每个 feature 的 HTML，没有点名 spec-publish。
现在在代码里的位置：spec 站点只部署在本机（SKILL.md:23-27、SKILL.md:71）；要公开到互联网上时先问用户，agent 不自己加 GitHub Pages 的 workflow（SKILL.md:38-39）。
SKILL.md 的这几句由 commit `e36934e`（2026-12-13）写入；它们是不是因为这次决策才写的，属于 UNKNOWN，那个 commit 的说明只提了 SDD 的 ARD-DA。
SKILL.md 没有提 artifact，见 design 的 QUES-H。
一天后的 SDD 的 ARD-DA 把"本机"定成了 `http://localhost:8099/specs/`。

### ARD-B

理由：很多项目有好几个 worktree，各有各的 `docs/book/html`。只列主检出，每个项目一个入口，看到的是已经合并的版本（提问记录里这个选项的说明）。
主检出指 `git clone` 得到的那个目录；linked worktree 指用 `git worktree add` 给同一个仓库另开的工作目录。
被否决的方案：每个项目的页面列出它所有的 worktree，这样能看到每个分支上的 spec（提问记录的另一个选项）。
出处：用户 2026-12-06（会话 27f2734d）的提问记录，用户选"Main checkout only (Recommended)"。
现在在代码里的位置：网站显示每个仓库的主检出，不显示 linked worktree（SKILL.md:43-44）；只有 worktree 里有站点的项目不被列出（SKILL.md:79）。
这条决策是为 2026-12-06 的主页做的；2026-12-13 起同一条规则用在 dashboard 的网站上，SDD 的 ARD-DA 的规则一段也写了网站链接到每个仓库的主检出。
linked worktree 里的页面由 coworker dashboard 另外提供，本 skill 在那里只重建页面（SKILL.md:50-53，commit `3da0c77`）；这一段的来由是 UNKNOWN，见 design 的 QUES-G。

### ARD-A

理由：用户想从一个地方进到所有项目的 spec，并且不想动文件。
用户原话："我的所有spec 显得文档, 都统一发布,在project 下一个主页, 然后在project folder 下面一个spec-driven 的主页, spec driven 做一个spec-publish 的skill  , 就是publish 到这个project folder去……每一个project 网页一层 每个project 一个spec , link 到我的spec html 不要改他们的文件位置"。
名字 `spec-publish` 出自这句话；skill 放在本仓库的 `skills/spec-publish/`（commit `545f6f8`）。
被否决的方案：把各项目的站点搬到一个目录，用户明说"不要改他们的文件位置"。
复制一份到一个目录的做法有没有讨论过，属于 UNKNOWN：这次只核对了上面引用的原话和提问记录，没有通读会话。
出处：用户 2026-12-06（会话 27f2734d，2026-12-07T07:27Z）；commit `545f6f8`；PR #10。
现在在代码里的位置：网站只链接到各项目自己的 `docs/book/html`，什么都不复制（SKILL.md:26-27）；不移动、不复制、不编辑项目的 spec 文件（SKILL.md:72）。
**后来的修改。** 用户原话里的"在project 下一个主页"，也就是 `~/project/index.html` 和 8098 端口上的服务器，已由 SDD 的 ARD-DA 改成 dashboard 网站下的 `http://localhost:8099/specs/`；"只链接，不搬文件"没有变。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版草稿（没有提交）：按会话 27f2734d、8f2adb13 和 commit `545f6f8` 记录了六条决策 |
| — | 2026-12-25 | 按 master 98ae80f 的代码核对后提交；去掉已被 SDD 的 ARD-DA 取代的三条，留三条 |
| — | 2026-12-25 | 审查后修改：收窄开头关于 SKILL.md 的说法，写出三条保护，说明"本机"的含义，补术语和行号说明 |
| — | 2026-12-25 | 新增 ARD-D：删掉旧脚本和它的测试 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
