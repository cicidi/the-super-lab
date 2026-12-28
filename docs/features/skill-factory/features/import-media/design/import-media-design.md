---
feature: import-media
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# import-media — 把 GoPro 和 Google Takeout 的照片视频导入照片盘

本篇说明 `import-media` 这个 skill 现在怎么工作。
需求见 [PRD](../prd/import-media-prd.md)，决策见 [decision-history](../decision-history/import-media-decision-history.md)。
源文件：`personal-skills/import-media/SKILL.md` 和它旁边的脚本 `import_media.py`。
这个 skill 在 2026-12-25 提交进仓库。提交前，照片盘和日志目录的位置从两个文件里拿掉，改由环境变量或本机的配置文件给出（DSGN-B）。
本篇是从这两个文件反过来写成的；两个文件没有说的事，写 UNKNOWN。

## Problem Statement

新的照片和视频留在 GoPro 相机里，或者留在 Google Drive 上的 Google Takeout 包里，需要搬到本机的照片盘上（SKILL.md 的 description）。
Google Takeout 是 Google 的数据导出服务，它把导出的照片打成 zip 包。
手工用 `cp`、`rsync` 或 `unzip` 搬文件，不会留下清单行，也不会留下 `.extracted` 标记（SKILL.md 的 Anti-Patterns 一节）。
相机清空存储卡之后会重复使用文件名，所以不同批次的文件可能同名（SKILL.md 的 Where things go 一节）。
用户最初在哪次对话里、为什么提出这个 skill：UNKNOWN，两个源文件没有记录。

## Solution

一份 SKILL.md 流程加一个脚本 `import_media.py`。
脚本只做复制：它从不覆盖、改名、删除或转换任何文件，相机上、Drive 上、照片盘上都一样。
它唯一会删的，是复制失败后自己留下的、没有写完的 `.importing.part` 文件（下文简称 `.part`；见 `import_media.py` 开头的说明）。
相机文件复制后按大小核对；从 Takeout zip 取出的文件按 sha256 核对。sha256 是由文件内容算出的一串校验值，内容不同，值就不同。
每个复制成功的文件在清单（manifest）里记一行，写明来源和 sha256。
agent 按 SKILL.md 先试跑（dry run，只列出要做什么，不真的复制），把结果给用户看，再真跑，最后汇报。
整理、去重和改名不归本 skill，归照片库项目；照片库项目会读本 skill 填进去的目录。

## User Stories

- 作为用户，我接上了 GoPro，想把里面的文件放到照片盘上。
- 作为用户，Drive 里到了一个新的 Google Takeout 包，我想把它下载并解开到照片盘上。
- 作为用户，我说要做定期的照片和视频导入，agent 就按流程做一遍。

## Implementation Decisions

skill 有两个文件：SKILL.md 是给 agent 读的流程，`import_media.py` 是一个只用 Python 标准库的脚本。
脚本调用两个外部命令行工具：`gio` 用来挂载相机并复制相机文件，`rclone` 用来列出和下载 Drive 上的文件。
agent 自己还要运行 `findmnt`（看盘有没有挂上）和 `lsusb`（看 USB 上有没有相机）。
SKILL.md 给出脚本安装后的位置：`${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py`。skill 现在随插件安装，`~/.claude/skills/` 下没有它，只可能有旧副本。
用 USB 找相机、读相机只在 Linux 上能用，因为靠 `gio`。别的系统（例如 macOS）把卡插进读卡器，用 `--source` 指向它；这时是普通文件夹，脚本用 Python 直接复制，不需要 `gio`。
相机文件用 `gio copy` 复制，而不是从挂载路径直接读。脚本的注释给出理由：`gio` 用一次 MTP 请求传完整个文件，从挂载路径读同一个文件，实测慢约 20 倍（1.7 MB/s 对 34 MB/s）。
MTP 是相机通过 USB 把文件交给电脑的一种连接方式。
`gio copy` 会覆盖目标文件，所以脚本永远让它写到带 `.part` 后缀的临时文件名（`copy_gopro_verified` 的注释）。
frontmatter 写的是 `license: MIT` 和 `compatibility: claude-code`。

## Design

**DSGN-A 何时用，何时不用。** 用户接上了 GoPro、Drive 里到了新的 Takeout 包、或者用户要做定期导入时用（PRD-A；SKILL.md 的 When to Use 一节）。
整理、去重或改名照片库时不用，那是照片库项目的事。要腾出相机或 Drive 的空间时也不用，因为本 skill 从不删除。
从手机或别的相机导入时同样不用：只支持 GoPro 和 Takeout（When NOT to Use 一节）。
用户点名了一个来源，就只跑那一个；用户要做定期导入而没有点名，两个都跑，先 GoPro，后 Takeout（PRD-I、ARD-G、QUES-E）。

**DSGN-B 文件放在哪里。** 下表是 SKILL.md 的 Where things go 一节，路径相对于照片盘或日志目录。

| 内容 | 位置 |
|---|---|
| GoPro 文件 | 照片盘的 `data/gopro/import-<YYYY-MM-DD>/DCIM/...` |
| Takeout 的 zip 包 | 照片盘的 `data/google-takeout/zips/` |
| Takeout 解开后的内容 | 照片盘的 `data/google-takeout/takeout-<export time>/Takeout/...` |
| 运行日志 | 日志目录的 `import-<YYYY-MM-DD>.log` |
| 清单（每个复制的文件一行，带 sha256） | 日志目录的 `import-manifest.tsv` |

