# 长篇小说写作框架

版本 **2.1.0**。这是一个没有故事内容的 Markdown + Git 工作区：人物、世界、剧情和章节由作者在新项目中确定。模板提供事实分层、防剧透上下文装配、写前／写后规则两层分治、瘦卡场面设计、独立盲读与作者确认门禁；题材与声口由 `story-init` 和 `story.md` 确定。

## 创建新项目

```bash
python3 packaging/novel-project-bootstrap/scripts/bootstrap_project.py /absolute/path/to/new-novel
```

目标目录必须不存在或为空。默认初始化独立 Git 仓库；需要首个提交时加 `--commit`，不需要 Git 时加 `--no-git`。脚本先检查源模板，在临时目录复制、检查，再落盘；不复制 `.git/`、`.story-cache/` 或包装 Skill。创建后运行目标项目的 `story-init`，确认故事合同后才开始建章。

也可以使用 GitHub Template Repository 创建独立仓库。已有小说的升级请按 [升级说明](docs/upgrading.md) 合并，不能用空模板覆盖内容文件。

## 文件分工

| 路径 | 用途 |
|---|---|
| `story.md` | 题材、视角、世界／时代边界与「平台与读者节奏」 |
| `characters/`、`worldbuilding/`、`glossary/` | 人物（含人设锚点）、世界（支持 `triggers` 按需载入）与专有名词 |
| `plot/`、`plot/timeline.md`、`plot/logic/` | 大纲、单元方向、时间线与大场面规划推理链（写手不读） |
| `continuity/state.md` | 当前人物、物品和知情状态（仅记后文会用到的） |
| `continuity/relationships.md` | 按章节区间保存关系阶段与表达方式 |
| `continuity/scene-log.md` | 逐章经过、旁听者与执行账；开写不加载 |
| `continuity/promises/`、`questions/`、`archive/` | 活跃线索（规划时按“下一核验”到期自动召回）与定向读取的历史 |
| `chapters/drafts/` | 元数据、瘦卡控制卡和正文的唯一编辑源 |
| `chapters/final/` | 作者确认后由 `confirm-chapter` 生成的纯正文 |
| `references/style-guide.md` | 写前正面写作标准（≤10 条），写包／改包整份置尾 |
| `references/common-errors.md` | 写后检查单（≤20 条，A 栏自动检查 + B 栏对着读），写手提示不放 |
| `references/style-examples/` | 按场面拆分的写法样例目录，写作包按需 `--include` |
| `references/voice-samples.md` | 可选的已确认正文锚点，默认不进写作包；按需 `--voice-chapter` 或 `--include` |
| `references/session-prompts.md` | 写章、外部写手、换会话接手与就地确认提示模板 |
| `references/prompt-flow.md` | 一章从开卡到确认的整套提示流程（岗位、每步提示、过关条件），以及润句、全书切章、挪章尾切口三套批量配方 |
| `feedback/` | 每章交稿说明（最精彩／最没把握／要作者定）与作者读稿意见归档 |
| `editorial/` | 设计会与改稿方向会提案、受字数审计的写手提示归档、逻辑核对与盲读提示模板 |
| `novel-project.json` | 版本、字符预算、控制卡门槛与可配置 `lint` 规则 |
| `.cursor/skills/`、`.cursor/agents/` | 共用工作流与角色说明（Codex / Devin 复用同一份定义） |

正文保存实际场面，写作时的设定与当前状态从结构化事实源取得；不能用旧聊天记忆补设定。流程检查不能证明小说质量，好不好按写作标准和作者读稿判断。

## 写章、审阅与确认

控制卡由规划会话和作者定好，作者明确说开写才写正文；一章一个写作会话做到底，只推进已授权的章数。

```bash
python3 scripts/story.py new-chapter 1 章节标题
python3 scripts/story.py context --task plan --chapter 1 --out .story-cache/context/plan-1.md
# 按 references/chapter-template.md 填好控制卡（场面设计，区分「作者已定」与「规划提议」）后：
python3 scripts/story.py plan-check 1
python3 scripts/story.py context --task write --chapter 1 --out .story-cache/context/write-1.md
```

- `new-chapter` 第一个参数是卷号，章号自动生成。按 [完整读取协议](references/context-reading.md) 分段读完上下文包；生成回执不等于已读取。
- `write` 包自动精简防剧透：只带命名规范、本章人物正向卡（隐藏「目标与动机」）、在场人物状态、按控制卡 `triggers` 命中的规则体系、直连地点、上章结尾、写手版控制卡（隐藏「各方处境」「篇幅重心」）和末尾的写作标准；不带 `story.md`、时间线、关系卡、伏笔表、卷纲和纳入清单。
- 写手落笔前先盘场面写入 `.story-cache/logic/<四位章号>.md`，写完按写作标准自己删一遍，再按 [交稿流程](references/chapter-review-workflow.md) 派一道独立审阅：

