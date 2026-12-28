---
feature: prototype
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# prototype — 用完就扔的原型

本篇说明 `prototype` 这个 skill 现在怎么工作。源文件：`import-skills/prototype/SKILL.md`。
commit 78242fa 导入，8d451059 和 93d4a4a 移动过位置，2026-12-14 移到 `import-skills/`（skill-factory 的 ARD-G）；2026-12-25 在 `SKILL.md` 里加了本仓库自己的规则，见 Implementation Decisions。

## Problem Statement

有些设计问题在纸上想不清，例如状态机遇到少见的情况会怎么走，或者页面该长什么样。
wayfinder 定方向时需要这样一种 brief：能做出具体的东西，让人看了再判断（PRD-A、PRD-E）。

## Solution

一个由 SKILL.md 和三份方法文件组成的 skill：先判断问题属于逻辑还是 UI，再按六条共同规则做原型（PRD-C）。
它常由 wayfinder 的 prototype brief 调起，也可以单独使用（PRD-D）。

## User Stories

- 作为开发者，验证一个状态模型时，我想得到一个双击就能打开、点按钮就能推动它的网页，也能发给不写代码的人看。
- 作为开发者，决定页面样式时，我想在同一个页面上切换几种差别很大的方案。
- 作为维护 Python 这类项目的人，我想要终端版，这样验证过的逻辑能直接搬过去。
- 作为后来的读者，我想在 issue 或提交里查到原型回答了什么问题、结论是什么。

## Implementation Decisions

全部行为写在 SKILL.md 和三份方法文件里，没有脚本。原版正文没有改写；本仓库改了 frontmatter，并在 `SKILL.md` 里加了几句自己的规则（PRD-B、PRD-C）。
SKILL.md 用相对链接指向三份方法文件。`LOGIC.md` 和 `UI.md` 是上游 c00d7366 的原文；`LOGIC-TERMINAL.md` 是上游 fa460cb 的旧 `LOGIC.md`，上游已经删掉，我们留着（ARD-G）。

## Design

**DSGN-A 选分支。** 从用户的话和周围的代码判断问题类型；用户在场就直接问（PRD-E）。
问题含糊又问不到人时，后端模块走逻辑分支，页面或组件走 UI 分支，并把这个假设写在原型开头。

**DSGN-B 逻辑分支。** 回答"这个逻辑或状态模型对不对"。让状态机走一遍纸上难想清的情况。
默认做一个网页：只有一个 HTML 文件，双击就能打开，有随便点的按钮，也有一步步带着走的场景。细节写在 `LOGIC.md`（ARD-G）。
验证过的逻辑要搬进不是 JavaScript 或 TypeScript 的项目时，改做终端程序，用那个项目自己的语言，搬过去不用重写。细节写在 `LOGIC-TERMINAL.md`。用户点名要哪一种，就做哪一种。
选之前先看项目用什么语言，再去读对应的那一份方法文件；原型开头写明选了哪一种、为什么。

**DSGN-C UI 分支。** 回答"这个应该长什么样"。在同一个路由上生成几种差别很大的 UI 变体。
用 URL 查询参数和页面底部的浮动切换条来切换变体。细节写在 `UI.md`（ARD-F）。

**DSGN-D 就近放置，一眼可辨。** 原型代码放在它服务的模块或页面旁边，名字要让人看出是原型（PRD-C）。
UI 路由沿用项目现有的路由约定，不新造顶层目录；`UI.md` 里的 `/prototype/<name>` 只是例子（QUES-E）。

**DSGN-E 一下就能打开。** 网页版的逻辑原型双击打开；终端版和 UI 原型用项目已有的任务命令，例如 `pnpm <name>` 或 `python <path>`（PRD-E）。

**DSGN-F 默认不持久化。** 状态只放内存。问题本身涉及数据库时，用临时库或本地文件，名字写明"PROTOTYPE — wipe me"。
持久化正是原型要检验的东西，不该成为它的依赖（PRD-C）。

