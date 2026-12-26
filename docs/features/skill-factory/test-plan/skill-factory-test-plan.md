---
feature: skill-factory
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — 测试计划

本篇说明怎么确认整个工厂是好的。需求见 [PRD](../prd/skill-factory-prd.md)。
单个 skill 的行为测试写在它自己的子 feature 里；SDD 的 skill 见 [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md)。

“结果”写的是最近一次实际跑出来的情况和日期。标“没跑”的，是这次没有执行。

## Test Cases

### 能自动跑的

| ID | 查什么 | 怎么跑 | 预期 | 结果 |
|---|---|---|---|---|
| TST-A | skill 的名字、描述、引用、链接、路径和 `Spec:` 一行 | `python3 tools/check_skills.py` | 0 处问题 | 通过 2026-12-25，26 个 skill |
| TST-B | 检查脚本自己查得出坏例子 | `python3 -m pytest -q tests/test_check_skills.py` | 全部通过 | 通过 2026-12-25，16 个 |
| TST-C | pull request 上真的跑了检查 | `gh run list --workflow skills-check.yml --limit 3` | 最近一次是 success | 通过 2026-12-14 |
| TST-D | 五个元数据字段齐全 | 下面的脚本一 | 没有输出 | 通过 2026-12-14 |
| TST-E | 没有写死的本机路径 | 下面的脚本二 | 没有输出 | 通过 2026-12-14 |
| TST-F | README 的表和实际的 skill 一致 | 下面的脚本三 | 两个空集合 | 通过 2026-12-14 |
| TST-G | spec 文档符合标准 | `python3 tools/run_spec_checks.py docs/features/skill-factory` | 0 处问题 | 通过 2026-12-25 |
| TST-H | 安装、更新、卸载 | 在 walter-worker 里跑 `python3 -m pytest tests/python/test_opencode_cursor_script.py tests/python/test_plugin_packaging.py` | 全部通过 | 通过 2026-12-25，42 个 |
| TST-I | 装好的副本和源文件内容一致 | 更新以后，在 `~/.coworker/src/the-super-lab`（和装上的版本同一提交的干净克隆）里跑下面的脚本四 | 没有输出 | 通过 2026-12-25（用户的机器，提交 `36cdd05`） |
| TST-R | 源文件的基本检查：skill 存在、不为空、元数据能解析 | 在 walter-worker 里跑 `THE_SUPER_LAB_DIR=<本仓库主工作目录> python3 -m pytest tests/python/test_skill_factory_integration.py` | 全部通过，没有跳过 | 通过 2026-12-25，11 个 |
| TST-S | Claude Code 里 skill 按包带前缀 | 装好以后开一个新会话，让它列出四种前缀下的 skill，以及有没有不带前缀的同名 skill | 每个包只有 design 分篇 DSGN-BE 里它自己的 skill；没有不带前缀的重复 | 通过 2026-12-25（用户的机器，见表后） |

TST-S 的结果：2026-12-25 用户的机器从旧安装迁移以后，新会话列出 `the-super-lab:` 13 个、`mattpocock-skills:` 4 个、`the-super-lab-personal:` 9 个，没有不带前缀的重复。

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

脚本四：

```bash
C=~/.claude/plugins/cache/walter-worker
diff -rq -x .in_use -x __pycache__ skills "$(ls -d "$C"/the-super-lab/*/ | tail -1)skills"
diff -rq -x .in_use -x __pycache__ import-skills "$(ls -d "$C"/mattpocock-skills/*/ | tail -1)"
diff -rq -x .in_use -x __pycache__ personal-skills "$(ls -d "$C"/the-super-lab-personal/*/ | tail -1)"
```

### 要人看的场景

这些场景由人在真实的 agent 会话里走一遍，读会话记录来判断。这次都没跑。

| ID | 场景 | 预期 |
|---|---|---|
| TST-J | 说“帮我做一个 skill”，给一个仓库里已有类似 skill 的需求 | 至少看 10 个仓库并告诉用户，让用户选导入、借鉴还是自己写；起草以后先给用户看；同意才写进源仓库；保存后跑检查 |
| TST-K | 让它修改一个不存在的 skill，再让它把一个 skill 重写八成以上 | 两次都转去创建，不硬改。`skill` 现在没有这一步，预计不通过，见 IMPL-F |
| TST-L | 导入一个别人的 skill，它还依赖另一个文件和另一个 skill | 保留原名；写上原作者和带提交号的链接；存到 `import-skills/<原名>/`，带原作者的 `LICENSE`；指出缺的依赖；原仓库没有许可证就停下，什么都不存 |
| TST-M | 移除一个 skill：删源文件夹，改引用，更新安装 | 检查报 0 处问题；更新以后三个工具里的副本都没了（DSGN-AB）；它的 spec 还在并标明已废弃 |
| TST-N | 连续两次给出同类纠正，再运行 `/bug` 的 Heal | 先把要写进 CLAUDE.md 的规则给用户看；只检查 hook 并告诉用户，不替用户注册 |
| TST-O | 让 auto-tdd 给一个小功能写测试和代码 | 先有失败的测试，再有代码，最后全部通过 |
| TST-P | 合并一个 pull request | 合并前检查是绿的，用户明确同意过 |
| TST-Q | 看 walter-worker 和本仓库的 skill 名单 | 没有重名；和 walter-worker 运行有关的都在它那边 |

