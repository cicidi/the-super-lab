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

## 没做完的任务

## IMPL-A — 把格式规则放回仓库

**依赖：** 无
**挡住：** IMPL-B

`CONVENTIONS.md` 规定 skill 的格式，`skill` 创建时要读它，但用户 2026-08-02 要求把它加进 `.gitignore`，所以它只在本机的主工作目录里有一份。
把它放回 git，并改掉里面过时的 Cursor 安装位置。放回之前先查一遍，确认没有不该公开的内容。
开始之前，用户要先回答 design 的 QUES-A；不放回的话，就把 `skill` 和 README 里指向它的地方改掉。
本地分支 `fix/scan-findings` 去掉了 README 里的这个链接。如果它先合并，这一条要把链接加回来。

**Verify:** 新克隆一份仓库，README 里指向 `CONVENTIONS.md` 的链接能打开；`python3 tools/check_skills.py` 仍是 0 处问题。

## IMPL-B — 检查五个字段和必备章节

**依赖：** IMPL-A
**挡住：** 无

`tools/check_skills.py` 现在只查 `name` 和 `description`。
让它再查 `license`、`compatibility`、`metadata` 是否齐全，以及必备章节是否都有。
同时补上缺的部分：2 个 skill 缺字段，9 个缺必备章节，名单见 design 的 DSGN-I 和 DSGN-J。
导入的 4 个 skill 要不要补章节，先问用户：它们有意保留上游的写法。

**Verify:** 拿掉一个 skill 的 `license`，检查报错；恢复以后，全部 26 个 skill 通过。

## IMPL-C — 让 README 的目录和实际一致

**依赖：** 无
**挡住：** 无

README 的表里有 2 个已不存在的 skill（`doc-organize`、`doc-review`），漏了 5 个（`spec-organize`、`spec-pipeline`、`spec-publish`、`spec-review`、`spec-write`）。
`docs/book/imported-skills.md` 也过时了。
本地分支 `fix/scan-findings` 已经改好一部分（它把 `youtube-summarize` 列了两次，要去掉一行），等它合并以后再补剩下的，避免改两遍。
PRD-N 要求目录由脚本生成。最小的做法是让 `check_skills.py` 比较 README 的表和实际的文件夹，不一致就报错；同时把 `README.md` 加进 `skills-check.yml` 的触发路径，否则只改 README 的 pull request 不会跑检查。

**Verify:** test-plan 的 TST-F 输出两个空集合；从 README 里删掉一行，检查报错。

## IMPL-D — 去掉写死的本机路径

**依赖：** 无
**挡住：** 无

`personal-skills/transcribe-audio/SKILL.md` 的出处一行写着本机的绝对路径。
改成项目名加相对路径，并让 `check_skills.py` 查 `/home/<用户名>/` 和 `/Users/<用户名>/` 这样的写法。

**Verify:** test-plan 的 TST-E 没有输出。

## IMPL-E — 在 README 里写贡献说明

**依赖：** 无
**挡住：** 无

加一节，说明怎样创建和导入 skill、提交前跑什么检查、导入时怎样写明出处。

**Verify:** README 有这一节，里面的命令逐条运行过。

## IMPL-F — 恢复 skill 创建和修改时丢掉的几步

**依赖：** 无
**挡住：** 无

2026-08-02 的合并丢了三步，PRD-A、PRD-B 和 skill 的 PRD-B 仍然要求它们：

- 创建前至少在 GitHub 上看 10 个仓库，再让用户选：导入、借鉴，还是自己写。
- 起草以后收紧边界，把含糊的规则改成“什么情况做什么”，并配两三个短例子。旧文在 `git show a7f57de:ai-coworker-skills/skill-create/SKILL.md`。
- 修改前确认目标 skill 存在；不存在，或者改动达到八成以上，就转去创建。

**Verify:** test-plan 的 TST-J 和 TST-K 在真实会话里走通。

## 还不能开工的需求

下面三条要先由用户决定，定下来以后再写成任务。

| 需求 | 等什么 |
|---|---|
| PRD-M 导入内容的安全检查 | [skill 的 QUES-B](../features/skill/design/skill-design.md) |
| PRD-U 调用超过 10 次就收进来 | design 的 QUES-E |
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
| 2026-11-24 | 检查脚本和 CI；每个 skill 补写规格；spec-ingest 和 spec-ticket 取代 to-spec 和 to-tickets |
| 2026-12-06 | spec-publish |
| 2026-12-12 | 调研、访谈、找根因合成一个 research |

## 合并 skill 时怎么审查

这七条来自 2026-08-02 的合并，以后再合并 skill 时仍然用得上。

1. 每个被合并的 skill，它的核心流程在合并后都找得到。
2. 相同的步骤只出现一次，不是把几份文字并排放着。
3. 合并后的 skill 先弄清用户要什么，再进入一个分支；每个分支单独读得懂。
4. 不引用已经不存在的旧名字。
5. 评审类的 skill 写明严重度，低的不讨论。
6. 写明什么时候用、什么时候不用。
7. 符合 skill 的格式规则。

2026-08-02 的合并还留下一条教训：合并之前，先确认拿来合并的是最新版本，并逐条核对用户要过的功能有没有丢（DSGN-AN）。

## Change Log

| Date | Change |
|------|--------|
| 2026-07-24 | 第一版，按七个阶段记录 2026-06 到 2026-07 的开发，版本号 0.1 到 1.0 |
| 2026-09-25 | Merged the companion document of the same type into this file; added frontmatter and the drift table |
| 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| 2026-12-13 | 重写：已完成的阶段收成一张表，列出没做完的 IMPL-A 到 IMPL-F，保留合并审查的七条（ARD-F） |