```bash
mkdir -p .story-cache/reviews/0001
python3 scripts/story.py review-text 1 > .story-cache/reviews/0001/snapshot.md
# 独立审阅者只读快照、写作标准、主角及常驻视角人物档案（及读者节奏合同），先答读者五问
# 报告存为 .story-cache/reviews/0001/report-1.md；在 feedback/0001-章节标题.md 写交稿说明
python3 scripts/story.py wordcount --write
python3 scripts/story.py ready-chapter 1
```

- `ready-chapter` 校验 `lint`、审阅报告存在、`feedback/` 交稿说明已写、控制卡合格与可选声口门槛；通过后置为 `待审核`，不生成正稿。
- 草稿阶段只填本章 frontmatter 和 `continuity/scene-log.md`；**作者明确确认后**，在前台会话把确认版事实一次性回写进事实源，再运行：

```bash
python3 scripts/story.py confirm-chapter 1
```

`confirm-chapter` 会强制核对本章在场人物已建档、变动关键物品已在状态表或归档更新到本章；不手工编辑 `chapters/final/`。

## 辅助工具命令

```bash
# 交稿比数：对比最近三章已确认章的碎句率、一句话成段、叙述句均长、叙述认知词密度与重合率
python3 scripts/story.py prose-metrics 1

# 纯删水安全流水线：按“一行一句原句照抄”的删句清单删正文（不动控制卡），再核对零新增字
python3 scripts/story.py cut-apply chapters/drafts/卷一/0001-章节标题.md cuts.md
python3 scripts/story.py cut-check before.md after.md

# 按句比两稿：原样保留率与改、删、加的句子（润句对照、作者手改复盘、比稿）
python3 scripts/story.py sent-diff 旧稿.md 新稿.md

# 取出存档的提示正文，反引号里的相对路径换成外部模型工作区的绝对路径，并查自写字数
python3 scripts/story.py prompt-render editorial/prompts/0001-写稿-writer.md --root /path/to/workspace

# lint 默认不列已确认章节的文风提示；要看加 --all-prose
python3 scripts/story.py lint --all-prose

# 改动分级参考（若使用 review-start --independent --quiet 记录快照）：对比改动比例
python3 scripts/story.py review-diff 1
```

## 可配置的检查与门槛

所有项目级配置集中在 `novel-project.json`：

- **控制卡与提示门槛（`limits`）**：
  - `card_format_from`：从第几章起强制场面设计控制卡（新项目默认 `1`，老项目可设为切分章号以兼容旧六栏表）。
  - `gates_from`、`card_own_cjk`：从第几章起在 `plan-check` 拦截控制卡自写超字数（默认 2000 汉字，`>` 引用块原话不计）和心理／因果词。
  - `acts_max`、`acts_max_from`：可选的单章最大幕数上限（默认 `0` 不限）。
  - `chapter_max_chars`：可选的单章篇幅参考值（默认 `0` 不限；配置后 `ready-chapter` 超长只提示不硬拦）。
  - `writer_prompt_own_cjk`：`editorial/prompts/*.md` 中规划会话自写字数上限（默认 `200`，`rules_audit.py` 自动检查）。
- **文风与一致性检查（`lint`）**：
  - `name_shorthand`：登记控制卡与事实材料里的单字简称（不扫正文）。
  - `banned_names`：按 `from_chapter`（仅查首次出场）和 `allowed` 例外白名单拦截违规新起人名。
  - `anachronisms`：可配置的时代／世界观禁词表，支持 `scope: "narration"` 只查旁白放行对白。
  - `word_frequency`：可配置的口头禅／高频梗单章上限告警与修改建议。
  - `light_register`、`bare_dialogue`：默认关闭，按作品语域启用；`empty_emphasis`（空强调句）、`static_reactions`（静态反应重复）、否定式反应密度和同章重复短语默认开启，均可按需自定义 `pattern` 或关闭。
- **可选参照基线（`prose_reference`）**：可在项目中可选填入参照碎句率与叙述句均长，供 `prose-metrics` 输出对照行。

## 维护与验证

```bash
python3 scripts/story.py wordcount --write
python3 scripts/story.py reindex
python3 scripts/story.py stats
python3 scripts/story.py compile --out manuscript.md
python3 scripts/doctor.py --template
```

进入实际小说项目后运行不带 `--template` 的 `python3 scripts/doctor.py`。`doctor` 包含语法、单元测试、`lint`、`context-audit`、`rules_audit` 和配置检查；`--template` 另查模板洁净度。CI 覆盖 Python 3.9、3.11、3.13。

`.story-cache/` 里的临时上下文包与元数据缓存不入库；`.story-cache/reviews/`（审阅报告与快照）和 `.story-cache/logic/`（写手场面盘点）随仓库入库，支持换会话凭文件无损接手。

平台入口见 [Cursor / Codex / Devin 适配说明](docs/platform-adapters.md)，版本变化见 [CHANGELOG](CHANGELOG.md)，既有项目合并见 [升级说明](docs/upgrading.md)。[扩展性评估](docs/scalability-assessment.md) 保留历史性能基线。

当前未添加许可证。
