---
feature: skill-factory
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — 实现计划

本篇列出整个工厂还没做的事，以及已经完成的阶段。
单个 skill 的工作写在它自己的子 feature 里。需求见 [PRD](../prd/skill-factory-prd.md)，设计见 [design](../design/skill-factory-design.md)。

## Global Constraints

- 只改源仓库，不改已安装的副本。
- 改完 skill 要跑 `python3 tools/check_skills.py`，0 处问题才提交。
- 仓库是公开的，不写密钥、个人信息和公司内部信息。
- 合并进 master 和重新安装，都先得到用户同意。

## Acceptance Criteria

- 每条任务的 **Verify** 都实际跑过，结果写进工单。
- [test-plan](../test-plan/skill-factory-test-plan.md) 里对应的用例从“现在不通过”变成通过。
- design 的需求对照表里，对应那一行改成“做到”。

<a id="没做完的任务"></a>

## 任务

## IMPL-A — 把格式规则放回仓库

**依赖：** 无
**挡住：** IMPL-B

**状态：** 已完成 2026-12-14（分支 feat/spec-cleanup）

`CONVENTIONS.md` 规定 skill 的格式，`skill-builder` 创建 skill 时要读它。但用户 2026-08-02 要求把它加进 `.gitignore`，所以只有本机的主工作目录里有一份。
把它放回 git，并改掉里面过时的 Cursor 安装位置。放回之前先查一遍，确认没有不该公开的内容。
用户 2026-12-14 决定放回（ARD-H）。README 里的链接已加回。

**Verify:** 新克隆一份仓库，README 里指向 `CONVENTIONS.md` 的链接能打开；`python3 tools/check_skills.py` 仍是 0 处问题。

## IMPL-B — 检查五个字段和必备章节

**依赖：** IMPL-A
**挡住：** 无

五个字段是否齐全，`tools/check_skills.py` 现在只查 `name` 和 `description`；它查的全部项目见 design 分篇的 [DSGN-W](../design/skill-factory-design-verify-upgrade.md)。
让它再查 `license`、`compatibility`、`metadata` 是否齐全，以及必备章节是否都有。
同时补上缺的部分：11 个 skill 缺必备章节，名单见 design 分篇的 [DSGN-J](../design/skill-factory-design-why-and-anatomy.md)。缺的字段已经补齐（2026-12-14）。
导入的 6 个 skill 要不要补章节，先问用户：它们有意保留上游的写法。

**Verify:** 拿掉一个 skill 的 `license`，检查报错；恢复以后，全部 28 个 skill 通过。

## IMPL-C — 让 README 的目录和实际一致

**依赖：** 无
**挡住：** 无

**状态：** 已完成 2026-12-14（分支 feat/import-skills）

PRD-N 要求目录由脚本生成。最小的做法：`check_skills.py` 比较 README 的表和实际的文件夹，不一致就报错；只改 README 的 pull request 也跑这个检查。

**Verify:** test-plan 的 TST-F 输出两个空集合；从 README 里删掉一行，检查报错。

## IMPL-D — 去掉写死的本机路径

**依赖：** 无
**挡住：** 无

**状态：** 已完成 2026-12-14（分支 feat/import-skills）

skill 里不写本机的绝对路径，用项目名加相对路径。`check_skills.py` 查 `/home/<用户名>/` 和 `/Users/<用户名>/` 这样的写法。

**Verify:** test-plan 的 TST-E 没有输出。

## IMPL-E — 在 README 里写贡献说明

**依赖：** 无
**挡住：** 无

加一节，说明怎样创建和导入 skill、提交前跑什么检查、导入时怎样写明出处。

**Verify:** README 有这一节，里面的命令逐条运行过。

## IMPL-F — 恢复 skill 创建和修改时丢掉的几步

**依赖：** 无
**挡住：** 无

2026-08-02 的合并丢了三步，PRD-A、PRD-B 和 skill-builder 的 PRD-B 仍然要求它们：