**DSGN-G 不打磨。** 不写测试，不做超出"能跑"所需的错误处理，不做抽象。目的是尽快学到东西（PRD-C）。

**DSGN-H 展示状态。** 逻辑分支每做一步、UI 分支每切一次变体，都打印或渲染全部相关状态，让用户看到变了什么（PRD-E）。

**DSGN-I 收尾留档。** 把验证过的决定并入正式代码；原型本身提交到一个临时分支，不进主分支（PRD-C）。
在实现 issue 上留一个指向该分支的链接，把结论和它回答的问题写进 issue 或提交。主分支只留结论。
并进正式代码的部分照项目平时的做法审查。用户说不提交时，原型留在本地，并说明它在哪里（QUES-C）。
还没有答案，或没有变体胜出时，说清还差什么，问用户是改原型还是停下。如果停下，就不往正式代码里并东西，原型照样留档，并记下「没有结论」。

**DSGN-J 在 wayfinder 里的位置。** wayfinder 的 prototype 接口默认用本 skill，安装时可换成别的实现（PRD-A、PRD-D）。
prototype brief 属于 HITL。它的产出是决定而不是交付物，所以跳过 wayfinder 的交付前审查（import-skills/wayfinder/SKILL.md），但并进正式代码的部分仍要审查（QUES-B）。

**DSGN-K 出处与安装。** frontmatter 写有 `source_author: mattpocock` 和原文链接（PRD-B）。
`compatibility` 字段声明支持 Claude Code 和 OpenCode（PRD-F）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `import-skills/prototype/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一个设计问题需要<br/>用一次性的原型来回答"])
  identify["先弄清要回答的是哪个问题：<br/>看用户的提示、周围的代码，<br/>用户在场时也可以问"]
  which{"是哪个问题？"}
  reach{"联系得上用户吗？"}
  ask[/"问用户是哪个问题"/]
  code{"周围的代码是什么？"}
  assumeLogic["默认做 logic；在原型的开头<br/>写明这个假设"]
  assumeUi["默认做 UI；在原型的开头<br/>写明这个假设"]
  toLogic(["转到：Logic 原型"])
  toUi(["转到：UI 原型：选 sub-shape"])
  start --> identify
  identify --> which
  which -->|"这套逻辑或状态模型<br/>感觉对不对"| toLogic
  which -->|"这个东西应该长什么样"| toUi
  which -->|"确实分不清"| reach
  reach -->|"是"| ask
  reach -->|"否"| code
  ask --> which
  code -->|"后端模块"| assumeLogic
  code -->|"页面或组件"| assumeUi
  assumeLogic --> toLogic
  assumeUi --> toUi
```

### Logic 原型

