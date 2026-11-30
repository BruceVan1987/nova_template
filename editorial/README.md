# editorial/ 编辑部目录

编辑部与评审产出只写本目录和 `feedback/`，不直接改动 `chapters/`、`story.md` 和已锁定大纲。

同一个模型扮演的几个岗位，意见不计票，只按理由核实。若项目启用了多模型背对背设计会（不同写手／评审模型＋规划会话各自出意见），控制卡里“规划提议”和普通拍子可以投票留、并、删，过半数照办；“作者已定”须全票才能建议否决，并连同理由报给作者定夺（见 [`references/chapter-review-workflow.md`](../references/chapter-review-workflow.md)）。

## 结构

- `prompts/`：规划会话发给外部写手或模型会话的提示归档（受 `scripts/rules_audit.py` 自写字数上限检查），见 [`prompts/README.md`](prompts/README.md)。
- `proposals/<卷>/<单元>/<四位章号>.md`：设计会、改稿方向会与方案评审结论（采纳／驳回／收入素材库／待作者拍板）。单元级方案可用 `_单元.md`。
- `materials/<分类>/<主题>.md`：素材库，可按剧情／人物／设定／桥段分类，每条注明来源与适用位置。
- `reviews/核对提示.md`：逻辑核对与问题单核对的可复用提示模板。
- `reviews/试读/`：盲读打分提示模板（[`盲读提示.md`](reviews/试读/盲读提示.md)）及各章盲读报告。
- `reviews/规则盘点/`：定期（约每十章）把作者意见、手改 diff 和两张规则单统一盘点的报告。

所有评审与盘点都只作线索，规则改动统一走 [`references/style-guide.md`](../references/style-guide.md)（写前）和 [`references/common-errors.md`](../references/common-errors.md)（写后）。
