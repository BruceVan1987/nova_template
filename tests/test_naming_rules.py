"""命名规范摘录进上下文包，新起人名按 lint.banned_names 拦下。"""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_story_scaffold import load_story_module


class NamingRulesTests(unittest.TestCase):
    def setUp(self):
        self.story = load_story_module()
        self.rules = [{
            "pattern": "[一二三四五六七八九十廿]+[娘郎]|娘$",
            "from_chapter": 16,
            "reason": "新起的名字不用数字排行，也不用“X娘”",
        }]

    def hits(self, name, chapter, first=None):
        with mock.patch.dict(self.story.LINT_CONFIG, {"banned_names": self.rules}):
            return self.story._banned_name_hits(name, chapter, first)

    def test_new_name_with_rank_number_is_blocked_on_debut(self):
        self.assertTrue(self.hits("朱四娘", 16, 16))
        self.assertTrue(self.hits("赵十一郎", 17))

    def test_old_names_and_plain_names_pass(self):
        self.assertFalse(self.hits("卢十一郎", 9, 9))
        self.assertFalse(self.hits("九娘", 16, 3))
        self.assertFalse(self.hits("牛奎", 16, 16))
        self.assertFalse(self.hits("牛家娘子", 16, 16))

    def test_allowed_exception_name_passes(self):
        self.rules[0]["allowed"] = ["三娘子"]
        self.assertFalse(self.hits("三娘子", 33, 33))
        self.assertTrue(self.hits("五娘子", 33, 33))

    def test_naming_table_excerpt_skips_empty_template_and_reads_filled_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            empty = Path(directory) / "empty-naming.md"
            empty.write_text(
                "# 命名规范\n\n## 人物命名\n\n"
                "| 文化／地区／族群 | 命名结构 | 示例 | 禁用或避讳 |\n"
                "|---|---|---|---|\n"
                "| _(暂无)_ | | | |\n",
                encoding="utf-8",
            )
            with mock.patch.object(self.story, "NAMING_PATH", empty):
                self.assertEqual(self.story._naming_rules_excerpt(), "")
        with tempfile.TemporaryDirectory() as directory:
            naming = Path(directory) / "naming-conventions.md"
            naming.write_text(
                "# 命名规范\n\n## 人物命名\n\n"
                "| 文化／地区／族群 | 命名结构 | 示例 | 禁用或避讳 |\n"
                "|---|---|---|---|\n"
                "| 北方城邦 | 姓加单字名 | 周越 | 不用数字排行 |\n\n"
                "## 其他说明\n\n不纳入上下文。\n",
                encoding="utf-8",
            )
            with mock.patch.object(self.story, "NAMING_PATH", naming):
                excerpt = self.story._naming_rules_excerpt()
        self.assertIn("不用数字排行", excerpt)
        self.assertNotIn("不纳入上下文", excerpt)


if __name__ == "__main__":
    unittest.main()
