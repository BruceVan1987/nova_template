---
name: chapter-writing
description: >-
  按作者确认的控制卡写一章正文，并负责这一章的改稿直到作者确认。
---

# 章节写作

怎么写只看 [`references/style-guide.md`](../../../references/style-guide.md)（写作标准）。本 Skill 只管步骤。

## 0. 前提

- 控制卡由规划会话和作者一起定好（格式见 [`references/chapter-template.md`](../../../references/chapter-template.md)），作者说开写才动笔。写作会话不读 `plot/arcs/`、`plot/logic/` 和后续章节规划；卡上没写的后续安排，正文不提前兑现、预告或暗示。
- 任何时刻只允许一个执行者生成或改写章节正文。禁止让多个 subagent、任务或线程并行写不同章，也禁止并行生成同一章的完整、局部或候选正文，无论最后打算拼接还是只选一份。
- 一章一个写作会话：从开写一直负责到这一章确认，各轮改稿也在这里做；上下文实在太大时才换新会话，换的时候只靠仓库里的文件接手（见 [`references/session-prompts.md`](../../../references/session-prompts.md)）。

## 1. 读材料

```bash
python3 scripts/story.py plan-check <章号>
python3 scripts/story.py context --task write --chapter <章号> --out .story-cache/context/write-<章号>.md
# 若开工提示点名了写法样例，可附加 --include references/style-examples/<样例>.md
```

- `plan-check` 查控制卡结构齐不齐、卡的自写字数、心思词和幕数上限；不过就交回规划会话，不自己补。
- 写作包里有：命名规范（如已填写）、本章人物正向卡、相关的当前状态、按需触发的规则体系与直连地点、上章结尾、控制卡（不带各方处境与篇幅重心），最后是写作标准。按[上下文完整读取协议](../../../references/context-reading.md)从头读到尾，返回被截断就补读。
- 写法样例只学写法、节奏与落点，其中人物和情节不是本书事实。

## 2. 落笔前先盘场面

只凭写作包，逐幕写进 `.story-cache/logic/<四位章号>.md`（入库），用箭头和短语，不写成句子：

- 每方此刻要什么、知道什么 → 看见或遇到什么 → 做什么；
- 旁人押的是什么、此刻盼着看到什么；同一个动作，旁人眼里和视角人物心里各是什么样；
- 每一步是一个节拍；标出哪几拍是重场（放慢写成场面），哪些是过场（一两句带过）；
- 读者此刻以为会怎样。

每件「必须发生的事」都要能从人物档案、上章结尾和前面几幕推出来。推不出来就停下交回规划会话，不靠加规则、旁白或新人物来圆。开工提示说明本章有规划推理链（大场面）时，盘完先停下交规划会话核对，对上了再写正文。

## 3. 写正文

- 按写作标准写，只写进草稿控制卡分隔线之后，不改控制卡和 frontmatter 以外的文件。
- 人物照盘好的逻辑行动，正文不誊写盘点，不替读者解释。
- 若正文篇幅明显膨胀到撑出独立下一章，在自然的钩子处拆成两章：后半章用 `new-chapter` 另建，控制卡把剩下的幕挪过去，两章各走交稿流程。

## 4. 写完先自己删一遍

一幕一幕重读，按写作标准第 8 条只删不加：读者推得出来的解释、没带新东西的镜头、写成场面的过场。删完可以跑 `python3 scripts/story.py prose-metrics <章号>`；若「叙述认知词/千字」高于已确认章基线，说明叙述还在替人物讲心里话，再删一遍。

## 5. 审阅与交稿

按 [`references/chapter-review-workflow.md`](../../../references/chapter-review-workflow.md) 派一道独立审阅、处置意见（大改整幕后，除逻辑核对外应与上一版做匿名甲乙并排盲读确认变好），然后：

- 填好本章 frontmatter；写 `continuity/scene-log.md` 的本章段。新登场人物如需建档，只建最小档案（姓名、身份、首次出场）。
- 在 `feedback/<四位章号>-<标题>.md` 写交稿说明（格式见 [`feedback/README.md`](../../../feedback/README.md)）。
- 运行 `python3 scripts/story.py wordcount --write` 与 `python3 scripts/story.py ready-chapter <章号>`，连同 `.story-cache/reviews/<四位章号>/` 和 `.story-cache/logic/<四位章号>.md` 一起提交（入库审阅报告一律用仓库相对路径，落盘前清理 `file:///` 本机绝对路径）。交稿终审时，凡 `lint` 报出 `[空强调句]` 或 `[否定式反应密度]`，一律实查清理，不当成普通词频提示放过。作者确认之前不运行 `confirm-chapter`。

## 6. 回写事实

**时机：** 草稿阶段的细节作者可能删改，过早写进事实源，删掉的东西会在后文一次次长回来。所以交稿时只填 frontmatter 和 `scene-log.md` 本章段；**作者明确确认时**才按下面各项一次回写，回写的是作者确认的那一版正文。`confirm-chapter` 会核对本章在场人物已建档、变动关键物品已更新到本章，没回写就拒绝确认。

**写什么：** 事实源只记后文会用到、会被写错的东西：人物在哪、手里有什么、谁知道什么、欠下和许下的承诺、长期关系、反复出场的人物和地点的要紧特征。一次性的布景、路人、吃食、天气和小动作不写进事实源，留在正文和 `scene-log.md` 里。

- 人物／物品／秘密变化同步 `continuity/state.md`；伏笔与悬念同步各自 `_index.md`；术语同步 `glossary/`；方位同步 `worldbuilding/geography.md`。这些文件只改写成最新状态，不追加“第N章实际……”段落。
- 新人物首次有效行动，或旧人物的行动、关系、认知变化时，更新人物档案与 `plot/character-pipeline.md`。单纯在场不算推进。
- 关系阶段或稳定冲突方式改变时，在 `continuity/relationships.md` 关闭旧区间、新增阶段。