按 `SKILL.md` 的 Pick a branch 和 `LOGIC.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Logic 原型"])
  wrong{"问题是不是<br/>这个东西应该长什么样？"}
  toUi(["转到：UI 原型：选 sub-shape"])
  named{"用户点名要网页版<br/>或终端版了吗？"}
  look["先看项目用什么语言：<br/>看构建文件和周围的代码，<br/>这时还不读方法文件"]
  lang{"验证过的逻辑，要搬进不是 JavaScript<br/>或 TypeScript 的项目吗？"}
  toTerm(["转到：Logic 原型：终端版"])
  l1["1. 写明问题：用一段话写出状态模型和<br/>要回答的问题，放在网页最上面，<br/>看得见，不只是注释"]
  shape{"2. 把逻辑单独放进一个 script 块，<br/>写成可搬走的模块：<br/>哪种形状适合这个问题？"}
  reducer["纯 reducer"]
  machine["状态机"]
  funcs["在一个普通数据类型上的<br/>一小组纯函数"]
  klass["方法接口清楚的<br/>类或模块"]
  pure["保持纯：不碰页面元素；<br/>页面调用它，没有东西反向流回去"]
  l3["3. 做成一个 HTML 文件，双击就能打开：<br/>不用框架、不用服务器；<br/>文字用业务的说法，不用代码的说法"]
  parts["从上到下：标题和一句说明、当前状态、<br/>随便点的按钮、带着走的场景<br/>（每个场景一个标签页，从固定的状态开始）"]
  l4["4. 交给用户：把文件发过去，<br/>或者替用户打开"]
  more{"用户想加新的动作或场景吗？"}
  add["改原型，再交给用户；<br/>原型是会变的"]
  answered{"原型回答了它的问题吗？"}
  l5["5. 记下答案；验证过的逻辑搬进<br/>正式模块，网页外壳放到<br/>一次性的分支"]
  toCapture(["转到：Capture it when done（收尾）"])
  askNext[/"说清还差什么，问用户：<br/>改原型，还是停下？"/]
  next{"用户选哪个？"}
  noAns(["停止：不往正式代码里并东西；<br/>原型按规则 6 留档，记下问题<br/>和「没有结论」"])
  start --> wrong
  wrong -->|"是"| toUi
  wrong -->|"否"| named
  named -->|"网页版"| l1
  named -->|"终端版"| toTerm
  named -->|"没有"| look
  look --> lang
  lang -->|"是"| toTerm
  lang -->|"否"| l1
  l1 --> shape
  shape -->|"动作是一个个独立的事件，<br/>状态是单个值"| reducer
  shape -->|"现在哪些动作合法，<br/>正是问题的一部分"| machine
  shape -->|"没有隐含的当前状态，<br/>只有变换"| funcs
  shape -->|"逻辑自己持有持续的<br/>内部状态"| klass
  reducer --> pure
  machine --> pure
  funcs --> pure
  klass --> pure
  pure --> l3
  l3 --> parts
  parts --> l4
  l4 --> more
  more -->|"是"| add
  more -->|"否"| answered
  add --> more
  answered -->|"是"| l5
  answered -->|"否"| askNext
  askNext --> next
  next -->|"改原型"| add
  next -->|"停下"| noAns
  l5 --> toCapture
```

### Logic 原型：终端版

按 `LOGIC-TERMINAL.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Logic 原型，终端版"])
  l1["1. 写明问题：用一段话写出状态模型和<br/>要回答的问题，放在原型的 README 里<br/>或文件开头的注释里"]
  runtime{"2. 选语言：项目有<br/>明显在用的运行环境吗？"}
  host["用宿主项目在用的那一种；不加<br/>新的包管理器或运行环境"]
  askLang[/"问用户用哪种语言"/]
  shape{"3. 把逻辑单独放进一个可搬走的模块：<br/>哪种形状适合这个问题？"}
  reducer["纯 reducer"]
  machine["状态机"]
  funcs["在一个普通数据类型上的<br/>一小组纯函数"]
  klass["方法接口清楚的<br/>类或模块"]
  pure["保持纯：没有 I/O，没有终端代码；<br/>TUI 调用它，没有东西反向流回去"]
  l4["4. 做一个能把状态显示出来的最小 TUI：<br/>当前状态在最上面，键盘快捷键<br/>在最下面，都在一屏里"]
  lib{"项目里已经有<br/>样式库吗？"}
  useLib["可以用它"]
  ansi["用原生的 ANSI 转义码<br/>做加粗和变暗"]
  runner{"5. 让它一条命令就能跑：<br/>宿主项目有 task runner 吗？"}
  script["在现有的 task runner 里加一个脚本"]
  readme["把命令写在原型 README 的<br/>最上面"]
  l6["6. 交给用户：把运行命令<br/>告诉用户"]
  more{"用户想加新的动作吗？"}
  add["改原型，再交给用户；<br/>原型是会变的"]
  answered{"原型回答了它的问题吗？"}
  l7["7. 记下答案；验证过的逻辑搬进<br/>正式模块，TUI 外壳放到<br/>一次性的分支"]
  toCapture(["转到：Capture it when done（收尾）"])
  askNext[/"说清还差什么，问用户：<br/>改原型，还是停下？"/]
  next{"用户选哪个？"}
  noAns(["停止：不往正式代码里并东西；<br/>原型按规则 6 留档，记下问题<br/>和「没有结论」"])
  start --> l1
  l1 --> runtime
  runtime -->|"是"| host
  runtime -->|"否"| askLang
  host --> shape
  askLang --> shape
  shape -->|"动作是一个个独立的事件，<br/>状态是单个值"| reducer
  shape -->|"现在哪些动作合法，<br/>正是问题的一部分"| machine
  shape -->|"没有隐含的当前状态，<br/>只有变换"| funcs
  shape -->|"逻辑自己持有持续的<br/>内部状态"| klass
  reducer --> pure
  machine --> pure
  funcs --> pure
  klass --> pure
  pure --> l4
  l4 --> lib
  lib -->|"是"| useLib
  lib -->|"否"| ansi
  useLib --> runner
  ansi --> runner
  runner -->|"是"| script
  runner -->|"否"| readme
  script --> l6
  readme --> l6
  l6 --> more
  more -->|"是"| add
  more -->|"否"| answered
  add --> more
  answered -->|"是"| l7
  answered -->|"否"| askNext
  askNext --> next
  next -->|"改原型"| add
  next -->|"停下"| noAns
  l7 --> toCapture
```

