# 项目地图

这是一个尚未初始化故事内容的长篇小说写作工作区。正文不是设定事实源；写作前必须读取结构化文件与定向上下文，不得凭对话记忆补设定，也不得另建一套重复目录。

## 协作原则

- 从原始需求和问题本质出发，不套用题材惯例或旧项目模板内容。
- 动机或目标不清楚且会改变作品方向时，先与作者讨论。
- 遇到问题追根因；正文问题改正文，事实问题改事实源，流程问题才改工具。
- 工作汇报只保留会改变判断、写作或下一步行动的信息。
- 需要作者拍板的事优先用结构化提问（如弹窗多选）：一次最多四题，每题两到四个选项，推荐项放第一个并标“（推荐）”，允许作者自行输入。每题写成不看前文也能懂的一句话，每个选项照实写明代价（要靠巧合、对手不动、读者早知道等）；控制卡、正文、盘点这类要通读的内容先贴出来，提问只收决定。只问真正要作者定的事，细节自己定；子代理不向作者弹窗。

## 唯一事实源

一件事只放一个地方。

| 内容 | 唯一入口 |
|---|---|
| 怎么写（写前正面写作标准） | `references/style-guide.md` |
| 写后检查单（词句与常见毛病） | `references/common-errors.md` |
| 题材、世界与时代边界、平台节奏 | `story.md` |
| 人物的性格、声口、外貌与人设锚点 | `characters/`；登记表为 `characters/_index.md` |
| 起名 | `references/naming-conventions.md` |
| 反复关系戏的阶段 | `continuity/relationships.md` |
| 当前人物、物品、秘密边界 | `continuity/state.md` |
| 地理方位与距离 | `worldbuilding/geography.md` |
| 大纲、分卷与日期 | `plot/`、`plot/timeline.md` |
| 大场面的规划推理链（写手不读） | `plot/logic/` |
| 活跃伏笔／悬念 | `continuity/promises/`、`continuity/questions/` |
| 已结束历史 | `continuity/archive/`，仅按关键词或显式焦点加载 |
| 专有名词 | `glossary/terms/` 与 `glossary/_index.md` |
| 逐章经过 | `continuity/scene-log.md`（按章号取用，开写不载入） |
| 写法样例（非事实） | `references/style-examples/`，按场面拆单文件，写作包按需 `--include` |
| 草稿与控制卡格式 | `references/chapter-template.md` |
| 实体格式 | `references/entity-templates.md` |

`chapters/drafts/<卷>/` 是章节元数据和正文的唯一编辑源。`chapters/final/<卷>/` 只能由 `python3 scripts/story.py confirm-chapter <章号>` 生成，禁止手工编辑、复制或改 status。

## 工作流路由

1. 新故事：`story-init`。
2. 规划大纲、单元和下一章：`plot-structure`，先读其中「规划的分寸」：规划设计戏，不写计划书。
3. 写新章：`chapter-writing`。控制卡由规划会话和作者定好，作者说开写才开写作会话。写作会话不读 `plot/arcs/`、`plot/logic/`，只按控制卡和写作包写，不提前暗示后续章节。
4. 只读审阅：项目级 `draft-reviewer`，按 `references/draft-review-protocol.md`。
5. 按意见改稿、修连续性或修已确认章节：`revision-continuity`。
   - 作者读稿意见写在 `feedback/<四位章号>-<标题>.md`，逐条接受或打回（打回写理由）；流程见 `feedback/README.md`。
   - 会话分工：一章一个写作会话，从开写一直负责到这一章确认，各轮改稿也在这个会话里做；上下文实在太大时才换新会话。模板见 `references/session-prompts.md`；多模型分岗时整套提示流程见 `references/prompt-flow.md`。
6. 作者明确确认章节：在前台会话里按 `story-maintenance` 回写事实并运行 `confirm-chapter`；subagent 不得确认。
7. 统计、索引和导出：`story-maintenance` 或 `scripts/story.py` 对应命令。
8. 剧情分支整体回滚：仅在作者明确授权回滚点后使用 `story-branch-rollback`。

章节正文的生成与改写是项目级串行临界区：任何时刻只能有一个正文执行者处理一章，不得把完整、局部或候选正文交给多个 subagent、任务或线程并行产出。规划阶段的关键角色人物推演可以并行，但输出不得是可直接拼接或粘贴的正文。

## 维护原则

- 写前要做到的只写进 `references/style-guide.md`（写作标准，不超过十条），写后查的毛病只写进 `references/common-errors.md`（写后检查单，不超过二十条）；人物、起名、世界设定各回各的文件。别的文件只引用，不复制。
- 一次性偏好不升级为全局规则；作者新指出的毛病先进写后检查单，跨章复发、写歪了事后补不回来的才升进写作标准；加一条就合并或删掉一条旧的。`rules_audit.py` 盯住写作标准的篇幅上限与写手提示自写字数上限。每十章左右统一盘一次规则。
- 事实源只存当前状态，只记后文会用到的；逐章经过写入 `continuity/scene-log.md`，人物档案不积累逐章流水。
- 事实回写在作者确认章节时一次性完成，草稿阶段只填本章 frontmatter 和 `scene-log.md`。每个单元结束后做一轮清理与压缩（见 `story-maintenance`）。
- 修改规则后运行 `python3 scripts/rules_audit.py`；修改脚本后运行测试、`lint` 和 `context-audit`（或 `python3 scripts/doctor.py`）。

## 草稿与确认边界

- 只推进作者授权的章数；缺少单元方向、需要改变已锁定方向时，先交作者决定。
- 只要用户要求的是评估、审阅或报告，保持只读，不顺手改稿。
- 用户未明确确认前，章节保持 `draft` 或 `待审核`，不得生成或改写正稿。
- 交稿前派一道独立审阅，流程见 [章节交稿流程](references/chapter-review-workflow.md)；`ready-chapter` 通过后置为待审核。待审核不等于作者确认。

常驻流程约束见 [`.cursor/rules/novel-style.mdc`](.cursor/rules/novel-style.mdc)。