- 创建前至少在 GitHub 上看 10 个仓库，再让用户选走哪条路（skill-builder 的 [PRD-B](../features/skill-builder/prd/skill-builder-prd.md)）。
- 起草以后收紧边界，把含糊的规则改成“什么情况做什么”，并配两三个短例子。旧文在 `git show a7f57de:ai-coworker-skills/skill-create/SKILL.md`。
- 修改前确认目标 skill 存在；什么情况转去创建，见 skill-builder 的 [PRD-D](../features/skill-builder/prd/skill-builder-prd.md)。

**Verify:** test-plan 的 TST-J 和 TST-K 在真实会话里走通。

## IMPL-G — 按包分开安装，名字带前缀

**状态：** 已完成 2026-12-25（walter-worker `a443159`，本仓库 `bb42b06` 和 `36cdd05`；用户的机器已迁移，TST-S 通过）
**依赖：** 无
**挡住：** 无

这条任务在本篇之内没有依赖，但它要等 walter-worker 的 install-and-uninstall 把安装做成 plugin（那边的 Plugin packaging 任务）以后才能完成。

落实 PRD-V，规则见 [design 分篇](../design/skill-factory-design-namespace.md)的 DSGN-BE 到 DSGN-BG。要改三处，装上以后还有一步：

- walter-worker 的 marketplace 把导入的 skill 拆成 `mattpocock-skills` 包，并让它随 `the-super-lab` 一起安装。
- 本仓库的 pull request 30：导入的 skill 里跨包的路径改成写裸名和文件名；`check_skills.py` 把 `import-skills/` 当作这个包的根来查。
- 本仓库的 `CONVENTIONS.md` 和 README 写明三个包和它们的前缀。
- 装上以后：旧副本里，manifest 记着的那些由 walter-worker 的 `setup/uninstall.sh` 清掉，其余的手工删；再把 design 的 DSGN-AA、DSGN-AB 和 test-plan 的 TST-I、TST-R 改到新的安装方式。

**Verify:** test-plan 的 TST-S 通过。

## IMPL-H — 每个 skill 的 design 画出流程，改 skill 先改 spec

**状态：** 已完成 2026-12-25（the-super-lab PR #33）
**依赖：** 无
**挡住：** 无

落实 PRD-Q 和 ARD-J，规则见 design 的 [DSGN-BA](../design/skill-factory-design.md)。要做四件事：

- 每个 skill 的 design 加 `## Flow` 一节，画出每一步和每个分支。
- 每个 `SKILL.md` 加 `Spec:` 一行；`CONVENTIONS.md` 和 `/skill-builder` 的 create、edit 改成先改 spec。
- `tools/check_skills.py` 检查 `Spec:` 一行和它指的 Flow 一节。
- 给还没有 spec 的 spec-publish 和 import-media 写 spec。

**Verify:** test-plan 的 TST-A、TST-B、TST-G 通过。

## IMPL-I — 重新整理 spec 目录，每个 skill 一份 spec

**状态：** 已完成 2026-12-26（the-super-lab PR 44）
**依赖：** 无
**挡住：** 无

落实 ARD-M、SDD 的 ARD-DL 和 research 的 ARD-X（工单 cicidi/agent-job-tracker#128）：

- 两条 skill 链搬进 design，删掉 discovery-research 和 downstream-delivery。
- quality-automation 移到 SDD 下，改名 spec-checks。
- 给 spec-write 和 spec-review 各写一份 spec，`SKILL.md` 的 `Spec:` 一行跟着改。
- research 的 spec 目录由 find-unknowns 改名为 research。

**Verify:** test-plan 的 TST-A、TST-B、TST-G 通过；`./tools/run_sdd_mechanical.sh` 以 0 退出。

## IMPL-J — 导入的 skill 知道出处，能定期更新

**状态：** 已完成 2026-12-27（the-super-lab PR 85，walter-worker PR 231）
**依赖：** 无
**挡住：** 无

落实 skill-builder 的 PRD-M 和 ARD-O（工单 cicidi/agent-job-tracker#181）：