### Logic 原型：终端版怎么运行

按 `LOGIC-TERMINAL.md` 的第 4 步画成。TUI 指在终端里运行的界面。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户运行原型"])
  init["1. 初始化状态：内存里的一个对象；<br/>渲染第一帧"]
  read["2. 读一次按键或一行输入，<br/>分发给一个修改状态的处理函数"]
  render["3. 清屏并重新渲染整帧：<br/>替换，不是追加"]
  quit{"4. 用户退出了吗？"}
  done(["结束：程序退出"])
  start --> init
  init --> read
  read --> render
  render --> quit
  quit -->|"否"| read
  quit -->|"是"| done
```

### UI 原型：选 sub-shape

按 `UI.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：UI 原型"])
  wrong{"问题是关于逻辑或状态，<br/>而不是长什么样吗？"}
  toLogic(["转到：Logic 原型"])
  host{"有合适的现有页面<br/>可以放这些变体吗？"}
  subA["Sub-shape A（首选）：在同一个路由上渲染<br/>各个变体；数据获取、参数和 auth 不动，<br/>只换渲染的部分"]
  inside["Sub-shape A：把变体挂在<br/>宿主页面里面"]
  sanity{"用 sub-shape B 之前再核对一次：<br/>真的没有现有页面<br/>可以嵌进去吗？"}
  subB["Sub-shape B（最后的办法）：按项目的<br/>路由惯例建一个一次性的路由，<br/>名字一看就知道是原型"]
  toProcess(["转到：UI 原型：过程"])
  start --> wrong
  wrong -->|"是"| toLogic
  wrong -->|"否"| host
  host -->|"是：路由已经存在"| subA
  host -->|"是：还没有页面，但它<br/>本来就该放在某个页面里"| inside
  host -->|"否"| sanity
  sanity -->|"有一个"| inside
  sanity -->|"真的没有"| subB
  subA --> toProcess
  inside --> toProcess
  subB --> toProcess
