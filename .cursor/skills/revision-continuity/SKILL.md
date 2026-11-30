---
name: revision-continuity
description: >-
  按明确意见修改章节正文或修复连续性；只读审稿与单纯确认定稿不使用本技能。
---

# 改稿与连续性修复

怎么写只看 [`references/style-guide.md`](../../../references/style-guide.md)（写作标准）。本 Skill 只管步骤。未确认章节的改稿由这一章的写作会话做（见 `chapter-writing`）。

## 1. 读材料

```bash
python3 scripts/story.py context --task revise --chapter <章号> --out .story-cache/context/revise-<章号>.md
```

按[上下文完整读取协议](../../../references/context-reading.md)读完。改稿包有时间线、当前状态、本章正文和写作标准。当前状态是最新快照，修订早先的章节时不能当成本章开头已知。修改涉及旧伏笔、方位、亲属、数量或关系阶段时，用 `--focus`／`--include` 补原文证据。若修改动了控制卡，同时运行 `python3 scripts/story.py plan-check <章号>` 确认卡仍合格。

## 2. 意见怎么处理

- **作者的意见最大**，在 `feedback/<四位章号>-<标题>.md` 里逐条写接受或打回，打回写理由。
- **别人的意见先核实**：审阅者或编辑部的意见对照写作标准和控制卡「作者已定」，站得住再改；挪动人或物、改动场面状态的，先对照盘点和前文。和「作者已定」冲突的不改，写明依据。
- **删比补好**：意见指出说不通、缺交代，先考虑删掉造成漏洞的那句；补解释、补人物排最后，且不超出控制卡。
- **逻辑问题回到处境上重推**：动哪一幕，先把那一幕重盘进 `.story-cache/logic/<四位章号>.md`，不靠加规则、旁白打补丁。
- 作者在对话里拍板的新事，追加进控制卡的「作者已定」。
- 保留作者手改过的句子和无关段落；手改句里的错字、别字和病句照改，在处理结果里列出改了哪几处，不留给作者自己定。修一处牵动后文指代、数量、物品位置或人物知情的，改到闭合。

## 3. 改完交付

- 改动大（换了场面、关键选择或结局），按 [`references/chapter-review-workflow.md`](../../../references/chapter-review-workflow.md) 再派一道独立审阅（建议新旧稿并排盲读）；只动了措辞的，复读改动段和前后段即可。
- 只编辑 `chapters/drafts/`；未确认章节只更新本章 frontmatter 和 `continuity/scene-log.md` 本章段，其余事实源等作者确认时再一次回写（见 `chapter-writing` 第 6 节）。已确认章节修订时，事实变化同步事实源，再按作者授权运行 `confirm-chapter` 刷新正稿。
- 在反馈文件里写处理结果和简短交稿说明，运行 `wordcount --write` 与 `ready-chapter <章号>` 后提交。
