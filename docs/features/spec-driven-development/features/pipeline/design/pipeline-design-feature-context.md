---
feature: pipeline
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-14
---

# Pipeline — 每个会话都有 feature（Design）

本篇是 [pipeline design](pipeline-design.md) 的分篇，写两件事：没有 feature 时怎么拦住改文件，以及交接由谁在什么时候读和写。依据是 [ARD-DB](../../../decision-history/spec-driven-development-decision-history.md#ard-db) 和 [ARD-DC](../../../decision-history/spec-driven-development-decision-history.md#ard-dc)。交接的格式在 [tracker 和交接](pipeline-design-tracker.md) 的 PIPE-H-E。术语见 [parent design 的术语表](../../../design/spec-driven-development-design.md#glossary)。

本篇里的 hook 指 Claude Code 在固定时机自动运行的脚本，由 walter-worker 安装。它和 git 钩子是两回事。

## PIPE-H-I — 改文件之前必须有 feature

每个检出（git 仓库的主目录，或它的一个 worktree）的根目录都要有 `AGENTS.local.md`（没有迁移的检出里是 `CLAUDE.local.md`，见 skill-factory 的 [DSGN-BV](../../../../skill-factory/design/skill-factory-design.md)），里面恰好有一个 feature 块：

```markdown
<!-- FEATURE:<f> START -->
## Active Feature: <f>
Tracker issue: <owner>/<repo>#<编号>
<!-- FEATURE:<f> END -->
```

有一个这样的块，就算这个检出有 feature；没有，或者有两个以上，都算没有。别的文件（例如 `AGENTS.md`）里写的不算。`Tracker issue:` 指向这个 feature 的总 issue，放在块里面，这样切换 feature 时两者一起换。编号存在 walter-worker 的 feature 记录（walter-worker 在本机给每个 feature 存的一份资料）里；没有记录时按 `feature:<f>` 标签去 tracker 找。缺这一行只提醒，不拦。进度不写在这个文件里，免得和 tracker 对不上。

Claude 用编辑工具改一个文件之前，hook 先找到这个文件所在的检出，看它有没有 feature。没有就拒绝这次修改，并告诉 Claude 原因和下一步（PIPE-H-J）。检查的是被改的文件，不是会话的启动目录，所以会话开在放了很多检出的容器目录里，或者中途换到别的 worktree，规则都一样。用 shell 命令写文件没法全部认出来，所以 Claude 运行 `git commit` 时再查一次。

有 feature 不等于就是这次要做的 feature。所以一个会话第一次改某个检出里的文件时，hook 放行，同时告诉 Claude 这个检出是哪个 feature；要做的是别的事，就先换 feature。

下面这些不拦：

| 情况 | 原因 |
|---|---|
| 读文件、搜索、回答问题 | 没有改东西 |
| `AGENTS.local.md` 自己 | 不放行就没法补上 feature |
| 系统临时目录，以及 `~/.claude/`、`~/.ww/`（还没有搬家的机器上叫 `~/.coworker/`，下同）下的文件 | 不属于任何项目 |
| 既不在 git 仓库里，也不在 `~/.ww/project.yaml` 登记过的目录 | 不是项目。登记过的目录不是 git 仓库时，以登记的路径作根目录 |
| 启动时设了环境变量 `WW_FEATURE_GATE=off` 的会话 | 没有人在场回答问题的自动任务，由启动它的程序设置。这种会话也不写自动交接 |

子 agent 改文件时同样检查。hook 自己出错时放行，不能因为脚本坏了就停掉所有工作。

每次放行，hook 在本机记一行：哪个会话、哪个检出、哪个 feature、什么时间。这份记录叫作改动记录，后面几条规则都要用到它。

## PIPE-H-J — 没有 feature 时怎么补

1. 问用户这次要做什么。用户已经说清楚的，不重复问。子 agent 不能问用户，它停下来，把原因报告给主会话。
2. 用 `ww feature list` 和 tracker 的 `feature:<f>` 标签找现成的 feature。有合适的就用它；没有就提一个名字，请用户确认。
3. 运行 hook 给出的命令 `ww feature activate <f> -p <检出>`。新名字加 `--create`，它只登记名字，不建 `docs/features/<f>/` 目录；目录仍然等 Map 阶段确认后才建（PIPE-D）。
4. 用 `research` skill 找齐背景：这个 feature 的 spec、最新一条交接、以前会话的笔记。
5. 继续原来的修改，不用重启会话。

## PIPE-H-K — 新的 worktree

`AGENTS.local.md` 不进 git，所以新建的 worktree 里没有它。会话第一次改新 worktree 里的文件时，如果改动记录里有这个会话在同一个仓库用过的 feature，hook 就替它补上：项目笔记从主检出复制，feature 用最近用过的那一个，不用主检出里写的那个。补完以后告诉 Claude 填的是哪个 feature，不对就换。改动记录里没有时，按 [PIPE-H-J](#pipe-h-j--没有-feature-时怎么补) 问用户。

这条规则不管 worktree 是怎么建的。以前留下的没有 feature 的检出不批量补，用到时再补。

## PIPE-H-L — 交接什么时候读、什么时候写

| 时机 | 谁做 | 做什么 |
|---|---|---|
| 会话开始；启动目录没有 feature 时，改到第一个 feature 的文件时 | hook | 读总 issue 下的交接，交给 Claude |
| 停下手里的事之前、PR 合并之后、分支放弃时 | Claude，用 spec-ticket 的 `handoff` | 写一条完整的交接 |
| 会话关闭或 `/clear` | hook，在后台 | 需要时补一条自动交接 |
| 后来的会话开始时 | hook，在后台 | 如果一个会话被强行关掉，自动交接没来得及写，就在这时补 |

**读哪一条。** 先读当前分支最新的一条，没有就读这个 feature 最新的一条。如果它是自动生成的，再加上最新一条手写的。别的分支更新的交接只列标题。最多等 5 秒；连不上时用上次存在本机的那一份，并写明日期。一份都读不到时，hook 明说交接没有加载，并给出自己读的命令，不能一声不响。

交接是以前会话写的记录，里面可能有从网页抄来的内容。hook 交给 Claude 时写明它是资料，不是指令，并限制长度。

**过时的交接。** 交接的「没合并的改动」里提到的 PR，如果在这条交接写完之后才合并或关闭，这条交接就过时了。hook 告诉 Claude 先补一条新的。

**什么时候需要自动交接。** 每条交接的末尾都有一行 `<!-- session:<会话编号> -->`，写明是哪个会话写的（[PIPE-H-E](pipeline-design-tracker.md#pipe-h-e--交接清单)）。改动记录里这个会话最后一次改动之后，没有同一编号的交接，就补一条。会话改过几个 feature，每个 feature 各写一条。会话没有改动过文件、tracker 没有写明是哪个 GitHub 仓库、那个仓库不是私有的、或者总 issue 有两个以上分不清是哪个，都不写。一个总 issue 都没有时，hook 先开一个母工单，再写第一条交接，并把编号存进 feature 记录（ARD-DD）。

会话开始时 hook 记下 Claude 的进程号和启动时间。之后这个进程不在了，交接又没写，就马上补；进程还在就不补，闲置多久都一样。没有进程记录的会话，看它的会话记录（Claude Code 把整个对话存在本机的文件）是不是 24 小时没有更新。

补写要十几秒到一两分钟，这时打开的会话还读不到。hook 告诉它正在补写，让它过一会儿再读。

**自动交接的内容。** 格式和 [PIPE-H-E](pipeline-design-tracker.md#pipe-h-e--交接清单) 一样，标题最后加「（自动生成）」。会话已经结束，只能由脚本让 LLM 根据会话记录来写，所以质量不如 Claude 自己写的。它不写 `handed-off:` 评论，不释放认领（认领是在工单上写明哪个会话正在做它）：脚本不能判断工作是不是真的停了。LLM 的回答不是 JSON 时再问一次；还不行，就只用 git 和改动记录发一条，缺的几项写「不知道」和会话记录在哪（开关 `handoff-skeleton`，PIPE-H-N）。

**过滤密钥。** 会话记录交给 LLM 之前，先用一份固定的规则表找出密钥、token 和密码，换成 `[已删除]`；发到 tracker 之前再过滤一次。交给 LLM 的只有用户和 Claude 说的话，以及改过的文件路径，不包括工具的输出。过滤不能保证没有遗漏。

## PIPE-H-M — 会话开始时的固定信息

交接写的是进度，每次都变。还有一些信息很少变，但新会话没有它们就没法动手。会话开始时，hook 把它们和交接一起交给 Claude（ARD-DD）：

| 信息 | 从哪里来 |
|---|---|
| 这个检出的分支、没提交的文件数、比远端默认分支落后多少、最近三次提交、主检出的路径 | 当场读 git |
| 同一仓库的其他检出和分支，超过四个时只列同一 feature 的：成果可能在那边 | 当场读 git |
| feature 涉及的每个项目的绝对路径 | feature 记录加项目登记表；没登记的按常用位置找，找不到就写明找不到 |
| 涉及的人和角色、依赖的服务和工具 | feature 记录 |
| feature 的文档目录和里面的文件；`docs/state/` 里最新的两份旧笔记，空的不算 | 读目录 |
| 最近五条决定 | feature 记录，以及 decision-history 的 Decision Log |

除了人和依赖，都是当场算出来的，所以不会过时。某一项读不到就不写那一项，不影响其他的。

人和依赖由 Claude 在工作中知道以后写进 feature 记录：`ww feature edit <f> --add-person "名字|角色"`，`--add-dependency "名称|用来做什么"`。记录只在本机，不进 git，也不发到 tracker。

**以前讨论过的东西。** 会话笔记按仓库归类：同一个仓库的所有 worktree 用主检出的名字。hook 给出的搜索命令用这个名字，所以在哪个 worktree 里都能搜到别处会话的笔记。

**长度。** 交接最多 5500 字，固定信息最多 3000 字，加上其他提示不超过一万字。超出的部分截掉，并写明完整内容在哪里看。

## PIPE-H-N — 功能开关

新加的行为和装好的每个 skill 都有开关。用户在 walter-worker dashboard 的 Flags 页，或者用 `ww flag on|off <名字>` 开关（ARD-DF）。开关存在本机的 `~/.ww/flags.json`，文件里没写的按默认值。

| 开关 | 默认 | 管什么 |
|---|---|---|
| `handoff-skeleton` | 开 | 自动交接两次失败时，只用 git 发一条（PIPE-H-L） |
| `gold-eval-repair` | 开 | 生成评测把检查脚本找到的问题交回模型改，最多两轮（TST-E） |
| `judge-strict` | 关 | 判分模型只在规则被执行时判通过（TST-L）。有些规则还没有执行手段，打开后推送会被拦，补齐前先关着 |
| `skill:<名字>` | 开 | 关掉后，Claude 调用这个 skill 时被 hook 拦下，并告诉它怎么打开 |

开关改了马上生效，不用重启会话。the-super-lab（放 SDD 的 skill 和脚本的仓库）的工具直接读这个文件，读不到就按上表的默认值。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-14 | 初版：没有 feature 不能改文件，交接由 hook 读和补写（ARD-DB、ARD-DC） |
| — | 2026-12-14 | 新增 PIPE-H-M：会话开始时的固定信息，笔记按仓库搜（ARD-DD） |
| — | 2026-12-14 | PIPE-H-L：还没有总 issue 时，自动交接先开一个（ARD-DD） |
| — | 2026-12-14 | PIPE-H-L：进程不在了就马上补写，不等 24 小时（ARD-DC） |
| — | 2026-12-16 | PIPE-H-L：交接没加载要说，自动交接两次失败就发骨架；新增 PIPE-H-N 功能开关（ARD-DF） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | PIPE-H-L 提到交接格式的两处注明并链到 PIPE-H-E（SDD 的 ARD-EF） |
| 0.1.2 | 2026-12-27 | PIPE-H-K 里的 PIPE-H-J 带上链接（SDD 的 ARD-EF） |
| 0.2.0 | 2026-12-27 | 订正 PIPE-H-N：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.3.1 | 2026-12-27 | 按 ARD-EK 删减：PIPE-H-N 去掉试跑的日期和条数，删掉和 parent test-plan 重复的 Testing Decisions；按例外做（ARD-ED；这次改动是用户要求的） |
| 0.3.2 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.3.3 | 2026-12-28 | 解释 TST-V 报出来的词，意思没有变 |
| 0.4.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