```

### UI 原型：过程

按 `UI.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：UI 原型：过程"])
  u1["1. 写明问题并定 N：默认 3 个变体，<br/>最多 5 个；把计划用一行写在<br/>原型所在的位置或文件开头"]
  u2["2. 起草每个变体：都要守住页面的用途<br/>和数据、项目的组件库、<br/>一个清楚的导出组件名"]
  similar{"有两份草稿太像，<br/>结构上没有区别吗？"}
  redo["带着明确的要求重做其中一份，<br/>例如：不要用卡片网格"]
  mutate{"有变体需要改数据吗？"}
  stub["让它指向一个 stub"]
  u3["3. 把它们接到一起：路由上放一个切换组件；<br/>用哪个变体看 URL 的 search param，<br/>没有时用 A"]
  shape{"哪种 sub-shape？"}
  keepA["现有的数据获取全部留在切换组件上面；<br/>每个变体只换渲染出来的<br/>那棵子树"]
  routeB["一次性的路由按项目的路由惯例放，<br/>挂同一个切换组件"]
  u4["4. 做浮动的切换条：一个共用的组件，<br/>固定在屏幕底部中间，有左箭头、<br/>变体标签、右箭头"]
  u5["5. 交给用户：给出 URL<br/>和 ?variant= 的各个 key"]
  won{"有变体胜出了吗？"}
  u6["6. 记下答案：哪个<br/>变体，为什么"]
  shape2{"哪种 sub-shape？"}
  foldA["把胜出的变体并进现有页面；从 main 里<br/>去掉落选的变体和切换组件"]
  promB["把胜出的变体升级成正式路由；<br/>从 main 里去掉一次性路由<br/>和切换组件"]
  rewrite["并进去时把胜出的变体认真重写；<br/>全部变体放到<br/>一次性的分支上"]
  toCapture(["转到：Capture it when done（收尾）"])
  askNext[/"说清还差什么，问用户：<br/>改变体，还是停下？"/]
  next{"用户选哪个？"}
  noAns(["停止：不往正式代码里并东西；<br/>原型按规则 6 留档，记下问题<br/>和「没有结论」"])
  start --> u1
  u1 --> u2
  u2 --> similar
  similar -->|"是"| redo
  similar -->|"否"| mutate
  redo --> similar
  mutate -->|"是"| stub
  mutate -->|"否"| u3
  stub --> u3
  u3 --> shape
  shape -->|"A，现有页面"| keepA
  shape -->|"B，新页面"| routeB
  keepA --> u4
  routeB --> u4
  u4 --> u5
  u5 --> won
  won -->|"是"| u6
  won -->|"否"| askNext
  askNext --> next
  next -->|"改变体"| u2
  next -->|"停下"| noAns
  u6 --> shape2
  shape2 -->|"A"| foldA
  shape2 -->|"B"| promB
  foldA --> rewrite
  promB --> rewrite
  rewrite --> toCapture
```

### UI 原型：切换条怎么运行

按 `UI.md` 的第 4 步画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：带变体的页面打开了"])
  prod{"是 production 构建吗？"}
  hidden(["结束：切换条不显示"])
  name{"当前变体导出了名字吗？"}
  both["标签显示变体的 key<br/>和那个名字"]
  key["标签显示变体的 key"]
  act{"用户做了什么？"}
  focus{"焦点在 input、textarea 或<br/>contenteditable 元素上吗？"}
  pass(["结束：不拦截方向键"])
  cycle["切到上一个或下一个变体，<br/>到头后绕回去"]
  url(["结束：用框架的 router 更新 URL 的<br/>search param，这样变体可以分享，<br/>刷新后也不变"])
  start --> prod
  prod -->|"是"| hidden
  prod -->|"否"| name
  name -->|"是"| both
  name -->|"否"| key
  both --> act
  key --> act
  act -->|"点了一个箭头"| cycle
  act -->|"按了左或<br/>右方向键"| focus
  focus -->|"是"| pass
  focus -->|"否"| cycle
  cycle --> url
```

