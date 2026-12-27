---
feature: pic-to-txt
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# pic-to-txt — 决策记录

本篇按时间倒序记录 `pic-to-txt` 这个 skill 的关键决策。
需求见 [PRD](../prd/pic-to-txt-prd.md)，设计见 [design](../design/pic-to-txt-design.md)。
ARD-A 到 ARD-E 出自 2026-07-18 的会话 b1cdd2d6，同日由 commit 1e029ae 落地。
ARD-F 到 ARD-H 出自用户 2026-11-24 的审阅回复，同日由 commit 23f0dd9 落地。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-H | 2026-11-24 | SKILL.md 按 `ocr.py` 的实际做法描述 auto 语言检测 |
| ARD-G | 2026-11-24 | 触发词加上照片转文字、OCR these photos、HEIC、pic 2 txt、把图片导成文档等 |
| ARD-F | 2026-11-24 | `ocr.py` 支持 HEIC/HEIF：先转成临时 JPEG 再 OCR |
| ARD-A | 2026-07-18 | 原始 OCR 结果存为 `_raw_ocr_output.txt`；LLM 修正必做，原始结果不交付 |
| ARD-B | 2026-07-18 | 输出文件以文件夹名命名，存回图片所在的文件夹 |
| ARD-C | 2026-07-18 | 放在 personal-skills，并附带 `ocr.py` 脚本统一调用两个引擎 |
| ARD-D | 2026-07-18 | 图片按文件名自然排序，文件顺序就是页序 |
| ARD-E | 2026-07-18 | 中文用 PaddleOCR，英文用 EasyOCR，不用 Tesseract |

## Evidence Appendix

### ARD-H

理由：SKILL.md 说 auto 看 `.chs` 扩展名和 `.zh/` 子目录，`ocr.py` 实际只看文件名和文件夹名里的汉字。
以代码为准，并提醒 `IMG_1234.HEIC` 这类名字总被判为英文。
被否决的方案：改代码去配合旧描述。出处：用户 2026-11-24 审阅回复；design 的 QUES-C。

### ARD-F

理由：两次实际使用时，用户给的都是 iPhone 的 HEIC 照片（a2dcb9ad、78981854），脚本不认，只能先手工转格式。
转换时依次试 pillow-heif、`heif-convert`、ImageMagick；都不行就报错并列出安装方法。
被否决的方案：要求用户先手工转格式；只支持 pillow-heif 一种。出处：用户 2026-11-24 审阅回复。

### ARD-G

理由：2026-07-26 用户说"导成prd 文档"，又说"我有skill pic 2 txt"，skill 都没被触发（a2dcb9ad）。
被否决的方案：保持原触发词。出处：用户 2026-11-24 审阅回复；PRD-F。

### ARD-A

理由：用户要求"再用llm 优化"（PRD-B）。SKILL.md 写明 OCR 有错字，原始结果不能当成品。
“保存原始结果”和“修正必做”这两条由 agent 写入，用户没有逐条确认。
被否决的方案：直接交付原始 OCR 文本。出处：b1cdd2d6（2026-07-18）；commit 1e029ae。

### ARD-B

理由：用户要求结果放在当前文件夹，一个文件夹一份文档（PRD-A）。以文件夹名命名由 agent 定。
被否决的方案：UNKNOWN，对话里没有讨论别的命名方式。
出处：b1cdd2d6（2026-07-18）；当晚的产出 `slides/the-impact-of-ai-on-home-prices.md` 即按此命名。

### ARD-C

理由：agent 用选择题问放在哪里，选项是 personal-skills 和项目本地（PRD-E）。
被否决的方案：只放在当时的视频项目里。
`ocr.py` 把两个引擎的调用包成一条命令，由 agent 加入，用户没有专门要求。
出处：b1cdd2d6（2026-07-18）；commit 1e029ae。

### ARD-D

理由：agent 问是否按文件名排序，另一个选项是"自定义顺序"；复述的结论是按文件名排序（PRD-D）。
自然排序指 page2 排在 page10 前面，由 `ocr.py` 的 `natural_sort_key` 实现。
被否决的方案：自定义顺序。出处：b1cdd2d6（2026-07-18）。

### ARD-E

理由：agent 调研了三个开源引擎的中文准确率：Tesseract 约 82-85%，EasyOCR 约 88-93%，PaddleOCR 95% 以上（b1cdd2d6）。
随后 agent 复述"中文用 PaddleOCR（最强中文），英文用 EasyOCR"（PRD-C）。用户点选的原始答案没有存档。
被否决的方案：Tesseract；以及"你推荐吧"，即交给 agent 自选。
2026-07-22 用户问起百度的 Unlimited-OCR，agent 建议暂不替换；用户没有回复（会话 1de9cb65），见 design 的 QUES-D。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 pic-to-txt 的决策 |
| — | 2026-11-24 | 新增 ARD-F（HEIC）、ARD-G（触发词）、ARD-H（auto 描述） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 更正开头：ARD-F 到 ARD-H 出自 2026-11-24，去掉「此后没有再改过」 |
