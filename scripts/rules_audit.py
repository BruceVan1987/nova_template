#!/usr/bin/env python3
"""Audit rule entrypoints after a writing-workflow refactor."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
QUALITY_RULES = ROOT / "references" / "style-guide.md"
CHAPTER_WRITING_SKILL = ROOT / ".cursor" / "skills" / "chapter-writing" / "SKILL.md"
RETIRED_RULE_FILES = (
    "references/human-review-rules.md",
    "references/anti-ai-taste-checklist.md",
    "references/hooks-and-pacing.md",
    "references/review-modules/dialogue-relationships.md",
    "references/review-modules/quantities-objects.md",
    "references/review-modules/scene-continuity.md",
)
RULE_ENTRYPOINTS = (
    ROOT / "AGENTS.md",
    ROOT / ".cursor" / "rules" / "novel-style.mdc",
    ROOT / ".cursor" / "skills" / "chapter-writing" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "revision-continuity" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "plot-structure" / "SKILL.md",
    ROOT / "references" / "draft-review-protocol.md",
    ROOT / "references" / "chapter-review-workflow.md",
    ROOT / "references" / "context-reading.md",
    ROOT / ".cursor" / "agents" / "draft-reviewer.md",
    ROOT / ".codex" / "agents" / "draft-reviewer.toml",
    ROOT / ".cursor" / "agents" / "chapter-drafter.md",
    ROOT / ".codex" / "agents" / "chapter-drafter.toml",
    ROOT / "scripts" / "story.py",
)
# 防劣化：这些正向要求一旦被删，模型会退回“人人讲理、给台账写正文”的默认倾向。
REQUIRED_PHRASES = (
    (ROOT / "references/chapter-template.md", "本章时间范围", "控制卡缺时间范围"),
    (ROOT / "references/chapter-template.md", "篇幅重心", "控制卡缺篇幅重心"),
    (ROOT / "references/chapter-template.md", "### 作者已定", "控制卡缺作者已定"),
    (ROOT / "references/chapter-template.md", "### 规划提议", "控制卡缺规划提议"),
    (ROOT / "references/chapter-template.md", "### 逐幕安排", "控制卡缺逐幕安排"),
    (ROOT / "references/chapter-template.md", "各方处境", "逐幕缺各方处境"),
    (ROOT / "references/chapter-template.md", "必须发生的事", "逐幕缺必须发生的事"),
    (CHAPTER_WRITING_SKILL, "plan-check", "开写前未核验控制卡结构"),
    (CHAPTER_WRITING_SKILL, "盘场面", "落笔前没有先盘场面"),
    (ROOT / ".cursor/skills/revision-continuity/SKILL.md", "plan-check", "改稿未核验控制卡结构"),
    (QUALITY_RULES, "读者五问", "写作标准缺读者五问"),
    (ROOT / "references/chapter-review-workflow.md", "blind-only", "交稿缺独立审阅"),
    (ROOT / "references/chapter-review-workflow.md", "读者五问", "交稿审阅没有先答读者五问"),
    (ROOT / "references/draft-review-protocol.md", "blind-only", "审阅缺隔离模式"),
    (ROOT / "references/draft-review-protocol.md", "读者五问", "审阅协议没有读者五问"),
)
MUST_REFERENCE_QUALITY_RULES = (
    ROOT / "AGENTS.md",
    ROOT / ".cursor" / "rules" / "novel-style.mdc",
    ROOT / ".cursor" / "skills" / "chapter-writing" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "revision-continuity" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "plot-structure" / "SKILL.md",
    ROOT / "references" / "draft-review-protocol.md",
    ROOT / "references" / "chapter-review-workflow.md",
    ROOT / ".cursor" / "agents" / "draft-reviewer.md",
    ROOT / ".cursor" / "agents" / "chapter-drafter.md",
    ROOT / ".codex" / "agents" / "chapter-drafter.toml",
    ROOT / "scripts" / "story.py",
)
CANONICAL_ONLY_PHRASES = (
    "卡要瘦，设计照写",
    "信息直说，意思留白",
    "禁止先预告",
    "情绪落在手上",
)
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
SERIAL_CHAPTER_REQUIREMENTS = (
    ("单一正文执行者", re.compile(r"任何时刻只允许一个执行者生成或改写章节正文")),
    ("不并行生成完整或局部候选正文", re.compile(r"禁止并行生成同一章的完整、局部或候选正文")),
)
GLOBAL_SERIAL_CHAPTER_REQUIREMENTS = (
    ("项目级单一正文执行者", re.compile(r"章节正文的生成与改写是项目级串行临界区.*一个正文执行者")),
    ("人物推演不可直接粘贴", re.compile(r"输出不得是可直接拼接或粘贴的正文")),
)
CONTEXT_FILE_HANDOFF_ENTRYPOINTS = (
    ROOT / ".cursor" / "skills" / "plot-structure" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "chapter-writing" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "revision-continuity" / "SKILL.md",
    ROOT / ".cursor" / "agents" / "chapter-drafter.md",
    ROOT / "references" / "draft-review-protocol.md",
)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def project_limits() -> dict:
    try:
        return json.loads((ROOT / "novel-project.json").read_text(encoding="utf-8")).get("limits", {})
    except (OSError, ValueError):
        return {}


def author_preference_errors() -> list[str]:
    """写法只写在写作标准里；story.md「基调与文风」只指向它。"""
    story = ROOT / "story.md"
    if not story.is_file():
        return []
    text = story.read_text(encoding="utf-8")
    section = re.search(r"^## 基调与文风\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    errors = []
    if section and "style-guide.md" not in section.group(1):
        errors.append("story.md「基调与文风」应只指向 references/style-guide.md（写作标准）")
    if section and re.search(r"^\s*-\s", section.group(1), re.MULTILINE):
        errors.append("story.md「基调与文风」里又写了规矩条目：写法放进写作标准，人物放进人物档案")
    return errors


PROMPTS_DIR = ROOT / "editorial" / "prompts"
CJK = re.compile(r"[\u4e00-\u9fff]")


def prompt_own_cjk(text: str) -> int:
    """规划会话自己写的汉字数：去掉 frontmatter、代码块、行内代码（路径）和引用块（作者、读者原话）。"""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^```.*?^```[^\n]*$", "", text, flags=re.MULTILINE | re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    own = [line for line in text.splitlines() if not line.lstrip().startswith(">")]
    return len(CJK.findall("\n".join(own)))


def writer_prompt_errors(prompts_dir: Path | None = None, limit: int | None = None) -> list[str]:
    """给写手的提示存在 editorial/prompts/，规划会话自写部分不超过上限。"""
    prompts_dir = prompts_dir or PROMPTS_DIR
    if limit is None:
        limit = project_limits().get("writer_prompt_own_cjk", 200)
    if not prompts_dir.is_dir():
        return []
    errors = []
    for path in sorted(prompts_dir.glob("*.md")):
        if path.name == "README.md":
            continue
        count = prompt_own_cjk(path.read_text(encoding="utf-8"))
        if count > limit:
            errors.append(
                f"{path.name}：规划会话自写 {count} 个汉字，超过 {limit}。"
                "作者原话、读者意见放进引用块（>）原样给，别翻译成规矩；任务只写一两句"
            )
    return errors


# 写作包里不该出现的台账：要承接的已写进控制卡，其余只会诱导剧透或堆砌。
WRITE_PACK_FORBIDDEN_BLOCKS = ("故事时间线", "关系声口卡", "活跃伏笔", "活跃悬念", "最近两章摘要", "声口样本")
# 写作包里不给写手的控制卡字段，跟 story.py 的 WRITER_HIDDEN_CARD_FIELDS 一致。
WRITER_HIDDEN_FIELD = re.compile(r"^(\s*)-\s*(?:各方处境|篇幅重心)[：:]", re.MULTILINE)


def ready_chapter() -> int | None:
    """最新一章控制卡结构齐全的章号；规划中的空卡不拿来审计写作包。"""
    numbers = []
    for path in (ROOT / "chapters" / "drafts").glob("*/*.md"):
        match = re.match(r"(\d{4})-", path.name)
        if match:
            numbers.append(int(match.group(1)))
    for number in sorted(numbers, reverse=True):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "story.py"), "plan-check", str(number)],
            cwd=ROOT, capture_output=True, text=True,
        )
        if result.returncode == 0:
            return number
    return None


def chapter_card(chapter: int) -> str | None:
    paths = list((ROOT / "chapters" / "drafts").glob(f"*/{chapter:04d}-*.md"))
    if len(paths) != 1:
        return None
    source = paths[0].read_text(encoding="utf-8")
    marker = "## 本章控制卡"
    if marker not in source:
        return None
    return source.split(marker, 1)[1].split("\n---\n", 1)[0].strip()


def context_file_handoff_errors(path: Path) -> list[str]:
    if not path.is_file():
        return [f"上下文文件交接入口缺失：{rel(path)}"]
    source = path.read_text(encoding="utf-8")
    errors = []
    if "context-reading.md" not in source:
        errors.append(f"{rel(path)} 未引用上下文完整读取协议 context-reading.md")
    commands = re.findall(
        r"python3\s+scripts/story\.py\s+context\b([^\n`]*)",
        re.sub(r"\\\n\s*", " ", source),
    )
    if not commands or any("--out" not in command for command in commands):
        errors.append(f"{rel(path)} 的上下文命令必须用 --out 保存完整包后分段读取")
    return errors


def check_context(task: str, chapter: int, includes=()) -> list[str]:
    command = [
        sys.executable,
        str(ROOT / "scripts" / "story.py"),
        "context",
        "--task",
        task,
        "--chapter",
        str(chapter),
    ]
    for path in includes:
        command.extend(["--include", str(path)])
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    context_label = f"{task}（显式纳入写作标准）" if includes else task
    if result.returncode:
        return [f"{context_label} 上下文生成失败：{result.stderr.strip() or result.stdout.strip()}"]
    errors = []
    # 只统计实际渲染的来源，不能靠标签，也不能把「因预算省略」清单算作已载入。
    count = sum(
        (ROOT / path).resolve() == QUALITY_RULES.resolve()
        for path in re.findall(r"^来源：`([^`]+)`；原因：", result.stdout, re.MULTILINE)
    )
    expected_count = int(task in ("write", "revise", "review") or any(
        (ROOT / path).resolve() == QUALITY_RULES.resolve() for path in includes
    ))
    if count != expected_count:
        errors.append(f"{context_label} 上下文应载入 {expected_count} 次写作标准，实际 {count} 次")
    blocks = re.findall(r"^# \[(?:P\d|TARGET)\] (.+)$", result.stdout, re.MULTILINE)
    if task in ("write", "revise") and blocks[-1:] != ["写作标准"]:
        errors.append(f"{context_label} 包末必须是「写作标准」，实际为：{blocks[-1] if blocks else '（无）'}")
    if task == "write":
        card = chapter_card(chapter)
        rendered = re.search(
            r"^# \[P0\] 目标章控制卡\n\n来源：`[^`]+`；原因：[^\n]*\n\n(.*?)(?=\n\n---\n\n# \[|\Z)",
            result.stdout, re.MULTILINE | re.DOTALL,
        )
        shown = rendered.group(1) if rendered else ""
        kept, skip_indent = [], None
        for line in (card or "").splitlines():
            if skip_indent is not None:
                if line.strip() and len(line) - len(line.lstrip()) > skip_indent:
                    continue
                skip_indent = None
            match = WRITER_HIDDEN_FIELD.match(line)
            if match:
                skip_indent = len(match.group(1))
            elif line.strip():
                kept.append(line)
        if not card or not rendered or any(line not in shown for line in kept):
            errors.append("write 上下文没有原样载入控制卡（各方处境、篇幅重心除外）")
        if WRITER_HIDDEN_FIELD.search(shown):
            errors.append("write 上下文不应载入控制卡的「各方处境」「篇幅重心」")
        for block in blocks:
            if block in WRITE_PACK_FORBIDDEN_BLOCKS or block.startswith(("当前 arc：", "现场记录：", "规划推理链")):
                errors.append(f"write 上下文不应载入「{block}」")
    if "审阅专项：" in result.stdout:
        errors.append(f"{task} 上下文仍载入已废弃的审阅专项")
    return errors


def main() -> int:
    errors: list[str] = []
    limit = project_limits().get("style_guide_bytes", 8000)
    errors.extend(writer_prompt_errors())

    if not QUALITY_RULES.is_file():
        errors.append("缺少 references/style-guide.md（写作标准）")
    elif limit and len(QUALITY_RULES.read_bytes()) > limit:
        errors.append(f"style-guide.md 超过 {limit} 字节：加一条就合并或删掉一条旧的")

    for retired in RETIRED_RULE_FILES:
        if (ROOT / retired).exists():
            errors.append(f"废弃规则文件仍存在：{retired}")

    for path in RULE_ENTRYPOINTS:
        if not path.is_file():
            errors.append(f"规则入口缺失：{rel(path)}")
            continue
        text = path.read_text(encoding="utf-8")
        for retired in RETIRED_RULE_FILES:
            if retired.split("/")[-1] in text:
                errors.append(f"{rel(path)} 仍引用 {retired}")

    for path in MUST_REFERENCE_QUALITY_RULES:
        if path.is_file() and "style-guide.md" not in path.read_text(encoding="utf-8"):
            errors.append(f"{rel(path)} 未引用唯一写作质量规范")

    if not CHAPTER_WRITING_SKILL.is_file():
        errors.append(f"章节写作 Skill 缺失：{rel(CHAPTER_WRITING_SKILL)}")
    else:
        chapter_skill_text = CHAPTER_WRITING_SKILL.read_text(encoding="utf-8")
        for label, pattern in SERIAL_CHAPTER_REQUIREMENTS:
            if not pattern.search(chapter_skill_text):
                errors.append(f"章节写作缺少串行不变量：{label}")

    agents_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8") if (ROOT / "AGENTS.md").is_file() else ""
    for label, pattern in GLOBAL_SERIAL_CHAPTER_REQUIREMENTS:
        if not pattern.search(agents_text):
            errors.append(f"项目级章节串行规则缺失：{label}")

    for path, phrase, label in REQUIRED_PHRASES:
        if not path.is_file() or phrase not in path.read_text(encoding="utf-8"):
            errors.append(f"{rel(path)}：{label}（缺少「{phrase}」）")

    for path in CONTEXT_FILE_HANDOFF_ENTRYPOINTS:
        errors.extend(context_file_handoff_errors(path))

    for phrase in CANONICAL_ONLY_PHRASES:
        if QUALITY_RULES.is_file() and phrase not in QUALITY_RULES.read_text(encoding="utf-8"):
            errors.append(f"写作标准里找不到规矩句「{phrase}」，审计清单需要同步")
        for path in RULE_ENTRYPOINTS:
            if path.is_file() and phrase in path.read_text(encoding="utf-8"):
                errors.append(f"{rel(path)} 复制了只应存在于 style-guide.md 的规则句：{phrase}")

    markdown_files = [
        ROOT / "AGENTS.md",
        ROOT / ".cursor" / "rules" / "novel-style.mdc",
        QUALITY_RULES,
        ROOT / "references" / "common-errors.md",
        ROOT / "references" / "style-examples" / "README.md",
        ROOT / "references" / "technique-notes.md",
        ROOT / "references" / "draft-review-protocol.md",
        ROOT / "references" / "chapter-review-workflow.md",
        ROOT / "references" / "context-reading.md",
        ROOT / "references" / "session-prompts.md",
        *sorted((ROOT / ".cursor" / "skills").glob("*/SKILL.md")),
        ROOT / ".cursor" / "agents" / "draft-reviewer.md",
        ROOT / ".cursor" / "agents" / "chapter-drafter.md",
        ROOT / "references" / "chapter-template.md",
        ROOT / "references" / "voice-samples.md",
        ROOT / "continuity" / "scene-log.md",
        ROOT / "feedback" / "README.md",
        ROOT / "editorial" / "README.md",
        ROOT / "editorial" / "prompts" / "README.md",
        ROOT / "story.md",
    ]
    for path in markdown_files:
        if not path.is_file():
            continue
        for raw_target in MARKDOWN_LINK_RE.findall(path.read_text(encoding="utf-8")):
            target = raw_target.strip().strip("<>").split("#", 1)[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{rel(path)} 存在断链：{raw_target}")

    errors.extend(author_preference_errors())

    chapter = ready_chapter()
    if chapter is not None:
        for task in ("write", "revise", "review"):
            errors.extend(check_context(task, chapter))
            errors.extend(check_context(task, chapter, (QUALITY_RULES, "references/../references/style-guide.md")))
        errors.extend(check_context("plan", chapter))
        errors.extend(check_context("plan", chapter, (QUALITY_RULES,)))

    if errors:
        print("规则审计失败：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("规则审计通过：")
    print("- 写法只有 references/style-guide.md（写作标准）一份，篇幅在上限内；别处只引用、不复制")
    print("- 章节正文只能串行生成")
    print("- 旧规则文件与引用均已清除")
    print("- 本地 Markdown 链接有效；story.md「基调与文风」只指向写作标准")
    print("- 规划、写章、改稿、写手与事实核对均用 --out 文件交接并引用完整读取协议")
    if chapter is not None:
        print(f"- 第{chapter}章：write/revise/review 各载入一次写作标准，写包和改包以它收尾；write 载入控制卡（各方处境、篇幅重心留给规划），不带时间线和台账")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