### Rules that apply to both：两种原型都适用的规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何原型，logic 或 UI"])
  r1["1. 从第一天起就是一次性的：放在靠近<br/>它将被使用的地方，起一个让人<br/>一看就知道是原型的名字"]
  route{"它是一次性的 UI 路由吗？"}
  convention["遵守项目的路由惯例；<br/>不要发明新的顶层结构"]
  r2["2. 一下就能打开：网页版双击；终端版<br/>和 UI 用项目现有的 task runner，<br/>一条命令就能跑"]
  db{"3. 问题明确<br/>涉及数据库吗？"}
  scratch["用一个临时数据库或本地文件，<br/>名字写明 PROTOTYPE, wipe me"]
  memory["不做持久化：状态放在内存里"]
  r4["4. 不做打磨：不写测试，错误处理<br/>只做到能跑，<br/>不做抽象"]
  branch{"5. 把状态显示出来：哪个分支？"}
  logic["每个动作之后，打印或渲染<br/>全部相关的状态"]
  ui["每次切换变体时，打印或渲染<br/>全部相关的状态"]
  toCapture(["转到：Capture it when done（收尾）"])
  start --> r1
  r1 --> route
  route -->|"是"| convention
  route -->|"否"| r2
  convention --> r2
  r2 --> db
  db -->|"是"| scratch
  db -->|"否"| memory
  scratch --> r4
  memory --> r4
  r4 --> branch
  branch -->|"logic"| logic
  branch -->|"UI"| ui
  logic --> toCapture
  ui --> toCapture
```

### Capture it when done：收尾

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Capture it when done（收尾，规则 6）"])
  fold["把验证过的决定并进正式代码；<br/>这部分照项目平时的做法审查，<br/>原型本身不审查"]
  nc{"用户说了不提交原型吗？"}
  keepLocal["原型留在本地不提交，<br/>说明它在哪里"]
  commit["把原型作为第一手资料留下来：<br/>提交到一次性的分支，不进 main"]
  pointer["在实现用的 issue 上留一个<br/>指向那个分支的说明"]
  answer["把答案也记下来：结论和它解决的问题，<br/>写在 issue 或一次提交里"]
  done(["结束：main 分支只留下<br/>验证过的决定"])
  start --> fold
  fold --> nc
  nc -->|"是"| keepLocal
  nc -->|"否"| commit
  keepLocal --> answer
  commit --> pointer
  pointer --> answer
  answer --> done
```

## Testing Decisions

本 skill 没有自动测试或评测集。
导入时的测试计划只查 frontmatter、出处和正文是否原样（wayfinder-import-test-plan 的 TC-01 到 TC-03、TC-05）。
有记录的真实使用只有一次，在 2026-11-05（会话 1afe4b90）：agent 去读 `UI.md` 时发现文件不存在，只能按 SKILL.md 的概述做。

## Out of Scope

