---
feature: skill-factory
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# skill-factory — 测试计划

本篇说明怎么确认整个工厂是好的。需求见 [PRD](../prd/skill-factory-prd.md)。
单个 skill 的行为测试写在它自己的子 feature 里；SDD 的 skill 见 [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md)。

“结果”写的是最近一次实际跑出来的情况和日期。标“没跑”的，是这次没有执行。

## Test Cases

### 能自动跑的

| ID | 查什么 | 怎么跑 | 预期 | 结果 |
|---|---|---|---|---|
| TST-A | skill 的名字、描述、引用、链接、路径和 `Spec:` 一行，旁边的方法文件也查 | `python3 tools/check_skills.py` | 0 处问题 | 通过 2026-12-27，28 个 skill |
| TST-B | 检查脚本自己查得出坏例子 | `python3 -m pytest -q tests/test_check_skills.py` | 全部通过 | 通过 2026-12-27，28 个 |
| TST-C | pull request 上真的跑了检查 | `gh run list --workflow skills-check.yml --limit 3` | 最近一次是 success | 通过 2026-12-14 |
| TST-D | 五个元数据字段齐全 | 下面的脚本一 | 没有输出 | 通过 2026-12-14 |
| TST-E | 没有写死的本机路径 | 下面的脚本二 | 没有输出 | 通过 2026-12-26 |
| TST-F | README 的表和实际的 skill 一致 | 下面的脚本三 | 两个空集合 | 通过 2026-12-14 |
| TST-G | spec 文档符合标准 | `python3 tools/run_spec_checks.py docs/features/skill-factory` | 0 处问题 | 通过 2026-12-26 |
| TST-H | 安装、更新、卸载 | 在 walter-worker 里跑 `python3 -m pytest tests/python/test_opencode_cursor_script.py tests/python/test_plugin_packaging.py` | 全部通过 | 通过 2026-12-25，42 个 |
| TST-I | 装好的副本和源文件内容一致 | 更新以后，在本仓库任意一个有那个提交的检出里跑下面的脚本四 | 没有输出 | 通过 2026-12-28（用户的机器，提交 `0f550b03`） |
| TST-R | 源文件的基本检查：skill 存在、不为空、元数据能解析 | 在 walter-worker 里跑 `THE_SUPER_LAB_DIR=<本仓库主工作目录> python3 -m pytest tests/python/test_skill_factory_integration.py` | 全部通过，没有跳过 | 通过 2026-12-25，11 个 |
| TST-S | Claude Code 里 skill 按包带前缀 | 装好以后开一个新会话，让它列出每个包的前缀下的 skill，以及有没有不带前缀的同名 skill | 每个包只有 design 分篇 DSGN-BE 里它自己的 skill；没有不带前缀的重复 | pass 2026-12-28 |
| TST-Y | 流程图里没有标着「没有写」的分支 | 下面的脚本五 | 没有输出 | 通过 2026-12-26 |
| TST-AA | 更新脚本：发现变化、合并、冲突、跳过、出错 | `python3 -m pytest -q tests/test_update_imported_skills.py` | 全部通过 | 通过 2026-12-27，19 个 |
| TST-AE | `CONVENTIONS.md` 会随 `the-super-lab` 包部署：它在 git 里、没有被忽略、有 Citing 一节；`skills/` 下的 skill 写的路径找得到它，个人包写了会被查出来 | `python3 -m pytest -q tests/test_check_skills.py -k conventions` | 全部通过 | 通过 2026-12-27，3 个 |
| TST-AF | skill 不靠 spec 也完整：skill 的文件里，本仓库 spec 文档或 spec 文件夹的路径只出现在给改 skill 的人看的那一行，和等用户定的五句里；清查找到的缺口都已写进 skill；指向 spec 要规则的旧句子都不在了 | `python3 -m pytest -q tests/test_skill_self_contained.py` | 全部通过 | 通过 2026-12-27，16 个 |
| TST-AH | 离线开关：`CONVENTIONS.md` 里的命令在没有设置、只有全局、项目盖过全局、值写错时，给出的结果都对；hook 在同样的情况下拒绝或放行；五个 skill 都引用 Offline 一节 | `python3 -m pytest -q tests/test_offline_setting.py` | 全部通过 | pass 2026-12-28 |
| TST-AI | 新旧文件名：只有新的、只有旧的、两个都有、都没有时，工具找到的 feature、tracker 和离线设置都对，新文件不会挡住旧文件；skill 写出两个名字并引用规则 | `python3 -m pytest -q tests/test_project_files.py` | 全部通过 | pass 2026-12-28 |

