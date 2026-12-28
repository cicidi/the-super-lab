---
feature: tmux-status-bar
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# tmux-status-bar — tmux 状态栏显示项目上下文

本篇说明 `tmux-status-bar` 这个 skill 现在怎么工作。
源文件：`personal-skills/tmux-status-bar/SKILL.md`（commit 5cc3d4b 加入，c2b3f22 把 initiative 改称 feature，2026-11-24 改成单行路径版，见 ARD-M）。

## Problem Statement

从 8 月 1 日起，用户只要状态栏显示当前文件夹路径（PRD-K）。本机配置已经改了，旧版 SKILL.md 却仍是五字段版。
照旧版执行会不备份、不询问就覆盖 `~/.tmux.conf`（PRD-L）。本 skill 要能原样重建本机现行的状态栏（ARD-M）。

## Solution

一个 personal skill，分四步：在临时目录生成新文件，备份，给用户看 diff，确认后写入并重新加载（PRD-H、ARD-M）。
脚本每次刷新时输出当前窗格的路径，tmux 把它放在状态栏右侧。

## User Stories

- 作为开发者，我说"customize tmux"，agent 先备份、给我看 diff，我确认后才把状态栏配好。
- 作为开发者，配完后看不到输出时，我按 SKILL.md 的 Fallback 一节逐项检查。

## Implementation Decisions

skill 有 SKILL.md 和 `propose.sh`。后者把两个拟用的文件写到临时目录，样式照本机现行文件（ARD-M）；没有安装步骤。
以前由 agent 按文字描述手工替换旧段落。2026-12-26 用本机的配置试了一次，这样做会删掉别的程序写在段落里的行，所以改成脚本。
`status_info.sh` 只用 POSIX sh 和 tmux，不调用 git 和 ww 命令，也不读 feature（ARD-M）。

## Design

**DSGN-A 触发。** 用户说"customize tmux""tmux bar""tmux status"等短语时使用（PRD-H）。通用 tmux 配置、插件安装和非 tmux 的终端提示符（例如 zsh 提示符）不用本 skill。

**DSGN-B 右侧路径脚本。** tmux 把当前窗格路径作为参数传给 `status_info.sh`（PRD-K）。脚本不自己去问 tmux，因为同时连着两个会话时，`tmux display-message` 给的是最近用过的那个会话的路径，另一条状态栏就会显示错的路径。家目录本身显示成 `~`；路径以家目录开头时，开头这一段换成 `~`；取不到路径时输出 `~`（ARD-M）。

**DSGN-C 状态栏样式。** 单行，底色 `#102D46`（Benjamin Blue 的 Deep Ocean），文字 `#EAE7DD`（ARD-M）。
右侧是黄色 📂 加白色路径，长度上限 200。

**DSGN-D 左侧和窗口列表。** 左侧是黄色会话名加绿色 `●`。当前窗口黄底深字加粗，其他窗口灰蓝字（ARD-M）。
消息和活动窗格的边框也用黄色 `#F2C94C`。

**DSGN-E 先备份。** 写任何文件前，把 `~/.tmux.conf` 和 `status_info.sh` 复制成带时间戳的副本。
副本名形如 `~/.tmux.conf.bak-YYYYmmdd-HHMMSS`（PRD-L、ARD-M）。

**DSGN-F 先给用户看 diff。** 新文件先写到临时目录，再用 `diff -u` 和现有文件对比（PRD-L）。
如果 conf 的 diff 去掉了状态栏设置以外的行，而这些行在后面又没有再出现，就什么都不写，告诉用户是哪些行，然后停下。
用户说"是"才写入；两份 diff 都为空就说明已是最新，直接结束（ARD-M）。

