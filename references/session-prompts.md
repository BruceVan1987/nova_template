# 会话提示模板

多模型分岗时，从开卡到确认每一步发什么提示，见 [`prompt-flow.md`](prompt-flow.md)。

## 会话分工

- **规划会话（责编）**：和作者一起定单元方向、单章控制卡、开设计会与改稿方向会；卡交作者过目，作者明确说开写，才启动写作会话。
- **一章一个写作会话**：从开写一直负责到这一章确认，作者的每一轮意见都在这个会话里处理；作者明确说“确认”，就在本章前台会话就地回写事实并运行 `confirm-chapter`。只有上下文实在太大时，才用下方「换会话接手」模板切到新会话。
- **大场面章核对**：写手落笔前盘完 `.story-cache/logic/<四位章号>.md`，与 `plot/logic/<四位章号>.md` 对照、必要时请作者过目后再开写正文。
- **可选的外部主笔写手模式**：若项目将“规划／审稿会话”与“正文主笔模型”拆开，写手只读写作包和作者认可的定稿样章，不读原始人物档案、单元卡、伏笔表和问题单，防止提前剧透与上帝视角。

模板里的 `N` 为章号，`标题` 为章节标题。

## 写一章（会话内完整流程）

> 你负责写《<书名>》第N章《标题》。先读 `AGENTS.md` 和 `.cursor/skills/chapter-writing/SKILL.md`，按步骤执行。控制卡在 `chapters/drafts/<卷>/<四位章号>-<标题>.md`，作者已过目；不读 `plot/arcs/`、`plot/logic/` 和后续章节规划。
>
> （可选）写法样例（规划会话按本章场面挑一两段）：`references/style-examples/<样例>.md`
>
> （大场面章才写）本章有规划推理链：落笔前先盘场面写入 `.story-cache/logic/<四位章号>.md`，停下交规划会话核对，对上了再写正文。
>
> 交付后你就是本章前台：作者的每一轮意见都在本会话按 `.cursor/skills/revision-continuity/SKILL.md` 处理；作者确认后，按 `chapter-writing` 第 6 节回写事实并运行 `confirm-chapter N`。

## 外部正文写手（只读写作包模式）

规划会话先生成写作包：`python3 scripts/story.py context --task write --chapter N --out .story-cache/context/write-N.md`（需要写法样例时加 `--include`）。发出前将提示存进 `editorial/prompts/`（规划会话自写部分不超过 200 汉字，`scripts/rules_audit.py` 自动检查）：

> 你是本书的正文写手，写第N章《标题》。只读 `.story-cache/context/write-N.md`（以及附带的定稿样章，如有），不读别的文件。控制卡里的事照写，「作者已定」一条不改；样章只照口吻和分寸。
>
> 只写正文，不要标题、控制卡和说明；场与场之间用单独一行 `***`。把正文写进 `<输出路径>`，不改别的文件。

## 换会话接手（上下文过大时才用）

> 第N章《标题》由你接手，前一个会话的上下文太大了。先读 `AGENTS.md`、`.cursor/skills/chapter-writing/SKILL.md` 和 `.cursor/skills/revision-continuity/SKILL.md`。控制卡、场面盘点（`.story-cache/logic/<四位章号>.md`）、审阅报告（`.story-cache/reviews/<四位章号>/`）和反馈文件（`feedback/<四位章号>-<标题>.md`）就是全部交接材料，不凭对话记忆补。当前要做的事：<简述当前轮任务>。
>
> 之后你就是本章前台，处理作者的意见和确认。

## 作者确认（作者在前台会话亲口确认时，就地执行）

1. 若作者在确认前手改了正文，先复读改动段和前后段，同步受影响的事实。
2. 按 `chapter-writing` 第 6 节，把作者确认的这一版正文的事实一次回写进事实源（只记后文会用到的；清掉草稿阶段已删掉的残留细节）。
3. 运行 `python3 scripts/story.py confirm-chapter N`，在 `feedback/<四位章号>-<标题>.md` 末尾勾选确认。