- 导入 humanizer 和 humanizer-zh，并给 4 个旧的补上提交号。
- 更新脚本、`/skill-builder update` 和每周的检查。
- walter-worker 的 marketplace 加两个包（DSGN-BH），在本仓库的改动合并以后合并。

**Verify:** test-plan 的 TST-A、TST-B、TST-AA、TST-AB 通过。

## IMPL-K — skill 怎么引用写进 CONVENTIONS.md，skill 引用它

**Status:** done 2026-12-28 (PR #116)
**依赖：** 无
**挡住：** 无

落实 PRD-W 新加的一句和 [ARD-R](../decision-history/skill-factory-decision-history.md#ard-r)。要做四件事：

- `CONVENTIONS.md` 加 Citing 一节；Source Repo vs Deployed Copies 一节写明哪个包带着这份文件；Flow 一节的写法直接写出来，不再让人去照抄一篇 spec。
- `skill-builder` 的 create 和 edit 引用 Citing 一节；import 第 7 步原来只写 spec 的一个编号，改成把还差的两处写出来。
- `skills/spec-organize/SPEC-STANDARD.md` 里给 skill 的那一条改成一句话，引用 `CONVENTIONS.md`。
- `tests/test_check_skills.py` 加三个用例：`CONVENTIONS.md` 在 git 里、没有被忽略、有 Citing 一节；`skills/` 下的 skill 写的路径找得到它；个人包里的 skill 写了这个路径会被查出来。

**Verify:** test-plan 的 TST-AE 通过；TST-A 仍是 0 处问题；合并并更新安装以后，TST-I 的脚本四没有输出。

## IMPL-L — skill 要用的 spec 内容写进 skill

**Status:** done 2026-12-27 (a6d8c6ca)
**依赖：** 无
**挡住：** 无

落实 PRD-W 新加的一句和 [ARD-S](../decision-history/skill-factory-decision-history.md#ard-s)。三份清查列出了每一处「不打开 spec 就不知道怎么做」的地方，逐处把内容写进 skill：

- spec-write：不悄悄改上游文档；什么算「已经生效的方向」；查重名时看 spec-organize 的 `NAMING.md`。
- spec-organize：`CLEANUP.md` 写上清单的五种类别和什么算被引用，另两个文件改成指向它；`SPEC-STANDARD.md` 补上七处原来只写了编号或术语的内容。
- spec-review：查 `**后来的修改。**` 一行的范围，由一个编号改成日期。
- wayfinder：按阶段推荐哪个 skill 的表、拆分标准、本地 tracker 的 `Tracker:` 一行、改地图正文前先重读。只改本仓库加的段落。
- spec-ticket：交接一节不再指向 spec；改 `last_action:` 一行前先重读；回顾里写什么。
- spec-pipeline：收敛的三个条件、拆分标准；PRD 的五项和六种要提交的文档类型引用 spec-organize 的 `SPEC-STANDARD.md`。
- spec-organize、spec-pipeline、research 三个文件夹里，拿文件名代替规则或格式的地方改成相对链接。

skill-builder 的两处在 IMPL-K 里已经改好。`Spec:` 这类一行和「以契约或 design 为准」的句子这次不动，等用户定（ARD-S）。

**Verify:** test-plan 的 TST-AF 通过；TST-A 仍是 0 处问题；SDD 的 TST-AA、TST-AF 和 spec-cleanup 的 TST-R 通过。

## 还不能开工的需求

下面这条要先由用户决定，定下来以后再写成任务。PRD-U 不用写任务：由用户点名才收，不做自动收（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)）。

| 需求 | 等什么 |
|---|---|
| PRD-D 移除 skill 要不要一个命令 | 现在靠人做三步（DSGN-AY）。用户没有提过要命令 |

## 已完成的阶段

逐条提交见 decision-history 的 [早期决策](../decision-history/skill-factory-decision-history.md#早期决策0001-到-0130)。

| 时间 | 做了什么 |
|---|---|
| 2026-06-10 | 建仓库，写出第一个 skill：skill-create |
| 2026-06-11 | skill-edit、skill-import、质量门、命名规则，第一批导入 |
| 2026-06-12 到 2026-06-23 | devil-advocate、work-review、contrarian-review，清理和大迁移 |
| 2026-07-01 到 2026-07-22 | tmux、多模型、文档整理、图片转文字、转写、YouTube 和视频、活动查找等 skill |
| 2026-08-02 | 合并近似的 skill，只留两个目录，导入 wayfinder 等 7 个（ARD-A、ARD-B、ARD-C） |
| 2026-11-24 | 检查脚本和 CI；每个 skill 补写 spec；spec-ingest 和 spec-ticket 取代 to-spec 和 to-tickets |
| 2026-12-06 | spec-publish |
| 2026-12-12 | 调研、访谈、找根因合成一个 research |

## 合并 skill 时怎么审查

这七条来自 2026-08-02 的合并，以后再合并 skill 时仍然用得上。

1. 合并以后，每个被合并的 skill 的核心流程都还找得到。
2. 相同的步骤只出现一次，不是把几份文字并排放着。
3. 合并后的 skill 先弄清用户要什么，再进入一个分支；每个分支单独读得懂。
4. 不引用已经不存在的旧名字。
5. 评审类的 skill 写明严重度，严重度低的不讨论。
6. 写明什么时候用、什么时候不用。
7. 符合 skill 的格式规则。

2026-08-02 的合并还留下一条教训：合并之前，先确认拿来合并的是最新版本，并逐条核对用户要过的功能有没有丢（DSGN-AN）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-07-24 | 第一版，按七个阶段记录 2026-06 到 2026-07 的开发，版本号 0.1 到 1.0 |
| — | 2026-09-25 | Merged the companion document of the same type into this file; added frontmatter and the drift table |
| — | 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| — | 2026-12-13 | 重写：已完成的阶段收成一张表，列出没做完的 IMPL-A 到 IMPL-F，保留合并审查的七条（ARD-F） |
| — | 2026-12-14 | IMPL-C、IMPL-D 完成；IMPL-B 里缺的字段已补 |
| — | 2026-12-14 | IMPL-A 完成（ARD-H） |
| — | 2026-12-25 | 新增 IMPL-G：按包分开安装，名字带前缀（ARD-I） |
| — | 2026-12-25 | IMPL-G 完成：三处改动已合并，用户的机器已迁移 |
| — | 2026-12-25 | 新增 IMPL-H：每个 skill 的 design 画出流程，改 skill 先改 spec（ARD-J） |
| — | 2026-12-26 | 新增 IMPL-I：重新整理 spec 目录（ARD-M） |
| — | 2026-12-26 | PRD-M 从「还不能开工」里去掉：skill-builder 的 import 已经先读一遍内容（它的 DSGN-C） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 新增 IMPL-J：导入的 skill 能更新 |
| 0.2.1 | 2026-12-27 | IMPL-J 完成 |
| 0.2.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.3 | 2026-12-27 | 任务一节改名（其中多数已完成）；IMPL-A 用现在的名字；IMPL-B 的数目更新；IMPL-G 分清三处改动和装上以后的事 |
| 0.2.4 | 2026-12-27 | IMPL-F 的两步改成引用 skill-builder 的 PRD-B、PRD-D；IMPL-B 的 DSGN-J、IMPL-H 的 DSGN-BA、QUES-E 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.5 | 2026-12-27 | PRD-U 改成由用户点名，不用写任务（ARD-P） |
| 0.3.0 | 2026-12-27 | 订正 IMPL-B：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | 新增 IMPL-K：skill 怎么引用写进 `CONVENTIONS.md`（ARD-R）。新写的一条超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.5.0 | 2026-12-27 | 新增 IMPL-L：skill 要用的 spec 内容写进 skill（ARD-S）。新写的一条超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.5.1 | 2026-12-28 | IMPL-K 完成：更新安装以后 TST-I 通过 |