数据目录（照片盘上的 `data` 目录）和日志目录每台机器不同，仓库里不写。脚本先读环境变量 `IMPORT_MEDIA_DATA` 和 `IMPORT_MEDIA_LOGS`；没有时，再读 `~/.config/import-media/env` 里 `NAME=value` 形式的行，值两边的引号不算在内。两处都没有时，脚本退出并说明要设哪两个名字（PRD-H、ARD-E、QUES-A）。
每次 GoPro 导入有自己的 `import-<日期>` 目录，因为相机清卡后会重复使用文件名（ARD-A）。
`IMPORT_MEDIA_REMOTE` 是 Drive 文件夹，读法相同，默认值是 `gdrive:Takeout`（`import_media.py` 开头）。

**DSGN-C 第 1 步：检查目标盘。** agent 对数据目录运行 `findmnt --target`，确认挂载选项以 `rw`（可读写）开头。
盘不在或只读时，停下来告诉用户。

**DSGN-D 第 2 步：GoPro。** agent 先请用户打开相机并用 USB 接上；相机上 Connections 里的 USB Connection 必须设成 MTP。
然后试跑：`python3 "${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py" gopro --dry-run`。
试跑报告没有找到相机时，用 `lsusb` 查有没有 GoPro 设备（vendor id `2672`）。
没有设备，说明相机没开、线只能充电、或者相机在另一种 USB 模式。读卡器里的卡可以用 `--source <卡的挂载点>`。
`lsusb` 看得到设备而脚本仍找不到相机，说明相机接上了但没有挂载：请用户确认 USB Connection 是 MTP，再重新插一次。
两种情况下，agent 都把查到的结果告诉用户，并问是重试、改用读卡器，还是这次不导 GoPro。用户回答之后才再试跑（ARD-H、QUES-D）。
试跑之后，agent 把最后一行给用户看：要复制的文件数、总大小、剩余空间（PRD-C）。
真跑是同一条命令去掉 `--dry-run`；总大小超过几个 GB 时放到后台跑。SKILL.md 记了一个测得的速度：USB 2 上约 30 MB/s，所以 100 GB 大约一小时。
最后读运行的最后一行，写着 `failed=0` 才可以报告成功。

**DSGN-E 第 3 步：Google Takeout 的一次性设置。** 这一段由用户自己做，共三件事。
第一，在 Google Takeout 里只选 Google Photos，delivery method 选 "Add to Drive"，file type 选 `.zip`。选定期导出（每 2 个月一次，共 1 年）后，新的包会自动送到 Drive。
第二，在 Google Cloud console 建一个个人的 OAuth client，也就是让 `rclone` 以用户身份登录 Google 所用的一对 id 和 secret。要求是：项目启用 Google Drive API，OAuth consent screen 的 audience 选 "External" 并发布，credential 类型选 "Desktop app"。
用个人 client 的理由写在 SKILL.md 里（ARD-C）：`rclone` 共用的 client 正在停用，2026-12-12 Google 拒绝了一次通过它的登录，错误是 `Error 403: rate_limit_exceeded`。
第三，用这个 client 建只读的 Drive remote：`rclone config create gdrive drive scope=drive.readonly client_id=<id> client_secret=<secret>`。remote 是 `rclone` 里一个远端存储的配置名。
这条命令会打开浏览器登录 Google，必须由用户在自己的终端里运行，这样 secret 不会进入对话。
remote 已经存在但没有 token 时，运行 `rclone config reconnect gdrive:` 重新登录一次。

**DSGN-F 第 3 步：Google Takeout 的每次运行。** 先试跑：`python3 "${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py" takeout --dry-run`，它列出还没下载的包和这些包的总大小。
agent 把这个大小和剩余空间比一比。解开之后 zip 还留着，所以一个包大约要占它两倍大小的空间。
空间不够时不真跑：告诉用户需要多少、还剩多少，什么都不删，直接去第 4 步汇报（ARD-H、QUES-D）。
真跑是同一条命令去掉 `--dry-run`，放到后台跑：它下载新的 zip，再把每个 zip 解开一次。
最后读运行的最后一行，写着 `failed_files=0` 才可以报告成功。

**DSGN-G 第 4 步：汇报。** agent 按运行日志告诉用户：复制了多少文件、跳过了多少、失败的文件和原因、复制了多少字节、还剩多少空间，以及日志和清单的路径（PRD-G）。
还要说明：照片库项目的 catalog（照片目录库）要重新扫描 `data/gopro` 和 `data/google-takeout`，新文件才会出现在照片库里。

**DSGN-H 脚本的共同规则。** 脚本的用法是 `import_media.py gopro [--source DIR] [--dry-run]` 和 `import_media.py takeout [--dry-run]`。
启动时，如果数据目录或日志目录不存在，脚本就退出，并显示以 `is the destination disk mounted?` 结尾的消息。
要用的程序（GoPro 是 `gio`，Takeout 是 `rclone`）没有装时，脚本也退出，并说缺哪一个；`gopro --source DIR` 指向普通文件夹，或者带 `--dry-run` 时，用不到 `gio`，所以不查。
每条日志同时打印到屏幕和追加到当天的 `import-<日期>.log`。试跑时除了日志什么都不写。
清单是一个 tab 分隔的文件，列是 `imported_at`、`source`、`src_path`、`dest_path`、`size`、`mtime`、`sha256`；文件不存在时先写表头。
复制一个文件之前，目标盘的剩余空间必须不少于文件大小加 2 GiB，否则这个文件记为失败。
每个文件先写成带 `.importing.part` 后缀的名字；核对通过后设好修改时间，在清单里加一行，最后才改成最终名字。如果清单写不进去，这个文件就算失败（PRD-E），也不留在盘上：留下的话，它下次会被跳过，清单里就永远没有它。
目标位置有失效的链接时，也算已经存在，不替换。
有文件失败时，脚本的 exit code 是 1；全部成功时是 0。

