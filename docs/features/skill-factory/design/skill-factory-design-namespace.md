---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# skill-factory — skill 的命名空间：包和前缀

本篇是 [skill-factory 设计](skill-factory-design.md) 的一个分篇（part）。
13 个必备章节只在入口文件里，本篇只回答一个问题：怎样一眼看出一个 skill 是谁写的、从哪里来，同时不让源文件绑在某一个 AI 工具上。
它落实的需求是 [PRD-V](../prd/skill-factory-prd.md)，决策是 [ARD-I](../decision-history/skill-factory-decision-history.md#ard-i)。

先说明五个词。

- **裸名**是 `SKILL.md` 里 `name` 字段的值，例如 `spec-write`。它和文件夹同名（[DSGN-L](skill-factory-design-why-and-anatomy.md)）。
- **包**是一组一起安装、共用一个前缀的 skill。
- **前缀**是工具加在裸名前面的包名，中间用冒号隔开，例如 `the-super-lab:spec-write`。
- **plugin** 是 Claude Code 的安装单位。一个 plugin 带着一组 skill，Claude Code 把 plugin 的名字当作这些 skill 的前缀。plugin 的**根**是它被安装时整个拷走的那个文件夹。
- **marketplace** 是一份清单文件，列出可以安装的 plugin，以及每个 plugin 从哪里取。

## 证据从哪里来

用户的话来自 2026-12-25 的会话 8613cccd。
Claude Code 的行为来自它的官方文档和同一天在本机做的五次试验。
两者都记在 `raw/research/2026-12-25-skill-namespace.md`，下文叫它“研究记录”。
walter-worker 一侧的做法来自它的 install-and-uninstall spec 和实现（walter-worker 的 pull request 129 和 134）。2026-12-25 时，这两个 pull request 都还没有合并。

## 用户要什么

用户想让 skill 的名字带上出处，原话是“这样的话我好区分哪些 skill 是我 create 的，哪些是 Claude 原生的”，以及“相当于是得有 Java 的那种 package name 一样的”。
这不是第一次提：2026-06 用户就要过“安装后名字带前缀”，后来前缀被去掉了（[另一个分篇的对照表](skill-factory-design-why-and-anatomy.md)）。
这一次用户把它归到 skill-factory 的通用性和扩展性里，并定了四点：

- 自己写的 skill 用 `the-super-lab:` 这个前缀。
- 个人用的 skill 用 `the-super-lab-personal:`。它单独安装，这一点是 walter-worker install-and-uninstall 的 PRD-M 定的，用户这次说保持。
- 导入的 skill 用原仓库的名字作前缀，现在是 `mattpocock-skills:`。
- 源文件、OpenCode 和 Cursor 里保持裸名。扩展先只为用户自己考虑。

## 规则

**DSGN-BD 裸名不变，包由所在目录决定。**
源文件里不写前缀：`name` 字段和文件夹名都还是裸名（PRD-F）。
一个 skill 属于哪个包，先看它所在的顶层目录。只有 `import-skills/` 里的 skill 才再看 `metadata` 里的 `source_url` 指向哪个仓库。
`skills/` 里的 `research` 和 `auto-tdd` 也带着 `mattpocock/skills` 的 `source_url`，因为它们合并过别人的内容。它们在 `skills/` 里，所以属于 `the-super-lab` 包。
这样同一份 `SKILL.md` 不用改，三个工具都能读（PRD-H、PRD-R）。

**DSGN-BE 五个包。**
下表是包名的唯一出处。加包、改包名都改这张表。

| 源目录 | 包名 | 里面是什么 | plugin 的根 | 怎么安装 |
|---|---|---|---|---|
| `skills/` | `the-super-lab` | 用户自己写的 skill | 仓库根 | 随 walter-worker 一起装 |
| `personal-skills/` | `the-super-lab-personal` | 用户个人用的 skill | `personal-skills/` | 用户要的时候才装 |
| `import-skills/` 里来自 `mattpocock/skills` 的 | `mattpocock-skills` | 别人写的、导入的 skill | `import-skills/` | 随 walter-worker 一起装（DSGN-BG） |
| `import-skills/` 里来自 `blader/humanizer` 的 | `blader-humanizer` | `humanizer` | `import-skills/` | 随 walter-worker 一起装 |
| `import-skills/` 里来自 `op7418/Humanizer-zh` 的 | `op7418-humanizer-zh` | `humanizer-zh` | `import-skills/` | 随 walter-worker 一起装 |

起名的默认办法有两条。
自己的包用本仓库的名字 `the-super-lab`。其中要单独安装的那部分，在包名后面再加一个说明用途的词，例如 `-personal`。
导入的包用原仓库的所有者和仓库名，全小写，用连字符连接，所以 `mattpocock/skills` 写成 `mattpocock-skills`。
默认办法得出的名字不合法、和已有的包相同，或者来源不是 GitHub 仓库时，另起一个名字，以表里写的为准。

导入的 skill 有的被改过，例如 `wayfinder`。前缀说明它从哪里来，不表示它和原仓库一字不差。改了什么可以看 git 历史，原作者和出处在 `metadata` 里（[DSGN-BB](skill-factory-design.md)）。

原仓库自己也发布了一个叫 `mattpocock-skills` 的 plugin（它的 `.claude-plugin/plugin.json`，2026-12-25 是 1.3.2 版），里面有这 4 个 skill 的原版。
本仓库的包和它同名，但内容不同。用户 2026-12-25 知道这一点后，仍然选了这个名字。后果见入口文件的 Risks and Mitigations。

plugin 的根不能随便选。一个 plugin 如果以仓库根为根，就一定会带上 `skills/` 里的全部 skill；清单里的 `skills` 字段只能再加目录，不能去掉这个目录（研究记录的试验四）。
所以只有 `the-super-lab` 以仓库根为根，其余的包以自己的目录为根。几个导入的包共用 `import-skills/`，各自列出自己的 skill 文件夹。

**DSGN-BF 每个工具怎么体现包。**

| 工具 | 包怎么体现 | skill 叫什么 |
|---|---|---|
| Claude Code | 每个包是一个 plugin，plugin 的名字就是包名 | `the-super-lab:spec-write`、`the-super-lab-personal:pic-to-txt`、`mattpocock-skills:wayfinder` |
| OpenCode | 不体现，所有 skill 都在 `~/.config/opencode/skills/<裸名>/`（[DSGN-AA](skill-factory-design-verify-upgrade.md)；入口文件的 QUES-H 已定） | 裸名 |
| Codex | 按会话列出的安装路径读 SKILL.md，个人包单独选装 | 裸名或客户端列出的限定名 |
| Cursor | 不体现，所有 skill 都在 `~/.cursor/skills/<裸名>/`（[DSGN-AA](skill-factory-design-verify-upgrade.md)） | 裸名 |

在 Claude Code 里裸名仍然能用。只要没有别的命令用同一个名字，用户输入 `/spec-write`，或者模型用裸名调用，都会找到带前缀的那个 skill（研究记录的试验二和试验五）。
Claude Code 的文档没有说 `name` 字段里可以写冒号，本仓库的命名规则（PRD-F）也只允许小写字母、数字和连字符，所以前缀不写进源文件。
OpenCode 和 Cursor 有没有别的办法表示前缀是 UNKNOWN，这次没有查。

**DSGN-BG skill 之间用裸名互相引用，不用路径跨包。**
`SKILL.md` 和文档里提到另一个 skill 时只写裸名，例如 `/spec-write`，不写前缀。带前缀的写法只在 Claude Code 里成立，写进去就破坏了 DSGN-BD。
现在没有脚本挡住带前缀的写法：`tools/check_skills.py` 的 `skill-ref` 检查只认 `/裸名`。这一条靠约定。

裸名在一台机器上必须只指向一个 skill。`check_skills.py` 的 `duplicate` 检查在查全部 skill 时保证三个目录里没有重名（提交前的钩子只查改到的 skill，不查这一项）。和 walter-worker 不重名这一点，由 test-plan 的 TST-Q 检查。

`the-super-lab` 和 `mattpocock-skills` 两个包互相调用：`spec-write` 调用 `wayfinder`，`wayfinder` 又调用 `research` 和 `spec-ticket`。
所以这两个包必须同时装着，办法是把它们都作为 walter-worker 这个 plugin 的依赖，一起安装、一起卸载。个人包可以调用它们，它们不能调用个人包，因为个人包不一定装了。

Claude Code 把每个 plugin 的根单独拷走，一个包里的文件读不到另一个包的文件。
所以一个 skill 不能用路径指向别的包里的文件。要用别的包里的内容时，写出那个 skill 的裸名和文件名，例如“`spec-organize` 的 `SPEC-STANDARD.md`”。
同一个包里跨 skill 的路径写成 `${CLAUDE_PLUGIN_ROOT}/<从包的根算起的路径>`，这是本仓库 pull request 30 的做法（PRD-W）。`check_skills.py` 查这样的路径存不存在，也查相对链接有没有指到 skill 文件夹外面（[DSGN-W](skill-factory-design-verify-upgrade.md)）。
`CONVENTIONS.md` 在仓库根，所以只有 `the-super-lab` 包带着它，这个包里的 skill 把它写成 `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`。另外四个包读不到它，要用的规则自己写一遍（[ARD-R](../decision-history/skill-factory-decision-history.md#ard-r)）。

Codex 从 SKILL.md 的真实路径（先解析符号链接）找包根。自有 skill 从所在目录上两级，个人和导入 skill 上一级。保留项目工作目录，逐条命令代入绝对路径。调用另一个 skill 时，Claude Code 用 Skill 工具，Codex 在原会话读目标的安装文件并执行，保留输入、确认和返回位置。缺必要工具或授权且没有规定的替代办法时，在该步停下说明。各入口的依赖和验证范围见仓库的 CLIENTS.md。

**DSGN-BH 加一个包要改三处。**

1. 把 skill 放进本仓库。新来源的导入 skill 仍然放在 `import-skills/`，不为它另建顶层目录。
2. 在 DSGN-BE 的表里加一行，写明包名、它包含哪些 skill 和 plugin 的根。
3. 在 walter-worker 的 marketplace 里加一个 plugin，根是 `import-skills/`，并列出这个包的 skill 文件夹。

以 `import-skills/` 为根的 plugin 可以逐个列出自己的 skill 文件夹（研究记录的试验三），所以三个导入包可以共用这一个目录。
两个来源有同名的 skill 时不能都导入，因为裸名只能指向一个。这种情况还没有遇到，遇到时由用户决定导入哪一个。
这套做法只为用户自己设计。别人往里加自己的包、两个人的包名相撞怎么办，都不在范围内（用户 2026-12-25）。

**DSGN-BI 包名定了就不轻易改。**
包名一旦用起来，就会出现在调用记录、笔记和别的仓库的清单里。改包名会让这些地方全部失效，所以改包名要先有一条新的决策，并在同一次改动里找出所有写着旧名字的地方。

## 现在做到哪里

| 规则 | 2026-12-25 的状态 |
|---|---|
| DSGN-BD 源文件用裸名 | 做到，由 `check_skills.py` 检查 |
| DSGN-BE、DSGN-BF 在 Claude Code 里带前缀 | 做到：三处改动已合并，用户的机器已从旧安装迁移（test-plan 的 TST-S） |
| DSGN-BE 两个 humanizer 包 | 做到（2026-12-27）：更新 `walter-worker` 时它们自动装上，新会话里名字正确 |
| DSGN-BE 个人包单独安装 | 做到：它不是 `walter-worker` 的依赖，要另外运行一次安装 |
| DSGN-BF OpenCode 和 Cursor 用裸名 | 做到 |
| DSGN-BG 互相引用用裸名 | 现有的文件都这样写，靠约定，没有脚本挡住带前缀的写法 |
| DSGN-BG 不用路径跨包 | 做到：4 处路径已改成写裸名和文件名，`check_skills.py` 按包的根检查（提交 `18ba336`） |
| DSGN-BG 两个包一起安装 | 做到：两个包都是 `walter-worker` 这个 plugin 的依赖 |

要做的事写在 [impl-plan](../impl-plan/skill-factory-impl-plan.md) 的 IMPL-G，验收是 [test-plan](../test-plan/skill-factory-test-plan.md) 的 TST-S。

## 没有选的做法

| 做法 | 为什么不选 |
|---|---|
| 在 `name` 字段里直接写 `the-super-lab:spec-write` | Claude Code 的文档没有说可以；和“名字等于文件夹名”（PRD-F）冲突；另外两个工具读不了 |
| 给名字加连字符前缀，例如 `the-super-lab-spec-write` | 26 个 skill 都要改名、改文件夹，所有互相引用也要改。用户 2026-12-25 选了保持裸名 |
| 三个目录共用 `the-super-lab:` 一个前缀 | 从名字上分不出哪些是别人写的；个人 skill 也没法单独安装 |
| 导入的叫 `the-super-lab-import:` 或 `the-super-lab-mattpocock:` | 用户 2026-12-25 两次都选了原仓库的名字，来源更直观。后一个名字是为了避开和原作者的 plugin 同名提出的 |
| 导入的包以仓库根为根，这样它的 skill 还能用路径读到 `skills/` 里的文件 | 自己写的 13 个 skill 会同时出现在 `mattpocock-skills:` 下面（研究记录的试验四） |
| OpenCode 里按包分目录 | 在 OpenCode 里看不出区别，只改变磁盘上的摆放，还要改安装脚本。用户 2026-12-25 决定不分 |
| 在本仓库再放一份 marketplace | walter-worker 已经定了只用一个 marketplace（它的 install-and-uninstall ARD-H）。再放一份，就要让两份清单一直保持一致 |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-25 | 初版：三个包和它们的前缀，每个工具怎么体现，互相引用用裸名、不用路径跨包，加一个包要改哪里（ARD-I） |
| — | 2026-12-25 | DSGN-BF：OpenCode 里不按包分目录，QUES-H 已定 |
| — | 2026-12-25 | “现在做到哪里”一表更新到三处改动合并以后 |
| — | 2026-12-26 | DSGN-BG 引用新的 PRD-W，写明由哪个脚本查 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-BE 加两个包：`blader-humanizer` 和 `op7418-humanizer-zh` |
| 0.2.1 | 2026-12-27 | 两个 humanizer 包已经能装 |
| 0.2.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.3 | 2026-12-27 | `import-skills/` 现在由三个导入包共用 |
| 0.2.4 | 2026-12-27 | DSGN-BF 的两个安装位置注明 DSGN-AA，DSGN-BG 的路径检查注明 DSGN-W（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.3.0 | 2026-12-27 | DSGN-BG：只有 `the-super-lab` 包带着 `CONVENTIONS.md`，另外四个包要用的规则自己写一遍（ARD-R） |
