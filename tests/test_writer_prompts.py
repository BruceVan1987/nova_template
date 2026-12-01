"""给写手的提示：规划会话自写部分有字数上限，引用的原话、路径不算。"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rules_audit", ROOT / "scripts" / "rules_audit.py")
rules_audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules_audit)


class WriterPromptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, text):
        (self.dir / name).write_text(text, encoding="utf-8")

    def test_short_prompt_passes(self):
        self.write("0001-润色-writer.md", "---\nrole: writer\n---\n这是第1章：`/x/城门.md`\n\n请按意见润色。\n")
        self.assertEqual(rules_audit.writer_prompt_errors(self.dir, 200), [])

    def test_long_own_text_fails(self):
        self.write("0002-写稿-writer.md", "不许这样写。" * 60)
        errors = rules_audit.writer_prompt_errors(self.dir, 200)
        self.assertEqual(len(errors), 1)
        self.assertIn("0002-写稿-writer.md", errors[0])

    def test_quoted_originals_and_paths_do_not_count(self):
        quoted = "\n".join("> 作者原话：读起来别扭，逻辑不通，这一段要重想。" for _ in range(40))
        self.write("0002-重写-writer.md", f"按作者的意见重写：`{'很长的中文路径' * 20}`\n\n{quoted}\n")
        self.assertEqual(rules_audit.writer_prompt_errors(self.dir, 200), [])

    def test_readme_is_skipped(self):
        self.write("README.md", "说明" * 300)
        self.assertEqual(rules_audit.writer_prompt_errors(self.dir, 200), [])


if __name__ == "__main__":
    unittest.main()
