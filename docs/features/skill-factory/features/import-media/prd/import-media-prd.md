---
feature: import-media
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# import-media — 需求

本篇写 `import-media` 这个 skill 要做到什么。skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent 怎么做一类事。
实现见 [design](../design/import-media-design.md)，决策见 [decision-history](../decision-history/import-media-decision-history.md)。
本篇是 2026-12-26 从已经写好的 skill 和 design 反过来整理的。用户当初提出它的对话没有找到，所以下面的需求没有用户原话，查不到的写 UNKNOWN。

## Overview

`import-media` 把新的照片和视频搬到本机的照片盘上。来源有两个：GoPro 相机，和 Google Drive 上的 Google Takeout 包。
Google Takeout 是 Google 的数据导出服务，它把导出的照片打成 zip 包。
这个 skill 原来只在用户的机器上，2026-12-25 用户决定提交进仓库（design 的 QUES-B）。
用户最初在哪次对话里、为什么提出它：UNKNOWN。

## Goals and Success Metrics

目标一：新的照片和视频到了照片盘上，每一个都核对过，并且查得到从哪里来。
目标二：来源和盘上已有的文件都不受影响。
一次导入算成功的条件：GoPro 运行的最后一行写着 `failed=0`，Takeout 运行的最后一行写着 `failed_files=0`（SKILL.md 的 Process 一节；design 的 [DSGN-D](../design/import-media-design.md)、[DSGN-F](../design/import-media-design.md)）。
别的可量化指标：UNKNOWN，没有记录。

## User Stories

- 作为用户，我接上 GoPro，想把里面的新文件放到照片盘上。
- 作为用户，Drive 里到了一个新的 Takeout 包，我想把它下载并解开到照片盘上。
- 作为用户，我想先看到这次要复制多少、盘上够不够放，再决定要不要真的开始。

## Functional Requirements

每一条后面写明出处。没有另外说明的，都是从 SKILL.md 和脚本 `import_media.py` 现在的做法整理的，用户没有逐条确认。

**PRD-A 从两个来源导入。** 把 GoPro 相机和 Google Takeout 包里的新照片、视频导入本机的照片盘（SKILL.md 的 description）。

**PRD-B 来源只读，什么都不删。** 相机上、Drive 上和照片盘上已有的文件，都不删除、不改名、不移动、不覆盖（SKILL.md 开头和 Quality Gates 一节）。
脚本只会删它自己没有复制完的临时文件。

**PRD-C 先试跑，再真跑。** 真的复制之前先试跑一次：只列出要复制什么、一共多大，并把结果给用户看（SKILL.md 的 Quality Gates 一节）。

**PRD-D 试跑和真跑处理同一批包。** Takeout 的试跑和真跑必须处理同一批 zip 包：Drive 上有、本机还没有的那些。
这是 agent 2026-12-25 定的（[ARD-F](../decision-history/import-media-decision-history.md#ard-f)）。

**PRD-E 每个副本都核对，并留下记录。** 相机文件核对大小，Takeout 里的文件核对 sha256。sha256 是由文件内容算出的一串校验值，内容不同，值就不同。
每个复制成功的文件在清单里记一行，写明从哪里来、放到哪里和它的 sha256（SKILL.md 开头）。

**PRD-F 已经导入过的不再复制。** 留在存储卡上的旧文件和已经解开过的 Takeout 包，再次运行时跳过（SKILL.md 的 Where things go 和 Process 两节）。

**PRD-G 失败要如实报告。** 每一条失败都告诉用户。运行没有以 `failed=0` 结束时，不能说存储卡可以清空（SKILL.md 的 Quality Gates 一节）。

**PRD-H 不写死某台机器的路径。** 照片盘和日志目录的位置从环境变量或本机的配置文件读，仓库里不写。两处都没有时，脚本停下并说明要设什么（[ARD-E](../decision-history/import-media-decision-history.md#ard-e)）。

**PRD-I 用户点名哪个来源就跑哪个。** 用户要做定期导入而没有点名时，两个都跑，先 GoPro，后 Takeout。
这是 agent 2026-12-25 定的（[ARD-G](../decision-history/import-media-decision-history.md#ard-g)）。

## Out of Scope

- 整理、去重和改名照片库：归照片库项目。
- 腾出相机或 Drive 的空间：本 skill 从不删除（PRD-B）。
- 手机和别的相机：只支持 GoPro 和 Google Takeout。

出处是 SKILL.md 的 When NOT to Use 一节（design 的 [DSGN-A](../design/import-media-design.md)）。用户划这条范围的原话没有找到，属于 UNKNOWN。

## Resources Needed

- **限制：** Takeout 要导出成 `.zip`（design 的 [DSGN-E](../design/import-media-design.md)）；一个包解开以后 zip 还留着，大约要占它两倍大小的空间（design 的 [DSGN-F](../design/import-media-design.md)）。
- **偏好：** UNKNOWN，没有记录。
- **时间：** 没有记录期限，属于 UNKNOWN。SKILL.md 记了一个测得的速度：USB 2 上约 30 MB/s，100 GB 大约一小时（design 的 [DSGN-D](../design/import-media-design.md)）。
- **资源：** 一块可以写入的照片盘；用户要把相机接上电脑并设成 MTP（相机通过 USB 传文件的一种方式）。用 Takeout 时，用户要先做一次性的设置（design 的 DSGN-E）。
- **工具：** Python 3；`gio` 用来读相机，`rclone` 用来读 Drive；`findmnt` 和 `lsusb` 用来检查盘和相机。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：从 SKILL.md、脚本和 design 整理出 PRD-A 到 PRD-I（tracker cicidi/agent-job-tracker#156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | Goals、Out of Scope 和 Resources Needed 里的四句注明出处 design 的 DSGN-A、DSGN-D、DSGN-E、DSGN-F（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 PRD-B：说法和出处、现在的实现对齐 |
