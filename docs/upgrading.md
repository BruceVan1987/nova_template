# 升级说明

配置 `schema_version` 仍为 `1`。已有小说升级时按文件职责合并；`bootstrap_project.py` 只用于创建空白新项目，不能覆盖内容文件。

---

## 从 2.0.0 升级到 2.1.0

2.1.0 源自长篇实战的六周复盘：规则拆分为写前标准与写后检查单、控制卡改为瘦卡场面设计并新增三道门槛、写作包大幅瘦身防剧透、交付改为独立审阅报告＋交稿说明、事实回写后移到作者确认时并由 `confirm-chapter` 强校验。

### 合并顺序

1. **保存现场并建升级分支**：先确认当前 Git 工作区干净，在独立分支合并更新。
2. **更新脚本与测试**：合并 `scripts/story.py`、`scripts/rules_audit.py`、`scripts/doctor.py` 及 `tests/`。
3. **更新 `.gitignore`**：将 `.story-cache/` 改为忽略缓存但保留 `.story-cache/reviews/` 和 `.story-cache/logic/` 入库，便于跨会话无损接手。
4. **更新 `novel-project.json`**：
   - 将 `template_version` 标为 `"2.1.0"`，保持 `mode: "project"`。
   - 按当前章节进度设置新门槛切分点，避免追溯破坏已确认老章：
     - `limits.card_format_from`：设为**下一章章号**（该章之前的旧六栏表控制卡仍兼容）。
     - `limits.gates_from`：设为下一章章号（开启 2000 字自写上限与卡内禁心理／因果词检查）；按需设置 `chapter_max_chars`、`acts_max` 与 `acts_max_from`。
     - `limits.style_guide_bytes` 调整为 `8000`，补充 `limits.writer_prompt_own_cjk: 200`。
     - 写到一半改成“每章最多两幕”：`acts_max` 设为 2、`acts_max_from` 设为下一章章号，只管以后的新章；已写的章要不要按场景重新切章，见 [`references/prompt-flow.md`](../references/prompt-flow.md) 配方 B。
   - 在 `lint` 中按需补充 `banned_names`、`anachronisms`、`word_frequency`（空数组表示不启用）。
5. **拆分规则单**：
   - 将 `references/style-guide.md` 精简为 ≤10 条的**写前正面写作标准**，保留作品专属语域与作者认可的原句例子；检查 `story.md` 的「基调与文风」只指向 `references/style-guide.md`，不另列规矩条目。
   - 新增 `references/common-errors.md`（写后检查单，≤20 条，A 栏自动检查 + B 栏对着读）。
   - 按需同步 `references/chapter-template.md`、`references/context-reading.md`、`references/entity-templates.md`（人设锚点）、`references/technique-notes.md`、`references/session-prompts.md` 及 `references/style-examples/README.md`。
6. **补齐协作目录与工作流入口**：
   - 新增 `feedback/README.md`、`editorial/`（`README.md`、`prompts/README.md`、`reviews/核对提示.md`、`reviews/试读/盲读提示.md`）与 `plot/logic/`。
   - 合并 `AGENTS.md`、`.cursor/`、`.codex/`、`.devin/`（保留作品自定义的平台配置与模型绑定）。
7. **体检验证**：运行 `python3 scripts/doctor.py`，确认 `rules_audit`、`lint`、`context-audit` 和全部测试通过后再继续写新章。

### 兼容说明

- 老章的六栏逐幕表在 `card_format_from` 之前继续被 `plan-check` 与 `context` 接受。
- 旧的 `review-start` / `review-finish` / `review-check` 命令仍保留；同时 `ready-chapter` 已支持检查 `.story-cache/reviews/<四位章号>/report-*.md`（或已有 `record.json`）加 `feedback/<四位章号>-<标题>.md` 中的「交稿说明」。
- 草稿阶段的未登记人物在 `lint` 中降为提醒，改由 `confirm-chapter` 在作者确认时强制核对建档与物品状态同步。

---

## 从 1.1.0 升级到 2.0.0（历史参考）

1. 先保存当前 Git 状态并建独立分支。
2. 更新 `scripts/`、`tests/` 与回滚脚本；合并 `.cursor/`、`.codex/`、`.devin/` 与 `AGENTS.md`。
3. 在 `novel-project.json` 补入 `lint` 字段并保持 `mode: "project"`。
4. 缺少 `continuity/scene-log.md` 时创建空文件，将逐章经过迁出热事实源。
5. 运行 `python3 scripts/doctor.py`，修复实际报错后再恢复写作。