**DSGN-I 脚本：gopro。** 给了 `--source DIR` 时，脚本把它当作相机的根目录，不自动找相机。
没给时，脚本用 `gio` 挂载 MTP 或 gphoto2 设备，再找路径里带 gopro 字样的 `DCIM` 目录，最多找 10 次，每次间隔 1 秒。
找不到相机，或者根目录下没有 `DCIM` 目录时，日志记 `no camera found`，exit code 是 1。
`DCIM` 下读不了的文件夹，每个记一条 `FAILED`，算一个失败；中途消失的文件只算它自己失败。
对 `DCIM` 下的每个文件，脚本先看 `data/gopro` 下是否已有文件名相同、大小相同、前 1 MiB 的 sha256 也相同的文件；有就记 `skip`，不再复制。所以留在卡上的旧文件不会被复制第二次（PRD-F）。
这一批的目标路径已经存在时，记 `FAILED`，不覆盖。
试跑时只记 `would copy`。真跑时复制到 `.part`：相机上的文件用 `gio copy`（ARD-B），普通文件夹里的直接复制；如果复制报错，或者副本的大小和源文件不同，就删掉 `.part` 并记 `FAILED`。
成功时算出副本的 sha256，在清单里加一行，改成最终名字，日志记 `copied`。
最后一行以 `gopro done:` 开头，给出 `copied`（试跑时是 `would copy`）、总大小、`skipped`、`failed` 和 `free`。

**DSGN-J 脚本：takeout。** 环境变量里没有 `RCLONE_DRIVE_CLIENT_ID`，而 home 目录下有 `.zshrc.secrets` 文件时，脚本从这个文件读出 client 的 id 和 secret。
然后用 `rclone lsf` 列出 Drive 文件夹里的文件；列不出来时，日志记 `cannot list`，exit code 是 1。
只有名字是 `takeout-*.zip` 的文件算作要导入的包。有 `.tgz` 或 `.tar.gz` 文件时，日志记一条 `WARNING`：这些文件被忽略，Takeout 要导出成 `.zip`。
要下载的是 Drive 上有、`zips/` 目录里还没有的那些 zip。
试跑时，对每个要下载的包记 `would download`，再记 `rclone size` 给出的这些包的总大小，exit code 是 0。
真跑时用 `rclone copy` 加 `--immutable`，只下载同一批包；没有要下载的，就不运行它（PRD-D、ARD-F、QUES-F）。
下载失败时，日志记 `rclone copy failed`，exit code 是 1。
`rclone` 报告成功、但某个包不在 `zips/` 里时，记一条 `FAILED`，算一个失败，`downloaded` 不把它算进去。
之后看 `zips/` 里的每个 zip：旁边没有 `.extracted` 标记的，按 DSGN-K 解开到 `takeout-<export time>` 目录（目录名是 zip 文件名去掉末尾的序号）。
一个 zip 本身读不出来时（例如下载坏了），记一条 `FAILED`，算一个失败，然后接着解下一个 zip。要重新下载，先把坏的那个移走。
一个 zip 的所有条目都没有失败，才在它旁边写下 `.extracted` 标记；有标记的 zip 以后不再解（PRD-F）。
最后一行以 `takeout done:` 开头，给出 `downloaded`、`failed_files` 和 `free`。

**DSGN-K 脚本：解开一个 zip。** 脚本逐个处理 zip 里的条目，目录条目直接跳过。
条目的路径是绝对路径或含有 `..` 时，记 `FAILED: unsafe path in zip`，不解。
目标文件已经存在时：大小和 CRC-32（zip 里给每个条目记的校验值）都和条目相同才算跳过；否则记 `FAILED`，不覆盖。只比大小不够：两个包里可以有路径和大小都相同、内容不同的文件。
否则把条目写到 `.part`，一边写一边算 sha256；写完后核对大小，再把 `.part` 重新读一遍算 sha256，两个值要一致。
不一致就删掉 `.part`，记 `FAILED: copy does not match the source`。
条目的数据损坏、解不出来时，同样删掉 `.part`，记 `FAILED`，接着处理下一个条目。
zip 没有给条目写日期时，修改时间用 1980-01-01，也就是 zip 格式里最早的日期。
核对一致，就在清单里加一行，再改成最终名字。这一行的 `source` 列写 `takeout`，`src_path` 列写成 `<Drive 文件夹>/<zip 名>!<条目名>`。
函数最后交回三个计数：复制的、跳过的、失败的。

