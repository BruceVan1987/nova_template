# 平台入口

规则与角色说明共用 `.cursor/skills/`、`.cursor/agents/` 和 `references/`。各平台文件只负责入口、工具权限与读取方式；更换平台不另立写作规则。

| 平台 | 入口 | 模型选择 |
|---|---|---|
| Cursor | `.cursor/skills/`、`.cursor/agents/`、`.cursor/rules/` | 按会话配置 |
| Codex | `.agents/skills/` 链接、`.codex/agents/*.toml` | 本模板不固定模型或推理力度，按父会话与平台默认配置解析 |
| Devin | `.devin/agents/`、`.devin/rules/` | 本模板不固定模型，由平台默认子代理路由决定；不保证跟随父模型 |
| 通用主会话（如 Claude Code / Antigravity 等） | 根目录 `AGENTS.md`；主会话担任规划责编或本章前台，按需派发只读子代理 | 派发时可按岗位指定模型；推荐见下文“角色与模型分工” |

Codex 的自定义入口包含 `name`、`description` 和 `developer_instructions`；审阅者设置只读沙箱，但会话的实时权限覆盖仍以平台为准。

Devin 的自定义代理采用 Markdown frontmatter。需要固定模型时，维护者在自己的项目入口配置 `model`，并核对当前平台支持。

## 角色与模型分工（可选推荐）

本模板不绑定任何具体厂商或模型名称。若项目具备多模型条件，推荐按岗位解耦，避免“同一模型既写又审”的盲区：

- **主笔写手**：优先选长文本叙述稳定、人物声口自然的最强写作模型，保持全书文风一致；只读写作包与作者认可的定稿样章，提示简短（受 `editorial/prompts/` 自写字数上限约束）。
- **规划会话（责编）**：负责控制卡、设计会组织、核对筛查与作者拍板记录；需要长段补戏或重写时交回主笔写手，避免责编顺手改写导致文风割裂。
- **交叉逻辑核对与独立盲读读者**：优先使用**未写过本章任何一稿**的独立模型或全新无历史子代理，隔离控制卡与预期结论，先过逻辑关再打分；改稿复审用匿名甲乙并排盲读消除单次打分漂移。
- **杂活助手与人物推演**：删句清单（“一行一句原句照抄”，由 `cut-apply` + `cut-check` 机械执行）、标分幕、写摘要、起副标题、挑改坏的句子，以及只需四五行欲望与毛病判断的人物推演，都交给主会话自带的中档模型子代理（如 Claude Code 的 Sonnet），后台并行；外部写作模型的额度留给正文、设计会、核对与盲读。

每一步的现成提示、外部模型 CLI 的安全跑法和来源项目的实测配置，见 [`references/prompt-flow.md`](../references/prompt-flow.md)。

会话管理上，**一章一个写作会话做到底**（覆盖写稿、各轮改稿直到作者就地确认），下一章再开新会话，只靠仓库里入库的事实源、`.story-cache/logic/` 与 `.story-cache/reviews/` 文件接手，避免跨章堆积无效历史。

## 上下文交接

主执行者用 `context --out .story-cache/context/<任务>-<章号>.md` 保存完整包并按 `references/context-reading.md` 分段读完。写手只读同一文件，不自行重建包，也不读 `plot/arcs/`、`plot/logic/` 和写后检查单。独立审阅者只接收 `review-text` 导出的纯正文快照、写作标准、主角及常驻视角人物档案（及 `story.md` 中的读者节奏合同），不能接收控制卡、源稿或完整上下文包。

## Devin 写入护栏

`.devin/config.json` 列出生成正稿、快照和索引的文件写入禁止项；`.devin/hooks.v1.json` 的 PreToolUse hook 对 `write`、`edit`、`apply_patch`、`notebook_edit` 执行同一份清单。确认与回滚命令保留平台询问设置。个人覆盖使用已忽略的 `.devin/config.local.json`。

该 hook 只管匹配的文件工具，不拦截终端命令；自身错误按平台规则记录并放行。仓库测试验证配置和 hook 输入输出。
