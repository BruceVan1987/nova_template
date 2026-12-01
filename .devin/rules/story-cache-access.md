---
trigger: always_on
---

# 缓存文件访问

主执行者先用 `context --out .story-cache/<任务文件>.md` 保存完整包。写手收到章号、目标草稿和该文件路径；不自行重建包。文件工具无法访问缓存时，经终端读取同一文件，按 `references/context-reading.md` 分段核对完整性。

审阅者只读委派给出的纯正文快照路径（`review-text` 导出）、写作标准和主角及常驻视角人物档案；报告原文由主执行者存进 `.story-cache/reviews/<四位章号>/report-<轮次>.md`。