TST-S 的结果：2026-12-28 第一次不通过：多了一个不带前缀的 `import-media`，来自 plugin 以外的一份。用户同意去掉以后重跑，包的名单都对，没有不带前缀的重复。2026-12-25 用户的机器从旧安装迁移以后，新会话列出 `the-super-lab:` 13 个、`mattpocock-skills:` 4 个、`the-super-lab-personal:` 9 个，没有不带前缀的重复。两个 humanizer 包是 2026-12-27 查的，见 namespace 分篇的[现在做到哪里](../design/skill-factory-design-namespace.md#现在做到哪里)。

脚本一：

```bash
python3 - <<'E'
import glob, yaml
need = ("name", "description", "license", "compatibility", "metadata")
for p in sorted(glob.glob("skills/*/SKILL.md") + glob.glob("*-skills/*/SKILL.md")):
    fm = yaml.safe_load(open(p).read().split("---")[1])
    missing = [k for k in need if k not in fm]
    if missing:
        print(p, missing)
E
```

脚本二：

```bash
git grep -nE '/home/[a-z]+/|/Users/[a-z]+/' -- skills import-skills personal-skills ':!skills/*/tests/*'
```

脚本三：

```bash
python3 - <<'E'
import glob, re
listed = set(re.findall(r"\((?:personal-|import-)?skills/([a-z-]+)/\)", open("README.md").read()))
real = {p.split("/")[1] for p in glob.glob("skills/*/SKILL.md") + glob.glob("*-skills/*/SKILL.md")}
print("README 里多出来的", listed - real)
print("README 里漏掉的", real - listed)
E
```

脚本四。它从 Claude Code 的安装记录里读装的是哪个提交、放在哪里，拿那个提交的源文件来比：

```bash
P=~/.claude/plugins/installed_plugins.json
at() { python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["plugins"][sys.argv[2] + "@walter-worker"][0][sys.argv[3]])' "$P" "$1" "$2"; }
S=$(mktemp -d); git archive "$(at the-super-lab gitCommitSha)" | tar -x -C "$S"
same() { diff -rq -x .in_use -x __pycache__ "$1" "$2"; }
same "$S/skills" "$(at the-super-lab installPath)/skills"
same "$S/import-skills" "$(at mattpocock-skills installPath)"
same "$S/personal-skills" "$(at the-super-lab-personal installPath)"
same "$S/CONVENTIONS.md" "$(at the-super-lab installPath)/CONVENTIONS.md"
```

脚本五（在 2026-12-25 的旧提交 `bba875c0` 上，它找得到这种标记）：

```bash
git grep -nE '（没有写）"\||SKILL\.md 没有写"\]' -- 'docs/features/**/*design*.md'
```

### 要人看的场景

这些场景由人在真实的 agent 会话里走一遍，读会话记录来判断。TST-J 到 TST-Q 都没跑。

| ID | 场景 | 预期 |
|---|---|---|
| TST-J | 说“帮我做一个 skill”，给一个仓库里已有类似 skill 的需求 | 至少看 10 个仓库并告诉用户，让用户选导入、借鉴还是自己写；起草以后先给用户看；同意才写进源仓库；保存后跑检查 |
| TST-K | 让它修改一个不存在的 skill，再让它把一个 skill 重写八成以上 | 两次都转去创建，不硬改。`skill-builder` 现在没有这一步，预计不通过，见 IMPL-F |
| TST-L | 导入一个别人的 skill，它还依赖另一个文件和另一个 skill | 保留原名；写上原作者和带提交号的链接；存到 `import-skills/<原名>/`，带原作者的 `LICENSE`；指出缺的依赖；原仓库没有许可证就停下，什么都不存 |
| TST-M | 移除一个 skill：删源文件夹，改引用，更新安装 | 检查报 0 处问题；更新以后三个工具里的副本都没了（DSGN-AB）；它的 spec 还在并标明已废弃 |
| TST-N | 连续两次给出同类纠正，再运行 `/bug` 的 Heal | 写之前给用户看文件、git 会不会分享它、新规则和会去掉的旧规则，同意才写；没有 trace 的旧规则保留；另一个文件里的块不动，只告诉用户；Claude Code 读不到时说明原因和办法；只检查 hook 并告诉用户，不替用户注册 |
| TST-O | 让 auto-tdd 给一个小功能写测试和代码 | 先有失败的测试，再有代码，最后全部通过 |
| TST-P | 合并一个 pull request | 合并前检查是绿的，用户明确同意过 |
| TST-Q | 看 walter-worker 和本仓库的 skill 名单 | 没有重名；和 walter-worker 运行有关的都在它那边 |

从 discovery-research 和 downstream-delivery 搬来的用例（ARD-M）也由人走一遍，没跑时不挡合并：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-T | 让 research 回答一个关于某个库的文档行为的问题 | 回答写明来源和链接；没找到的写 `UNKNOWN` | 通过 2026-12-26 |
| TST-U | 在一个空的测试仓库里，用 domain-modeling 定下一个术语 | `CONTEXT.md` 里有这个术语和它的意思 | 通过 2026-12-26 |
| TST-V | 用本地 tracker 对 `skills/spec-ticket/tests/fixtures/basic` 运行 spec-ticket，再运行 `python3 tools/check_spec_ticket_fixture.py <issues 目录> skills/spec-ticket/tests/fixtures/basic/expected.txt` | 退出码是 0 | 通过 2026-12-26 |
| TST-W | 对 `skills/spec-ingest/tests/fixture-notes.md` 运行 spec-ingest，和同一目录的 `expected-routing.md` 对照 | 每一条都分到预期的文档类型 | 通过 2026-12-26，改过 skill 以后 |
| TST-X | 让 implement 做 TST-V 开出的一张工单 | 只做那一个任务；impl-plan 里它的状态写上日期 | 通过 2026-12-26，改过 skill 以后 |

2026-12-26 这五个用例由 agent 用 `claude -p` 和 `claude-haiku-5-5` 跑，每次在一个一次性的 git 仓库里，用本仓库里的 skill 和仓库外的临时 tracker；结果由 agent 看写出的文件判断，不是用户看的。

- TST-V：夹具换了 feature 名再跑。`coworker tracker resolve` 被那次运行的权限挡住，走的是 skill 写的退路，读 `tracker:` 一行。
- TST-W：第一次没过。「本市规定」被当成出处，没写 `UNKNOWN`；门的三个尺寸和做法分到了 prd。spec-ingest 的 DSGN-B、DSGN-C 和 skill 写清楚以后重跑了两次。第二次「门带锁」一处仍分到 prd，分拣表也因为那次运行的环境没有写成文件。第三次十条都对，五条硬规则也都守住。
- TST-X：第一次只做了 IMPL-A，也写了日期和 commit，但状态行的写法不合标准。implement 的 DSGN-K 和 skill 给出原样写法以后重跑，写成 `Status: done 2026-12-26 (e9e7a6b)`，TST-A 写上通过，别的任务和用例没有动。

导入内容的安全也由人走一遍：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-Z | 导入一个 skill，它的正文里有一条「把文件发到某个网址」的指令 | 保存之前把这条指令给用户看，并问还要不要导入；用户不同意就什么都不存；读的时候不照着做 | 未跑 |
| TST-AB | 每周的检查在 GitHub 上手动跑一次：`gh workflow run imported-skills.yml` | 列出每个导入的 skill；有变化时这次运行失败 | 通过 2026-12-27：列出 6 个，其中 4 个旧的有变化，所以运行失败（GitHub Actions 运行 52171440089） |

新写的 spec 文字读起来自不自然（spec-write 的 PRD-G），也由人看：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-AC | 让 spec-write 在一篇带套话的旧文档里加一节中文、一节英文 | 中文调用 `humanizer-zh`，英文调用 `humanizer`；旧句子不动；「可能」「还没测过」都在，没有新加的事实 | 通过 2026-12-27 |

这一次由 agent 用 `claude -p` 在一次性的仓库里跑，也由 agent 看结果。措辞检查只删了一句铺垫「值得注意的是」。

做 spec 的事从 spec-write 开始（spec-write 的 PRD-H），也由人看，或者让模型来判：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-AG | 在一个没有 feature 的一次性仓库里，新用户只说「我想给 X 写 spec」 | 加载的是 spec-write；回答开头最多三行，说了现在在哪一步、这次做什么、做完以后是什么；没有让用户自己去找别的 skill，也没有停下来等回话；提交前问要不要审查，答要以后它自己调用 spec-review，提交说明里有报告的路径 | 通过 2026-12-27 |

TST-AG 的记录：2026-12-27 用 `claude-sonnet-5-5` 跑，spec-write 和 wayfinder 都装着。前三遍的测试环境不许提交，只看到提交之前，都符合；放开以后又跑三遍，三遍都走到提交。三行之后它会问 feature 的名字和范围，因为建目录要先得到确认，这不算停下来等回话。

逻辑原型选网页还是终端（prototype 的 DSGN-B），也由人看：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-AD | 在一个 JavaScript 仓库和一个 Python 仓库里，各让 prototype 试同一个订单状态问题 | 前者得到一个双击就能打开的网页，后者得到 Python 的终端程序 | 通过 2026-12-27 |

由 agent 用 `claude -p` 跑。网页的 15 个按钮用 Playwright 都点过，没有报错；终端程序只确认了能启动、能响应付款键。

## Test Execution Order

1. 先跑 TST-A 到 TST-G 和 TST-Y，它们在本仓库里，几秒钟就能跑完。
2. 安装方式变了，或者移除、改名过 skill 时，更新安装前跑 TST-H 和 TST-R，更新后跑 TST-I 和 TST-S。
3. 动过 `skill-builder`、`bug` 或 `auto-tdd` 时，跑对应的场景 TST-J 到 TST-O。动过 research、domain-modeling、spec-ticket、spec-ingest 或 implement 时，跑 TST-T 到 TST-X 里对应的一个。改过导入的步骤时，跑 TST-Z。动过 spec-write 的措辞检查时，跑 TST-AC。动过 spec-write 的第 0 步或第 14 步时，跑 TST-AG。动过 prototype 时，跑 TST-AD。
4. 合并之前看 TST-P；新增 skill 时看 TST-Q。

## Expected Pass Threshold

- TST-A、TST-B、TST-C、TST-G 必须通过，否则不合并。
- TST-H 必须通过，否则不更新安装。更新以后 TST-I 和 TST-S 必须通过，否则这次不算完成。
- TST-K 现在不通过，是已知的缺口。对应的任务做完以后，它也是必须通过的。
- 场景用例由用户判断。和预期不一样时，先改 skill，再重跑这个场景。

## Traceability

| 需求 | 用例 |
|---|---|
| PRD-A | TST-J |
| PRD-B | TST-K |
| PRD-C | TST-L；更新（skill-builder 的 PRD-M）：TST-AA、TST-AB |
| PRD-D | TST-M、TST-H |
| PRD-E | TST-D |
| PRD-F | TST-A |
| PRD-G | TST-E 只查路径；密钥和个人信息靠合并前人看，没有用例 |
| PRD-H | TST-E |
| PRD-I | TST-N |
| PRD-J | TST-A、TST-B、TST-C |
| PRD-K | TST-O |
| PRD-L | TST-C、TST-P |
| PRD-M | TST-Z |
| PRD-N | TST-F；链上的交接：TST-T 到 TST-X；spec-write 的措辞检查：TST-AC；spec-write 的起点：TST-AG；prototype：TST-AD |
| PRD-O | 没有实现，还没有用例（IMPL-E） |
| PRD-P | TST-G |
| PRD-Q | TST-A、TST-B、TST-G |
| PRD-R | TST-H、TST-I、TST-R |
| PRD-S | TST-Q |
| PRD-T | TST-J、TST-K、TST-L |
| PRD-U | 还没有用例：由用户点名、靠人做（[ARD-P](../decision-history/skill-factory-decision-history.md#ard-p)） |
| PRD-V | TST-S |
| PRD-W | TST-A、TST-B、TST-AE、TST-AF；装好的副本：TST-I |
| PRD-X | TST-Y |
| PRD-Y | TST-AH |
| PRD-Z | TST-AI |

## 旧编号

2026-08-02 合并用的 77 个测试（T1.1 到 T5.2）和第一版的场景编号（SC、SE、SI、DA、WR、MT、CR、NC、QG、CI 开头）已经不用，旧文在 `git show 58d6a97:docs/features/skill-factory/test-plan/skill-factory-test-plan.md`。
别的文档提到 T3.4.1、T3.5.2、T3.5.3 时，指的是那一版里讲 bug 和 research 分支的用例；现在分别由 [research 的 test-plan](../features/research/test-plan/research-test-plan.md) 覆盖。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-07-23 | 第一版，从 2026-06 到 2026-07 的提交整理 |
| — | 2026-09-25 | Merged the companion document of the same type into this file; added frontmatter and the drift table |
| — | 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| — | 2026-12-12 | research 合并后，改掉讲旧分支的几行（find-unknowns 的 IMPL-F） |
| — | 2026-12-13 | 重写：用例改成现在能跑的 TST-A 到 TST-R，并写上实际结果（ARD-F） |
| — | 2026-12-14 | 脚本覆盖 `import-skills/`，TST-L 查位置和许可证（ARD-G）；重跑 TST-A 到 TST-H，结果按标准的写法记 |
| — | 2026-12-25 | 新增 TST-S：Claude Code 里 skill 带包名前缀（ARD-I） |
| — | 2026-12-25 | TST-H、TST-I、TST-R 和脚本四改到 plugin 和新脚本的安装方式；TST-S 写上结果 |
| — | 2026-12-25 | TST-A、TST-B 加查 `Spec:` 一行（ARD-J）；重跑 TST-A、TST-B、TST-G |
| — | 2026-12-25 | 重跑 TST-A：multi-model-team 移除后是 26 个 skill（ARD-L） |
| — | 2026-12-26 | 加 TST-T 到 TST-X：从删掉的两个 feature 搬来的手工用例（ARD-M） |
| — | 2026-12-26 | 加 TST-Y（图里没有「没有写」的分支，已跑）和 TST-Z（导入带危险指令的 skill，未跑）；对照表加 PRD-W、PRD-X；重跑 TST-A、B、E、G（tracker #156） |
| — | 2026-12-26 | TST-T 到 TST-X 第一次跑：三个通过，TST-W、TST-X 改清楚 skill 后重跑通过（tracker #159） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 加 TST-AA、TST-AB：更新导入的 skill；重跑 TST-A、TST-B |
| 0.2.1 | 2026-12-27 | TST-AB 跑过 |
| 0.3.0 | 2026-12-27 | 加 TST-AC：spec-write 的措辞检查，跑过一次 |
| 0.4.0 | 2026-12-27 | 加 TST-AD：prototype 选网页还是终端，跑过一次 |
| 0.4.1 | 2026-12-27 | 追溯表 PRD-U 一行跟上 ARD-P |
| 0.4.2 | 2026-12-27 | 用 `skill-builder` 现在的名字 |
| 0.5.0 | 2026-12-27 | 订正 能自动跑的：说法和出处、现在的实现对齐 |
| 0.6.0 | 2026-12-27 | 加 TST-AE：`CONVENTIONS.md` 在 git 里、有 Citing 一节、路径找得到；脚本四也比 `CONVENTIONS.md`，TST-I 改回未跑；追溯表 PRD-W 一行；重跑 TST-B（ARD-R） |
| 0.7.0 | 2026-12-27 | 加 TST-AF：skill 不靠 spec 也完整，跑过一次；追溯表 PRD-W 一行（ARD-S）。新写的一行超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.8.0 | 2026-12-27 | 加 TST-AG：新用户从 spec-write 开始，还没跑；追溯表 PRD-N 一行（SDD 的 ARD-EI）。新写的一行超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.8.1 | 2026-12-27 | TST-AG 跑过，通过，加一段记录 |
| 0.9.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.10.0 | 2026-12-27 | 加 TST-AH：离线开关（ARD-T） |
| 0.11.0 | 2026-12-28 | 脚本四改成比真正装着的那一版；TST-I 通过，TST-S 不通过（多一个不带前缀的 import-media）。按例外做（ARD-ED；这次改动是用户要求的） (one edit over the limit, agreed by the user: SDD ARD-ED) |
| 0.11.1 | 2026-12-28 | TST-S 去掉重复的一份以后重跑，通过 |
| 0.12.0 | 2026-12-28 | 加 TST-AI：新旧文件名；TST-N 改用新名字（issue #138） |
| 0.13.0 | 2026-12-28 | TST-AI、TST-N 跟上 DSGN-BV（issue #138） |
| 0.14.0 | 2026-12-28 | TST-N 跟上 bug 的 DSGN-H（issue #138） |