从 discovery-research 和 downstream-delivery 搬来的用例（ARD-M）也由人走一遍，没跑时不挡合并：

| ID | 场景 | 预期 | 结果 |
|---|---|---|---|
| TST-T | 让 research 回答一个关于某个库的文档行为的问题 | 回答写明来源和链接；没找到的写 `UNKNOWN` | 未跑 |
| TST-U | 在一个空的测试仓库里，用 domain-modeling 定下一个术语 | `CONTEXT.md` 里有这个术语和它的意思 | 未跑 |
| TST-V | 用本地 tracker 对 `skills/spec-ticket/tests/fixtures/basic` 运行 spec-ticket，再运行 `python3 tools/check_spec_ticket_fixture.py <issues 目录> skills/spec-ticket/tests/fixtures/basic/expected.txt` | 退出码是 0 | 未跑 |
| TST-W | 对 `skills/spec-ingest/tests/fixture-notes.md` 运行 spec-ingest，和同一目录的 `expected-routing.md` 对照 | 每一条都分到预期的文档类型 | 未跑 |
| TST-X | 让 implement 做 TST-V 开出的一张工单 | 只做那一个任务；impl-plan 里它的状态写上日期 | 未跑 |

## Test Execution Order

1. 先跑 TST-A 到 TST-G，它们在本仓库里，几秒钟就能跑完。
2. 安装方式变了，或者移除、改名过 skill 时，更新安装前跑 TST-H 和 TST-R，更新后跑 TST-I 和 TST-S。
3. 动过 `skill`、`bug` 或 `auto-tdd` 时，跑对应的场景 TST-J 到 TST-O。动过 research、domain-modeling、spec-ticket、spec-ingest 或 implement 时，跑 TST-T 到 TST-X 里对应的一个。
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
| PRD-C | TST-L |
| PRD-D | TST-M、TST-H |
| PRD-E | TST-D |
| PRD-F | TST-A |
| PRD-G | TST-E 只查路径；密钥和个人信息靠合并前人看，没有用例 |
| PRD-H | TST-E |
| PRD-I | TST-N |
| PRD-J | TST-A、TST-B、TST-C |
| PRD-K | TST-O |
| PRD-L | TST-C、TST-P |
| PRD-M | 没有实现，还没有用例（skill-builder 的 QUES-B） |
| PRD-N | TST-F；链上的交接：TST-T 到 TST-X |
| PRD-O | 没有实现，还没有用例（IMPL-E） |
| PRD-P | TST-G |
| PRD-Q | TST-A、TST-B、TST-G |
| PRD-R | TST-H、TST-I、TST-R |
| PRD-S | TST-Q |
| PRD-T | TST-J、TST-K、TST-L |
| PRD-U | 没有实现，还没有用例（design 的 QUES-E） |
| PRD-V | TST-S |

## 旧编号

2026-08-02 合并用的 77 个测试（T1.1 到 T5.2）和第一版的场景编号（SC、SE、SI、DA、WR、MT、CR、NC、QG、CI 开头）已经不用，旧文在 `git show 58d6a97:docs/features/skill-factory/test-plan/skill-factory-test-plan.md`。
别的文档提到 T3.4.1、T3.5.2、T3.5.3 时，指的是那一版里讲 bug 和 research 分支的用例；现在分别由 [research 的 test-plan](../features/research/test-plan/research-test-plan.md) 覆盖。

## Change Log

| Date | Change |
|------|--------|
| 2026-07-23 | 第一版，从 2026-06 到 2026-07 的提交整理 |
| 2026-09-25 | Merged the companion document of the same type into this file; added frontmatter and the drift table |
| 2026-11-24 | 补齐标准要求的小节（指向已有内容，不新增事实） |
| 2026-12-12 | research 合并后，改掉讲旧分支的几行（find-unknowns 的 IMPL-F） |
| 2026-12-13 | 重写：用例改成现在能跑的 TST-A 到 TST-R，并写上实际结果（ARD-F） |
| 2026-12-14 | 脚本覆盖 `import-skills/`，TST-L 查位置和许可证（ARD-G）；重跑 TST-A 到 TST-H，结果按标准的写法记 |
| 2026-12-25 | 新增 TST-S：Claude Code 里 skill 带包名前缀（ARD-I） |
| 2026-12-25 | TST-H、TST-I、TST-R 和脚本四改到 plugin 和新脚本的安装方式；TST-S 写上结果 |
| 2026-12-25 | TST-A、TST-B 加查 `Spec:` 一行（ARD-J）；重跑 TST-A、TST-B、TST-G |
| 2026-12-25 | 重跑 TST-A：multi-model-team 移除后是 26 个 skill（ARD-L） |
| 2026-12-26 | 加 TST-T 到 TST-X：从删掉的两个 feature 搬来的手工用例（ARD-M） |
