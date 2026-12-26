---
feature: import-media
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# import-media — 决策记录

本篇只记 `import-media` 这个 skill 自己的决定。
需求见 [PRD](../prd/import-media-prd.md)，设计见 [design](../design/import-media-design.md)。
本篇是 2026-12-26 补写的，只收 design、git 历史和 SKILL.md 里有记录的决定。没有记录的理由、否决的方案和做决定的人，写 UNKNOWN。
ARD-A、ARD-B、ARD-C 在 skill 提交进仓库之前就定了，真正的日期是 UNKNOWN，表里写的是它们第一次出现在仓库里的日期。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-I | 2026-12-26 | 脚本的路径从插件目录写起，不再指向旧的安装位置 |
| ARD-H | 2026-12-25 | 相机接上了却找不到，或者空间不够时，停下告诉用户，不自己往下走 |
| ARD-G | 2026-12-25 | 用户点名哪个来源就只跑哪个；定期导入没有点名时两个都跑 |
| ARD-F | 2026-12-25 | Takeout 的试跑和真跑处理同一批 zip 包 |
| ARD-E | 2026-12-25 | 照片盘和日志目录的位置从环境变量或本机的配置文件读，不写进仓库 |
| ARD-D | 2026-12-25 | 把这个 skill 提交进仓库，放在 `personal-skills/` |
| ARD-C | 2026-12-25 | 用用户自己的 OAuth client 登录 Google Drive，不用 `rclone` 共用的那个 |
| ARD-B | 2026-12-25 | 相机文件用 `gio copy` 复制，不从挂载路径直接读 |
| ARD-A | 2026-12-25 | 每次 GoPro 导入用自己的 `import-<日期>` 目录 |

## Evidence Appendix

<a id="ard-i"></a>

### ARD-I

理由：原来的路径指向旧的安装副本，只装插件的机器上没有那个文件，照着做会失败。
被否决的方案：UNKNOWN，没有记录。
出处：2026-12-26 对全部 skill 的检查，见 [skill-factory 的 ARD-O](../../../decision-history/skill-factory-decision-history.md#ard-o)；commit `f232071a`。检查是用户要求的，这一处怎么改由 agent 定。

<a id="ard-h"></a>

### ARD-H

理由：SKILL.md 原来没有写这两个分支怎么走。
规则：`lsusb` 看得到相机而脚本找不到时，请用户确认相机设成 MTP 并重新插，再由用户选重试、用读卡器，还是这次不导 GoPro。Takeout 的空间不够时不真跑，告诉用户需要多少、还剩多少，什么都不删。
被否决的方案：UNKNOWN，没有记录。
出处：design 的 QUES-D。agent 按用户 2026-12-25「别再问我了」定，用户没有逐条确认。

<a id="ard-g"></a>

### ARD-G

理由：SKILL.md 把两个来源依次排着，没有说什么时候只跑一个。
被否决的方案：UNKNOWN，没有记录。
出处：design 的 QUES-E。agent 按用户 2026-12-25「别再问我了」定，用户没有逐条确认。

<a id="ard-f"></a>

### ARD-F

理由：原来试跑只列本机还没有的包，真跑却把 Drive 上全部的包交给 `rclone copy`，两边数的不是同一批。
规则：两边都只处理 Drive 上有、`zips/` 目录里还没有的包；没有要下载的，就不运行 `rclone copy`。
代价：本机已有的 zip 和 Drive 上的不一样时，脚本不会发现。
被否决的方案：保持原样，真跑时把全部包交给 `rclone copy --immutable`。
出处：design 的 QUES-F；commit `1a345029`。agent 按用户 2026-12-25「别再问我了」定，用户没有逐条确认。

<a id="ard-e"></a>

### ARD-E

理由：SKILL.md 和脚本原来写着某一台机器的绝对路径，仓库的约定不允许（`CONVENTIONS.md` 的 Prohibited 一节）。
规则：先读环境变量，再读 `~/.config/import-media/env`；两处都没有，脚本退出并说明要设哪两个名字。
代价：没有默认值，每台机器要先设好才能运行。
被否决的方案：UNKNOWN，没有记录。
出处：design 的 QUES-A；commit `bba875c0`。由谁选定这种做法：UNKNOWN。

<a id="ard-d"></a>

### ARD-D

理由：UNKNOWN，design 只记了这是用户的决定，没有记原因。
被否决的方案：UNKNOWN，没有记录。
出处：design 的 QUES-B（「用户 2026-12-25 决定」）；commit `bba875c0`。

<a id="ard-c"></a>

### ARD-C

OAuth client 是让 `rclone` 以用户身份登录 Google 所用的一对 id 和 secret。
理由：`rclone` 共用的 client 正在停用，2026-12-12 Google 拒绝了一次通过它的登录，错误是 `Error 403: rate_limit_exceeded`。
代价：用户要在 Google Cloud console 里自己建一个 client。
被否决的方案：用 `rclone` 共用的 client。
出处：SKILL.md 的 Google Takeout 一节；design 的 DSGN-E。由谁定的：UNKNOWN。

<a id="ard-b"></a>

### ARD-B

理由：`gio` 用一次请求传完整个文件；从挂载路径读同一个文件，测得慢约 20 倍（1.7 MB/s 对 34 MB/s）。
代价：`gio copy` 会覆盖它的目标，所以脚本先写成带 `.part` 后缀的临时文件，核对以后才改名。
被否决的方案：从挂载路径直接读。
出处：`personal-skills/import-media/import_media.py` 的注释；design 的 Implementation Decisions 一节。由谁定的、在哪一天测的：UNKNOWN。

<a id="ard-a"></a>

### ARD-A

理由：相机清空存储卡以后会重复使用文件名，不同批次的文件可能同名。
被否决的方案：写进已有的目录，例如 `data/gopro/DCIM`。那里的文件是照片库项目的源文件，必须保持原样。
出处：SKILL.md 的 Where things go 和 Anti-Patterns 两节。由谁定的：UNKNOWN。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：从 design、git 历史和 SKILL.md 整理出 ARD-A 到 ARD-I |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