**DSGN-G 只替换状态栏的设置。** 新段落会设置一批选项，`propose.sh` 只换掉旧文件里设置这些选项的行，不管它们在哪里（ARD-M）。
别的程序写在中间的行、加在状态栏后面的内容（`set -ag status-right`），以及 tmux-continuum 自动保存会话的调用都留着；`status-keys`、`status-position` 这类新段落不设的选项也不动。
没有旧设置时，新段落放在第一行加载插件的命令之前；没有插件就放在末尾。再跑一次，结果不变。
真彩色、鼠标、插件等其他行一律不动；写完用 `tmux source-file` 重新加载。

**DSGN-I 让位给 walter-worker。** `~/.tmux.conf` 里有 walter-worker 的段落时，状态栏由它设置，样式相同；本 skill 什么都不写，告诉用户后停下。否则两份设置并存，后读的会盖掉 walter-worker 的。

**DSGN-H 不再显示的字段。** 项目名（PRD-A）、分支（PRD-B）、git 状态（PRD-C）、feature（PRD-D）、创建时间（PRD-E）、字段名（PRD-F）、深灰底（PRD-G）都已去掉。
worktree（PRD-I）和 AI 会话信息（PRD-J）也不加。依据是用户最新的要求 PRD-K（ARD-C、ARD-M）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/tmux-status-bar/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Step 1 和 Step 2：写出拟用的文件，备份

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：设置或恢复状态栏"])
  tmp[["Step 1：运行 propose.sh，<br/>输出到临时目录（mktemp -d），<br/>不写到真实路径"]]
  hasConf{"~/.tmux.conf 存在吗？"}
  alone["拟用的文件里<br/>只有状态栏这一段"]
  ww{"文件里有 walter-worker<br/>的段落吗？"}
  leave(["停止：什么都不写；告诉用户<br/>状态栏由 walter-worker 设置，<br/>用 ww setup 更新"])
  old{"有哪一行设置了<br/>新段落里的选项吗？"}
  swap["去掉这些行，把新段落放在第一行原来的位置；<br/>其他行原样保留，continuum 的<br/>自动保存调用搬进新段落"]
  plugin{"有加载插件的行吗？"}
  before["把新段落放在第一行加载插件的命令之前"]
  atEnd["把新段落放到文件末尾"]
  bak["Step 2：把两个现有的文件各复制一份，<br/>名字后面加 .bak-TS（TS 是日期和时间）"]
  tell["把备份的路径告诉用户"]
  next(["转到：Step 3 和 Step 4"])
  start --> tmp
  tmp --> hasConf
  hasConf -->|"否"| alone
  hasConf -->|"是"| ww
  ww -->|"是"| leave
  ww -->|"否"| old
  old -->|"是"| swap
  old -->|"否"| plugin
  plugin -->|"是"| before
  plugin -->|"否"| atEnd
  alone --> bak
  swap --> bak
  before --> bak
  atEnd --> bak
  bak --> tell
  tell --> next
```

### Step 3 和 Step 4：给用户看 diff，写入并重新加载

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 3 和 Step 4"])
  show["Step 3：对两个文件各运行 diff -u，<br/>把两份 diff（或新文件）给用户看"]
  only{"conf 的 diff 里去掉的行，<br/>都是状态栏的设置，<br/>或者在后面又出现吗？"}
  empty{"两份 diff 都是空的吗？"}
  upToDate(["停止：告诉用户状态栏已经是最新的"])
  ask[/"问：Apply these changes?"/]
  yes{"用户说 yes 了吗？"}
  nothing(["停止：什么都不改"])
  write["Step 4：建好 ~/.tmux/scripts，把脚本<br/>复制进去并设为可执行，<br/>把 conf 复制为 ~/.tmux.conf"]
  reload[["运行 tmux source-file ~/.tmux.conf"]]
  done(["结束：状态栏设置好了"])
  others(["停止：什么都不写，<br/>告诉用户还碰到了哪些行"])
  start --> show
  show --> only
  only -->|"是"| empty
  only -->|"否"| others
  empty -->|"是"| upToDate
  empty -->|"否"| ask
  ask --> yes
  yes -->|"是"| write
  yes -->|"否"| nothing
  write --> reload
  reload --> done
```