**DSGN-L 质量门和反模式。** SKILL.md 的 Quality Gates 一节有四条 MUST 和一条 NICE。
MUST：真跑之前先试跑，并把试跑的汇总给用户看（PRD-C）。
MUST NOT：不得删除、移动或改名相机上、Drive 上或照片盘上的任何东西（PRD-B）。
MUST NOT：运行没有以 `failed=0` 结束时，不得说存储卡可以清空（PRD-G）。
MUST：把日志里每一条 `FAILED` 行都报告给用户。
NICE：GoPro 真跑之后再试跑一次，确认它报告没有剩下要复制的文件。
反模式有三条：手工用 `cp` 或 `rsync` 复制（清单被跳过）；往已有的目录（例如 `data/gopro/DCIM`）里写，那些文件是照片库项目的源文件，必须保持原样；用 `unzip` 解 Takeout 的 zip（清单行和 `.extracted` 标记被跳过）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/import-media/SKILL.md` 和它旁边的 `import_media.py` 画成（2026-12-25 提交进仓库时的版本）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 1. 检查目标盘

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：这个 skill 被调用"])
  s1[["1. 对数据目录<br/>运行 findmnt --target"]]
  rw{"盘在不在，而且挂载选项<br/>是否以 rw 开头？"}
  stop(["停止：告诉用户盘不在<br/>或者是只读的"])
  which{"要导入哪个来源？"}
  toGopro(["转到：2. GoPro"])
  toTakeout(["转到：3. Google Takeout"])
  start --> s1
  s1 --> rw
  rw -->|"否"| stop
  rw -->|"是"| which
  which -->|"用户点名 GoPro，或者<br/>没有点名（两个都跑）"| toGopro
  which -->|"用户只点名 Takeout"| toTakeout
```

### 2. GoPro

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：2. GoPro"])
  g1[/"2.1 请用户打开相机并用 USB 接上；<br/>相机上 Connections 里的<br/>USB Connection 必须设成 MTP"/]
  g2[["2.2 试跑（dry run）：<br/>import_media.py gopro --dry-run"]]
  noCam{"它是否报告<br/>没有找到相机？"}
  lsusb[["用 lsusb 查有没有 GoPro 设备<br/>（vendor id 2672）"]]
  dev{"列出了 GoPro 设备吗？"}
  cause["相机没开，或者线只能充电，<br/>或者相机在另一种 USB 模式"]
  card["读卡器里的卡可以用<br/>--source 加卡的挂载点"]
  g3["2.3 真跑之前必须（MUST）：给用户看<br/>试跑的最后一行（要复制的文件数、<br/>总大小、剩余空间）"]
  big{"2.4 总大小是否超过<br/>几个 GB？"}
  runBg[["在后台真跑：同一条命令<br/>去掉 --dry-run"]]
  run[["真跑：同一条命令<br/>去掉 --dry-run"]]
  g5["2.5 读这次运行的最后一行"]
  f0{"它写的是 failed=0 吗？"}
  nice[["NICE：再试跑一次，确认它报告<br/>没有剩下要复制的文件"]]
  bad["不要报告成功；不得（MUST NOT）<br/>说存储卡可以清空"]
  mtp["相机接上了，但没有挂载：请用户确认<br/>USB Connection 是 MTP，再重新插一次"]
  askCam[/"把查到的告诉用户，并问：重试、<br/>改用读卡器，还是这次不导 GoPro？"/]
  cam{"用户怎么选？"}
  both{"这次也要导入 Takeout 吗？"}
  toTakeout(["转到：3. Google Takeout"])
  toReport(["转到：4. 汇报"])
  start --> g1
  g1 --> g2
  g2 --> noCam
  noCam -->|"是"| lsusb
  noCam -->|"否"| g3
  lsusb --> dev
  dev -->|"否"| cause
  dev -->|"是"| mtp
  cause --> card
  mtp --> card
  card --> askCam
  askCam --> cam
  cam -->|"重试，或者改用读卡器<br/>（加 --source）"| g2
  cam -->|"这次不导"| both
  g3 --> big
  big -->|"是"| runBg
  big -->|"否"| run
  runBg --> g5
  run --> g5
  g5 --> f0
  f0 -->|"是"| nice
  f0 -->|"否"| bad
  nice --> both
  bad --> both
  both -->|"是"| toTakeout
  both -->|"否"| toReport
```

### 3. Google Takeout：每次运行

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：3. Google Takeout"])
  setup{"一次性设置做过了吗？"}
  toSetup(["转到：Google Takeout：一次性设置"])
  t1[["3.1 试跑：<br/>import_media.py takeout --dry-run<br/>（列出还没下载的包<br/>和它们的总大小）"]]
  show["真跑之前必须（MUST）：<br/>给用户看试跑的汇总"]
  t2["3.2 把这个大小和剩余空间比一比；<br/>解开之后 zip 还留着，所以一个包<br/>大约要占它两倍大小的空间"]
  room{"剩余空间够吗？"}
  t3[["3.3 在后台真跑：同一条命令<br/>去掉 --dry-run（下载新的 zip，<br/>然后把每个 zip 解开一次）"]]
  t4["3.4 读这次运行的最后一行"]
  f0{"它写的是 failed_files=0 吗？"}
  good["可以报告成功"]
  bad["不要报告成功"]
  small["不真跑：告诉用户需要多少空间、<br/>还剩多少；什么都不删"]
  toReport(["转到：4. 汇报"])
  start --> setup
  setup -->|"否"| toSetup
  setup -->|"是"| t1
  t1 --> show
  show --> t2
  t2 --> room
  room -->|"是"| t3
  room -->|"否"| small
  small --> toReport
  t3 --> t4
  t4 --> f0
  f0 -->|"是"| good
  f0 -->|"否"| bad
  good --> toReport
  bad --> toReport
```

