"""控制卡（场面设计）的结构校验、门槛与交稿比数。"""

import unittest
from unittest import mock

from test_story_scaffold import load_story_module


SCENE_CARD = """## 本章控制卡

- 本章时间范围：第一日清晨到上午。
- 今天的危：追兵已经封了北门，午时前必须出城。
- 篇幅重心：第2幕是重场，第1幕一两句带过。
- 人物画面：老船家缺左手两指，话多。

### 作者已定

- 惊马靠扔出去的袍子。

### 逐幕安排

#### 第1幕 清晨，城门

- 各方处境：甲要走，守兵堵着城门。
- 必须发生的事：一阵风过去，马群躁动。

#### 第2幕 上午，河湾

- 各方处境：追兵骑马赶到，甲一行上了船。
- 必须发生的事：马群炸窝，船离岸。

---

正文。
"""

OLD_CARD = """## 本章控制卡

- 本章时间范围：第一日。

### 逐幕安排

| 幕次 | 时段与地点 | 幕初状态 | 本幕依次发生的事 | 知情变化与触发点 | 幕末状态 |
|---|---|---|---|---|---|
| 1 | 清晨，门外 | 甲在门外 | 甲敲门，乙开门 | 无新增知情 | 门开了 |

---

正文。
"""


class SceneDesignCardTests(unittest.TestCase):
    def setUp(self):
        self.story = load_story_module()

    def error(self, card, chapter=20):
        with mock.patch.dict(self.story.LIMIT_CONFIG, {"card_format_from": 20, "gates_from": 0}):
            return self.story.control_card_act_plan_error(card, chapter)

    def test_complete_scene_design_passes(self):
        self.assertIsNone(self.error(SCENE_CARD))

    def test_each_required_field_is_checked(self):
        cases = {
            "篇幅重心": SCENE_CARD.replace("- 篇幅重心：第2幕是重场，第1幕一两句带过。\n", ""),
            "作者已定": SCENE_CARD.replace("- 惊马靠扔出去的袍子。", "- 待填"),
            "必须发生的事": SCENE_CARD.replace("- 必须发生的事：马群炸窝，船离岸。", "- 必须发生的事："),
            "各方处境": SCENE_CARD.replace("- 各方处境：甲要走，守兵堵着城门。\n", ""),
            "时段与地点": SCENE_CARD.replace("#### 第2幕 上午，河湾", "#### 第2幕"),
        }
        for field, card in cases.items():
            with self.subTest(field=field):
                self.assertIn(field, self.error(card))

    def test_acts_must_be_numbered_from_one(self):
        self.assertIn("连续递增", self.error(SCENE_CARD.replace("#### 第2幕", "#### 第3幕")))

    def test_old_table_still_accepted_before_cutover_only(self):
        self.assertIsNone(self.error(OLD_CARD, chapter=19))
        self.assertIsNone(self.error(OLD_CARD, chapter=None))
        self.assertIn("场面设计格式", self.error(OLD_CARD, chapter=20))

    def test_whole_card_goes_to_planning(self):
        view = self.story._control_card_view(SCENE_CARD)
        self.assertIn("### 作者已定", view)
        self.assertIn("各方处境", view)
        self.assertNotIn("正文。", view)

    def test_writer_view_keeps_planner_proposals(self):
        card = SCENE_CARD.replace("### 逐幕安排", "### 规划提议\n\n- 船先撑走，甲留下。\n\n### 逐幕安排", 1)
        self.assertIsNone(self.error(card, chapter=44))
        view = self.story._control_card_write_view(card)
        self.assertIn("### 规划提议", view)
        self.assertIn("- 船先撑走，甲留下。", view)

    def test_writer_view_hides_stances_and_focus(self):
        with mock.patch.dict(self.story.LIMIT_CONFIG, {"chapter_max_chars": 4000}):
            view = self.story._control_card_write_view(SCENE_CARD)
        self.assertIn("### 作者已定", view)
        self.assertIn("- 必须发生的事：马群炸窝，船离岸。", view)
        self.assertIn("- 人物画面：老船家缺左手两指，话多。", view)
        self.assertNotIn("各方处境", view)
        self.assertNotIn("篇幅重心", view)
        self.assertIn("- 篇幅：全章 4000 字上下", view)
        nested = SCENE_CARD.replace("- 各方处境：甲要走，守兵堵着城门。", "- 各方处境：\n  - 甲要走。\n  - 守兵堵着城门。")
        with mock.patch.dict(self.story.LIMIT_CONFIG, {"chapter_max_chars": 0}):
            view = self.story._control_card_write_view(nested)
        self.assertNotIn("守兵堵着城门", view)
        self.assertNotIn("篇幅：", view)
        self.assertIn("- 必须发生的事：一阵风过去，马群躁动。", view)