### Undo：撤销

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：需要撤销这次改动"])
  back["把 .bak-TS 文件复制回去"]
  reload[["再运行一次 tmux source-file"]]
  done(["结束"])
  start --> back
  back --> reload
  reload --> done
```

### Fallback：出问题时的检查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：状态栏右边什么都不显示，<br/>或者只显示 ~"])
  c1["检查：tmux display-message -p -F 加<br/>pane_current_path 能返回一个路径"]
  c2["检查：脚本有执行权限"]
  c3["检查：status-right-length 是 200"]
  which{"把三项的结果告诉用户；<br/>哪一项不对？"}
  noPath(["停止：问题在 tmux，<br/>不在这两个文件里；什么都不改"])
  askX[/"问用户要不要给脚本加上执行权限"/]
  yesX{"用户说 yes 了吗？"}
  addX["运行 chmod +x"]
  same(["停止：什么都不改"])
  again(["转到：Step 1 和 Step 2，重新做一遍"])
  unknown(["停止：告诉用户没有找到原因"])
  done(["结束"])
  start --> c1
  c1 --> c2
  c2 --> c3
  c3 --> which
  which -->|"取不到路径"| noPath
  which -->|"没有执行权限"| askX
  which -->|"长度不是 200"| again
  which -->|"三项都对"| unknown
  askX --> yesX
  yesX -->|"是"| addX
  yesX -->|"否"| same
  addX --> done
```

### 拟用的 status_info.sh 打印什么

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：tmux 为状态栏右边<br/>运行 status_info.sh"])
  get["读第一个参数：tmux 传来的<br/>pane_current_path"]
  none{"路径是空的吗？"}
  tilde(["结束：打印 ~"])
  isHome{"路径就是 home 目录吗？"}
  home{"路径是以 home 目录<br/>开头的吗？"}
  short(["结束：打印 ~/ 加上路径的其余部分"])
  full(["结束：原样打印路径"])
  start --> get
  get --> none
  none -->|"是"| tilde
  none -->|"否"| isHome
  isHome -->|"是"| tilde
  isHome -->|"否"| home
  home -->|"是"| short
  home -->|"否"| full