### Google Takeout：一次性设置

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Google Takeout：一次性设置，<br/>由用户来做"])
  u1["1. 在 Google Takeout 里只选 Google Photos，<br/>delivery method 选 Add to Drive，<br/>file type 选 .zip"]
  sched["定期导出的选项（每 2 个月一次，共 1 年）<br/>会让新的包自动送到，<br/>不用再做别的"]
  u2["2. 在 Google Cloud console 建一个个人的<br/>OAuth client：启用 Drive API，<br/>consent screen 选 External 并发布，<br/>credential 类型选 Desktop app"]
  token{"3. gdrive 这个 remote 是否<br/>已经存在，但没有 token？"}
  create[["用户在自己的终端里运行：<br/>rclone config create gdrive drive<br/>scope=drive.readonly，带上 client id<br/>和 secret（会打开浏览器登录）"]]
  again[["rclone config reconnect gdrive:<br/>重新登录一次"]]
  back(["转到：3. Google Takeout：每次运行"])
  start --> u1
  u1 --> sched
  sched --> u2
  u2 --> token
  token -->|"否"| create
  token -->|"是"| again
  create --> back
  again --> back
```

### 4. 汇报

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：4. 汇报"])
  r1["按运行日志告诉用户：复制了多少文件，<br/>跳过了多少文件，失败的文件和原因，<br/>复制了多少字节，还剩多少空间，<br/>日志和清单（manifest）的路径"]
  failed{"日志里有 FAILED 行吗？"}
  each["必须（MUST）：把每一条 FAILED 行<br/>都报告给用户"]
  rescan["说明：照片库项目的 catalog 要重新扫描<br/>data/gopro 和 data/google-takeout，<br/>新文件才会出现在照片库里"]
  done(["结束"])
  start --> r1
  r1 --> failed
  failed -->|"是"| each
  failed -->|"否"| rescan
  each --> rescan
  rescan --> done
```

### Where things go：位置从哪里来

三个名字各走一遍：`IMPORT_MEDIA_DATA`、`IMPORT_MEDIA_LOGS`、`IMPORT_MEDIA_REMOTE`。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：脚本查找数据目录、<br/>日志目录和 Drive 文件夹"])
  env{"环境变量里有这个名字吗？"}
  over(["结束：用环境变量的值"])
  file{"~/.config/import-media/env<br/>里有这个名字吗？"}
  fromFile(["结束：用文件里的值"])
  which{"这个名字是<br/>IMPORT_MEDIA_REMOTE 吗？"}
  def(["结束：用默认值 gdrive:Takeout"])
  stop(["停止：退出，并提示要设<br/>IMPORT_MEDIA_DATA 和 IMPORT_MEDIA_LOGS"])
  start --> env
  env -->|"有"| over
  env -->|"没有"| file
  file -->|"有"| fromFile
  file -->|"没有"| which
  which -->|"是"| def
  which -->|"不是"| stop
```

### 脚本内部：gopro

按 `import_media.py` 画成，它是第 2.2 步和第 2.4 步运行的脚本。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：import_media.py gopro"])
  cfg{"IMPORT_MEDIA_DATA 和<br/>IMPORT_MEDIA_LOGS 都有值吗？"}
  noCfg(["停止：退出，并提示要设这两个名字"])
  dirs{"数据目录和日志目录<br/>都存在吗？"}
  noDisk(["停止：退出，并显示消息 is the<br/>destination disk mounted?"])
  prog{"gio 装了吗，或者用不到它<br/>（--source 是普通文件夹，或者试跑）？"}
  noProg(["停止：退出，并显示<br/>gio is not installed"])
  src{"给了 --source DIR 吗？"}
  auto[["用 gio 挂载相机，找 GoPro 的<br/>DCIM 目录，最多找 10 次，<br/>每次间隔 1 秒"]]
  dcim{"有没有一个带 DCIM 目录<br/>的根目录？"}
  noCam(["停止：日志记 no camera found；<br/>exit code 1"])
  more{"DCIM 下还有下一个文件吗？"}
  known{"data/gopro 下是否已有文件名、大小<br/>和前 1 MiB 都相同的文件？"}
  skip["日志记 skip；算作跳过"]
  exists{"import-DATE 里的目标路径<br/>已经存在吗？"}
  failEx["日志记 FAILED：exists with different<br/>content; not overwritten"]
  dry{"是试跑吗？"}
  would["日志记 would copy"]
  space{"剩余空间是否至少有<br/>文件大小加 2 GiB？"}
  failSp["日志记 FAILED：not enough free space"]
  gio[["复制到目标文件名加 .part：<br/>相机上的用 gio copy，<br/>普通文件夹里的直接复制"]]
  ok{"复制成功了吗，而且大小<br/>和源文件相同吗？"}
  failCp["删掉 .part 文件；日志记 FAILED"]
  unread["DCIM 下读不了的文件夹：<br/>每个日志记 FAILED"]
  keep["算出副本的 sha256，设好它的时间，<br/>在清单里加一行，把 .part 改成<br/>最终文件名，日志记 copied"]
  sum["日志记最后一行：copied 或 would copy、<br/>大小、skipped、failed、free"]
  any{"failed 大于 0 吗？"}
  exit1(["结束：exit code 1"])
  exit0(["结束：exit code 0"])
  start --> cfg
  cfg -->|"否"| noCfg
  cfg -->|"是"| dirs
  dirs -->|"否"| noDisk
  dirs -->|"是"| prog
  prog -->|"否"| noProg
  prog -->|"是"| src
  src -->|"是"| dcim
  src -->|"否"| auto
  auto --> dcim
  dcim -->|"否"| noCam
  dcim -->|"是"| unread
  unread --> more
  more -->|"是"| known
  more -->|"否"| sum
  known -->|"是"| skip
  known -->|"否"| exists
  skip --> more
  exists -->|"是"| failEx
  exists -->|"否"| dry
  failEx --> more
  dry -->|"是"| would
  dry -->|"否"| space
  would --> more
  space -->|"否"| failSp
  space -->|"是"| gio
  failSp --> more
  gio --> ok
  ok -->|"否"| failCp
  ok -->|"是"| keep
  failCp --> more
  keep --> more
  sum --> any
  any -->|"是"| exit1
  any -->|"否"| exit0
```