class CardGateTests(unittest.TestCase):
    """第 gates_from 章起：卡的自写字数上限、卡里不写人物心思和单章幕数上限。"""

    def setUp(self):
        self.story = load_story_module()

    def error(self, card, chapter=44, limit=2000, acts_max=0, acts_from=0):
        config = {
            "card_format_from": 20, "gates_from": 44, "card_own_cjk": limit,
            "acts_max": acts_max, "acts_max_from": acts_from,
        }
        with mock.patch.dict(self.story.LIMIT_CONFIG, config):
            return self.story.control_card_act_plan_error(card, chapter)

    def test_gates_start_at_configured_chapter(self):
        card = SCENE_CARD.replace("甲要走，守兵堵着城门。", "甲心里挂着刚才被人抢了风头。")
        self.assertIsNone(self.error(card, chapter=43))
        self.assertIsNone(self.error(card, chapter=None))
        error = self.error(card)
        self.assertIn("人物心思", error)
        self.assertIn("plot/logic/0044.md", error)

    def test_card_size_counts_own_text_only(self):
        size = len(self.story.HANZI_RE.findall(SCENE_CARD.split("---")[0]))
        self.assertIsNone(self.error(SCENE_CARD, limit=size))
        quoted = SCENE_CARD.replace("### 逐幕安排", "> 作者：乙心里一紧，随即释然，转向头疼。\n\n### 逐幕安排")
        self.assertIsNone(self.error(quoted, limit=size))
        padded = SCENE_CARD.replace("- 惊马靠扔出去的袍子。", "- 惊马靠扔出去的袍子，袍子是青色的。")
        self.assertIn("超过上限", self.error(padded, limit=size))

    def test_acts_max_gate_blocks_excess_acts(self):
        three_acts = SCENE_CARD.replace(
            "---",
            "#### 第3幕 午后，渡口\n\n- 各方处境：众人登岸。\n- 必须发生的事：船家收钱离开。\n\n---",
            1,
        )
        self.assertIsNone(self.error(three_acts, chapter=44, acts_max=2, acts_from=45))
        self.assertIn("最多 2 幕", self.error(three_acts, chapter=45, acts_max=2, acts_from=45))


class ProseMetricsTests(unittest.TestCase):
    def setUp(self):
        self.story = load_story_module()

    def test_metrics_count_fragments_paragraphs_and_card_overlap(self):
        prose = "# 第1章 测试\n\n他走进门。\n\n“你来了。”她说，他点头，坐下，喝了一口很淡的酒，酒淡得像水。\n"
        metrics = self.story._prose_metrics(prose, "他走进门喝了一口很淡的酒")
        self.assertEqual(metrics["一句话成段"], 0.5)
        self.assertGreater(metrics["碎句率"], 0)
        self.assertGreater(metrics["与卡重合"], 0)
        self.assertNotIn("你来了", "".join(prose.split("“")[0]))

    def test_metrics_report_overlap_with_logic_chain(self):
        prose = "# 第1章 测试\n\n他把刀交了出去，徒手下场，对手围着他转。\n"
        copied = self.story._prose_metrics(prose, "", "约定撑过三炷香→刀交了出去徒手下场")
        clean = self.story._prose_metrics(prose, "", "幕后人想拖延→跳上桌子喊停手")
        self.assertGreater(copied["与推理链重合"], 0)
        self.assertEqual(clean["与推理链重合"], 0.0)


if __name__ == "__main__":
    unittest.main()