```

## Testing Decisions

`tests/test_tmux_status_bar.py` 测 `propose.sh`：换掉哪些行、留下哪些行、再跑一次不变、路径怎么显示；有 tmux 时，还让 tmux 把配置读一遍。agent 怎么照 SKILL.md 做，没有自动测试。
2026-11-24 核对过：SKILL.md 里的脚本和状态栏段落与本机文件逐字一致，`diff` 没有输出（ARD-M）。
验证方式就是看状态栏；没有输出时按 Fallback 一节检查窗格路径、脚本执行权限和右侧长度，再按不对的那一项处理。

## Out of Scope

通用 tmux 配置、插件安装、非 tmux 的终端提示符，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/tmux-status-bar-prd.md)，决策见 [decision-history](../decision-history/tmux-status-bar-decision-history.md)。
本机现行的 tmux 配置记在 computer-config 仓库的 `docs/tmux-config/spec/tmux-config-spec.md`（commit eeba774）。
walter-worker 曾有带 worktree 和 emoji 的富版脚本，可用 `git show 87f4413:setup/status_info.sh` 查看（ARD-D、ARD-E）。

## Alternatives Considered

在 `~/.tmux.conf` 里内联 git 命令：被否决，取不到窗格目录（ARD-J）。
把会话本身改名为 `tmux:名字`：被否决，改由脚本加标签（ARD-G）。
在状态栏里画提交图：被否决，太宽（ARD-H）。
由 walter-worker 的安装脚本统一部署：先采纳，后撤回（ARD-E、ARD-B）。
把五字段版留作选项：被否决，用户最新只要路径（ARD-M）。

## Drawbacks

脚本不读 git，状态栏上看不出分支和未提交的改动（PRD-B、PRD-C 已被 PRD-K 取代）。
脚本和状态栏段落都由 `propose.sh` 写出，样式表和说明在 SKILL.md 里，改字段时两个文件要一起改。
执行 skill 仍会换掉用户手改过的状态栏段落；有备份和确认，但要用户自己看懂 diff。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 用户以后又改了本机状态栏，SKILL.md 再次过时 | 写前看 diff；本机改动后同步更新 SKILL.md（ARD-M） |
| 找旧状态栏段落时多删或漏删了行 | 写之前检查 conf 的 diff 去掉了哪些行，规则见 DSGN-F；换哪些行见 DSGN-G |
| `~/.tmux.conf` 里没有 `# --- Status Bar` 标记 | 按选项名找旧行；没有旧行时新段落放哪里，见 DSGN-G |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 用户说的"git tree"是状态计数，还是别的（比如 worktree 列表）（PRD-C）？ | 已定：不再显示 git 信息，问题不再适用（ARD-M） | cicidi | no |
| QUES-B | feature 该读 `.coworker/features/.active` 还是 CLAUDE.local.md（PRD-D）？ | 已定：两者都不读，feature 字段已去掉（ARD-M） | cicidi | no |
| QUES-C | skill 要不要改成只显示文件夹路径（PRD-K），把五字段版留作选项？ | 已定：改成只显示文件夹路径，不留五字段选项（ARD-M） | cicidi | no |
| QUES-D | 改 `~/.tmux.conf` 前要不要先征得用户同意（PRD-L）？ | 已定：要。先备份、给用户看 diff，确认后才写（ARD-M） | cicidi | no |
| QUES-E | When NOT to Use 指向的 tmux-setup 已不存在，改指哪里？ | 已定：删掉这条引用，不改指别处（ARD-M） | cicidi | no |
| QUES-F | worktree 字段（PRD-I）和 AI 会话信息（PRD-J）还要补进 skill 吗？ | 已定：不补，用户最新要求只显示路径（PRD-K、ARD-M） | cicidi | no |

## Reversibility

skill 本身在 git 跟踪的 `personal-skills/tmux-status-bar/SKILL.md`，用 `git revert` 即可撤回。
执行 skill 会改写 `~/.tmux.conf` 和 `~/.tmux/scripts/status_info.sh`，两者不在 git 里；写前留有 `.bak-时间戳` 副本，复制回去再重新加载即可恢复（DSGN-E）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 tmux-status-bar 的 design，引用 PRD-A 到 PRD-L |
| — | 2026-11-24 | 按 ARD-M 改写：单行路径版、写前备份并确认、只换状态栏段落；QUES-A 到 QUES-F 已答 |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 补上 Flow 里没有写的分支：diff 碰到别的行就停下，Fallback 三项检查之后怎么做；由 agent 按用户「别再问我了」定，SKILL.md 跟着改。六个问题早已由 ARD-M 回答，答案前标上「已定」 |
| — | 2026-12-26 | DSGN-B：路径改由 tmux 传参（skill-factory 的 ARD-O） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-G、新的 DSGN-I 和图：旧段落由 `propose.sh` 替换，不再删掉别的程序的行；有 walter-worker 的段落时让位。DSGN-B：家目录显示成 `~` |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 风险表里新段落的插入位置改成和 DSGN-G 一致。Drawbacks 更正：脚本由 `propose.sh` 写出，不在 SKILL.md 里；风险表里检查 diff 的说法改成和 DSGN-F、SKILL.md 的 Step 3 一致 |
| 0.2.3 | 2026-12-27 | 风险表两行不再抄检查 diff 和放新段落的规则，改成引用 DSGN-F、DSGN-G（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 订正 DSGN-A：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