### 脚本内部：takeout

按 `import_media.py` 画成，它是第 3.1 步和第 3.3 步运行的脚本。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：import_media.py takeout"])
  cfg{"IMPORT_MEDIA_DATA 和<br/>IMPORT_MEDIA_LOGS 都有值吗？"}
  noCfg(["停止：退出，并提示要设这两个名字"])
  dirs{"数据目录和日志目录<br/>都存在吗？"}
  noDisk(["停止：退出，并显示消息 is the<br/>destination disk mounted?"])
  prog{"rclone 装了吗？"}
  noProg(["停止：退出，并显示<br/>rclone is not installed"])
  client{"环境变量里是否没有 OAuth client id，<br/>而且 home 目录里有 secrets 文件？"}
  load["从 secrets 文件读出<br/>client id 和 secret"]
  list[["rclone lsf：列出 Drive<br/>文件夹里的文件"]]
  listed{"列出成功了吗？"}
  noList(["停止：日志记 cannot list；exit code 1"])
  tgz{"有 .tgz 或 .tar.gz 文件吗？"}
  warn["日志记 WARNING：这些文件被忽略；<br/>export Takeout as .zip"]
  todo["要下载的：Drive 上每一个还不在<br/>zips 目录里的 takeout zip"]
  dry{"是试跑吗？"}
  dryEnd(["结束：对每个包日志记 would download，<br/>再记这些包的 rclone size；<br/>exit code 0"])
  none{"有要下载的包吗？"}
  copy[["rclone copy 加 --immutable：<br/>只下载要下载的那些 zip"]]
  copied{"rclone copy 成功了吗？"}
  noCopy(["停止：日志记 rclone copy failed；<br/>exit code 1"])
  arrived{"每个包都在 zips 目录里了吗？"}
  lost["对缺的每个包日志记 FAILED；<br/>failed_files 加 1"]
  more{"zips 目录里还有下一个<br/>takeout zip 吗？"}
  marker{"这个 zip 旁边有<br/>.extracted 标记吗？"}
  badZip["日志记 FAILED：the zip cannot be read；<br/>failed_files 加 1"]
  readable{"这个 zip 读得出来吗？"}
  extract["把 zip 解开到 takeout-EXPORT TIME<br/>（见「脚本内部：解开一个 zip」一节）"]
  clean{"是否每个条目都解开了，<br/>没有一个失败？"}
  mark["写下 .extracted 标记"]
  sum["日志记最后一行：downloaded、<br/>failed_files、free"]
  any{"failed_files 大于 0 吗？"}
  exit1(["结束：exit code 1"])
  exit0(["结束：exit code 0"])
  start --> cfg
  cfg -->|"否"| noCfg
  cfg -->|"是"| dirs
  dirs -->|"否"| noDisk
  dirs -->|"是"| prog
  prog -->|"否"| noProg
  prog -->|"是"| client
  client -->|"是"| load
  client -->|"否"| list
  load --> list
  list --> listed
  listed -->|"否"| noList
  listed -->|"是"| tgz
  tgz -->|"是"| warn
  tgz -->|"否"| todo
  warn --> todo
  todo --> dry
  dry -->|"是"| dryEnd
  dry -->|"否"| none
  none -->|"有"| copy
  none -->|"没有"| more
  copy --> copied
  copied -->|"否"| noCopy
  copied -->|"是"| arrived
  arrived -->|"是"| more
  arrived -->|"否"| lost
  lost --> more
  more -->|"是"| marker
  more -->|"否"| sum
  marker -->|"是"| more
  marker -->|"否"| readable
  readable -->|"否"| badZip
  readable -->|"是"| extract
  badZip --> more
  extract --> clean
  clean -->|"是"| mark
  clean -->|"否"| more
  mark --> more
  sum --> any
  any -->|"是"| exit1
  any -->|"否"| exit0
