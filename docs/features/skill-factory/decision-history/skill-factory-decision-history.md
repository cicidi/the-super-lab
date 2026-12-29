---
feature: skill-factory
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# skill-factory — Decision History

本篇记录 skill-factory 作为一个整体的决策。
需求见 [PRD](../prd/skill-factory-prd.md)，设计见 [design](../design/skill-factory-design.md)。
单个 skill 的决策写在它自己的子 feature 里（`docs/features/skill-factory/features/<skill>/decision-history/`）。

决策只增加、不删除。被推翻的决策划掉，并指向取代它的那一条。
新决策用字母编号。编号 0001 到 0130 的旧决策保留原号，放在后面单独一节（[ARD-F](#ard-f)）。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-T | 2026-12-27 | 一行 `offline: true` 让 skill 不上网、不往外发；规则只写在 `CONVENTIONS.md`，五个 skill 引用 |
| ARD-S | 2026-12-27 | skill 不靠 spec 也完整：照着 skill 做事要用的规则、取值和格式都写在 skill 自己的文件里（这个说法是 agent 对用户原话的理解） |
| ARD-R | 2026-12-27 | `CONVENTIONS.md` 和 skill 一起部署；所有 skill 共用的规则只写在它里面，skill 引用它；skill 怎么引用，写在它的 Citing 一节 |
| ARD-Q | 2026-12-27 | 必须赶在动手之前加载的 skill，描述里写上用户平时的说法，再写一句「先加载它」（agent 推荐） |
| ARD-P | 2026-12-27 | 本机的 skill 由用户点名才收进 `personal-skills/`，不按调用次数自动收 |
| ARD-O | 2026-12-26 | 检查全部 skill：致命的问题直接改；移除 `english-grammar-fix`，spec 留作记录；其余不合并 |
| ARD-N | 2026-12-26 | `devil-advocate` 恢复成单独的 skill，有自己的 spec；spec-review 让出这几个触发词 |
| ARD-M | 2026-12-26 | 删除 discovery-research 和 downstream-delivery 两个 feature，它们的 skill 链搬进本 feature 的 design；spec-write 和 spec-review 在这里各有一份 spec |
| ARD-L | 2026-12-25 | 移除 `multi-model-team` 这个 skill；没有取代者，spec 留作记录 |
| ARD-K | 2026-12-25 | 管理 skill 的那个 skill 由 `skill` 改名为 `skill-builder`，仍是一个 skill、四种用法 |
| ARD-J | 2026-12-25 | 在这里写的每个 skill 都有 SDD spec，导入的 skill 在第一次修改前补上；流程图画在 design 的 Flow 一节里；`SKILL.md` 写明 spec 在哪；新建和修改 skill 都先改 spec |
| ARD-I | 2026-12-25 | Claude Code 里 skill 带包名作前缀：自己写的 `the-super-lab`，个人用的 `the-super-lab-personal`，导入的用原仓库名；源文件和另两个工具用裸名 |
| ARD-H | 2026-12-14 | `CONVENTIONS.md` 放回 git；`personal-skills/` 继续公开；仓库里不放个人数据 |
| ARD-G | 2026-12-14 | skill 分三个目录：`skills/`、`import-skills/`、`personal-skills/`，名字不加前缀；安装时装到一起 |
| ARD-F | 2026-12-13 | 总文档按现在的实现重写；正文只写现状，旧说法在本篇划掉；旧编号 0001 到 0130 保留 |
| ARD-D | 2026-11-23 | 安装由 walter-worker 的安装脚本完成，装进 Claude Code、Cursor 和 OpenCode |
| ARD-E | 2026-11-04 | doc-review 改名 spec-review，doc-organize 改名 spec-organize；文档规则归 SDD |
| ARD-C | 2026-08-02 | 和 walter-worker 运行有关的 skill 搬到 walter-worker |
| ~~ARD-B~~ | ~~2026-08-02~~ | ~~只留 `skills/` 和 `personal-skills/` 两个目录，名字不加前缀~~ 已被 [ARD-G](#ard-g) 取代 |
| ARD-A | 2026-08-02 | 把 38 个 skill 里近似的合并成 10 个，一个入口用子命令或提问分支 |

## 早期决策（0001 到 0130）

第 0001 到 0126 条由 14 份按天的记录合并而来，那些记录是从会话和提交里自动生成的，用词保持原样。
日期写 unknown 的，是当时没有记下日期。原表的 Status 和 Supersedes 两列对每一条都是 accepted 和 —，没有信息，已去掉。
划掉的是结果已经不再成立的决策。没有划掉的，不代表每一条都核对过：它们多数是“某天做了某件事”的记录。

| 编号 | Date | Decision |
|---|---|---|
| 0001 | 2026-06-10 | fix: skill-create quality gate improvements from round-01 review |
| 0002 | 2026-06-10 | docs: round-01 agent-B evaluation — both skills PASS |
| ~~0003~~ | ~~2026-06-10~~ | ~~skill: add skill-edit and skill-import from round-01 Agent-A~~ 已被 [ARD-A](#ard-a) 取代 |
| 0004 | 2026-06-10 | chore: remove ai-worker-skills, fix skill-create description and references |
| 0005 | 2026-06-10 | docs: implementation plan for skill-factory bootstrap |
| 0006 | 2026-06-10 | docs: add skill-factory bootstrap design spec |
| ~~0007~~ | ~~2026-06-10~~ | ~~refactor: move skills into walter-worker-skills namespace~~ 已被 [ARD-B](#ard-b) 取代 |
| 0008 | 2026-06-10 | feat: initialize skill-factory project with skill-create |
| 0009 | 2026-06-10 | Public open source repository |
| ~~0010~~ | ~~2026-06-10~~ | ~~Directory structure: ai-worker-skills/ for own skills, import/ for imported, personal/ for private~~ 已被 [ARD-B](#ard-b) 取代 |
| ~~0011~~ | ~~2026-06-10~~ | ~~Naming convention: ai-worker-skills get prefix 'ai-worker-', imports keep original name~~ 已被 [ARD-B](#ard-b) 取代 |
| ~~0012~~ | ~~2026-06-10~~ | ~~Use Claude Code local marketplace via extraKnownMarketplaces~~ 已被 [ARD-D](#ard-d) 取代 |
| ~~0013~~ | ~~2026-06-10~~ | ~~skill-import skill behavior: fetch, extract, write metadata, register in marketplace~~ 已被 [ARD-D](#ard-d) 取代 |
| ~~0014~~ | ~~2026-06-10~~ | ~~META.yaml schema with source, upstream_commit, license, imported_at, imported_by, note~~ 已被 [skill-builder 的 ARD-J](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-j) 取代 |
| ~~0015~~ | ~~2026-06-10~~ | ~~CI workflow to validate import metadata completeness~~ 已被 [skill-builder 的 ARD-K](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-k) 取代 |
| 0016 | 2026-06-10 | Test flat vs nested SKILL.md structure |
| ~~0017~~ | ~~2026-06-10~~ | ~~OpenCode installation: git plugin + project-level symlink~~ 已被 [ARD-D](#ard-d) 取代 |
| 0018 | 2026-06-10 | Personal skills symlinked directly, gitignored, not in marketplace |
| ~~0019~~ | ~~2026-06-11~~ | ~~skill: add walter-worker-devil-advocate — multi-agent adversarial review for specs and design docs~~ 已被 [ARD-A](#ard-a) 取代 |
| 0020 | 2026-06-11 | skill: add 5 migrated coworker skills |
| 0021 | 2026-06-11 | feat(skill-create): Phase 0 multi-source search — GitHub (>=10 repos), web search, import-vs-inspire |
| ~~0022~~ | ~~2026-06-11~~ | ~~refactor: three-directory structure with walter-worker- prefix naming~~ 已被 [ARD-B](#ard-b) 取代 |
| ~~0023~~ | ~~2026-06-11~~ | ~~fix(skill-import): add author preservation, import/ subdirectory, and anti-pattern for lost authorsh~~ 已被 [ARD-B](#ard-b) 取代 |
| 0024 | 2026-06-11 | docs: final verification logs and bootstrap summary |
| 0025 | 2026-06-11 | fix(tdd): optimize description and overview per skill-factory conventions |
| ~~0026~~ | ~~2026-06-11~~ | ~~skill: import tdd from mattpocock/skills~~ 已被 [ARD-A](#ard-a) 取代 |
| ~~0027~~ | ~~2026-06-12~~ | ~~skill: add walter-worker-work-review — 2-agent gatekeeper for work acceptance sign-off~~ 已被 [ARD-A](#ard-a) 取代 |
| ~~0028~~ | ~~2026-06-18~~ | ~~skill: add walter-worker-contrarian-review — 5-agent adversarial document review~~ 已被 [ARD-A](#ard-a) 取代 |
| 0029 | 2026-06-23 | chore: remove self-heal/self-analyze from personal-skills (in walter-worker-skills) |
| 0030 | 2026-06-23 | chore: remove self-strain |
| 0031 | 2026-06-23 | fix: add english-grammar-fix (was untracked) |
| 0032 | 2026-06-23 | refactor: rename self-patch to english-grammar-fix |
| 0033 | 2026-06-23 | chore: remove skills deleted from walter-worker (flow-*, connect-*, doc-review, bug-sleuth, bug-create |
| 0034 | 2026-06-23 | chore: remove gate-* skills (not in walter-worker scope) |
| 0035 | 2026-06-23 | chore: remove self-init (walter-worker skills/init/ is more current) |
| ~~0036~~ | ~~2026-06-23~~ | ~~feat: add self-heal and self-analyze skills~~ 已被 [ARD-A](#ard-a) 取代 |
| 0037 | 2026-06-23 | chore: remove session-memory (moved to walter-worker) |
| 0038 | 2026-06-23 | chore: remove initiative-create/edit (moved to walter-worker) |
| 0039 | 2026-06-23 | refactor: rename skills to simplified naming, migrate 21 AI coworker skills |
| 0040 | 2026-06-23 | chore: remove docs/superpowers from tracking, add to gitignore |
| 0041 | 2026-06-23 | feat: add auto-tdd, session-memory, initiative-create/edit skills; add contrarian-review Mode 1 |
| 0042 | 2026-06-24 | fix: re-apply skill fixes lost during rebase (frontmatter + sections) |
| 0043 | 2026-06-24 | chore: contrarian review overhaul — source repo enforcement, naming cleanup, tests, docs |
| 0044 | 2026-07-01 | skill: add tmux-status-bar — tmux bar with project, git, and initiative context |
| 0045 | 2026-07-02 | fix: remove walter-worker- prefix from 4 skill frontmatter names |
| 0046 | 2026-07-14 | skill: add multi-model-team — GLM 5.2 architect + DeepSeek v4 Pro worker orchestration |
| 0047 | 2026-07-17 | fix: knowledge-repo is separate repo at different path, not under project/ |
| 0048 | 2026-07-17 | docs: clarify knowledge-repo is separate repo, add CLAUDE.md reference example |
| 0049 | 2026-07-17 | docs: add INDEX.md generation workflow + content summary column |
| 0050 | 2026-07-17 | refactor: filename must include type suffix |
| 0051 | 2026-07-17 | docs: add naming anti-pattern rule — no generic file names |
| ~~0052~~ | ~~2026-07-17~~ | ~~feat: add state type (10 types). state files: dated, overwrite not append~~ 已被 [ARD-E](#ard-e) 取代 |
| 0053 | 2026-07-17 | fix: remove dates from suffix section examples |
| 0054 | 2026-07-17 | refactor: no dates on any file with Change Log (all 8 main types) |
| 0055 | 2026-07-17 | fix: split naming — dated vs dateless types |
| 0056 | 2026-07-17 | feat: add 22 skills migrated from walter-worker |
| ~~0057~~ | ~~2026-07-17~~ | ~~feat: add doc-organize skill (9 doc types, 6 stages, INDEX.md)~~ 已被 [ARD-E](#ard-e) 取代 |
| 0058 | 2026-07-18 | skill: add image review gate + scatterbrain design system to youtube-research-pipeline |
| 0059 | 2026-07-18 | skill: add youtube-research-pipeline — end-to-end YouTube video research pipeline with 3-agent deep |
| 0060 | 2026-07-18 | skill: add pic-to-txt — extract text from image folders using OCR + LLM refinement |
| 0061 | 2026-07-18 | feat: add transcript refinement step using LLM + metadata + comments |
| 0062 | 2026-07-18 | feat: add screenshot+OCR tier for burned-in subtitles |
| 0063 | 2026-07-18 | feat: add full transcription pipeline to youtube-summarize skill |
| 0064 | 2026-07-18 | feat: add youtube-summarize skill for summarizing YouTube video content |
| 0065 | 2026-07-22 | skill: add transcribe-audio — local GPU Whisper audio-to-text |
| 0066 | 2026-07-22 | skill: add create-video-workflow v3 — 7-phase human-in-the-loop content factory |
| 0067 | 2026-07-22 | skill: enhance skill-create — add Phase 3 Precision & Examples with legal-clause bounds and 2-3 exam |
| 0068 | 2026-07-22 | docs: add orphan folder cleanup step to doc-organize reorganize workflow |
| 0069 | 2026-07-23 | skill(luma-event-scout): add Robotics Reading Club to seed calendars |
| 0070 | 2026-07-23 | skill(luma-event-scout): add form filling rules + verification gate |
| 0071 | 2026-07-23 | skill(luma-event-scout): move personal info to ~/.person_info.md |
| 0072 | 2026-07-23 | skill(luma-event-scout): replace scraping with public API, clean up failed approaches |
| 0073 | 2026-07-23 | skill(luma-event-scout): note __NEXT_DATA__ 20-event limit, add Playwright scroll strategy |
| 0074 | 2026-07-23 | skill(luma-event-scout): lower hackathon prize threshold to K+ |
| 0075 | 2026-07-23 | skill(luma-event-scout): add hackathon prize/host quality gates |
| 0076 | 2026-07-23 | skill(luma-event-scout): clarify hackathons are acceptable with speaker gate |
| 0077 | 2026-07-23 | skill(luma-event-scout): add __NEXT_DATA__ JSON extraction method |
| 0078 | 2026-07-23 | skill(luma-event-scout): expand to entire Bay Area — SF + South Bay + Peninsula |
| 0079 | 2026-07-23 | skill(luma-event-scout): add broad AI search, hard speaker gate, dual-list output |
| 0080 | unknown | Add 'variant': 'thinking-high' to the build agent in opencode config |
| ~~0081~~ | ~~unknown~~ | ~~重建三个平级的 skill 目录：walter-worker-skills、import-skills、personal-skills~~ 已被 [ARD-B](#ard-b) 取代 |
| ~~0082~~ | ~~unknown~~ | ~~walter-worker-skills 和 personal-skills 下的 skill 在 name 字段加 walter-worker- 前缀，文件夹名不改；import-skills 不加前缀；修~~ 已被 [ARD-B](#ard-b) 取代 |
| 0083 | unknown | 在 skill-create 的 Phase 0 增加 GitHub 搜索（≥10 repo）和 Web 搜索，并提供 import/吸收灵感/自建三种决策分支 |
| ~~0084~~ | ~~unknown~~ | ~~在 ~/.claude/CLAUDE.md 添加规则：每次请求至少问1-3个 clarify 问题，除非置信度≥90%~~ 已不成立：全局 `CLAUDE.md` 现在规定把握超过 80% 就直接做 |
| 0085 | unknown | 为 skill-import 增加 metadata.source_author 和 metadata.source_url 字段，并在 Quality Gates 中验证 |
| ~~0086~~ | ~~unknown~~ | ~~导入的 skill 放入独立的 import-skills/ 目录，而非 walter-worker-skills/import/~~ 已被 [ARD-B](#ard-b) 取代 |
| 0087 | unknown | 保留并修复 skill-create 作为自举起点，而非从头重建 |
| 0088 | unknown | Follow exact skill-create process phases (0->1->2->3->4) for skill-edit creation |
| ~~0089~~ | ~~unknown~~ | ~~Use provided requirements as user answers during interview (Phase 1)~~ 已被 [ARD-F](#ard-f) 取代 |
| 0090 | unknown | Accept default factor weights (Accuracy 0.4, Edge cases 0.3, Readability 0.15, Speed 0.1, Tool integ |
| 0091 | unknown | Build SKILL.md following opencode 5-field frontmatter format and CONVENTIONS.md body structure with |
| 0092 | unknown | Include anti-patterns section in SKILL.md |
| 0093 | unknown | Include quality gates section that blocks if violated (MUST gates) |
| 0094 | unknown | Present diff summary and get user approval before editing (Step 4) |
| 0095 | unknown | Use Edit tool for targeted changes, never Write on entire file, never create new file |
| 0096 | unknown | Run quality gates before commit; MUST gates block publish |
| 0097 | unknown | Use conventional commit message format: skill(<name>): <imperative verb> <description> |
| 0098 | unknown | Output only final SKILL.md content at end, not actually create files or commit |
| 0099 | unknown | Redirect to skill-create if target skill doesn't exist or change is ≥80% rewrite |
| 0100 | unknown | Skip interview phase and go directly to build with pre-specified requirements |
| 0101 | unknown | Use webfetch (preferred) or curl to fetch source SKILL.md |
| 0102 | unknown | Auto-convert frontmatter: map name to kebab-case, rewrite description to start with 'Use when...', d |
| 0103 | unknown | Auto-adapt body sections: map Philosophy→overview, Anti-Pattern→Anti-Patterns, Workflow→Process, Che |
| 0104 | unknown | Implement Ambiguity Triggers: ask user one question at a time only when mapping is ambiguous (no lic |
| 0105 | unknown | Define Quality Gates as MUST (block commit) and NICE (warn only) checklists |
| 0106 | unknown | Include Anti-Patterns section with four specific anti-patterns |
| 0107 | unknown | Target <150 lines but accept 186 lines due to required content (conversion table, gates, anti-patter |
| 0108 | unknown | Tighten NICE gate 'Body < 500 lines' to '< 150 lines' in skill-create |
| 0109 | unknown | Add 'Anti-Patterns section present' as NICE gate in skill-create |
| 0110 | unknown | Add 'Quality Gates section with MUST/NICE checkboxes' as NICE gate in skill-create |
| 0111 | unknown | Add 'Philosophy-driven overview' as NICE requirement in skill-create Phase 2 |
| 0112 | unknown | Add 'No deploy/ concept' prohibition as MUST gate in skill-create |
| 0113 | unknown | Add 'description ≤ 500 chars' as NICE gate in skill-create |
| 0114 | unknown | Accept Agent-B's assessment that skill-edit and skill-import have zero MUST violations |
| 0115 | unknown | Commit changes to skill-create and report with specific commit message |
| ~~0116~~ | ~~unknown~~ | ~~Use main agent orchestration with stateless subagents for each round (con, pro, judge) in devil-advo~~ 已被 [ARD-A](#ard-a) 取代 |
| ~~0117~~ | ~~unknown~~ | ~~Change output path for devil-advocate from project default to {project-path}/docs/devil-advocate/YYY~~ 已被 [ARD-A](#ard-a) 取代 |
| ~~0118~~ | ~~unknown~~ | ~~Create two output files for devil-advocate: discussion.md (full debate) and report.md (summary).~~ 已被 [ARD-A](#ard-a) 取代 |
| ~~0119~~ | ~~unknown~~ | ~~Limit debate to max 5 rounds, then fall back to 3-agent majority vote on unresolved points.~~ 已被 [ARD-A](#ard-a) 取代 |
| 0120 | unknown | Use triggers 'review spec', '杠精', 'devil advocate', 'adversarial review' for devil-advocate skill. |
| 0121 | unknown | Use sequential two-agent architecture (Collector then Reviewer) without auto-retry for work-review s |
| 0122 | unknown | Agent 1 (Collector) writes a test plan (scenarios, types, steps) but no executable test code. |
| 0123 | unknown | Agent 2 (Reviewer) executes the test plan by running existing UT/FT, writing Playwright for E2E, and |
| ~~0124~~ | ~~unknown~~ | ~~Output for work-review goes to {project-path}/docs/work-review/YYYY-MM-DD-<topic>/ with acceptance.m~~ 已被 [ARD-A](#ard-a) 取代 |
| 0125 | unknown | Use triggers 'work review', 'acceptance', 'sign off', 'verify work' for work-review skill. |
| 0126 | unknown | Compress SKILL.md to under 150 lines to pass quality gate. |
| 0127 | 2026-09-25 | Consolidated fourteen per-day decision records into this single append-only history |
| ~~0128~~ | ~~2026-09-25~~ | ~~Folded the design/ directory into the spec's Design sections; design is not one of the six types~~ 已被 [ARD-F](#ard-f) 取代 |
| ~~0129~~ | ~~2026-09-25~~ | ~~Marked the skill-factory documents stale rather than rewriting them to match the code~~ 已被 [ARD-F](#ard-f) 取代 |
| ~~0130~~ | ~~2026-09-25~~ | ~~Four documents keep their own section shapes instead of the standard template; reported, not forced~~ 已被 [ARD-F](#ard-f) 取代 |

## Evidence Appendix

<a id="ard-t"></a>

### ARD-T

**Depends on:** [ARD-R](#ard-r)

**决策。** 加一个离线开关：`CLAUDE.local.md` 或 `~/.claude/CLAUDE.md` 里的一行 `offline: true`。打开后 skill 不上网搜，issue 写成本地文件，回复里写明跳过了什么。Claude Code 里再用一个 hook 拒绝 `WebSearch` 和 `WebFetch`。

**原因。** 用户 2026-12-27 交来的问题清单（2026-12-23）里有一条：`research`、`devil-advocate`、`bug` 会往外发查询或内容，没有设置能关掉；在数据不许外发的机器上，只能整个不用。用户同意先做这一项（「2 ok」）。
写法照 `tracker:` 一行，用户只需要记一种写法，不装 walter-worker 也能用。查的时候发现 `spec-review` 和 `skill-builder` 也会自己上网搜，一起管（agent 定）。

**否决的方案。** 环境变量：换一个终端就没了，在文件里也看不见。每个 skill 各写一遍规则：违反 ARD-R。只写规则、不加 hook：2026-12-27 实测，请求里明写「上网查」时，`research` 把查开关和上网搜放在同一步里发出去；改过措辞以后，三次里仍有一次先搜了。

**Dependency review:** spec-driven-development/ARD-EF、ARD-S、ARD-R 2026-12-28 keep: 离线开关和规则写在哪一处无关（agent 判的，用户还没看过）。

<a id="ard-s"></a>

### ARD-S

**Depends on:** [ARD-R](#ard-r), [ARD-J](#ard-j), spec-driven-development/ARD-EF

**决策。** skill 不靠 spec 也完整。模型照着一个 skill 做事时要用的规则、取值和格式，都写在这个 skill 自己的文件里。同一个文件夹里已经有文件写着的，用相对链接引用那个文件。同一个包里别的 skill 的文件和 `CONVENTIONS.md` 也算 skill 这一侧，照 Citing 一节引用（[ARD-R](#ard-r)）；不能拿来代替规则的只是 spec。

**原因。** 用户 2026-12-27 说（会话 3dad7f41）：「skill 不要引用 spec 里的东西，因为 spec 和 skill 以后会在独立的地方」，又说：「引用的话要用相对路径…这个俩文件以后不太可能在一起，所以不要把它们用这个相对路径然后呢就老老实实写一遍吧」。agent 同一天问：「spec 和 skill 分开以后，skill 里的 `Spec:` 那一行怎么办？」用户答：「spec 重新写一遍」。
前两句在 [ARD-R](#ard-r) 里已经引过，那里定的是「skill 不拿对 spec 的引用代替规则」。SDD 的 ARD-EF 当时写着：spec 和 skill 以后分开放只是用户说的打算，还不是一条单独的决定。本条把它记成决定。
同一天做了三份清查，28 个 skill 文件夹逐个读过，找到 7 个 skill 离开 spec 就做不全：spec-write、spec-organize、spec-review、wayfinder、spec-ticket、spec-pipeline、skill-builder。其中 skill-builder 的两处在 ARD-R 那次已经改好。
清查记录在 `docs/features/spec-driven-development/raw/research/2026-12-27-decisions/` 下，文件名是 `skill-self-contained-0.md`、`skill-self-contained-1.md`、`skill-self-contained-2.md`。

**规则。** 现行写法见 `CONVENTIONS.md` 的 Citing 一节，这一节这次没有改。这次要做的事见 impl-plan 的 [IMPL-L](../impl-plan/skill-factory-impl-plan.md#impl-l--skill-要用的-spec-内容写进-skill)。

**谁定的。** 用户 2026-12-27 定的：skill 不引用 spec 里的东西，要用的老老实实写一遍；问到 `Spec:` 一行时答「spec 重新写一遍」。

agent 定的，用户还没看过：

- 用户的这三句话，带这次改动的 agent 读成「skill 不靠 spec 也完整，模型要用的都写在 skill 里」。这是 agent 的理解，不是用户的原话。
- 清查找到的缺口都补进 skill。spec-review 这次只补一处：只用一个编号表示范围的那一句。
- 这次不改、留着问用户的有两样。一是 `Spec:`、`Authoritative spec:`、`Contract authority:` 这几行和它们的写法。二是 spec-write、spec-review、spec-ticket 里「skill 和 spec 不一致时以契约或 design 为准」的句子，连同查这些句子的测试。
- `import-skills/` 下的文件只改本仓库自己加的段落，不动上游的原文。
- spec 里要求 skill 指向 spec 的条款，先改条款和测试的文字，再改 skill。已知的是 spec-cleanup 的 DSGN-L 和 TST-R。
- research 按「仓库里有没有 `docs/features/spec-driven-development/`」分支的那一处不改。
- 同一天一并做的：spec-organize、spec-pipeline、research 三个文件夹里，拿文件名代替规则或格式的地方改成相对链接；只告诉模型读哪个文件的表和清单不动。用户说过这次引用的迁移是大规模改动。
- 加一个测试（test-plan 的 TST-AF）。

**否决的方案。** 趁 plugin 还带着 `docs/` 继续引用：spec 一搬走，被引用的规则就拿不到了；SDD 的实验里，被引用的文件不在时 24 次没有一次写对（[SDD 的 ARD-EF](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ef)）。现在就去掉 `Spec:` 一行：用户 2026-12-25 要过这一行（[ARD-J](#ard-j)），「spec 重新写一遍」说的是不是这一行还不清楚，所以先问。

**后来的修改。** 2026-12-28：「写在这个 skill 自己的文件里」也可以由脚本从 spec 原样复制，文件本身仍要完整，不链到 `docs/`。现在只有 `SPEC-STANDARD.md` 这样做，见 [SDD 的 ARD-EL](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-el)。

**Dependency review:** spec-driven-development/ARD-EF 2026-12-28 keep: 复制进来的文件也在 skill 自己的文件夹里，本条的要求仍然满足（agent 判的，用户还没看过）。

<a id="ard-r"></a>

### ARD-R

**Depends on:** [ARD-H](#ard-h), [ARD-I](#ard-i), [ARD-J](#ard-j), spec-driven-development/ARD-EF

**决策。** `CONVENTIONS.md`（写 skill 的规矩）和 skill 一起部署。所有 skill 共用的规则只写在它里面，skill 引用它，不各写一遍。skill 怎么引用，也写在那里，在 Citing 一节。

**原因。** agent 2026-12-27 问：`skill-builder` 的 `SKILL.md` 和 `CONVENTIONS.md` 要不要写上引用的规则。用户 2026-12-27 答：「CONVENTIONS md 是不是会和skill 一起部署 如果是 skill 也是写规则引用 .. 我建议一起部署」。
同一天查到的情况：`the-super-lab` 包以仓库根为根，所以装好的副本里有 `CONVENTIONS.md`；另外四个包以 `import-skills/` 或 `personal-skills/` 为根，里面没有它（design 分篇的 [DSGN-BE](../design/skill-factory-design-namespace.md)）。在这之前，本仓库没有测试查它在不在 git 里。
调查记录是 `docs/features/spec-driven-development/raw/research/2026-12-27-decisions/conventions-ships.md`。

**规则。** 现行写法见 `CONVENTIONS.md` 的 Citing 一节。定下的是四条：

- 一个 skill 文件夹里的规则写一处，同一个文件夹里别的文件用相对链接引用它。
- skill 不拿对 spec 的引用代替它要用的规则，要用的自己写一遍。用户同一天说：「skill 不要引用 spec 里的东西，因为 spec 和 skill 以后会在独立的地方」，又说：「…这个俩文件以后不太可能在一起，所以不要把它们用这个相对路径然后呢就老老实实写一遍吧」。
- 所有 skill 共用的规则写在 `CONVENTIONS.md`。`skills/` 下的 skill 引用它时写 `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`，后面带上那一节的名字。
- `import-skills/` 和 `personal-skills/` 下的 skill 读不到它，要用的规则自己写一遍。

**谁定的。** 用户 2026-12-27 定的：`CONVENTIONS.md` 和 skill 一起部署；skill 也用引用，规则只写一次。

agent 定的，用户还没看过：

- 用户说的「写规则引用」，agent 读成：规则在 `CONVENTIONS.md` 写一次，skill 引用它。这是 agent 的推断。
- 另外四个包不带 `CONVENTIONS.md`。这一点没有问用户。
- skill 这一侧的规则以 `CONVENTIONS.md` 的 Citing 一节为出处。`skills/spec-organize/SPEC-STANDARD.md` 留着 spec 文档的规则，skill 这一侧只用一句话引用 `CONVENTIONS.md`。
- `skill-builder` 的 create 和 edit 引用这一节，不再写一遍。它在检出（仓库在本机的一份工作目录）里做事，读检出里的那一份，所以只写文件名 `CONVENTIONS.md`。
- `CONVENTIONS.md` 里原来有一句让人去照抄一篇 spec 的 Flow 一节。按这条规则，这一句改成把写法直接写出来。
- `skill-builder` 的 import 第 7 步原来只写 spec 的一个编号（DSGN-BH），没写要做什么。按这条规则，改成把还差的两处写出来。
- `Spec:` 一行、它的两种写法和对它的检查，这次不改，留着问用户。
- 加三个测试（test-plan 的 TST-AE）；`tools/check_skills.py` 不改。

**否决的方案。** 在 `skill-builder` 的 `SKILL.md` 里把引用的规则再写一遍：两处以后会说得不一样。在 `import-skills/` 和 `personal-skills/` 里各放一份 `CONVENTIONS.md`：一份规则就有了三处。让 skill 用相对链接指向 `CONVENTIONS.md`：链接指到了 skill 文件夹外面，`check_skills.py` 会报 `escape`。

**Dependency review:** spec-driven-development/ARD-EF 2026-12-27 keep: ARD-EF 这次只加了一行，说 spec 和 skill 分开放现在是一条决定（[ARD-S](#ard-s)）；本条用到的「skill 不拿对 spec 的引用代替规则」没有变（agent 判的，用户还没看过）

**Dependency review:** spec-driven-development/ARD-EF 2026-12-28 keep: ARD-EF 又加了一个例外（由脚本复制整个文件）；本条用到的「skill 不拿对 spec 的引用代替规则」没有变（agent 判的，用户还没看过）。

<a id="ard-q"></a>

### ARD-Q

**Depends on:** none

**原因。** 描述只写「Use when the user wants TDD」这样的话时，小模型（Haiku 5.5）不加载 skill，直接动手。

**试出来的结果。** 2026-12-27，一次性仓库，只跑开头三步，数加载的次数。「没见过的说法」指描述里没有写进去的说法。

| skill | 请求 | 旧描述 | 新描述 |
|---|---|---|---|
| `auto-tdd` | 没见过的说法，中英文 | 0/6 | 8/8 |
| `bug` | 纠正 agent 的习惯，没见过的说法，中英文 | 0/6 | 7/8 |
| `spec-ticket` | 交接，写进描述的说法 | 0/2 | 4/4 |

`spec-ticket` 换成没见过的说法，用另一种写法试过，6 次都没加载；现在的写法没有试。不该加载的请求 9 次都没有加载。

**后来的修改。** 2026-12-27 又改了八个：`implement`、`wayfinder`、`domain-modeling`、`doc-protect`、`youtube-summarize`、`create-video-workflow`、`skill-builder` 和 `spec-ticket`。规则多一条：先概括哪一类请求，再举例。只堆例句时，换个说法就不加载：`implement` 和 `domain-modeling` 是 0/6，加上概括以后是 6/9。

常见说法 12 次全部加载。没见过的说法不稳定：`implement` 3/6，`domain-modeling` 3/3，`wayfinder` 3/4，`doc-protect` 3/7，`youtube-summarize` 2/2，`create-video-workflow` 和 `skill-builder` 都是 0/3，`spec-ticket` 的交接是 0/6。旧描述对同一批请求，除了 `youtube-summarize` 2/2，都是 0。不该加载的 10 次都没有加载。

同一天用全新的说法复测了 `auto-tdd` 和 `bug`：上表的描述只有 6/9 和 3/9。两个都改得更概括以后，另一批新说法是 6/6（旧 5/6）和 7/9（旧 0/9）；不该加载的 7 次没有加载。

**没有选的做法。** 全部改成以「Load this FIRST」开头：效果差不多，但和 "Use when" 开头的规定不一致。`research` 当时除外，它用这种开头明显更好（12/12 对 9/12）；2026-12-28 取消了这个例外。

**取消 `research` 的例外。** 2026-12-28（issue #145），Haiku 5.5，还是那 12 次没见过的说法。新写法把「先加载它」紧跟在第一句 "Use when …" 后面，不放在触发词之后：12/12，当时的描述也是 12/12。
不该加载的请求，新写法 0/3，当时的描述 1/3（「跑一下测试，告诉我有几个」）。
12 次很少，只说明没有看出变差；查资料的请求和属于别的 skill 的请求没有重测。

<a id="ard-p"></a>

### ARD-P

**Depends on:** none

**决策。** PRD-U 改成：用户点名要收哪个只在本机的 skill，才把它收进 `personal-skills/`。原来的要求是调用超过 10 次就收（用户 2026-07-24，会话 71979623）。

**原因。** agent 在 2026-12-25 定了不做自动收（design 的 QUES-E），PRD 却没有跟着改。用户 2026-12-27 说「按你的建议改 PRD-U，PRD-N 保留」（会话 f66ff85c），建议就是由用户点名。

**没有改的。** PRD-N（目录由脚本生成）照旧是要求；现在目录仍是手写的。

<a id="ard-o"></a>

### ARD-O

**决策。** 用户 2026-12-26 要求检查每个 skill 有没有价值、能不能合并、有没有旧的或错的内容，并说「致命问题直接改,不致命的,保留」（会话 24324874）。这里的致命问题，是指照着做会失败、会写错地方，或者会丢失、泄露数据。

**改了八处。** 每一处的 spec 也同时改了。

| skill | 原来的问题 |
|---|---|
| spec-publish | 链接写到 dashboard 不再读的目录 |
| skill-builder | `list` 列出的是 walter-worker 的 skill，本仓库的一个也没有 |
| bug | Report 带的标签不存在，建 issue 会失败 |
| bug | Heal 的记录有用户原话，却没有被 git 忽略 |
| import-media | 脚本路径指向旧副本，只装插件时不存在 |
| youtube-summarize | 只取英文字幕，中文视频被当成没有字幕 |
| tmux-status-bar | 同时连着两个会话时，路径会显示成另一个会话的 |
| luma-event-scout | 示例代码先用后定义，并且把 UTC 当成本地时间 |

**移除 `skills/english-grammar-fix/`。** 拿同一段埋了错误的英文，让读了和没有读这个 skill 的 agent 各试一次：没有读它的 agent 把语法错误全改对了，也没有动函数名和口语；读了它的 agent 留下一处没改，只把这一处列成建议。提交信息的格式另有 commit skill 管。没有别的 skill、工具或测试依赖它，2026-10-30 以来的对话记录里也没有调用过。要找回它，用 `git show f92098be:skills/english-grammar-fix/SKILL.md`。

**合并。** spec-pipeline 可以并进 spec-organize，但有三个工具写死了它的名字，合并的好处不大，这次不做。其余重叠的几对分工清楚，不合并。

<a id="ard-n"></a>

### ARD-N

**决策。** 恢复 `skills/devil-advocate/`，spec 在 [features/devil-advocate/](../features/devil-advocate/design/devil-advocate-design.md)。本条改掉 [ARD-A](#ard-a) 合并表里 devil-advocate 那一项；contrarian-review 和 work-review 仍在 spec-review 里。

**原因。** 用户 2026-12-26 的原话是「把devil-advoocate 弄回來. 但是一個skill 還有他的spec」（会话 24324874）。合并以后没有专门的正方，也没有 skill 负责挑战调查结论。

**旧决策。** 第 0116、0118、0119 条的内容由本条重新采用；第 0120 条的触发词里，只有「devil advocate」和「杠精」归它，「adversarial review」仍归 spec-review；第 0117 条（输出位置）没有恢复，见 [devil-advocate 的 ARD-B](../features/devil-advocate/decision-history/devil-advocate-decision-history.md#ard-b)。

<a id="ard-m"></a>

### ARD-M

**决策。** 删除 `docs/features/discovery-research/` 和 `docs/features/downstream-delivery/`。两篇 skill 链搬成本 feature 的分篇：[写 spec 之前](../design/skill-factory-design-chain-before-spec.md)和[从 spec 到代码](../design/skill-factory-design-chain-delivery.md)。`spec-write` 和 `spec-review` 在 `features/` 下各有一份 spec。quality-automation 的去向见 [SDD 的 ARD-DL](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dl)。

**原因。** 用户 2026-12-25 在会话 bec6e8cd 里问 discovery-research 是不是一个 skill，并要求「每一个skill单独一个spec」。它不是 skill：它和 downstream-delivery 都只描述一组 skill 怎么交接，那些 skill 在这里已经各有 spec。用户看过整理方案以后说：「可以，按这张表做，两个目录都删掉」。这推翻了 spec-ingest 的 ARD-N（原地改写，不删除），也推翻了 agent 当天定下的「留着」。

**搬走的和没搬的。** 两条链、还有用的已定问题（design 的 QUES-L 到 QUES-N）和没跑过的手工用例（test-plan 的 TST-T 到 TST-X）搬过来了。两份 PRD 和实现计划没有搬：需求写在各 skill 自己的 PRD 里，任务都已完成。
下面这些也没有搬，因为它们只说那两个 feature 自己：两边的 ARD-A（记下缺哪些章节）、DSGN-A 和 DSGN-B（旧入口 design 的位置和依赖）、discovery-research 的 QUES-A 到 QUES-D、downstream-delivery 的 QUES-B 到 QUES-F、QUES-H、QUES-I，以及已经通过的用例（discovery-research 的 TST-A 到 TST-D，downstream-delivery 的 TST-A、TST-B）。
[ARD-J](#ard-j) 里「共用一套 spec 的 skill 指向那一套」一句，对 spec-write 和 spec-review 不再适用。旧全文用 `git show 06a8bdb4:docs/features/<旧目录>/` 加文件路径来找。

**编号对照。** 别的文档和旧提交里的旧编号这样对应：

| 旧编号 | 现在 |
|---|---|
| discovery-research 的 DSGN-C 到 DSGN-G | DSGN-BJ 到 DSGN-BN |
| downstream-delivery 的 DSGN-C 到 DSGN-H | DSGN-BO 到 DSGN-BT |
| discovery-research 的 QUES-E | QUES-L |
| downstream-delivery 的 QUES-A | QUES-M |
| downstream-delivery 的 QUES-G | QUES-N |
| discovery-research 的 TST-E、TST-F | TST-T、TST-U |
| downstream-delivery 的 TST-C、TST-D、TST-E | TST-V、TST-W、TST-X |

**两条链跟着做的决定。** 这些决定不是在这里定的，分别记在下面的地方：

| 哪一件事 | 记在哪里 |
|---|---|
| 这一组的 skill 在 Claude Code 里各属于哪个包，名字带什么前缀 | [ARD-I](#ard-i) |
| 导入的 skill 和在本仓库写的 skill 各放在哪个目录 | [ARD-G](#ard-g) |
| 查清楚一件事从哪个 skill 进入；grilling 和 grill-with-docs 两个 skill 的去向 | [research 的 ARD-O](../features/research/decision-history/research-decision-history.md#ard-o) 和 [ARD-Q](../features/research/decision-history/research-decision-history.md#ard-q)；[grill-with-docs 的 ARD-I](../features/grill-with-docs/decision-history/grill-with-docs-decision-history.md#ard-i) |
| wayfinder 的访谈和查资料两个接口默认用哪个 skill，查资料的结果写到哪里 | [wayfinder 的 ARD-M](../features/wayfinder/decision-history/wayfinder-decision-history.md#ard-m) |
| research 在没有人在场时怎么查资料 | [research 的 ARD-M](../features/research/decision-history/research-decision-history.md#ard-m) 和 [ARD-W](../features/research/decision-history/research-decision-history.md#ard-w) |
| wayfinder 的地图和 brief 记在哪里，什么时候才建地图 | [SDD 的 ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct) |
| 一个 feature 在 tracker 上有几个总 issue | [SDD 的 ARD-DC](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dc) |
| tracker 是哪一个由谁来答，issue 带什么机器标签，本地 tracker 放在哪里 | walter-worker 的 install-and-uninstall 的 ARD-G。它不在本仓库；SDD 的 ARD-CT 末尾的「后来的修改」写了它改的地方 |
| research 这个 skill 的 spec 目录叫什么名字 | [research 的 ARD-X](../features/research/decision-history/research-decision-history.md#ard-x) |
| 写 spec 时的盲区由谁来发现 | [SDD 的 ARD-L](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-l)；[research 的 ARD-B](../features/research/decision-history/research-decision-history.md#ard-b) |
| spec 的 HTML 站点在 PR 合并以后发布到哪里 | [SDD 的 ARD-DA](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)；spec-publish 这个 skill 是怎么来的，见 [spec-publish 的 ARD-A](../features/spec-publish/decision-history/spec-publish-decision-history.md#ard-a) |
| 改了行为时哪几份 spec 文档要一起改 | [SDD 的 ARD-CZ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cz) |
| 任务状态和测试结果由谁写回 spec，这样的提交要不要审查 | [SDD 的 ARD-CY](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cy) 和 [ARD-DE](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-de) |
| 工单的状态和交接记在哪里 | [SDD 的 ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct) |
| 认领、完成、交接、接手这几个操作归哪个 skill | [spec-ticket 的 ARD-T](../features/spec-ticket/decision-history/spec-ticket-decision-history.md#ard-t) |
| implement 什么时候改工单的状态 | [implement 的 ARD-H](../features/implement/decision-history/implement-decision-history.md#ard-h) |
| implement 和 auto-tdd 怎么分工 | [implement 的 ARD-B](../features/implement/decision-history/implement-decision-history.md#ard-b) 和 [ARD-F](../features/implement/decision-history/implement-decision-history.md#ard-f) |
| implement 做完以后用哪个 skill 审查 | [implement 的 ARD-G](../features/implement/decision-history/implement-decision-history.md#ard-g) |
| to-spec 和 to-tickets 由哪两个 skill 取代 | [spec-ingest 的 ARD-E](../features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-e)；[spec-ticket 的 ARD-H](../features/spec-ticket/decision-history/spec-ticket-decision-history.md#ard-h) |
| spec-ingest 和 spec-write 各写什么 | [spec-ingest 的 ARD-B](../features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-b) 和 [ARD-I](../features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-i) |

<a id="ard-l"></a>

### ARD-L

**决策。** 删除 `skills/multi-model-team/`。这个 skill 让一个架构师模型拆任务、几个工人模型去实现。没有别的 skill 取代它。它的 spec（`docs/features/skill-factory/features/multi-model-team/`）留作记录，和以前移除的 skill 一样，design 开头写明已移除。

**原因。** 用户 2026-12-25 在会话 3614a260 里的原话：「这个 multi model team 不要了，删除。这个 skill 不要了。」当时 agent 正在问它的一个未决问题（拆分被否决后要不要再批准）。

**代价。** 它的 spec 里还开着的未决问题不再处理。已经装好的副本里这个 skill 还在，要等改动合并进 master、更新安装以后才消失。要找回它，用 `git show 49ce316d:skills/multi-model-team/SKILL.md`。

<a id="ard-k"></a>

### ARD-K

**决策。** 创建、修改、导入、列出 skill 的那个 skill，名字由 `skill` 改成 `skill-builder`。它仍是一个 skill，四种用法不变：`/skill-builder create`、`edit`、`import`、`list`。
源文件夹改成 `skills/skill-builder/`，spec 改成 `docs/features/skill-factory/features/skill-builder/`，三篇文档的文件名跟着改（一次 restructure）。改名以前的决策记录里写的 `/skill` 不改。

**原因。** 用户 2026-12-25 的原话：「skill 前缀改一下， 不要和 claude 里面skill 关键词 重名， 然后一个path 两个重复的skill 单词。 改成skillBuilder-create skillBuild-import 等等。」（会话 3614a260）。
名字写成 `skill-builder` 而不是 `skillBuilder`，因为 `CONVENTIONS.md` 规定 skill 的名字只用小写字母和连字符。

**代价。** 已经装好的副本里还是旧名字，要等改动合并进 master、更新安装以后才变。

**否决的方案。** 拆成 `skill-builder-create`、`skill-builder-edit`、`skill-builder-import`、`skill-builder-list` 四个 skill：agent 问了用户，用户选了「一个 skill，四种用法」。

<a id="ard-j"></a>

### ARD-J

**决策。** 在这里写的每个 skill 都有一份 SDD spec；导入的 skill 可以先没有，第一次在这里修改前补上。共用一套 spec 的 skill（SDD 那几个）都指向那一套，完全没有 spec 的 skill 才新建一份。
流程图画在 spec 的 design 那一个文件里，放在 Flow 一节，用中文。`SKILL.md` 里写一行说明 spec 在哪。新建和修改 skill 都先改 spec，再改 `SKILL.md`。导入别人的 skill 时不写 spec。

**后来的修改。** spec-write 和 spec-review 不再共用 SDD 那一套，各有一份 spec（[ARD-M](#ard-m)）。SDD 的 ARD-DY 曾让新写的 skill 少画流程图，SDD 的 ARD-EE 已撤回，本条照旧。

**原因。** 用户 2026-12-25 的原话：「每个skill 都应该有一个sdd spec 在spec 的design 文档里面画这个flow diagram 以后skill edit 应该先改sdd」（会话 3614a260）。新建 skill 也先写 spec，共用 spec 的 skill 指向那一套，这两点来自用户同一天的回答：「有些sdd 有一套统一个的spec ， 在skill 里面写上sdd的出处，下次好找，只有压根没有spec 的skill 才要创建spec ， skill edit skill create 都应该走sdd」。图用中文，是用户在同一次提问里选的「中文 (Recommended)」。
导入不写 spec，是用户同一天说的：「spec imprt 不用写spec」，agent 把它读成 skill import。用户当天确认了这个读法：「skillBuilder import 的时候不用重新写spec 直接import 就行， 除非我modify的时候我会开始 用skillBuilder 的 skill-edit 然后这个时候需要写spec」。

**否决的方案。** 在每个 skill 目录下放一份 `FLOW.md`：当天先这样做了，用户改了方向。把图放进 `SKILL.md`：agent 每次用这个 skill 都要把整个 `SKILL.md` 读进去，图会白占它能读的篇幅；而且同一件事会有两种说法。
把图单独放进一个分篇 `<spec>-design-flow.md`：当天也先这样做了，用户问「为什么不放在design 的md 文件里面」，并定下流程图代码不计入行数上限（spec-driven-development 的 ARD-DH），于是图又并回 design。

**代价。** 一个流程现在写在三处：`SKILL.md` 的步骤、design 的正文、Flow 一节的图，改一步要改三处。SDD 规定 AI 每次改文档不超过 10 行、200 字符，改图要拆成几次改（document-standard 的 QUES-J）。`skills/` 装成 plugin 后带着 `docs/`，它的 `Spec:` 一行写的是从 plugin 根目录起的路径；另外两个包不带 spec 文档，那里的 `Spec:` 一行写明 spec 在 the-super-lab 仓库里（ARD-I）。Flow 一节可以只有图，见 spec-driven-development 的 ARD-DI。

### ARD-I

**决策。** 每个 skill 属于一个包。Claude Code 把包名加在名字前面，例如 `the-super-lab:spec-write`。源文件、OpenCode 和 Cursor 里仍然用裸名。三个包和规则见 [design 分篇](../design/skill-factory-design-namespace.md)。
OpenCode 里也不按包分目录（用户 2026-12-25，design 的 QUES-H）。

**原因。** 用户想一眼分清哪些 skill 是自己写的、哪些是 Claude 自带的，并把它当作以后兼容和扩展的问题来定（用户 2026-12-25，会话 8613cccd）。
只有 Claude Code 有前缀，而前缀来自 plugin 的名字，所以不写进源文件。

**代价。** 导入的 skill 要拆成单独的包，walter-worker 的清单要跟着改。导入的 skill 有的被改过，前缀只说明它从哪里来。
原仓库自己发布了一个同名的 plugin `mattpocock-skills`。用户知道后仍然选这个名字（2026-12-25）。导入的 skill 也不能再用路径读 `skills/` 里的文件。

**否决的方案。** 在 `name` 里写冒号；给名字加连字符前缀；三个目录共用一个前缀；导入的叫 `the-super-lab-import` 或 `the-super-lab-mattpocock`。理由见 design 分篇的“没有选的做法”一节。

### ARD-H

**决策。** 三件事一起定：`CONVENTIONS.md`（写 skill 的规矩）放回 git；`personal-skills/` 的 9 个 skill 继续公开；公开的仓库里不放任何个人数据，包括 skill 和 spec 文档。

**原因。** `/skill` 新建 skill 时要读 `CONVENTIONS.md`，如果它不进 git，别的检出和别人那里都没有它（用户 2026-12-14，会话 8f2adb13）。仓库是公开的，个人数据放上去就收不回来。
需要个人资料的 skill 在运行时从仓库外的文件读，例如 luma-event-scout 读 `~/.person_info.md`。
同一天查了一遍：没有密钥、电话和地址；去掉了私有项目的名字、署名和几处个人情况。git 历史没有改写。

**否决的方案。** 把 `personal-skills/` 移出公开仓库（第 0018 条最初的要求）。

### ARD-G

**决策。** skill 分三个目录：`skills/` 放自己写的，`import-skills/` 放从别人那里导入的，`personal-skills/` 放个人用的。名字不加前缀。安装时三处的 skill 都装进各个工具自己的 skill 目录。

**原因。** 导入的 skill 是别人的作品，单独放是为了守住版权（用户 2026-12-13，会话 8f2adb13）。用户 2026-08-02 已经这样要求过，但提交 `93d4a4a` 没有照做（见 ARD-B）。
搬过去的是 domain-modeling、implement、prototype、wayfinder 四个，每个补上原作者的 MIT 许可全文。怎么导入见 [skill-builder 的 ARD-N](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-n)。

**否决的方案。** 保持现状，只靠 frontmatter 和 README 的标记区分。

**后来的修改。** [ARD-I](#ard-i) 改了“安装时三处的 skill 都装进各个工具自己的 skill 目录”一句：在 Claude Code 里按包分开安装，名字带包名前缀。

### ARD-F

**决策。** 总文档按现在的实现重写，取代第 0128、0129、0130 条。

**原因。** 用户 2026-12-13 说："skill factory 它这个 PRD 是对的，只是把里面有些旧的东西……strike through 了，然后整理一下，这文档还是要的……并且 update，按照现在最新的这些实现"（会话 8f2adb13）。
这句话也是 SDD 要求的重组授权：SDD 规定 AI 每次最多改 10 行、200 个字符，更大的改动要用户明确同意并记成决策（SDD 的 ARD-CE）。授权范围是本 feature 的 prd、design（含三个分篇）、impl-plan、test-plan 和本篇。

**规则。**

- 正文只写现在的情况。不再成立的说法从正文里拿掉，在本篇划掉，并指向取代它的决策。这样做是因为 SDD 只允许决策记录里出现删除线（SDD 的 ARD-BM）。
- 四份文档用 SDD 规定的章节和字母编号。旧编号和新编号的对照表在 [PRD](../prd/skill-factory-prd.md) 的附录。
- 旧决策 0001 到 0130 保留原来的数字编号，放在 `## 早期决策（0001 到 0130）` 一节。别的文档引用了这些编号，改号会让引用失效；其中 47 条没有日期，也排不进按日期倒序的新表。
- 新决策用字母编号，写进 `## Decision Log`。

**否决的方案。**

- 整份删掉旧文档：里面的目标、用户故事、取舍理由和合并表仍然有用，多个子 feature 也引用它们。
- 继续标成过时、不重写（第 0129 条）：读者分不清哪句还成立。
- 在正文里直接划掉旧句子：违反 SDD 的 ARD-BM。

**划掉的旧说法。** 下面是从四份文档正文里拿掉的内容。它们以前没有单独的决策编号，所以记在这里。

| 旧说法 | 原来在哪里 | 为什么不成立 | 现在以什么为准 |
|---|---|---|---|
| ~~三个目录 `walter-worker-skills/`、`import-skills/`、`personal-skills/`~~ | design、test-plan、impl-plan | 2026-08-02 合成两个目录 | [ARD-B](#ard-b)；DSGN-H |
| ~~名字带 `walter-worker-` 前缀；目录名带 `-skill`、`-pipeline` 类型后缀~~ | PRD 的 F6、design、test-plan | 前缀已去掉；现在 26 个 skill 里只有两个名字带这种后缀 | PRD-F |
| ~~frontmatter 有一个 `trigger` 字符串字段~~ | design 2.1 | 触发词现在写在 `metadata` 的 `triggers` 列表里 | DSGN-I |
| ~~每个导入的 skill 带一份 `META.yaml`，由 CI 检查是否完整~~ | design 2.2、test-plan | 仓库历史里从来没有出现过这个文件，也没有过这项 CI | [skill-builder 的 ARD-J](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-j)、DSGN-X |
| ~~`skill-create`、`skill-edit`、`skill-import` 是三个 skill~~ | 四份都有 | 合成一个 `skill` | [ARD-A](#ard-a) |
| ~~`devil-advocate`、`work-review`、`contrarian-review`、`bug-hunt`、`self-heal`、`self-analyze` 是单独的 skill~~ | 四份都有 | 分别并入 `spec-review`、`bug` 和 `research`；`devil-advocate` 2026-12-26 又恢复成单独的 skill（[ARD-N](#ard-n)） | [ARD-A](#ard-a)、[ARD-E](#ard-e) |
| ~~评审输出写到 `docs/devil-advocate/` 和 `docs/work-review/`~~ | design、test-plan | 现在写到 feature 的 `raw/review/` | `skills/spec-review/SKILL.md` |
| ~~state 文件带日期、只追加，共 10 种类型~~ | PRD 的 F8 | 文档类型归 SDD 规定 | [ARD-E](#ard-e) |
| ~~80% 的用户纠正自动写进 `CLAUDE.md`~~ | PRD 的目标表 | 现在只会自动记下疑似的纠正，规则由用户决定何时生成；2026-11-24 定下 agent 不替用户注册 hook | [bug 的 ARD-M](../features/bug/decision-history/bug-decision-history.md)；PRD-I |
| ~~每个 pull request 在沙盒 agent 里试跑一次 skill~~ | PRD 的 F15 | 从来没有做过，也没有沙盒 | PRD-J；真实使用的场景见 test-plan 的 TST-J 到 TST-O |
| ~~支持 500 个 skill，重新生成目录不到 1 秒~~ | PRD 的 N3 | 数字没有出处；skill 目录是手写的，没有生成这一步 | PRD-N |
| ~~每个 skill 带 `VERSION.md`，旧格式继续可用~~ | PRD 的 N5 | 用户定下只留一个版本 | [skill-builder 的 ARD-G](../features/skill-builder/decision-history/skill-builder-decision-history.md) |
| ~~每个 skill 带 `CHANGELOG.md`~~ | PRD 的 N6 | 改动历史放在 git 里 | [skill-builder 的 ARD-G](../features/skill-builder/decision-history/skill-builder-decision-history.md) |
| ~~所有 skill 只用英文~~ | PRD 的 Out of Scope | 现在多个 skill 的触发词是中英文都有 | 无，不再规定 |
| ~~创建时用“模拟访谈”代替真人回答~~ | design 的设计模式和取舍表 | 那是造第一批 skill 时的做法，现在的流程直接问用户 | `skills/skill-builder/SKILL.md` |
| ~~2026-06 到 2026-07 的七个阶段，和 2026-08-02 合并的五个阶段~~ | impl-plan | 都已完成，提交记录在早期决策和 ARD-A 里 | impl-plan 的 `## 已完成的阶段` |

**没有划掉、也没有定的。** “质量门不过就挡住提交”和“正文不超过 150 行”（第 0093、0096、0105、0107、0108、0126 条）现在没有程序执行，但也没有人决定取消，见 design 的 QUES-D。

**后来的修改。** 2026-12-25 由 agent 定：去掉 150 行限制，质量门是给 AI 看的清单（QUES-D）。

**旧全文在哪里。** 重写前的最后一版在提交 `58d6a97`（它随 pull request 13 进入 master），例如 `git show 58d6a97:docs/features/skill-factory/design/skill-factory-design.md`。
devil-advocate 和 work-review 的完整设计、2026-08-02 合并的逐步计划和测试脚本，都只留在那里。

### ARD-D

**决策。** 安装由 walter-worker 的安装脚本完成，取代插件市场和 git 插件。

**原因。** 用户 2026-09-24 把规则定下来：the-super-lab 是唯一的源头，每次先改这里，再部署到 Claude Code、OpenCode 和 Cursor（会话 ef7cf4dd）。
2026-11-23 的 walter-worker 提交 `a3d08d7` 让安装脚本把 `skills/` 和 `personal-skills/` 都部署到这三个工具。具体做法见 design 的 DSGN-AA。

**否决的方案。**

- 用 Claude Code 的本地插件市场安装（第 0012 条）。仓库里从来没有提交过插件市场需要的文件。当时为什么放弃，没有找到记录，属于 UNKNOWN。
- 用 git 插件加项目级符号链接装进 OpenCode（第 0017 条）。现在用的是用户级目录里的符号链接。

本条由 agent 于 2026-12-13 根据会话和提交补记。

**后来的修改。** [ARD-I](#ard-i) 改了“取代插件市场”一句：Claude Code 这一路要改用 plugin 安装，由 walter-worker 的 install-and-uninstall 来做，2026-12-25 还没有合并。

### ARD-E

**决策。** doc-review 改名 spec-review，doc-organize 改名 spec-organize。

**原因。** 提交 `c44e983`（2026-11-04）把 SDD 相关的 skill 整理到一起。
从这时起，写文档的规则以 [document-standard](../../spec-driven-development/features/document-standard/design/document-standard-design.md) 为准，不再由本 feature 规定。

**后果。** 早期决策里关于文档类型、文件命名和 state 文件的几条（第 0049 到 0055 条、第 0057 条、第 0068 条）现在归 SDD 管。其中明确不再成立的，在上面的表里划掉。

**否决的方案。** UNKNOWN。提交里没有写。

本条由 agent 于 2026-12-13 根据提交补记。

### ARD-C

**决策。** 和 walter-worker 运行有关的 skill 搬走。

**原因。** 用户 2026-08-02 说"skill factory 不应该再放 walter worker 的skill"（会话 b682481a）。
提交 `6006e34` 把 `initiative`、`dashboard`、`project`、`status`、`knowledge` 等搬到 walter-worker，提交信息写的理由是这些 skill 应该和它们服务的项目放在一起。

**否决的方案。** 全部留在一个仓库里。

本条由 agent 于 2026-12-13 根据会话和提交补记。

### ARD-B

**决策。** 只留 skills/ 和 personal-skills/ 两个目录，名字不加前缀。

**原因。** 提交 `8d451059` 取消了单独的导入目录，提交 `93d4a4a`（2026-08-02）把其余 skill 都放进 `skills/`。
这个做法和用户当时的话不一致。用户 2026-08-02 说："the lab skill 都放到skills folder 里面 ， person-skills 单独放在root folder 下面， import-skills 也在root"（会话 b682481a）。
`93d4a4a` 在一分钟以后提交，却把导入的 skill 也放进了 `skills/`，这是 agent 的做法，没有找到用户同意的记录。现状要不要接受，见 design 的 QUES-G。

**后来的修改。** 用户 2026-12-13 确认要单独的目录，已经搬过去（[ARD-G](#ard-g)）。

前缀在 2026-07-02 的提交 `bc4d6cc` 里先从四个 skill 的名字里去掉，2026-08-02 合并以后全部去掉。

**仍然成立的旧规则。** 导入的 skill 保留原名（第 0011 条的后半句），并保留原作者和出处（第 0023 条的前半句）。现在靠 frontmatter 里的 `source_author` 和 `source_url` 区分导入的 skill（[skill-builder 的 ARD-B、ARD-J](../features/skill-builder/decision-history/skill-builder-decision-history.md)）。

**否决的方案。** 三个平级目录加名字前缀（第 0022、0081、0082 条）。

本条由 agent 于 2026-12-13 根据提交补记。

### ARD-A

**决策。** 把近似的 skill 合并，一个入口里用子命令或提问来分支。

**原因。** 当时有 38 个 skill，很多是同一件事的增删改查，或者彼此重复。提交 `6086424`（2026-08-02）的标题说合成 11 个；当时的设计写的是 13 个，即下表的 10 个加上没有合并的 3 个。下表以设计为准。

**当时定的四条原则，现在仍在用。**

- 真的把流程合到一起，不是把几份文字堆在一份里。
- 先弄清用户要什么，再进入对应的分支。
- 评审按五档严重度打分，只讨论三档以上的问题，避免纠缠小事。
- 增删改查类的 skill 用子命令区分，像 git 那样。

**合并表。** 最后一列是 2026-12-13 的情况。

| 合并后的名字 | 当时吸收了 | 现在 |
|---|---|---|
| `initiative` | initiative-create、-edit、-activate、-deactivate、-list、-show、-remove | 搬到 walter-worker（ARD-C），后来改名 `feature` |
| `dashboard` | analytics-create-db、-daemon、-dashboard、-import、-once | 搬到 walter-worker（ARD-C） |
| `project` | project-add、-edit、-remove、-list、-show、-sync | 搬到 walter-worker（ARD-C） |
| `knowledge` | session-memory、knowledge-skill | 搬到 walter-worker（ARD-C） |
| `skill` | skill-create、-edit、-import、-list | 仍在，2026-12-25 改名为 skill-builder（ARD-K），见 [skill-builder](../features/skill-builder/design/skill-builder-design.md) |
| `doc-review` | devil-advocate、contrarian-review、work-review | 改名 `spec-review`（ARD-E） |
| `doc-organize` | doc-merge、doc-organize | 改名 `spec-organize`（ARD-E） |
| `bug` | bug-hunt、bug-report、self-analyze、self-heal | 仍在；找根因的部分 2026-12-12 并入 `research`（[research 的 ARD-P](../features/research/decision-history/research-decision-history.md)） |
| `auto-tdd` | auto-tdd、导入的 tdd | 仍在，见 [auto-tdd](../features/auto-tdd/design/auto-tdd-design.md) |
| `research` | find-my-unknown、superpowers 的 brainstorming | 仍在，2026-12-12 起是唯一的调研入口（[research 的 ARD-O](../features/research/decision-history/research-decision-history.md)） |

**没有合并的三个。** `english-grammar-fix` 是独立的小工具，和别的 skill 没有重叠（原文是 "Pure utility, no overlap with anything"）。
`multi-model-team` 的多模型流程是独有的（原文是 "Unique multi-model architecture"）。`status` 只是转调一条命令，后来也搬到了 walter-worker。

**评审类 skill 合并以后还留着什么。** work-review 的做法仍在 `spec-review` 的验收分支里：先由 Collector 写测试计划，再由 Reviewer 执行；触发词也沿用（第 0120 到 0123 条、第 0125 条）。
变了的是 devil-advocate 的辩论方式和输出位置（第 0116 到 0119 条、第 0124 条）：现在由两个评审各自独立地看，有分歧才辩论，最多 3 轮；结果写进 feature 的 `raw/review/`。
**后来的修改。** 2026-12-26 devil-advocate 恢复成单独的 skill（[ARD-N](#ard-n)）；上面这一句仍适用于 spec-review。

**推迟的一件事。** 那一轮没有动 `personal-skills/`。把两个 YouTube skill 合成 `/youtube` 的想法只记了下来，见 [youtube-summarize 的 QUES-B](../features/youtube-summarize/design/youtube-summarize-design.md)。

**代价。** 合并时删掉了用户要过的一些功能，后来又逐个恢复，见 design 分篇的 DSGN-AN。

**否决的方案。** 让 38 个 skill 保持各自独立。

本条由 agent 于 2026-12-13 根据旧 design 的 Skill Consolidation 一节补记。

### 早期决策的附录

以下每条保留当时记录的原文，包括被否决的方案。

第 0001 到 0126 条合并自： `2026-06-10-fix-skill-create-quality-gate-improvements-from-r-decision.md`, `2026-06-11-skill-add-ai-coworker-devil-advocate--multi-agen-decision.md`, `2026-06-12-skill-add-ai-coworker-work-review--2-agent-gatek-decision.md`, `2026-06-18-skill-add-ai-coworker-contrarian-review--5-agent-decision.md`, `2026-06-23-chore-remove-self-healself-analyze-from-personal-decision.md`, `2026-06-24-fix-re-apply-skill-fixes-lost-during-rebase-fron-decision.md`, `2026-07-01-skill-add-tmux-status-bar--tmux-bar-with-project-decision.md`, `2026-07-02-fix-remove-ai-coworker--prefix-from-4-skill-front-decision.md`, `2026-07-14-skill-add-multi-model-team--glm-52-architect---decision.md`, `2026-07-17-fix-knowledge-repo-is-separate-repo-at-different--decision.md`, `2026-07-18-skill-add-image-review-gate--scatterbrain-design-decision.md`, `2026-07-22-skill-add-transcribe-audio--local-gpu-whisper-au-decision.md`, `2026-07-23-skillluma-event-scout-add-robotics-reading-club-decision.md`, `unknown-add-variant-thinking-high-to-the-build-agent--decision.md`

### 0001 — fix: skill-create quality gate improvements from round-01 review

1. fix: skill-create quality gate improvements from round-01 review
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:59:31-07:00
- **Context**: git commit 33e48d2e
- **Rationale**: committed change
- **Commit**: `33e48d2e`
- **Confidence**: high

### 0002 — docs: round-01 agent-B evaluation — both skills PASS

2. docs: round-01 agent-B evaluation — both skills PASS
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:55:57-07:00
- **Context**: git commit d9baa432
- **Rationale**: committed change
- **Commit**: `d9baa432`
- **Confidence**: high

### 0003 — skill: add skill-edit and skill-import from round-01 Agent-A

3. skill: add skill-edit and skill-import from round-01 Agent-A
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:53:49-07:00
- **Context**: git commit 1d7bb7ed
- **Rationale**: committed change
- **Commit**: `1d7bb7ed`
- **Confidence**: high

### 0004 — chore: remove ai-worker-skills, fix skill-create description and references

4. chore: remove ai-worker-skills, fix skill-create description and references
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:47:31-07:00
- **Context**: git commit 8cb87bec
- **Rationale**: committed change
- **Commit**: `8cb87bec`
- **Confidence**: high

### 0005 — docs: implementation plan for skill-factory bootstrap

5. docs: implementation plan for skill-factory bootstrap
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:47:03-07:00
- **Context**: git commit 8ce5ae73
- **Rationale**: committed change
- **Commit**: `8ce5ae73`
- **Confidence**: high

### 0006 — docs: add skill-factory bootstrap design spec

6. docs: add skill-factory bootstrap design spec
- **Source**: git-commit
- **Timestamp**: 2026-06-10T23:43:57-07:00
- **Context**: git commit 5dcb52c7
- **Rationale**: committed change
- **Commit**: `5dcb52c7`
- **Confidence**: high

### 0007 — refactor: move skills into walter-worker-skills namespace

7. refactor: move skills into walter-worker-skills namespace
- **Source**: git-commit
- **Timestamp**: 2026-06-10T21:14:15-07:00
- **Context**: git commit 54496dad
- **Rationale**: committed change
- **Commit**: `54496dad`
- **Confidence**: high

### 0008 — feat: initialize skill-factory project with skill-create

8. feat: initialize skill-factory project with skill-create
- **Source**: git-commit
- **Timestamp**: 2026-06-10T21:10:17-07:00
- **Context**: git commit 5d9747e9
- **Rationale**: committed change
- **Commit**: `5d9747e9`
- **Confidence**: high

### 0009 — Public open source repository

9. Public open source repository
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: User originally chose private local, but later changed to public open source.
- **Rationale**: To share skills with the community and enable collaboration.
- **Alternatives rejected**: Private local, Public + private hybrid
- **Confidence**: high

### 0010 — Directory structure: ai-worker-skills/ for own skills, import/ for imported, personal/ for private

10. Directory structure: ai-worker-skills/ for own skills, import/ for imported, personal/ for private
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: Need to organize skills by source and visibility.
- **Rationale**: Clear separation; personal/ is gitignored for privacy; import/ has metadata for attribution.
- **Alternatives rejected**: Flat all in one directory, Nested by author only
- **Confidence**: high

### 0011 — Naming convention: ai-worker-skills get prefix 'ai-worker-', imports keep original name

11. Naming convention: ai-worker-skills get prefix 'ai-worker-', imports keep original name
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: User wanted brand recognition for own skills and clarity.
- **Rationale**: Easy to identify sources in tool UI; imports preserve upstream identity.
- **Alternatives rejected**: Same prefix for all, No prefix
- **Confidence**: high

### 0012 — Use Claude Code local marketplace via extraKnownMarketplaces

12. Use Claude Code local marketplace via extraKnownMarketplaces
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: Need a standard way to install skills.
- **Rationale**: Native support; no extra scripts for Claude; OpenCode uses separate symlink approach.
- **Alternatives rejected**: Symlink-only, Custom install script for each tool
- **Confidence**: high

### 0013 — skill-import skill behavior: fetch, extract, write metadata, register in marketplace

13. skill-import skill behavior: fetch, extract, write metadata, register in marketplace
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: Automate import of third-party skills with proper attribution.
- **Rationale**: Ensure license compliance and traceability; reusable workflow.
- **Alternatives rejected**: Manual copy-paste, Script without interactive prompts
- **Confidence**: high

### 0014 — META.yaml schema with source, upstream_commit, license, imported_at, imported_by, note

14. META.yaml schema with source, upstream_commit, license, imported_at, imported_by, note
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: Need structured metadata for each import for compliance.
- **Rationale**: Standard format; easy to validate in CI; human-readable.
- **Alternatives rejected**: Only README note, JSON schema
- **Confidence**: high

### 0015 — CI workflow to validate import metadata completeness

15. CI workflow to validate import metadata completeness
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: Ensure all imports meet attribution requirements.
- **Rationale**: Automated enforcement; prevent incomplete contributions.
- **Alternatives rejected**: Manual review only
- **Confidence**: high

### 0016 — Test flat vs nested SKILL.md structure

16. Test flat vs nested SKILL.md structure
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: User questioned deep nesting (skills/<name>/SKILL.md).
- **Rationale**: Validate compatibility with Claude Code marketplace; both passed, so may adopt flat structure for simplicity.
- **Alternatives rejected**: Assuming nested required
- **Confidence**: medium

### 0017 — OpenCode installation: git plugin + project-level symlink

17. OpenCode installation: git plugin + project-level symlink
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: OpenCode does not support marketplace natively.
- **Rationale**: Git plugin offers easy sharing; symlink for per-project control.
- **Alternatives rejected**: Only symlink, Only git plugin
- **Confidence**: high

### 0018 — Personal skills symlinked directly, gitignored, not in marketplace

18. Personal skills symlinked directly, gitignored, not in marketplace
- **Source**: opencode
- **Timestamp**: 2026-06-10
- **Context**: User wants private skills not exposed in public repo.
- **Rationale**: Privacy; simplifies git management; still usable via symlink.
- **Alternatives rejected**: Encrypted storage in repo, Separate private repo
- **Confidence**: high

### 0019 — skill: add walter-worker-devil-advocate — multi-agent adversarial review for specs and design docs

1. skill: add walter-worker-devil-advocate — multi-agent adversarial review for specs and design docs
- **Source**: git-commit
- **Timestamp**: 2026-06-11T22:52:46-07:00
- **Context**: git commit 70ccdc4a
- **Rationale**: committed change
- **Commit**: `70ccdc4a`
- **Confidence**: high

### 0020 — skill: add 5 migrated coworker skills

2. skill: add 5 migrated coworker skills
- **Source**: git-commit
- **Timestamp**: 2026-06-11T01:03:50-07:00
- **Context**: git commit a5dcc4e9
- **Rationale**: committed change
- **Commit**: `a5dcc4e9`
- **Confidence**: high

### 0021 — feat(skill-create): Phase 0 multi-source search — GitHub (>=10 repos), web search, import-vs-inspire

3. feat(skill-create): Phase 0 multi-source search — GitHub (>=10 repos), web search, import-vs-inspire
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:19:02-07:00
- **Context**: git commit d30f01c0
- **Rationale**: committed change
- **Commit**: `d30f01c0`
- **Confidence**: high

### 0022 — refactor: three-directory structure with walter-worker- prefix naming

4. refactor: three-directory structure with walter-worker- prefix naming
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:14:52-07:00
- **Context**: git commit a2e47245
- **Rationale**: committed change
- **Commit**: `a2e47245`
- **Confidence**: high

### 0023 — fix(skill-import): add author preservation, import/ subdirectory, and anti-pattern for lost authorsh

5. fix(skill-import): add author preservation, import/ subdirectory, and anti-pattern for lost authorsh
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:05:11-07:00
- **Context**: git commit 773594b9
- **Rationale**: committed change
- **Commit**: `773594b9`
- **Confidence**: high

### 0024 — docs: final verification logs and bootstrap summary

6. docs: final verification logs and bootstrap summary
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:01:52-07:00
- **Context**: git commit 3c058b5e
- **Rationale**: committed change
- **Commit**: `3c058b5e`
- **Confidence**: high

### 0025 — fix(tdd): optimize description and overview per skill-factory conventions

7. fix(tdd): optimize description and overview per skill-factory conventions
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:01:21-07:00
- **Context**: git commit d98ed8d3
- **Rationale**: committed change
- **Commit**: `d98ed8d3`
- **Confidence**: high

### 0026 — skill: import tdd from mattpocock/skills

8. skill: import tdd from mattpocock/skills
- **Source**: git-commit
- **Timestamp**: 2026-06-11T00:00:49-07:00
- **Context**: git commit eed365ce
- **Rationale**: committed change
- **Commit**: `eed365ce`
- **Confidence**: high

### 0027 — skill: add walter-worker-work-review — 2-agent gatekeeper for work acceptance sign-off

1. skill: add walter-worker-work-review — 2-agent gatekeeper for work acceptance sign-off
- **Source**: git-commit
- **Timestamp**: 2026-06-12T01:31:08-07:00
- **Context**: git commit 01f533c9
- **Rationale**: committed change
- **Commit**: `01f533c9`
- **Confidence**: high

### 0028 — skill: add walter-worker-contrarian-review — 5-agent adversarial document review

1. skill: add walter-worker-contrarian-review — 5-agent adversarial document review
- **Source**: git-commit
- **Timestamp**: 2026-06-18T21:26:45-07:00
- **Context**: git commit 3a54ffc6
- **Rationale**: committed change
- **Commit**: `3a54ffc6`
- **Confidence**: high

### 0029 — chore: remove self-heal/self-analyze from personal-skills (in walter-worker-skills)

1. chore: remove self-heal/self-analyze from personal-skills (in walter-worker-skills)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:29:10-07:00
- **Context**: git commit bd9bb024
- **Rationale**: committed change
- **Commit**: `bd9bb024`
- **Confidence**: high

### 0030 — chore: remove self-strain

2. chore: remove self-strain
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:28:01-07:00
- **Context**: git commit 06a4e020
- **Rationale**: committed change
- **Commit**: `06a4e020`
- **Confidence**: high

### 0031 — fix: add english-grammar-fix (was untracked)

3. fix: add english-grammar-fix (was untracked)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:26:39-07:00
- **Context**: git commit c329159c
- **Rationale**: committed change
- **Commit**: `c329159c`
- **Confidence**: high

### 0032 — refactor: rename self-patch to english-grammar-fix

4. refactor: rename self-patch to english-grammar-fix
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:26:27-07:00
- **Context**: git commit 7226d537
- **Rationale**: committed change
- **Commit**: `7226d537`
- **Confidence**: high

### 0033 — chore: remove skills deleted from walter-worker (flow-*, connect-*, doc-review, bug-sleuth, bug-create

5. chore: remove skills deleted from walter-worker (flow-*, connect-*, doc-review, bug-sleuth, bug-create
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:25:08-07:00
- **Context**: git commit 1b48039a
- **Rationale**: committed change
- **Commit**: `1b48039a`
- **Confidence**: high

### 0034 — chore: remove gate-* skills (not in walter-worker scope)

6. chore: remove gate-* skills (not in walter-worker scope)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:24:43-07:00
- **Context**: git commit 82c4563a
- **Rationale**: committed change
- **Commit**: `82c4563a`
- **Confidence**: high

### 0035 — chore: remove self-init (walter-worker skills/init/ is more current)

7. chore: remove self-init (walter-worker skills/init/ is more current)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:23:30-07:00
- **Context**: git commit 887a719b
- **Rationale**: committed change
- **Commit**: `887a719b`
- **Confidence**: high

### 0036 — feat: add self-heal and self-analyze skills

8. feat: add self-heal and self-analyze skills
- **Source**: git-commit
- **Timestamp**: 2026-06-23T23:11:04-07:00
- **Context**: git commit dce0d79c
- **Rationale**: committed change
- **Commit**: `dce0d79c`
- **Confidence**: high

### 0037 — chore: remove session-memory (moved to walter-worker)

9. chore: remove session-memory (moved to walter-worker)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T22:59:08-07:00
- **Context**: git commit fca74392
- **Rationale**: committed change
- **Commit**: `fca74392`
- **Confidence**: high

### 0038 — chore: remove initiative-create/edit (moved to walter-worker)

10. chore: remove initiative-create/edit (moved to walter-worker)
- **Source**: git-commit
- **Timestamp**: 2026-06-23T22:58:43-07:00
- **Context**: git commit 4d02f4cd
- **Rationale**: committed change
- **Commit**: `4d02f4cd`
- **Confidence**: high

### 0039 — refactor: rename skills to simplified naming, migrate 21 AI coworker skills

11. refactor: rename skills to simplified naming, migrate 21 AI coworker skills
- **Source**: git-commit
- **Timestamp**: 2026-06-23T22:18:22-07:00
- **Context**: git commit 3395648c
- **Rationale**: committed change
- **Commit**: `3395648c`
- **Confidence**: high

### 0040 — chore: remove docs/superpowers from tracking, add to gitignore

12. chore: remove docs/superpowers from tracking, add to gitignore
- **Source**: git-commit
- **Timestamp**: 2026-06-23T21:38:41-07:00
- **Context**: git commit add4f31e
- **Rationale**: committed change
- **Commit**: `add4f31e`
- **Confidence**: high

### 0041 — feat: add auto-tdd, session-memory, initiative-create/edit skills; add contrarian-review Mode 1

13. feat: add auto-tdd, session-memory, initiative-create/edit skills; add contrarian-review Mode 1
- **Source**: git-commit
- **Timestamp**: 2026-06-23T21:36:13-07:00
- **Context**: git commit 7bfe010f
- **Rationale**: committed change
- **Commit**: `7bfe010f`
- **Confidence**: high

### 0042 — fix: re-apply skill fixes lost during rebase (frontmatter + sections)

1. fix: re-apply skill fixes lost during rebase (frontmatter + sections)
- **Source**: git-commit
- **Timestamp**: 2026-06-24T00:27:37-07:00
- **Context**: git commit cca25cd5
- **Rationale**: committed change
- **Commit**: `cca25cd5`
- **Confidence**: high

### 0043 — chore: contrarian review overhaul — source repo enforcement, naming cleanup, tests, docs

2. chore: contrarian review overhaul — source repo enforcement, naming cleanup, tests, docs
- **Source**: git-commit
- **Timestamp**: 2026-06-24T00:26:28-07:00
- **Context**: git commit 559834af
- **Rationale**: committed change
- **Commit**: `559834af`
- **Confidence**: high

### 0044 — skill: add tmux-status-bar — tmux bar with project, git, and initiative context

1. skill: add tmux-status-bar — tmux bar with project, git, and initiative context
- **Source**: git-commit
- **Timestamp**: 2026-07-01T22:05:37-07:00
- **Context**: git commit 5cc3d4bc
- **Rationale**: committed change
- **Commit**: `5cc3d4bc`
- **Confidence**: high

### 0045 — fix: remove walter-worker- prefix from 4 skill frontmatter names

1. fix: remove walter-worker- prefix from 4 skill frontmatter names
- **Source**: git-commit
- **Timestamp**: 2026-07-02T12:22:15-07:00
- **Context**: git commit bc4d6cc0
- **Rationale**: committed change
- **Commit**: `bc4d6cc0`
- **Confidence**: high

### 0046 — skill: add multi-model-team — GLM 5.2 architect + DeepSeek v4 Pro worker orchestration

1. skill: add multi-model-team — GLM 5.2 architect + DeepSeek v4 Pro worker orchestration
- **Source**: git-commit
- **Timestamp**: 2026-07-14T12:36:08-07:00
- **Context**: git commit 56f3e001
- **Rationale**: committed change
- **Commit**: `56f3e001`
- **Confidence**: high

### 0047 — fix: knowledge-repo is separate repo at different path, not under project/

1. fix: knowledge-repo is separate repo at different path, not under project/
- **Source**: git-commit
- **Timestamp**: 2026-07-17T13:36:12-07:00
- **Context**: git commit 9aa3483d
- **Rationale**: committed change
- **Commit**: `9aa3483d`
- **Confidence**: high

### 0048 — docs: clarify knowledge-repo is separate repo, add CLAUDE.md reference example

2. docs: clarify knowledge-repo is separate repo, add CLAUDE.md reference example
- **Source**: git-commit
- **Timestamp**: 2026-07-17T13:27:46-07:00
- **Context**: git commit 6f4608e2
- **Rationale**: committed change
- **Commit**: `6f4608e2`
- **Confidence**: high

### 0049 — docs: add INDEX.md generation workflow + content summary column

3. docs: add INDEX.md generation workflow + content summary column
- **Source**: git-commit
- **Timestamp**: 2026-07-17T13:25:35-07:00
- **Context**: git commit 3ee687d2
- **Rationale**: committed change
- **Commit**: `3ee687d2`
- **Confidence**: high

### 0050 — refactor: filename must include type suffix

4. refactor: filename must include type suffix
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:57:24-07:00
- **Context**: git commit 8dc7afa9
- **Rationale**: committed change
- **Commit**: `8dc7afa9`
- **Confidence**: high

### 0051 — docs: add naming anti-pattern rule — no generic file names

5. docs: add naming anti-pattern rule — no generic file names
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:56:15-07:00
- **Context**: git commit 004def01
- **Rationale**: committed change
- **Commit**: `004def01`
- **Confidence**: high

### 0052 — feat: add state type (10 types). state files: dated, overwrite not append

6. feat: add state type (10 types). state files: dated, overwrite not append
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:09:19-07:00
- **Context**: git commit 46eaae74
- **Rationale**: committed change
- **Commit**: `46eaae74`
- **Confidence**: high

### 0053 — fix: remove dates from suffix section examples

7. fix: remove dates from suffix section examples
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:06:14-07:00
- **Context**: git commit af1689db
- **Rationale**: committed change
- **Commit**: `af1689db`
- **Confidence**: high

### 0054 — refactor: no dates on any file with Change Log (all 8 main types)

8. refactor: no dates on any file with Change Log (all 8 main types)
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:06:05-07:00
- **Context**: git commit 634494c5
- **Rationale**: committed change
- **Commit**: `634494c5`
- **Confidence**: high

### 0055 — fix: split naming — dated vs dateless types

9. fix: split naming — dated vs dateless types
- **Source**: git-commit
- **Timestamp**: 2026-07-17T12:01:07-07:00
- **Context**: git commit 951491e8
- **Rationale**: committed change
- **Commit**: `951491e8`
- **Confidence**: high

### 0056 — feat: add 22 skills migrated from walter-worker

10. feat: add 22 skills migrated from walter-worker
- **Source**: git-commit
- **Timestamp**: 2026-07-17T09:51:05-07:00
- **Context**: git commit aaa06765
- **Rationale**: committed change
- **Commit**: `aaa06765`
- **Confidence**: high

### 0057 — feat: add doc-organize skill (9 doc types, 6 stages, INDEX.md)

11. feat: add doc-organize skill (9 doc types, 6 stages, INDEX.md)
- **Source**: git-commit
- **Timestamp**: 2026-07-17T09:49:29-07:00
- **Context**: git commit ee7c7087
- **Rationale**: committed change
- **Commit**: `ee7c7087`
- **Confidence**: high

### 0058 — skill: add image review gate + scatterbrain design system to youtube-research-pipeline

1. skill: add image review gate + scatterbrain design system to youtube-research-pipeline
- **Source**: git-commit
- **Timestamp**: 2026-07-18T23:31:53-07:00
- **Context**: git commit 70959e94
- **Rationale**: committed change
- **Commit**: `70959e94`
- **Confidence**: high

### 0059 — skill: add youtube-research-pipeline — end-to-end YouTube video research pipeline with 3-agent deep

2. skill: add youtube-research-pipeline — end-to-end YouTube video research pipeline with 3-agent deep 
- **Source**: git-commit
- **Timestamp**: 2026-07-18T22:54:34-07:00
- **Context**: git commit d7723a20
- **Rationale**: committed change
- **Commit**: `d7723a20`
- **Confidence**: high

### 0060 — skill: add pic-to-txt — extract text from image folders using OCR + LLM refinement

3. skill: add pic-to-txt — extract text from image folders using OCR + LLM refinement
- **Source**: git-commit
- **Timestamp**: 2026-07-18T22:27:50-07:00
- **Context**: git commit 1e029ae5
- **Rationale**: committed change
- **Commit**: `1e029ae5`
- **Confidence**: high

### 0061 — feat: add transcript refinement step using LLM + metadata + comments

4. feat: add transcript refinement step using LLM + metadata + comments
- **Source**: git-commit
- **Timestamp**: 2026-07-18T22:04:58-07:00
- **Context**: git commit d64e05c0
- **Rationale**: committed change
- **Commit**: `d64e05c0`
- **Confidence**: high

### 0062 — feat: add screenshot+OCR tier for burned-in subtitles

5. feat: add screenshot+OCR tier for burned-in subtitles
- **Source**: git-commit
- **Timestamp**: 2026-07-18T22:02:48-07:00
- **Context**: git commit b04f00aa
- **Rationale**: committed change
- **Commit**: `b04f00aa`
- **Confidence**: high

### 0063 — feat: add full transcription pipeline to youtube-summarize skill

6. feat: add full transcription pipeline to youtube-summarize skill
- **Source**: git-commit
- **Timestamp**: 2026-07-18T22:01:38-07:00
- **Context**: git commit cd0e658d
- **Rationale**: committed change
- **Commit**: `cd0e658d`
- **Confidence**: high

### 0064 — feat: add youtube-summarize skill for summarizing YouTube video content

7. feat: add youtube-summarize skill for summarizing YouTube video content
- **Source**: git-commit
- **Timestamp**: 2026-07-18T21:56:09-07:00
- **Context**: git commit db0261dd
- **Rationale**: committed change
- **Commit**: `db0261dd`
- **Confidence**: high

### 0065 — skill: add transcribe-audio — local GPU Whisper audio-to-text

1. skill: add transcribe-audio — local GPU Whisper audio-to-text
- **Source**: git-commit
- **Timestamp**: 2026-07-22T23:42:53-07:00
- **Context**: git commit ee5f3d5a
- **Rationale**: committed change
- **Commit**: `ee5f3d5a`
- **Confidence**: high

### 0066 — skill: add create-video-workflow v3 — 7-phase human-in-the-loop content factory

2. skill: add create-video-workflow v3 — 7-phase human-in-the-loop content factory
- **Source**: git-commit
- **Timestamp**: 2026-07-22T01:20:51-07:00
- **Context**: git commit c4159a94
- **Rationale**: committed change
- **Commit**: `c4159a94`
- **Confidence**: high

### 0067 — skill: enhance skill-create — add Phase 3 Precision & Examples with legal-clause bounds and 2-3 exam

3. skill: enhance skill-create — add Phase 3 Precision & Examples with legal-clause bounds and 2-3 exam
- **Source**: git-commit
- **Timestamp**: 2026-07-22T00:56:39-07:00
- **Context**: git commit a7f57de6
- **Rationale**: committed change
- **Commit**: `a7f57de6`
- **Confidence**: high

### 0068 — docs: add orphan folder cleanup step to doc-organize reorganize workflow

4. docs: add orphan folder cleanup step to doc-organize reorganize workflow
- **Source**: git-commit
- **Timestamp**: 2026-07-22T00:56:17-07:00
- **Context**: git commit fe9d34e8
- **Rationale**: committed change
- **Commit**: `fe9d34e8`
- **Confidence**: high

### 0069 — skill(luma-event-scout): add Robotics Reading Club to seed calendars

1. skill(luma-event-scout): add Robotics Reading Club to seed calendars
- **Source**: git-commit
- **Timestamp**: 2026-07-23T23:18:39-07:00
- **Context**: git commit 5bfdb57e
- **Rationale**: committed change
- **Commit**: `5bfdb57e`
- **Confidence**: high

### 0070 — skill(luma-event-scout): add form filling rules + verification gate

2. skill(luma-event-scout): add form filling rules + verification gate
- **Source**: git-commit
- **Timestamp**: 2026-07-23T22:41:17-07:00
- **Context**: git commit 04eb9caf
- **Rationale**: committed change
- **Commit**: `04eb9caf`
- **Confidence**: high

### 0071 — skill(luma-event-scout): move personal info to ~/.person_info.md

3. skill(luma-event-scout): move personal info to ~/.person_info.md
- **Source**: git-commit
- **Timestamp**: 2026-07-23T22:32:38-07:00
- **Context**: git commit e169832b
- **Rationale**: committed change
- **Commit**: `e169832b`
- **Confidence**: high

### 0072 — skill(luma-event-scout): replace scraping with public API, clean up failed approaches

4. skill(luma-event-scout): replace scraping with public API, clean up failed approaches
- **Source**: git-commit
- **Timestamp**: 2026-07-23T22:12:15-07:00
- **Context**: git commit 24d42641
- **Rationale**: committed change
- **Commit**: `24d42641`
- **Confidence**: high

### 0073 — skill(luma-event-scout): note __NEXT_DATA__ 20-event limit, add Playwright scroll strategy

5. skill(luma-event-scout): note __NEXT_DATA__ 20-event limit, add Playwright scroll strategy
- **Source**: git-commit
- **Timestamp**: 2026-07-23T22:06:02-07:00
- **Context**: git commit 9e4fb21e
- **Rationale**: committed change
- **Commit**: `9e4fb21e`
- **Confidence**: high

### 0074 — skill(luma-event-scout): lower hackathon prize threshold to K+

6. skill(luma-event-scout): lower hackathon prize threshold to K+
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:54:13-07:00
- **Context**: git commit ff935e3f
- **Rationale**: committed change
- **Commit**: `ff935e3f`
- **Confidence**: high

### 0075 — skill(luma-event-scout): add hackathon prize/host quality gates

7. skill(luma-event-scout): add hackathon prize/host quality gates
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:52:48-07:00
- **Context**: git commit 0308f521
- **Rationale**: committed change
- **Commit**: `0308f521`
- **Confidence**: high

### 0076 — skill(luma-event-scout): clarify hackathons are acceptable with speaker gate

8. skill(luma-event-scout): clarify hackathons are acceptable with speaker gate
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:50:49-07:00
- **Context**: git commit c629b15c
- **Rationale**: committed change
- **Commit**: `c629b15c`
- **Confidence**: high

### 0077 — skill(luma-event-scout): add __NEXT_DATA__ JSON extraction method

9. skill(luma-event-scout): add __NEXT_DATA__ JSON extraction method
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:46:50-07:00
- **Context**: git commit c4fe0ad5
- **Rationale**: committed change
- **Commit**: `c4fe0ad5`
- **Confidence**: high

### 0078 — skill(luma-event-scout): expand to entire Bay Area — SF + South Bay + Peninsula

10. skill(luma-event-scout): expand to entire Bay Area — SF + South Bay + Peninsula
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:43:01-07:00
- **Context**: git commit 74e78bcb
- **Rationale**: committed change
- **Commit**: `74e78bcb`
- **Confidence**: high

### 0079 — skill(luma-event-scout): add broad AI search, hard speaker gate, dual-list output

11. skill(luma-event-scout): add broad AI search, hard speaker gate, dual-list output
- **Source**: git-commit
- **Timestamp**: 2026-07-23T21:39:16-07:00
- **Context**: git commit 0a50040c
- **Rationale**: committed change
- **Commit**: `0a50040c`
- **Confidence**: high

### 0080 — Add 'variant': 'thinking-high' to the build agent in opencode config

1. Add 'variant': 'thinking-high' to the build agent in opencode config
- **Source**: opencode
- **Context**: User requested to change thinking effort
- **Rationale**: Thinking effort is controlled via variant field; existing config had no variant for build agent, so added thinking-high variant
- **Confidence**: high

### 0081 — 重建三个平级的 skill 目录：walter-worker-skills、import-skills、personal-skills

2. 重建三个平级的 skill 目录：walter-worker-skills、import-skills、personal-skills
- **Source**: opencode
- **Context**: 原仓库结构混乱，用户明确要求三个独立目录存放不同来源的技能
- **Rationale**: 分离原生、导入和个人技能，便于管理和前缀规则实施
- **Alternatives rejected**: 原先的 walter-worker-skills/import/ 子目录
- **Confidence**: high

### 0082 — walter-worker-skills 和 personal-skills 下的 skill 在 name 字段加 walter-worker- 前缀，文件夹名不改；import-skills 不加前缀；修

3. walter-worker-skills 和 personal-skills 下的 skill 在 name 字段加 walter-worker- 前缀，文件夹名不改；import-skills 不加前缀；修
- **Source**: opencode
- **Context**: 用户要求所有自身技能显示前缀，但文件夹保持原名
- **Rationale**: 满足显示需求同时避免大量文件夹重命名操作
- **Alternatives rejected**: 文件夹也重命名, 仅在安装后修改显示名
- **Confidence**: high

### 0083 — 在 skill-create 的 Phase 0 增加 GitHub 搜索（≥10 repo）和 Web 搜索，并提供 import/吸收灵感/自建三种决策分支

4. 在 skill-create 的 Phase 0 增加 GitHub 搜索（≥10 repo）和 Web 搜索，并提供 import/吸收灵感/自建三种决策分支
- **Source**: opencode
- **Context**: 用户希望 skill-create 能从外部获取启发，支持复用或借鉴
- **Rationale**: 增强技能创建时的外部参考能力，提升创建质量
- **Alternatives rejected**: 仅限本地扫描
- **Confidence**: high

### 0084 — 在 ~/.claude/CLAUDE.md 添加规则：每次请求至少问1-3个 clarify 问题，除非置信度≥90%

5. 在 ~/.claude/CLAUDE.md 添加规则：每次请求至少问1-3个 clarify 问题，除非置信度≥90%
- **Source**: opencode
- **Context**: 用户要求在所有任务中强制澄清需求
- **Rationale**: 减少误解，提高需求准确性；90%阈值避免过度打扰
- **Alternatives rejected**: 总是提问不设阈值
- **Confidence**: high

### 0085 — 为 skill-import 增加 metadata.source_author 和 metadata.source_url 字段，并在 Quality Gates 中验证

6. 为 skill-import 增加 metadata.source_author 和 metadata.source_url 字段，并在 Quality Gates 中验证
- **Source**: opencode
- **Context**: 导入外部 skill 时需要保留原作者信息
- **Rationale**: 保证知识溯源，符合 open-source 规范
- **Alternatives rejected**: 不记录来源
- **Confidence**: high

### 0086 — 导入的 skill 放入独立的 import-skills/ 目录，而非 walter-worker-skills/import/

7. 导入的 skill 放入独立的 import-skills/ 目录，而非 walter-worker-skills/import/
- **Source**: opencode
- **Context**: 用户明确要求三个平级目录，导入 skill 不应混合在工厂原生目录内
- **Rationale**: 保持目录职责清晰，避免混淆
- **Alternatives rejected**: walter-worker-skills/import/ 子目录
- **Confidence**: high

### 0087 — 保留并修复 skill-create 作为自举起点，而非从头重建

8. 保留并修复 skill-create 作为自举起点，而非从头重建
- **Source**: opencode
- **Context**: skill-create 是创建其他技能的入口工具，需要先修复问题再使用
- **Rationale**: 确保自举系统正确运行，避免重复工作
- **Alternatives rejected**: 删除 skill-create 从零开始
- **Confidence**: high

### 0088 — Follow exact skill-create process phases (0->1->2->3->4) for skill-edit creation

9. Follow exact skill-create process phases (0->1->2->3->4) for skill-edit creation
- **Source**: opencode
- **Context**: User instructed to follow skill-create process exactly
- **Rationale**: Ensures consistency and quality enforcement across all skills
- **Confidence**: high

### 0089 — Use provided requirements as user answers during interview (Phase 1)

10. Use provided requirements as user answers during interview (Phase 1)
- **Source**: opencode
- **Context**: User role simulated answers based on requirements
- **Rationale**: Simulate realistic interview without actual human interaction
- **Alternatives rejected**: Real-time human interview
- **Confidence**: medium

### 0090 — Accept default factor weights (Accuracy 0.4, Edge cases 0.3, Readability 0.15, Speed 0.1, Tool integ

11. Accept default factor weights (Accuracy 0.4, Edge cases 0.3, Readability 0.15, Speed 0.1, Tool integ
- **Source**: opencode
- **Context**: AI asked if user accepts defaults; user answered yes
- **Rationale**: No need to customize
- **Alternatives rejected**: Custom weights
- **Confidence**: high

### 0091 — Build SKILL.md following opencode 5-field frontmatter format and CONVENTIONS.md body structure with

12. Build SKILL.md following opencode 5-field frontmatter format and CONVENTIONS.md body structure with 
- **Source**: opencode
- **Context**: Phase 2 requirement
- **Rationale**: Adhere to project conventions
- **Alternatives rejected**: Different format or longer document
- **Confidence**: high

### 0092 — Include anti-patterns section in SKILL.md

13. Include anti-patterns section in SKILL.md
- **Source**: opencode
- **Context**: Phase 2, instruction to include anti-patterns section, philosophy-driven approach
- **Rationale**: Prevent common mistakes
- **Confidence**: high

### 0093 — Include quality gates section that blocks if violated (MUST gates)

14. Include quality gates section that blocks if violated (MUST gates)
- **Source**: opencode
- **Context**: Phase 2, required by skill-create process
- **Rationale**: Enforce quality
- **Confidence**: high

### 0094 — Present diff summary and get user approval before editing (Step 4)

15. Present diff summary and get user approval before editing (Step 4)
- **Source**: opencode
- **Context**: Workflow requirement
- **Rationale**: Ensure user consent and review
- **Alternatives rejected**: Editing without approval
- **Confidence**: high

### 0095 — Use Edit tool for targeted changes, never Write on entire file, never create new file

16. Use Edit tool for targeted changes, never Write on entire file, never create new file
- **Source**: opencode
- **Context**: Step 5 of process
- **Rationale**: Prevent overwriting or creating new files (skill-create's job)
- **Alternatives rejected**: Using Write tool
- **Confidence**: high

### 0096 — Run quality gates before commit; MUST gates block publish

17. Run quality gates before commit; MUST gates block publish
- **Source**: opencode
- **Context**: Step 6 and Step 7
- **Rationale**: Ensure quality
- **Alternatives rejected**: Committing without verification
- **Confidence**: high

### 0097 — Use conventional commit message format: skill(<name>): <imperative verb> <description>

18. Use conventional commit message format: skill(<name>): <imperative verb> <description>
- **Source**: opencode
- **Context**: Publish step
- **Rationale**: Standard for project
- **Confidence**: high

### 0098 — Output only final SKILL.md content at end, not actually create files or commit

19. Output only final SKILL.md content at end, not actually create files or commit
- **Source**: opencode
- **Context**: Instructions at end
- **Rationale**: Avoid side effects in simulation
- **Alternatives rejected**: Actually writing to files
- **Confidence**: high

### 0099 — Redirect to skill-create if target skill doesn't exist or change is ≥80% rewrite

20. Redirect to skill-create if target skill doesn't exist or change is ≥80% rewrite
- **Source**: opencode
- **Context**: Process Step 1 and Step 3
- **Rationale**: Scope boundary
- **Alternatives rejected**: Attempting to edit non-existent skill or full rewrite
- **Confidence**: high

### 0100 — Skip interview phase and go directly to build with pre-specified requirements

21. Skip interview phase and go directly to build with pre-specified requirements
- **Source**: opencode
- **Context**: User instructed to skip Phase 1 interview and proceed to Phase 2 build using provided requirements.
- **Rationale**: Requirements were complete, no need for elicitation.
- **Alternatives rejected**: Conducting the interview phase to gather more details
- **Confidence**: high

### 0101 — Use webfetch (preferred) or curl to fetch source SKILL.md

22. Use webfetch (preferred) or curl to fetch source SKILL.md
- **Source**: opencode
- **Context**: Workflow step 2: fetch source content.
- **Rationale**: webfetch is more integrated; curl is fallback.
- **Alternatives rejected**: Using only one tool, Manual copy-paste
- **Confidence**: high

### 0102 — Auto-convert frontmatter: map name to kebab-case, rewrite description to start with 'Use when...', d

23. Auto-convert frontmatter: map name to kebab-case, rewrite description to start with 'Use when...', d
- **Source**: opencode
- **Context**: Frontmatter mapping required by requirements.
- **Rationale**: Standardize all skills to opencode 5-field format with consistent defaults.
- **Alternatives rejected**: Keeping original description verbatim, Asking user for all fields
- **Confidence**: high

### 0103 — Auto-adapt body sections: map Philosophy→overview, Anti-Pattern→Anti-Patterns, Workflow→Process, Che

24. Auto-adapt body sections: map Philosophy→overview, Anti-Pattern→Anti-Patterns, Workflow→Process, Che
- **Source**: opencode
- **Context**: Body section mapping required to match CONVENTIONS.md structure.
- **Rationale**: All imported skills must follow the same structure for consistency and AI readability.
- **Alternatives rejected**: Keeping source section names, Adding more mappings without user input
- **Confidence**: high

### 0104 — Implement Ambiguity Triggers: ask user one question at a time only when mapping is ambiguous (no lic

25. Implement Ambiguity Triggers: ask user one question at a time only when mapping is ambiguous (no lic
- **Source**: opencode
- **Context**: User requirement: ask ONE QUESTION AT A TIME only when ambiguous.
- **Rationale**: Minimize interruptions while ensuring correctness for edge cases.
- **Alternatives rejected**: Ask user to fill all gaps upfront, Silently guess all values
- **Confidence**: high

### 0105 — Define Quality Gates as MUST (block commit) and NICE (warn only) checklists

26. Define Quality Gates as MUST (block commit) and NICE (warn only) checklists
- **Source**: opencode
- **Context**: Quality section required by build instructions.
- **Rationale**: Ensure accuracy and compliance; separate blocking from non-blocking checks.
- **Alternatives rejected**: Single list of all checks, No quality gates
- **Confidence**: high

### 0106 — Include Anti-Patterns section with four specific anti-patterns

27. Include Anti-Patterns section with four specific anti-patterns
- **Source**: opencode
- **Context**: Required by build instructions to have anti-patterns section.
- **Rationale**: Prevent common mistakes during import (silent conversion, verbatim copy, skipped audit, write to existing dir).
- **Alternatives rejected**: Generic anti-patterns, Omit section
- **Confidence**: high

### 0107 — Target <150 lines but accept 186 lines due to required content (conversion table, gates, anti-patter

28. Target <150 lines but accept 186 lines due to required content (conversion table, gates, anti-patter
- **Source**: opencode
- **Context**: User requirement 'Target < 150 lines'; output ended at 186.
- **Rationale**: Content completeness prioritized over strict line count; line count is soft target.
- **Alternatives rejected**: Cutting required sections to meet line target
- **Confidence**: medium

### 0108 — Tighten NICE gate 'Body < 500 lines' to '< 150 lines' in skill-create

29. Tighten NICE gate 'Body < 500 lines' to '< 150 lines' in skill-create
- **Source**: opencode
- **Context**: Diagnosis of skill-create revealed the body line limit was too loose per CONVENTIONS.md requirement.
- **Rationale**: CONVENTIONS.md specifies body should be under 150 lines; the existing 500-line limit would allow overly long skills.
- **Alternatives rejected**: Keeping the limit at 500 lines
- **Confidence**: high

### 0109 — Add 'Anti-Patterns section present' as NICE gate in skill-create

30. Add 'Anti-Patterns section present' as NICE gate in skill-create
- **Source**: opencode
- **Context**: skill-create lacked a requirement for an Anti-Patterns section, though downstream skills need it.
- **Rationale**: Ensures generated skills include anti-patterns, aligning with CONVENTIONS.md.
- **Confidence**: high

### 0110 — Add 'Quality Gates section with MUST/NICE checkboxes' as NICE gate in skill-create

31. Add 'Quality Gates section with MUST/NICE checkboxes' as NICE gate in skill-create
- **Source**: opencode
- **Context**: skill-create did not require a Quality Gates section in generated skills.
- **Rationale**: Makes quality criteria explicit and traceable, improving skill consistency.
- **Confidence**: high

### 0111 — Add 'Philosophy-driven overview' as NICE requirement in skill-create Phase 2

32. Add 'Philosophy-driven overview' as NICE requirement in skill-create Phase 2
- **Source**: opencode
- **Context**: Phase 2 instructions in skill-create were missing guidance to include a philosophy-driven overview.
- **Rationale**: Philosophical framing improves skill cohesion and user understanding.
- **Confidence**: medium

### 0112 — Add 'No deploy/ concept' prohibition as MUST gate in skill-create

33. Add 'No deploy/ concept' prohibition as MUST gate in skill-create
- **Source**: opencode
- **Context**: CONVENTIONS.md prohibits deploy/ concept, but skill-create didn't check for it.
- **Rationale**: Prevents invalid skill structures from being created.
- **Confidence**: high

### 0113 — Add 'description ≤ 500 chars' as NICE gate in skill-create

34. Add 'description ≤ 500 chars' as NICE gate in skill-create
- **Source**: opencode
- **Context**: CONVENTIONS.md recommends description length ≤500 characters, but skill-create didn't enforce it.
- **Rationale**: Keeps descriptions succinct and readable.
- **Confidence**: high

### 0114 — Accept Agent-B's assessment that skill-edit and skill-import have zero MUST violations

35. Accept Agent-B's assessment that skill-edit and skill-import have zero MUST violations
- **Source**: opencode
- **Context**: Double-checked both skills against CONVENTIONS.md and found no issues.
- **Rationale**: Both skills pass all quality gates; no additional issues found.
- **Confidence**: high

### 0115 — Commit changes to skill-create and report with specific commit message

36. Commit changes to skill-create and report with specific commit message
- **Source**: opencode
- **Context**: Changes required version control tracking.
- **Rationale**: Follow standard development workflow for traceability.
- **Confidence**: high

### 0116 — Use main agent orchestration with stateless subagents for each round (con, pro, judge) in devil-advo

37. Use main agent orchestration with stateless subagents for each round (con, pro, judge) in devil-advo
- **Source**: opencode
- **Context**: During brainstorming for devil-advocate skill.
- **Rationale**: Clear state management, debuggable, follows project's existing pattern (Agent-A/B/C bootstrap).
- **Alternatives rejected**: Persistent sessions with task_id for cross-round memory (Scheme B) - risk of state drift and debugging difficulty.
- **Confidence**: high

### 0117 — Change output path for devil-advocate from project default to {project-path}/docs/devil-advocate/YYY

38. Change output path for devil-advocate from project default to {project-path}/docs/devil-advocate/YYY
- **Source**: opencode
- **Context**: User requested a specific location (docs/devil-advocate) instead of docs/superpowers/devil-advocate.
- **Rationale**: Direct user request.
- **Alternatives rejected**: Staying at docs/superpowers/
- **Confidence**: high

### 0118 — Create two output files for devil-advocate: discussion.md (full debate) and report.md (summary).

39. Create two output files for devil-advocate: discussion.md (full debate) and report.md (summary).
- **Source**: opencode
- **Context**: User asked '有没有discussion.md' (is there a discussion.md?).
- **Rationale**: Separate raw debate from human-readable summary.
- **Alternatives rejected**: Single report.md containing everything.
- **Confidence**: high

### 0119 — Limit debate to max 5 rounds, then fall back to 3-agent majority vote on unresolved points.

40. Limit debate to max 5 rounds, then fall back to 3-agent majority vote on unresolved points.
- **Source**: opencode
- **Context**: Part of devil-advocate process design.
- **Rationale**: Prevent infinite loops; voting provides tie-breaker.
- **Alternatives rejected**: No limit or different round count.
- **Confidence**: high

### 0120 — Use triggers 'review spec', '杠精', 'devil advocate', 'adversarial review' for devil-advocate skill.

41. Use triggers 'review spec', '杠精', 'devil advocate', 'adversarial review' for devil-advocate skill.
- **Source**: opencode
- **Context**: Defining skill activation.
- **Rationale**: Match user's intended use cases.
- **Alternatives rejected**: Single trigger only.
- **Confidence**: medium

### 0121 — Use sequential two-agent architecture (Collector then Reviewer) without auto-retry for work-review s

42. Use sequential two-agent architecture (Collector then Reviewer) without auto-retry for work-review s
- **Source**: opencode
- **Context**: During work-review brainstorming.
- **Rationale**: Simple, clear separation of concerns; user manually re-triggers after fixes.
- **Alternatives rejected**: Cyclic review with automatic re-check (Scheme B) - risk of infinite loop and skill responsibility creep.
- **Confidence**: high

### 0122 — Agent 1 (Collector) writes a test plan (scenarios, types, steps) but no executable test code.

43. Agent 1 (Collector) writes a test plan (scenarios, types, steps) but no executable test code.
- **Source**: opencode
- **Context**: User corrected that Agent 1 should not write test code, only test plan.
- **Rationale**: Keep Agent 1's role limited to analysis and specification; Agent 2 executes.
- **Alternatives rejected**: Agent 1 writing actual test scripts.
- **Confidence**: high

### 0123 — Agent 2 (Reviewer) executes the test plan by running existing UT/FT, writing Playwright for E2E, and

44. Agent 2 (Reviewer) executes the test plan by running existing UT/FT, writing Playwright for E2E, and
- **Source**: opencode
- **Context**: User specified that Agent 2 should actually run tests, possibly write code, and use Playwright/dev's tests.
- **Rationale**: Agent 2 validates each acceptance criterion through real execution.
- **Alternatives rejected**: Agent 2 only analyzing code without running tests.
- **Confidence**: high

### 0124 — Output for work-review goes to {project-path}/docs/work-review/YYYY-MM-DD-<topic>/ with acceptance.m

45. Output for work-review goes to {project-path}/docs/work-review/YYYY-MM-DD-<topic>/ with acceptance.m
- **Source**: opencode
- **Context**: During work-review output structure design.
- **Rationale**: Consistent with devil-advocate pattern, easy to find.
- **Alternatives rejected**: Output to default skill directory.
- **Confidence**: high

### 0125 — Use triggers 'work review', 'acceptance', 'sign off', 'verify work' for work-review skill.

46. Use triggers 'work review', 'acceptance', 'sign off', 'verify work' for work-review skill.
- **Source**: opencode
- **Context**: Defining skill activation.
- **Rationale**: Aligns with typical developer terminology.
- **Alternatives rejected**: Single or different triggers.
- **Confidence**: medium

### 0126 — Compress SKILL.md to under 150 lines to pass quality gate.

47. Compress SKILL.md to under 150 lines to pass quality gate.
- **Source**: opencode
- **Context**: After writing devil-advocate SKILL.md, it was 271 lines, then reduced to 175, then 155.
- **Rationale**: Line count limit (NICE: 150) enforced by project guidelines.
- **Alternatives rejected**: Leaving as is and ignoring quality gate.
- **Confidence**: high

### 0127 — Consolidated fourteen per-day decision records into this single append-only history

Date: 2026-09-25


### 0128 — Folded the design/ directory into the spec's Design sections; design is not one of the six types

Date: 2026-09-25


### 0129 — Marked the skill-factory documents stale rather than rewriting them to match the code

Date: 2026-09-25


### 0130 — Four documents keep their own section shapes instead of the standard template; reported, not forced

Date: 2026-09-25


## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-07-26 | Auto-generated from session analysis into fourteen per-day records |
| — | 2026-09-25 | Consolidated into this single append-only history; 126 decisions preserved in full |
| — | 2026-09-25 | Added 0127-0130 recording the docs/features consolidation |
| — | 2026-12-13 | 表格改成 SDD 的三列；新增 ARD-A 到 ARD-F；划掉结果已不成立的旧决策；旧编号移到单独一节 |
| — | 2026-12-14 | 新增 ARD-G，ARD-B 被取代 |
| — | 2026-12-14 | 新增 ARD-H：规矩文件放回 git，personal skill 公开但不含个人数据 |
| — | 2026-12-25 | 新增 ARD-I：Claude Code 里按包加前缀；ARD-G、ARD-D 加“后来的修改” |
| — | 2026-12-25 | ARD-I 补一句：OpenCode 里不按包分目录 |
| — | 2026-12-25 | 新增 ARD-J：每个 skill 有 spec，流程图在 design 里，改 skill 先改 spec |
| — | 2026-12-25 | 新增 ARD-K：`skill` 改名为 `skill-builder`；ARD-J 记下用户对导入不写 spec 的确认 |
| — | 2026-12-25 | 新增 ARD-L：移除 multi-model-team |
| — | 2026-12-26 | 新增 ARD-M：删除 discovery-research 和 downstream-delivery，skill 链搬进来 |
| — | 2026-12-26 | 新增 ARD-N：恢复 devil-advocate；ARD-A 加一行后来的修改 |
| — | 2026-12-26 | 新增 ARD-O：检查全部 skill，移除 english-grammar-fix |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | ARD-J 加一行后来的修改（SDD 的 ARD-DY） |
| 0.3.0 | 2026-12-27 | ARD-J：流程图的规则照旧（SDD 的 ARD-EE） |
| 0.3.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.2 | 2026-12-27 | ARD-B、ARD-F：写明当时未定的两个问题后来怎么定的；ARD-E 的“下面的表”改为“上面的表” |
| 0.4.0 | 2026-12-27 | 新增 ARD-P：PRD-U 由用户点名才收 |
| 0.5.0 | 2026-12-27 | 新增 ARD-Q：描述里写用户的说法和「先加载它」 |
| 0.6.0 | 2026-12-27 | ARD-Q 加一段后来的修改：又改了八个描述，先概括再举例 |
| 0.7.0 | 2026-12-27 | 新增 ARD-R：`CONVENTIONS.md` 和 skill 一起部署，skill 怎么引用写在它的 Citing 一节（用户 2026-12-27）。新写的一条超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.7.1 | 2026-12-27 | ARD-Q：`auto-tdd` 和 `bug` 用全新说法复测，描述再改一次 |
| 0.8.0 | 2026-12-27 | 新增 ARD-S：skill 不靠 spec 也完整，要用的规则写在 skill 自己的文件里（用户 2026-12-27；这个说法是 agent 的理解）。ARD-R 复核后保留（agent 判的）。新写的一条超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.9.0 | 2026-12-27 | 新增 ARD-T：离线开关。新写的一条超过一次改动的上限，按新条目整段写 |
| 0.10.0 | 2026-12-28 | ARD-S 加一行「后来的修改」：文件也可以由脚本从 spec 复制（SDD 的 ARD-EL）；ARD-R、ARD-S、ARD-T 复核后保留（agent 判的） |
| 0.11.0 | 2026-12-28 | ARD-Q：取消 `research` 的例外，写上重测的次数（issue #145） |
