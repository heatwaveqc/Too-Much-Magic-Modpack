import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import quest_chapter, quest_chapter_registry

class RegisteredChapterTests(unittest.TestCase):
    def test_ars_exact_projection(self):
        spec = quest_chapter_registry.load_specs()["Ars Nouveau"]
        quest_chapter.check_installed(spec)

    def test_second_chapter_discovery_and_projection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "manifest/quest_drafts/runtime"
            source.mkdir(parents=True)
            chapter = {"name": "Fixture Magic", "filename": "fixture_magic.snbt",
                       "group_id": "544D103000000000", "chapter_id": "1234567890000000", "order_index": 2}
            (root / "manifest/quest_chapters.json").write_text(json.dumps({"chapters":[chapter]}))
            spec = {"schema_version":1,"chapter":"Fixture Magic","slug":"fixture_magic","icon":"minecraft:stick",
                    "count":1,"previous_authored_count":1,"previous_runtime_count":1,"entry_key":"start",
                    "xp_only_keys":[],"rule_key":"fixture","rule_text":"fixture"}
            (source / "fixture_magic.chapter.json").write_text(json.dumps(spec))
            q = {"chapter":"Fixture Magic","title":"Begin","description":"Read this lesson.",
                 "criterion":{"type":"checkmark"},"reward":{"xp":1,"item":"minecraft:apple","count":1},
                 "depends":None,"optional":True,"quest_id":"1234567890000001","task_id":"1234567890000002",
                 "xp_reward_id":"1234567890000003","item_reward_id":"1234567890000004","key":"start",
                 "position":[0,0],"icon":"minecraft:stick","task_truth":"manual","reward_status":"authored","teaching_parents":[]}
            data = {"chapter":"Fixture Magic","quests":[q],"reserved_item_reward_ids":[],
                    "all_item_references":["minecraft:apple","minecraft:stick"]}
            (source / "fixture_magic_runtime.json").write_text(json.dumps(data))
            (source.parent / "fixture_magic.json").write_text(json.dumps({"presentation":{"positions":{
                "start":{"position":[0,0],"icon":"minecraft:stick","size":1}}}}))
            with patch.object(quest_chapter,"ROOT",root), patch.object(quest_chapter,"SOURCE",source):
                registered = quest_chapter_registry.load_specs(root)["Fixture Magic"]
                actual, positions = quest_chapter.source(registered)
                authored, resolved, layout, snbt, locale = quest_chapter.projections(registered,actual,positions)
                self.assertEqual(len(authored),1)
                self.assertIn('filename: "fixture_magic"',snbt)
                self.assertIn('icon: { id: "minecraft:stick" }',snbt)
                self.assertEqual(resolved[0]["quest_id"],q["quest_id"])
                self.assertIn("quest.1234567890000001.title",locale)
                q["reward"]={"xp":1}
                del q["item_reward_id"]
                (source / "fixture_magic_runtime.json").write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    quest_chapter.source(registered)

    def test_placeholder_section_replacement(self):
        spec = {"chapter":"Fixture Magic", "previous_authored_count":0,
                "previous_runtime_count":1, "count":2}
        other = {"chapter":"Other"}
        old = {"chapter":"Fixture Magic","quest_id":"1234567890000001"}
        additions = [old, {"chapter":"Fixture Magic","quest_id":"1234567890000002"}]
        self.assertEqual(quest_chapter.replace_section([other], additions, spec), [other, *additions])
        self.assertEqual(quest_chapter.replace_section([old, other], additions, spec, runtime=True),
                         [*additions, other])
        with self.assertRaises(ValueError):
            quest_chapter.replace_section([old, other], additions, spec)