```

### 脚本内部：解开一个 zip

按 `import_media.py` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：解开一个 zip"])
  more{"zip 里还有下一个条目吗？"}
  isDir{"这个条目是目录吗？"}
  unsafe{"它的路径是绝对路径，<br/>或者含有 .. 这一段吗？"}
  failPath["日志记 FAILED：unsafe path in zip"]
  exists{"目标文件已经存在吗？"}
  same{"大小和 CRC-32 都和<br/>这个条目相同吗？"}
  skip["算作跳过"]
  failSize["日志记 FAILED：exists with different<br/>content; not overwritten"]
  space{"剩余空间是否至少有<br/>条目大小加 2 GiB？"}
  failSp["日志记 FAILED：not enough free space"]
  stream["把条目写到目标文件名加 .part，<br/>一边写一边算 hash"]
  match{"数据解得出来吗，.part 的大小对吗，重新读出来的<br/>sha256 也一致吗？"}
  failCp["删掉 .part 文件；<br/>日志记 FAILED 和原因"]
  keep["设好它的时间，在清单里加一行，<br/>把 .part 改成最终文件名"]
  done(["结束：交回 copied、skipped<br/>和 failed 三个计数"])
  start --> more
  more -->|"否"| done
  more -->|"是"| isDir
  isDir -->|"是"| more
  isDir -->|"否"| unsafe
  unsafe -->|"是"| failPath
  unsafe -->|"否"| exists
  failPath --> more
  exists -->|"是"| same
  exists -->|"否"| space
  same -->|"是"| skip
  same -->|"否"| failSize
  skip --> more
  failSize --> more
  space -->|"否"| failSp
  space -->|"是"| stream
  failSp --> more
  stream --> match
  match -->|"否"| failCp
  match -->|"是"| keep
  failCp --> more
  keep --> more
```

## Testing Decisions

