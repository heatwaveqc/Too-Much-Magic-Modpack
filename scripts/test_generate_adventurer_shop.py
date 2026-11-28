import json
import unittest
from fractions import Fraction
from generate_adventurer_shop import ROOT, POLICY, quote, generate

P = json.loads(POLICY.read_text())
T = json.loads((ROOT / "config/qshop/shops/tmm.json").read_text())

def row(*tags, stack=64, food=False, spawn=False, relic=False, block=None, extra=()):
    return {"tags": ["tmm:shop/" + t for t in tags] + list(extra),
            "max_stack": stack, "food": food, "spawn_egg": spawn,
            "block_item": "buy/ores" in tags if block is None else block,
            "relic_template": relic}

class ShopTest(unittest.TestCase):
    def test_exact_bounds(self):
        for value in (1, 2, 9, 18, 64, 144, 8192, 16384, 1000000000000):
            for maximum in (1, 16, 64):
                for side in ("BUY", "SELL"):
                    q = quote(value, maximum, side, P)
                    if q:
                        n, price, efficiency = q
                        self.assertLessEqual(n, maximum)
                        self.assertGreaterEqual(price, 1)
                        self.assertLessEqual(price, P["max_price"])
                        self.assertTrue(Fraction(75,100) <= efficiency <= Fraction(85,100))
        self.assertEqual(quote(6400, 1, "BUY", P)[:2], (1,125))
        self.assertEqual(quote(6400, 1, "SELL", P)[:2], (1,80))
        self.assertIsNone(quote(1, 1, "SELL", P))
        self.assertIsNone(quote(0, 64, "BUY", P))

    def test_catalogue(self):
        facts = {
            "minecraft:iron_ore": row("buy/ores","eligible/overworld"),
            "minecraft:iron_ingot": row("sell/ingots","sell/gems"),
            "minecraft:nether_quartz_ore": row("buy/ores","eligible/nether"),
            "example:unreviewed_ore": row("buy/ores"),
            "replication:deepslate_replica_ore": row("buy/ores","eligible/overworld"),
            "example:tagged_gate": row("buy/ores","eligible/overworld","buy/progression_excluded"),
            "deeperdarker:gloomslate_iron_ore": row("buy/ores","eligible/otherside"),
            "minecraft:quartz": row("buy/raw_materials","eligible/nether","eligible/overworld"),
            "example:blocked_ore": row("buy/ores","eligible/overworld","excluded"),
            "example:egg": row("buy/raw_materials","eligible/overworld",spawn=True),
            "example:seed": row("buy/raw_materials","eligible/overworld"),
            "minecraft:bread": row("buy/food","eligible/overworld",food=True),
            "example:other_food": row(food=True),
            "apotheosis:gem": row("sell/gems",stack=1),
            "artifacts:thing": row("eligible/overworld",stack=1),
            "minecraft:diamond": row("sell/gems"),
        }
        values = {key: 6400 for key in facts if key != "minecraft:diamond"}
        shop, audit = generate(facts, values, P, T)
        self.assertEqual((shop,audit), generate(dict(reversed(list(facts.items()))), values, P,T))
        by = {r["item"]: r for r in audit}
        self.assertEqual(by["example:unreviewed_ore"]["status"],"acquisition_review")
        self.assertEqual(by["replication:deepslate_replica_ore"]["status"],"progression_excluded")
        self.assertEqual(by["example:tagged_gate"]["status"],"progression_excluded")
        self.assertEqual(by["deeperdarker:gloomslate_iron_ore"]["status"],"duplicate_ore_variant")
        self.assertEqual(by["minecraft:quartz"]["status"],"quoted")
        self.assertEqual(by["example:blocked_ore"]["status"],"excluded")
        self.assertEqual(by["example:egg"]["status"],"excluded")
        self.assertEqual(by["example:seed"]["status"],"market_only")
        self.assertEqual(by["example:other_food"]["status"],"acquisition_review")
        self.assertEqual(by["apotheosis:gem"]["status"],"component_review")
        self.assertEqual(by["artifacts:thing"]["status"],"component_review")
        self.assertEqual(by["minecraft:diamond"]["status"],"missing_emc")
        self.assertEqual(by["minecraft:iron_ingot"]["category"],"ingots")
        self.assertEqual(by["minecraft:nether_quartz_ore"]["status"],"gated_quote")
        entries = [e for t in shop["tabs"] for e in t["entries"]]
        self.assertEqual(len({e["uuid"] for e in entries}),len(entries))
        gated = next(e for e in entries if e["item"]["item"] == "minecraft:nether_quartz_ore")
        self.assertEqual(gated["requiredStages"],["tmm_shop_nether"])
        self.assertEqual(gated["requiredStageDescriptions"],["Visit the Nether"])
        self.assertFalse(any(e["item"]["item"] == "deeperdarker:gloomslate_iron_ore" for e in entries))
        self.assertEqual(len([e for e in entries if e["item"]["item"] == "tmm:coin"]),2)

    def test_ore_selection_and_fresh_relics(self):
        facts = {
            "minecraft:iron_ore": row("buy/ores","eligible/overworld"),
            "minecraft:deepslate_iron_ore": row("buy/ores","eligible/overworld"),
            "deeperdarker:sculk_stone_iron_ore": row("buy/ores","eligible/otherside"),
            "minecraft:raw_iron": row("buy/raw_materials","eligible/overworld"),
            "example:raw_tin": row("buy/raw_materials","eligible/overworld",extra=("c:raw_materials/tin",)),
            "example:ore_dust": row("buy/ores","eligible/overworld",block=False),
            "primalmagick:uranium_ore": row("buy/ores","eligible/overworld"),
            "artifacts:eternal_steak": row("buy/food","buy/artifacts","eligible/overworld",food=True,relic=True,stack=1),
            "relics:ghostly_mantle": row("buy/relics","eligible/overworld","eligible/nether",relic=True,stack=1),
            "artifacts:chorus_totem": row("buy/artifacts","eligible/end",relic=True,stack=1),
            "artifacts:warp_drive": row("buy/artifacts","eligible/overworld",relic=True,stack=1),
            "relics:ring_of_the_seven_deadly_sins": row("buy/relics","eligible/overworld","buy/progression_excluded",relic=True,stack=1),
        }
        values = {key: 1024 for key in facts}
        shop, audit = generate(facts, values, P,T)
        by = {r["item"]:r for r in audit}
        self.assertEqual(by["minecraft:iron_ore"]["preferred_ore"],"minecraft:deepslate_iron_ore")
        self.assertEqual(by["deeperdarker:sculk_stone_iron_ore"]["status"],"duplicate_ore_variant")
        self.assertEqual(by["minecraft:raw_iron"]["status"],"raw_metal_excluded")
        self.assertEqual(by["example:raw_tin"]["status"],"raw_metal_excluded")
        self.assertEqual(by["example:ore_dust"]["status"],"not_ore_block")
        self.assertEqual(by["primalmagick:uranium_ore"]["status"],"quoted")
        self.assertEqual(by["artifacts:eternal_steak"]["category"],"artifacts")
        self.assertEqual(by["relics:ghostly_mantle"]["price"],20)
        self.assertEqual(by["relics:ghostly_mantle"]["dimension"],"nether")
        self.assertEqual(by["artifacts:chorus_totem"]["dimension"],"end")
        self.assertEqual(by["artifacts:warp_drive"]["status"],"acquisition_review")
        self.assertEqual(by["artifacts:eternal_steak"]["dimension"],"overworld")
        e = next(e for t in shop["tabs"] for e in t["entries"] if e["item"]["item"] == "relics:ghostly_mantle")
        self.assertEqual(e["requiredStages"],["tmm_shop_nether"])
        self.assertEqual(by["relics:ring_of_the_seven_deadly_sins"]["status"],"progression_excluded")
        values.pop("minecraft:deepslate_iron_ore")
        _, audit = generate(facts,values,P,T)
        by = {r["item"]:r for r in audit}
        self.assertEqual(by["minecraft:deepslate_iron_ore"]["status"],"missing_emc")
        self.assertEqual(by["minecraft:iron_ore"]["status"],"duplicate_ore_variant")

if __name__ == "__main__":
    unittest.main()
