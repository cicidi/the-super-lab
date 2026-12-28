---
feature: skill-builder
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# skill-builder — 决策记录

本篇按时间倒序记录 `skill-builder` 这个 skill 的关键决策。它原名 `skill`，2026-12-25 改名（skill-factory 的 ARD-K）；改名以前的记录里写的 `/skill` 就是它。
需求见 [PRD](../prd/skill-builder-prd.md)，设计见 [design](../design/skill-builder-design.md)。
整个 skill-factory 层面的旧决策（编号 0001 起）在
[parent decision history](../../../decision-history/skill-factory-decision-history.md)。
opencode 会话按会话 id 前缀引用，数据在本机 opencode.db。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-P | 2026-12-28 | 导入的 skill 必须有 When to Use 和 When NOT to Use 两节，其余保留原作者的结构，可以没有 Process；`check_skills.py` 检查这两节 |
| ARD-O | 2026-12-27 | 导入的 skill 的 `source_url` 写死到提交号；新增 update 和 `tools/update_imported_skills.py`；每周检查只提醒，读过、用户同意才合并 |
| ARD-N | 2026-12-14 | 导入的 skill 放在根目录的 `import-skills/`，每个带原作者的 LICENSE；check_skills.py 检查出处、许可证、重名、本机路径和 README 的表 |
| ARD-M | 2026-12-13 | check_skills.py 也查 SKILL.md 旁边的顶层 `.md` 文件（方法文件）；pre-commit 钩子在提交这些文件时也跑 |
| ARD-L | 2026-11-24 | check_skills.py 也进 CI（`skills-check.yml`）和 pre-commit 钩子（`tools/git-hooks/pre-commit`，只在提交 SKILL.md 时跑） |
| ARD-K | 2026-11-24 | 新增 `tools/check_skills.py` 查 frontmatter、断掉的 skill 引用、链接和仓库路径；create、edit、import 保存后都要跑 |
| ARD-J | 2026-11-24 | import 记录 source_author、source_url（带 commit sha）和导入日期，并检查依赖 |
| ARD-A | 2026-08-02 | 把 skill-create、skill-edit、skill-import、skill-list 合成一个带子命令的 `skill` |
| ~~ARD-B~~ | ~~2026-08-02~~ | ~~导入的 skill 和自写的放在同一个 `skills/` 下，不再单设 import 目录；保留作者出处的要求不变~~ 已被 [ARD-N](#ard-n) 取代 |
| ARD-C | 2026-07-22 | create 增加 Precision & Examples 一步：像法律条文一样写清边界，并给 2 到 3 个示例 |
| ARD-D | 2026-06-11 | skill 文件夹名不加 `ai-coworker-` 前缀；导入的 skill 也不加 |
| ARD-E | 2026-06-11 | create 先搜 GitHub（至少 10 个 repo）和网页，再在导入、借鉴、自写三者中选一 |
| ~~ARD-F~~ | ~~2026-06-11~~ | ~~导入时保留原作者，并写到单独的 import 子目录~~ 已被 [ARD-B](#ard-b) 取代 |
| ARD-G | 2026-06-10 | 每个 skill 只有一份 SKILL.md；没有 deploy 概念，只留一个版本；change log 用 git log |
| ARD-H | 2026-06-10 | edit 只做小改动，不另建重复的 skill；目标不存在或要重写大半时转去 create |
| ARD-I | 2026-06-10 | 用 create 自举出 import 和 edit；产出不好时先修 create 再重做 |

## Evidence Appendix

### ARD-P

**Depends on:** [ARD-N](#ard-n), [ARD-O](#ard-o)

起因：用户的问题清单里有一条（tsl-013）：`CONVENTIONS.md` 写明三节都必须有，4 个导入的 skill 一节也没有，检查脚本也不报。清单给了两个办法：补上三节，或者写明导入的 skill 保留原来的结构。

选定的做法是 agent 定的：两个办法各取一半。When to Use 和 When NOT to Use 加在正文前面，不动原文，读的人和 agent 马上知道该不该用它。Process 不要求：给原文重排标题，以后每次 update 都会和原仓库冲突（ARD-O）。

这两节的内容原来写在 frontmatter 的 `when_to_use` 和 `when_not_to_use` 里，现在移到正文，字段删掉，免得两份不一致。

被否决：三节都补，理由同上。
被否决：只改规范，一节也不补。那样检查脚本没有东西可查，清单里说的缺口还在。

自己写的 skill 里也有几个缺这两节，不在这条清单里，这次没有改。

### ARD-O

**Depends on:** [ARD-J](#ard-j), [ARD-N](#ard-n)

理由：用户要导入的 skill「知道出处,能定期update」（2026-12-27，会话 c6dbb676）。4 个导入的 skill，链接原来都指向 `main`，看不出是哪一版，也就比不出落后多少。

提交号是补上的，办法是拿第一次导入的正文和原仓库的每个历史版本比较：

| skill | 提交 | 把握 |
|---|---|---|
| domain-modeling | `ee8bae4` | 正文完全一致 |
| prototype | `fa460cb` | 正文完全一致 |
| implement | `386d4ff` | 最接近的一版，相似度 0.91 |
| wayfinder | `2602257` | 推断：导入时就大改过，最接近的一版只有 0.29 |

被否决：自动合并，或自动开 pull request。skill 是给 agent 的指令，没人读过的新内容不能进来。
被否决：用 git submodule 直接引用原仓库。那样留不住我们自己的改动。
被否决：另写一份出处清单。出处已经写在 frontmatter 里（ARD-J），两份会不一致。

### ARD-N

理由：导入的 skill 是别人的作品，单独放才看得清哪些不是自己写的，也守住版权。用户 2026-12-13（会话 8f2adb13）："因为外部的导入 skill 是外面的人的东西，我为了保持版权，对吧？都叫 import skill"；安装时可以都装到一起。
用户 2026-08-02 就提过同一个要求（会话 b682481a），是 agent 在提交 `93d4a4a` 里把它们并进了 `skills/`，随后 import 流程也改成了存到 `skills/`。
原仓库是 MIT 许可，要求每份副本保留版权声明和许可全文。之前只有出处链接，没有全文，这次给 4 个导入的 skill 都补上了。
安装脚本只认得它知道的目录，所以 walter-worker 的改动要先合并、先安装（walter-worker setup-deploy 的 ARD-F），否则重装会删掉这 4 个已安装的 skill。
只借用了一部分内容的 skill（如 `research`）留在 `skills/`，在用到的文件里写明出处和许可全文。
被否决：保持现状，只靠 frontmatter 和 README 的标记区分。

### ARD-M

理由：research 合并后，内容在 6 份方法文件里，原来的检查只读 SKILL.md，查不到方法文件里断掉的链接和已不存在的 skill 名。
方法文件不查 frontmatter。试跑时，35 个 skill 的方法文件共报出 4 处：3 处是出处说明，1 处是用作例子的网址路径。这些都已处理，现在为 0。
顺带改了一处旧错：标题里带“upstream”这类出处词时，这个标题原来不会被认作当前小节。
出处：agent 定；依据是用户 2026-12-12（会话 8f2adb13）“为什么代办 你不能直接开始修复吗”。

### ARD-L

理由：只靠 /skill 拦不住手改的 SKILL.md。钩子测过三种情况：坏的提交会拦下，好的提交和不含 SKILL.md 的提交会放行。出处：用户 2026-11-24（会话 80291c19）"8 -10 按照你的建议来"。

**后来的修改。** ARD-M（2026-12-13）：钩子在提交 skill 目录下任何顶层 `.md` 时都跑，不只是 SKILL.md。

### ARD-K

理由：2026-11-24 审查发现 7 个 skill 引用已改名的 skill，没有工具能自动发现。旧名单取自 git 历史，不用手写。
用 4 个修复前的 SKILL.md 试跑，查出 11 处断掉的引用；当前的 27 个 skill 里是 0 处。
被否决：沿用 `tests/test_skills.sh`（指向已不存在的 `~/project/skill-factory`）；先上 pre-commit 和 CI。
出处：用户 2026-11-24（会话 80291c19）"其他几个按照你说的修"。

**后来的修改。** ARD-M（2026-12-13）：检查范围加上 SKILL.md 旁边的顶层 `.md` 文件。

### ARD-J

理由：用户两次要求导入保留原作者和出处（PRD-F）。因为缺少依赖检查，08-02 导入的
grill-with-docs 和 prototype 无法运行。被否决：只补格式。出处：用户 2026-11-24 审阅回复；commit 773594b。

**后来的修改。** ARD-O（2026-12-27）：提交号由「有就带上」改为必须写。

### ARD-A

理由：四个 skill 是同一组增删改查操作，合并后只有一个入口，用子命令分流（PRD-A）。
被否决的方案：保留四个独立的 skill。
出处：commit 6086424；parent design 的 Skill Consolidation 一节。
发起这次合并的那段对话没有找到，属于 UNKNOWN。

### ARD-B

理由：目录越少越好找；`CONVENTIONS.md` 现在写明导入的 skill 保留原名，和自写的同放 `skills/`（PRD-E）。
被否决的方案：单设 import 目录，即 ARD-F 的做法。
出处：commit 8d451059（import-skills 并入根目录）和 93d4a4a（全部移入 `skills/`）。
ARD-F 里保留原作者的部分仍然有效（PRD-F）。
但当前 SKILL.md 的 import 流程没写这一步；是有意去掉还是合并时漏掉，属于 UNKNOWN。

### ARD-C

理由：让新 skill 的规则边界更精确，并用示例说明。被否决的方案：UNKNOWN。
出处：commit a7f57de。当前 SKILL.md 已没有这一步，去掉的原因属于 UNKNOWN。

### ARD-D

理由：用户先要求所有自写 skill 加 `ai-coworker-` 前缀，随后改口：导入的"不要加前缀"，
文件夹名"不用加prefix，可以改 conventions"（ses_14aa890f，2026-06-11）。
被否决的方案：所有 skill 文件夹都加 `ai-coworker-` 前缀。
另有一条要求：安装后显示时带前缀（ses_14b5b4b7，2026-06-10）。
现行 `CONVENTIONS.md` 没有前缀规则；这条何时取消，属于 UNKNOWN。

### ARD-E

理由：用户希望先看有没有好的同类 skill，"给我一些idea"，再决定导入后改还是只吸收灵感（PRD-B）。
被否决的方案：只在本地扫描（parent decision history 第 0083 条）。
出处：ses_14bdec5d（2026-06-10）、ses_14aa890f（2026-06-11）；commit d30f01c。

### ARD-F

理由：用户要求导入的 skill"保留原作者信息"，并且不放在自写目录，而放 import 目录下（ses_14aa890f，2026-06-11）。
被否决的方案：不记录来源（parent decision history 第 0085 条）。
出处：commit 773594b。目录部分已被 ARD-B 推翻，作者部分在 ARD-B 中重申。

### ARD-G

理由：用户嫌多层目录复杂，问"为什么不是世界一个Skill.md 就行了"（ses_14b5b4b7，2026-06-10）。
又说"可以没有deploy 概念"，"change log 放在github log 就行"（ses_14bdec5d，2026-06-10）（PRD-G）。
被否决的方案：每个 skill 多层目录、带 deploy 副本、在文件里写 change log。
出处另见 `CONVENTIONS.md`（单一版本、不写 Changelog 两条）和 parent decision history 第 0112 条。

### ARD-H

理由：edit 是用户"发现问题了"后做"微小的改动"，不该"创建新的skill，去重复"（ses_14aa890f，2026-06-10）（PRD-D）。
被否决的方案：编辑不存在的 skill，或借 edit 整篇重写（parent decision history 第 0099 条）。

### ARD-I

理由：用户说 create"可以创建both skill-import and skill-edit"，产出不好就"修理skill-create"再重建（PRD-I）。
被否决的方案：删掉 skill-create 从零开始（parent decision history 第 0087 条）。
出处：ses_14aa890f（2026-06-10）；commit 1d7bb7e、33e48d2。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 skill 的决策 |
| — | 2026-11-24 | 新增 ARD-J：import 记录出处并检查依赖 |
| — | 2026-11-24 | 新增 ARD-K：check_skills.py |
| — | 2026-11-24 | 新增 ARD-L：CI 和 pre-commit |
| — | 2026-12-13 | 新增 ARD-M：check_skills.py 也查方法文件 |
| — | 2026-12-14 | 新增 ARD-N，ARD-B 被取代 |
| — | 2026-12-25 | 本 skill 由 `skill` 改名为 `skill-builder`，本篇跟着改名（skill-factory 的 ARD-K）；旧记录里的 `/skill` 不改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 新增 ARD-O：出处写死到提交号，导入的 skill 能更新 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.0 | 2026-12-28 | 新增 ARD-P：导入的 skill 要有哪几节 |