自动测试在 `tests/test_import_media.py`：位置怎么读，Takeout 选哪些包，以及用文件夹代替相机和 Drive 真跑脚本（复制、跳过、清单、坏的 zip）。真的相机和真的 Drive 没有自动测试（QUES-C），也没有评测集；SKILL.md 里没有 Test Scenarios 一节。
能在真跑之前检查结果的只有脚本的 `--dry-run`，以及 DSGN-L 里那条 NICE：真跑之后再试跑一次。
两个源文件里有三个测得的数字：USB 2 上约 30 MB/s（SKILL.md；DSGN-D），以及从挂载路径读和用 `gio copy` 复制的两个速度（`import_media.py` 的注释；decision-history 的 [ARD-B](../decision-history/import-media-decision-history.md#ard-b)）。
这些数字是哪一天、在哪一次运行里测的：UNKNOWN。
这个 skill 到写本篇时真实跑过几次、导入了多少文件：UNKNOWN，要看日志目录里的运行日志和清单才知道。

## Out of Scope

整理、去重、改名照片库，归照片库项目。
腾出相机或 Drive 的空间：本 skill 从不删除。
手机和别的相机：只支持 GoPro 和 Takeout（以上三条在 DSGN-A，出自 SKILL.md 的 When NOT to Use 一节）。
`.tgz` 和 `.tar.gz` 格式的 Takeout 包：脚本只记一条警告，不处理（DSGN-J）。

## Further Notes

skill-factory 整体的设计见 [parent design](../../../design/skill-factory-design.md)。
PRD 和 decision-history 是 2026-12-26 补写的，用户当初的原话和理由没有找到（QUES-B）。

## Alternatives Considered

两个源文件只记了下面几个被放弃的做法；其他考虑过什么：UNKNOWN，没有记录。

从挂载路径直接读相机文件：没有采用，测得比 `gio copy` 慢约 20 倍（`import_media.py` 的注释；[ARD-B](../decision-history/import-media-decision-history.md#ard-b)）。
用 `rclone` 共用的 OAuth client：没有采用，它正在停用，2026-12-12 的一次登录被拒绝（DSGN-E）。
手工用 `cp`、`rsync`、`unzip`：列为反模式，因为清单和标记会被跳过（DSGN-L）。
把 GoPro 文件写进已有的 `data/gopro/DCIM`：列为反模式；每次导入用自己的 `import-<日期>` 目录（DSGN-B）。

## Drawbacks

解开之后 zip 还留着，一个 Takeout 包大约占它两倍大小的空间（DSGN-F）。
相机文件只按大小核对；清单里的 sha256 是副本的，不是从相机上的源文件算出来的（DSGN-I）。
判断一个相机文件是否已经导入过，只比较文件名、大小和前 1 MiB，不读完整个文件（DSGN-I）。
一个 zip 只要有一个条目失败，就没有 `.extracted` 标记，以后每次运行都要把它已经解出的文件重读一遍来算 CRC-32（DSGN-K）。
2026-12-26 以前写下的 `.extracted` 标记仍然有效。那时只比大小，所以当时误跳过的文件不会再被发现（DSGN-K）。
Takeout 的一次性设置要用户手工做三件事，其中一步要在浏览器里登录（DSGN-E）。
导入之后，照片库项目的 catalog 要重新扫描，新文件才会出现在照片库里（DSGN-G）。
数据目录和日志目录没有默认值，每台机器要先设好环境变量或配置文件，否则脚本不运行（DSGN-B）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 照片盘没有挂上，或者是只读的 | 第 1 步用 `findmnt` 检查（DSGN-C）；数据目录或日志目录不存在时脚本直接退出（DSGN-H） |
| 脚本找不到相机 | 用 `lsusb` 查 vendor id `2672`；读卡器里的卡用 `--source`（DSGN-D） |
| 盘上的空间不够 | 试跑给出总大小和剩余空间；每个文件复制前要求剩余空间不少于文件大小加 2 GiB（DSGN-H） |
| 复制中断，或者副本和源不一致 | 先写 `.part`，核对通过才改名；不通过就删掉 `.part` 并记 `FAILED`（DSGN-I、DSGN-K） |
| 目标位置已经有同名但内容不同的文件 | 不覆盖，记 `FAILED`（DSGN-I、DSGN-K） |
| zip 里的条目想写到目标目录之外 | 绝对路径和含 `..` 的条目记 `FAILED`，不解（DSGN-K） |
| 导入有失败，用户却以为可以清空存储卡 | 没有 `failed=0` 不得说可以清卡；每条 `FAILED` 行都要报告（DSGN-L） |
| OAuth client 的 secret 进入对话 | 建 remote 的命令由用户在自己的终端里运行（DSGN-E） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | SKILL.md 和脚本原来写着某一台机器的绝对路径，仓库的约定不允许；怎么改？ | 已定：已改（2026-12-25）：两个文件里不再有路径，位置来自环境变量或 `~/.config/import-media/env`（DSGN-B） | cicidi | no |
| QUES-B | 这个 skill 没有 PRD 和 decision-history；要不要补？ | 已定（2026-12-26）：两篇都补上了，只写 design、git 历史和 SKILL.md 里有记录的事；用户当初的原话和理由没有找到，写 UNKNOWN。skill 提交进仓库是用户 2026-12-25 决定的（ARD-D） | cicidi | no |
| QUES-C | 脚本的复制、核对和清单没有自动测试；要不要加？ | 复制、核对和清单现在有自动测试，用文件夹代替相机和 Drive（`tests/test_import_media.py`）。留着：通过 MTP 找到并读真的相机，要接上相机才能测 | cicidi | no |
| QUES-D | 两个分支 SKILL.md 没有写怎么走：`lsusb` 看得到设备而脚本仍找不到相机；Takeout 的剩余空间不够。要不要补上？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：补上。看得到设备：请用户确认 MTP 并重新插，再由用户选重试、读卡器或不导（DSGN-D）。空间不够：不真跑，告诉用户差多少（DSGN-F） | cicidi | no |
| QUES-E | 一次导入，GoPro 和 Takeout 两个来源要不要都跑？`SKILL.md` 第 79 行 "### 2. GoPro" 和第 96 行 "### 3. Google Takeout" 依次排着，没有说什么时候只跑一个；脚本每次只收 `gopro` 或 `takeout` 中的一个（`import_media.py` 第 314 行） | 已定（agent 按用户 2026-12-25「别再问我了」定）：用户点名哪个就只跑哪个；要做定期导入而没有点名时两个都跑，没接相机时按 DSGN-D 问用户（DSGN-A） | cicidi | no |
| QUES-F | Takeout 的试跑和真跑数的不是同一批 zip，要不要改脚本？试跑只列 `zips/` 里还没有的包（`import_media.py` 第 282、285 到 287 行）；真跑把全部 `takeout-*.zip` 交给 `rclone copy --immutable`（第 291 到 292 行），最后一行的 `downloaded` 仍是开头算的那个数（第 308 行） | 已定（agent 按用户 2026-12-25「别再问我了」定）：改了脚本。试跑和真跑现在用同一批包：Drive 上有、`zips/` 里还没有的那些；没有要下载的就不运行 `rclone copy`。2026-12-25 用本地文件夹代替 Drive 试过。代价：本地已有的 zip 和 Drive 上的不一样时，脚本不会发现 | cicidi | no |

## Reversibility

本 skill 对来源只读：相机和 Drive 上的文件不会被改动，所以来源那一边没有需要撤回的东西。
照片盘上，一次导入只增加文件，不改已有的文件。清单里每个复制的文件有一行，记了它的目标路径，可以用来找出这次导入加进来的文件。
怎样撤回一次导入（删掉已复制的文件），SKILL.md 没有写；本 skill 自己不得删除盘上的任何东西（DSGN-L）。
skill 在 git 里，它的文件的改动可以用 `git revert` 撤回。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-25 | 初版：按 SKILL.md 和 import_media.py 反写出 import-media 的 design；流程图在 Flow 一节 |
| — | 2026-12-25 | skill 提交进仓库：位置改由环境变量或配置文件给出，不写某一台机器的路径；QUES-A 已答 |
| — | 2026-12-25 | agent-job-tracker#94：新增 QUES-E（两个来源要不要都跑）和 QUES-F（Takeout 试跑和真跑的差别）；skill 没有改 |
| — | 2026-12-25 | 补上 Flow 里没有写的两个分支；QUES-D、E、F 由 agent 按用户「别再问我了」定，SKILL.md 跟着改；脚本改成试跑和真跑用同一批 Takeout 包；QUES-B、QUES-C 留着 |
| — | 2026-12-25 | QUES-C：Takeout 选包加了测试；复制相机文件仍没有 |
| — | 2026-12-26 | 脚本路径改用插件目录（skill-factory 的 ARD-O） |
| — | 2026-12-26 | 已有的文件要大小和 CRC-32 都相同才跳过；坏的 zip 和坏的条目只算自己失败；没下载到的包和读不了的文件夹算失败；先记清单再改成最终名字；没有装的程序会说出来；配置值可以带引号；复制和清单有了自动测试（QUES-C） |
| — | 2026-12-26 | 补上 PRD 和 decision-history，各条款引用它们的编号；QUES-B 已定（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | Testing Decisions 里两个测得的速度不再抄一遍，改成引用 ARD-B，USB 2 的速度注明出处 DSGN-D；Alternatives Considered 和 Out of Scope 各一句注明出处 ARD-B、DSGN-A（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | DSGN-H、DSGN-I 和图：读卡器这样的普通文件夹不用 `gio`，所以 macOS 也能用；写明 USB 读相机只在 Linux 上能用 |