什么时候不用本 skill，见 PRD 的 [REF-RWV](../prd/prototype-prd.md#ref-rwv)。
原型不写测试，也不追求能上线（DSGN-G）。

## Further Notes

需求见 [PRD](../prd/prototype-prd.md)，决策见 [decision-history](../decision-history/prototype-decision-history.md)。
2026-11-05 用户说"干净整洁 易读给我整5个styple 选一个"，agent 用本 skill 做了 5 种样式的对比页（1afe4b90）。
用户随后改要 Google Cloud 文档风格；对比页 proto-clean-styles.html 按用户的提交范围留在本地，没有提交（~/.coworker/memory 的 commit scope 一条）。

## Alternatives Considered

自己从头写原型 skill：被否决，直接导入 Matt Pocock 的版本（ARD-E）。
像 wayfinder 那样改写正文：被否决，导入时只改 frontmatter（ARD-C）。
在 wayfinder 里写死 skill 名字：被否决，做成可替换的接口（ARD-D）。

## Drawbacks

网页版的逻辑是 JavaScript，搬进别的语言要重写，所以留着终端版，多一份文件要维护（ARD-G）。
用户说不提交时，原型只留在本地，没有分支可以找回，例如 2026-11-05 的原型页（QUES-C）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 原型代码被当成正式代码合进主分支 | 名字标明是原型；收尾时只把结论并入主分支（DSGN-D、DSGN-I） |
| 原型用的临时数据被当真 | 默认不持久化；必须用数据库时，名字写明 wipe me（DSGN-F） |
| 上游更新了 LOGIC.md、UI.md，本地不知道 | 每周的检查会提醒（skill-builder 的 DSGN-F）；`LOGIC-TERMINAL.md` 上游已经没有，由我们自己维护 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要补导上游的 `LOGIC.md`、`UI.md` 和 `agents/` 目录？ | 已定：补导 `LOGIC.md`、`UI.md`，先取 fa460cb 版（ARD-F），2026-12-27 改用 c00d7366 版（ARD-G）；`agents/` 不导入（ARD-F） | cicidi | no |
| QUES-B | prototype brief 要不要过交付前审查？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：原型本身照旧跳过，因为它用完就扔、不交付；并进正式代码的部分照项目平时的做法审查。用户原话"所有的代码都需要review"（d8d2da7f，17:27）说的是交付的代码，这是 agent 的理解 | cicidi | no |
| QUES-C | 收尾时原型放临时分支，还是留在本地不提交？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：默认放临时分支；用户说不提交时留在本地，并说明位置。2026-11-05 的原型页属于后一种 | cicidi | no |
| QUES-D | 支持 OpenCode 是用户的要求吗？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保留 `compatibility` 字段，不改。是不是用户的要求仍是 UNKNOWN，原话没有找到（PRD-F） | cicidi | no |
| QUES-E | sub-shape B 的一次性路由放在哪里？`import-skills/prototype/UI.md:29` 写 "Create a **throwaway route** following whatever routing convention the project already uses — don't invent a new top-level structure"（`SKILL.md:48` 也这样写）；`UI.md:76` 写 "For sub-shape B (new page): the throwaway route under `/prototype/<name>` mounts the same switcher"，这是一个新的顶层路径。 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不改 `UI.md`，它保持上游原文（ARD-C、ARD-F）；在 `SKILL.md` 规则 1 写明以项目的路由约定为准，`/prototype/<name>` 只是例子 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `import-skills/prototype/`，用 `git revert` 即可撤回。
原版可从 `source_url` 重新取回。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 prototype 的 design，引用 PRD-A 到 PRD-F |
| — | 2026-11-24 | `LOGIC.md`、`UI.md` 已补导（ARD-F）：更新 DSGN-B、DSGN-C，QUES-A 有答案 |
| — | 2026-12-14 | 源文件搬到 `import-skills/`，加原作者的 LICENSE（skill-factory 的 ARD-G） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | tracker #94：新增 QUES-E，`UI.md:76` 的 `/prototype/<name>` 和 `UI.md:29` 的「不新造顶层结构」对不上；skill 文件没有改 |
| — | 2026-12-25 | Flow 补上 2 个「没有写」的分支：原型没有答出问题、没有变体胜出（DSGN-I）。QUES-B 到 QUES-E 已定；已有答案的 QUES-A 标成已定。规则都加在 `SKILL.md`，`LOGIC.md`、`UI.md` 没有改。都是 agent 的选择，不是用户定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 开头的「内容没有改过」更正为：2026-12-25 加过本仓库自己的规则；Alternatives 写明只改 frontmatter 说的是导入时 |
| 0.2.0 | 2026-12-27 | 逻辑原型默认做网页，终端版留给非 JavaScript 的项目：DSGN-B、DSGN-E 和 Flow（ARD-G） |
| 0.2.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.2 | 2026-12-27 | Out of Scope：什么时候不用本 skill 不再抄一遍，改成引用 PRD 的 [REF-RWV](../prd/prototype-prd.md#ref-rwv)（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | DSGN-B 和 Flow：先看项目的语言，再选网页版还是终端版。在 Python 项目里真跑一次，agent 先读了 `LOGIC.md`，做成了网页 |
| 0.4.0 | 2026-12-27 | 订正 Open Questions、Solution、Implementation Decisions、Reversibility：说法和出处、现在的实现对齐 |
