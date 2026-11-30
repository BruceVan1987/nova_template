---
name: story-maintenance
description: 统计字数与进度、重建索引、导出稿件，或按作者明确授权确认章节。
---

# 进度、索引、校验、导出与确认

本 Skill 处理非写作类的项目管理动作，核心工具为 [`scripts/story.py`](../../../scripts/story.py)。

## 常用操作对照

| 需求 | 命令 |
|---|---|
| 快速查看总进度与分卷统计（不扫描正文） | `python3 scripts/story.py stats` |
| 统计当前正文字数（不写回） | `python3 scripts/story.py wordcount` |
| 明确要求刷新并写回字数 | `python3 scripts/story.py wordcount --write` |
| 重建各 `_index.md` | `python3 scripts/story.py reindex` |
| 一致性快速检查（死人复活/未登记人物/命名违规/重复章号/伏笔遗忘/物品状态未同步/地理方位矛盾/正稿与草稿不同步/单字简称/事实源日志化/声口样本失效/可配置文风告警） | `python3 scripts/story.py lint` |
| 确认某章定稿 | 按下文「确认章节」回写事实并确认 |
| 导出完整稿件（只拼 `已确认` 章节的正稿） | `python3 scripts/story.py compile --out manuscript.md` |
| 拟单章控制卡或写新章 | 使用 `chapter-writing` |
| 审阅草稿或修订已确认章节 | 使用 `draft-reviewer` 或 `revision-continuity` |
| 刷新章节元数据缓存 | `python3 scripts/story.py catalog --refresh` |
| 上下文边界与规则审计 | `python3 scripts/story.py context-audit` 与 `python3 scripts/rules_audit.py` |
| 全量项目体检 | `python3 scripts/doctor.py` |

## 确认章节

仅在本章前台主会话执行，并须有作者对目标章的明确确认（subagent 不得确认）。

- 作者在确认前手改了正文的，先复读改动段和前后段，同步受影响的事实。
- 先按 [`chapter-writing` 第 6 节](../chapter-writing/SKILL.md) 把作者确认的这一版正文的事实一次回写进事实源（只记后文会用到的），再运行 `python3 scripts/story.py confirm-chapter <章号>`；它会核对本章在场人物已建档、变动关键物品已在状态表或归档里更新到本章。
- 发现正文问题：报告后停止；纯确认不授权改稿、改题或处理其他章节。

## 单元结束后的清理与压缩

每个单元最后一章确认后，做一轮集中维护，不改正文：

- `continuity/state.md`：每行只留当前状态；离场不再出场的人物和用完的物品移进 `continuity/archive/`。
- 伏笔／悬念台账：已回收的移进归档；只剩一句话的边角线索，确认后文不用的直接关掉。
- `plot/timeline.md`：已结束单元压成几行概要，逐日明细移进归档。
- `worldbuilding/geography.md`、`glossary/`：删掉一次性的布景和词条，只留反复出场、后文要用的。
- `characters/`：只出场一次、后文不再用的路人，档案压成登记表里一行或移进归档；常驻人物删掉逐章流水，只留当前事实。
- `continuity/scene-log.md`：已结束单元的段落移进归档（开写本来就不载入，改稿也只取本章）。
- 清理后运行 `python3 scripts/story.py lint` 与 `python3 scripts/story.py context-audit`，交作者过目后提交。

## 汇报进度时

区分 `stats` 的登记值与 `wordcount` 的实时统计；查看进度或统计字数不自动写回。对照 [`story.md`](../../../story.md) 中已设定的目标节奏说明差距，没有目标时只汇报实际进度。
