#!/usr/bin/env python3
"""Generate an isolated #895 datapack overlay from exact pinned upstream JARs.

No network, pack assembly, index changes, or game launch. Output is a review
candidate, NOT a runtime activation. Unknown upstream data fails closed.
"""
import argparse
import copy
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

SWEM_SHA1 = "55ba0684e7bd852ba298a666595ac9c9f83977af"
CHAOS_SHA1 = "73704f38ac368c03716f9cc8f537470d3b352fa2"
CHANCE = 0.075
POOL = "tmm:chests/wild_hunt"
NAMESPACE = "born_in_chaos_v1"
FELSTEED = NAMESPACE + ":felsteed"
KNIGHT = NAMESPACE + ":fallen_chaos_knight"
SIR = NAMESPACE + ":sir_pumpkinhead"
PUMPKIN = NAMESPACE + ":infernal_evil_pumpkin"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def checked_jar(path, digest):
    h = hashlib.sha1()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    require(h.hexdigest() == digest, f"Wrong pinned JAR: {path}")
    jar = ZipFile(path)
    require(jar.testzip() is None, f"CRC failure: {path}")
    return jar

def read(jar, path):
    return json.loads(jar.read(path))

def path_for(rid, folder):
    ns, name = rid.split(":", 1)
    require(all(x not in ("", ".", "..") for x in name.split("/")), f"Bad ID: {rid}")
    return f"data/{ns}/{folder}/{name}.json"

def ids_from_conditions(conditions):
    # Accept only a direct table ID, or an OR of explicit table IDs.
    # Unknown conditions must be reviewed rather than silently broadened.
    def parse(c):
        kind = c["condition"]
        if kind == "neoforge:loot_table_id":
            rid = c["loot_table_id"]
            require(rid.startswith("minecraft:chests/"), f"Non-vanilla chest target: {rid}")
            return {rid}
        if kind == "minecraft:any_of":
            return set().union(*(parse(t) for t in c["terms"]))
        raise ValueError(f"Unexpected native target condition: {c}")
    require(len(conditions) == 1, f"Review native condition conjunction: {conditions}")
    return parse(conditions[0])

def native_modifiers(jar):
    reg = read(jar, "data/neoforge/loot_modifiers/global_loot_modifiers.json")
    ids = [x for x in reg["entries"] if x.startswith("swem:")]
    require(len(ids) == len(set(ids)) == 11, f"Expected eleven unique SWEM modifiers, got {ids}")
    out = []
    for rid in ids:
        data = read(jar, path_for(rid, "loot_modifiers"))
        require(data["type"] == "neoforge:add_table", f"Review non-add-table modifier {rid}")
        targets = ids_from_conditions(data["conditions"])
        source = data["table"]
        require(source.startswith("swem:"), f"Non-SWEM source {source}")
        require("lonely_cottage" not in source, "Refusing to repurpose cottage loot")
        out.append((rid, data, targets, source))
    require(any("minecraft:chests/simple_dungeon" in x[2] for x in out), "Dungeon injection missing")
    return out

def mean_rolls(value):
    if isinstance(value, int) and value > 0:
        return Fraction(value)
    if isinstance(value, dict) and value.get("type") == "minecraft:uniform":
        lo, hi = value["min"], value["max"]
        require(isinstance(lo, int) and isinstance(hi, int) and 0 <= lo <= hi, f"Unsupported rolls: {value}")
        return Fraction(lo + hi, 2)
    raise ValueError(f"Unsupported rolls: {value}")

def chance(conditions):
    product = Fraction(1)
    for c in conditions:
        require(c["condition"] == "minecraft:random_chance", f"Context-dependent native pool: {c}")
        p = Fraction(str(c["chance"]))
        require(0 <= p <= 1, f"Invalid chance {p}")
        product *= p
    return product

def weighted_native_entries(table):
    """Yield expected native item draws (before conditioning on nonempty).

    Pools with independent random-chance conditions and ordinary weighted
    item/empty entries are supported. Conditional entries, quality or
    context-dependent functions require manual review rather than guessed odds.
    """
    require(not table.get("functions"), "Review table-level functions")
    for pool in table["pools"]:
        require(not pool.get("functions"), "Review pool-level functions")
        require(pool.get("bonus_rolls", 0) == 0, "Review luck-dependent bonus rolls")
        draws = mean_rolls(pool["rolls"]) * chance(pool.get("conditions", []))
        entries = pool["entries"]
        for e in entries:
            require(e["type"] in ("minecraft:item", "minecraft:empty"), f"Review compound native entry: {e}")
            require(not e.get("conditions") and e.get("quality", 0) == 0, f"Review conditional/luck native entry: {e}")
            require(isinstance(e.get("weight", 1), int) and e.get("weight", 1) > 0, f"Invalid weight: {e}")
        total = sum(e.get("weight", 1) for e in entries)
        require(total > 0, "Empty native pool")
        for e in entries:
            if e["type"] == "minecraft:empty":
                continue
            require(e["name"].startswith("swem:"), f"Refusing to remove non-SWEM injected loot: {e}")
            # A single item draw must make exactly one nonempty stack. Preserve
            # native quantities/components, but require a later stack-limit
            # review for nontrivial native set_count functions.
            require(all(f.get("function") == "minecraft:set_count" and not f.get("conditions")
                        for f in e.get("functions", [])), f"Review native function: {e}")
            for f in e.get("functions", []):
                count = f["count"]
                if isinstance(count, int):
                    lo = hi = count
                else:
                    require(count.get("type") == "minecraft:uniform", f"Review count: {count}")
                    lo, hi = count["min"], count["max"]
                require(isinstance(lo, int) and isinstance(hi, int) and 1 <= lo <= hi <= 64
                        and not f.get("add", False), f"Review stack bounds: {f}")
            item = copy.deepcopy(e)
            item.pop("weight", None)
            item.pop("quality", None)
            yield item, draws * Fraction(e.get("weight", 1), total)

def shared_pool(jar, mods):
    # Each distinct original source table contributes its native expected item
    # draws once; duplicates would artificially favor multi-target tables.
    # Preserve within-source weighted rarity and retain dimension-specific
    # horse XP potions as opt-in rewards. This is a new across-table mixture.
    weights = {}
    for source in sorted({m[3] for m in mods}):
        table = read(jar, path_for(source, "loot_table"))
        for item, weight in weighted_native_entries(table):
            key = json.dumps(item, sort_keys=True, separators=(",", ":"))
            weights[key] = weights.get(key, Fraction(0)) + weight
    weights = {k: v for k, v in weights.items() if v > 0}
    require(weights, "No eligible SWEM items")
    denominator = math.lcm(*(v.denominator for v in weights.values()))
    ints = {k: int(v * denominator) for k, v in weights.items()}
    divisor = math.gcd(*ints.values())
    require(sum(v // divisor for v in ints.values()) <= 2**31 - 1, "Pool weights exceed Java int range")
    entries = [dict(json.loads(k), weight=v // divisor) for k, v in sorted(ints.items())]
    return {"type": "minecraft:chest", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": entries}]}

def overlay(jar):
    mods = native_modifiers(jar)
    pool = shared_pool(jar, mods)
    targets = sorted(set().union(*(m[2] for m in mods)))
    terms = [{"condition": "neoforge:loot_table_id", "loot_table_id": x} for x in targets]
    out = {path_for(POOL, "loot_table"): pool}
    # Reuse exactly one existing registered SWEM modifier; turn off the ten
    # others in place. No global registry replacement or unrelated GLM edits.
    for n, (rid, data, _, _) in enumerate(mods):
        if n == 0:
            replacement = {"type": "neoforge:add_table", "table": POOL,
                           "conditions": [{"condition": "minecraft:any_of", "terms": terms},
                                          {"condition": "minecraft:random_chance", "chance": CHANCE}]}
        else:
            replacement = copy.deepcopy(data)
            replacement["conditions"].append({"condition": "minecraft:random_chance", "chance": 0.0})
        out[path_for(rid, "loot_modifiers")] = replacement
    return out, {"native_modifiers": [m[0] for m in mods], "targets": targets,
                 "native_sources": sorted({m[3] for m in mods}), "entries": len(pool["pools"][0]["entries"])}

def enemy(rid, count, **extra):
    return dict(entity=rid, count=count, finalize_spawn=True, **extra)

def horsemen(count):
    # NBT mounts are a candidate only: upstream tracks the root entity.
    # Do not ship until the rider/horse completion and cleanup case passes.
    return dict(entity="minecraft:skeleton_horse", count=count, finalize_spawn=False,
                nbt={"Tame": 0, "Passengers": [{"id": "minecraft:skeleton",
                     "HandItems": [{"id": "minecraft:bow", "count": 1}, {}]}]})

def wave(*entities, ticks=1800):
    return {"entities": list(entities), "max_wave_time": ticks, "setup_time": 120}

def gateways():
    waves = [wave(horsemen(2)), wave(horsemen(4)),
             wave(enemy(FELSTEED, 2)),
             wave(enemy(FELSTEED, 3), enemy(KNIGHT, 2)),
             wave(horsemen(4), enemy(FELSTEED, 2), enemy(KNIGHT, 1), ticks=2400)]
    # No reward on individual waves. Native boss transformations may create
    # untracked successors: greater candidate remains held for phase QA.
    def gateway(waves, count, color, size):
        return {"type": "gateways:normal", "size": size, "color": color,
                "rules": {"spawn_range": 10, "leash_range": 40, "spacing": 56,
                          "remove_mobs_on_failure": True, "requires_nearby_player": True},
                "waves": waves, "rewards": [{"type": "gateways:loot_table", "loot_table": POOL,
                                            "rolls": count, "desc": "SWEM equestrian supplies"}],
                "failures": []}
    def recipe(name, middle):
        return {"type": "gateways:gate_recipe", "group": "tmm_wild_hunt",
                "pattern": [" B ", "LML", " E "],
                "key": {"B": {"item": "minecraft:bone"}, "L": {"item": "minecraft:leather"},
                        "M": {"item": middle}, "E": {"item": "minecraft:ender_pearl"}},
                "result": {"id": "gateways:gate_pearl"}, "gateway": "tmm:" + name}
    # Use infernal pumpkin for the greater recipe, not cheap bypass of the
    # native Sir Pumpkinhead summon. 20 draws is the proposed boss premium.
    return {
        "data/tmm/gateways/wild_hunt.json": gateway(waves, 10, "#736C94", "medium"),
        "data/tmm/gateways/wild_hunt_pumpkinhead.json": gateway(
            waves + [wave(enemy(SIR, 1), ticks=6000)], 20, "#C76825", "medium"),
        "data/tmm/recipe/gateways/wild_hunt.json": recipe("wild_hunt", "minecraft:iron_ingot"),
        "data/tmm/recipe/gateways/wild_hunt_pumpkinhead.json": recipe("wild_hunt_pumpkinhead", PUMPKIN)
    }

def verify_chaos(jar):
    lang = read(jar, f"assets/{NAMESPACE}/lang/en_us.json")
    for rid in (FELSTEED, KNIGHT, SIR):
        ns, name = rid.split(":")
        require(f"entity.{ns}.{name}" in lang, f"Missing exact entity lang key: {rid}")
    ns, name = PUMPKIN.split(":")
    require(f"block.{ns}.{name}" in lang or f"item.{ns}.{name}" in lang,
            f"Missing exact recipe ingredient lang key: {PUMPKIN}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--swem", type=Path, required=True)
    p.add_argument("--born-in-chaos", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="New empty review staging directory")
    args = p.parse_args()
    require(not args.out.exists() or (args.out.is_dir() and not any(args.out.iterdir())),
            "Refusing to overwrite any existing output")
    with checked_jar(args.swem, SWEM_SHA1) as swem, checked_jar(args.born_in_chaos, CHAOS_SHA1) as chaos:
        verify_chaos(chaos)
        files, report = overlay(swem)
        files.update(gateways())
    # All checks before writing. No index or shared integration mutations.
    for rel, value in sorted(files.items()):
        dest = args.out / "kubejs" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    report.update({"chance": CHANCE, "normal_rolls": 10, "greater_rolls": 20,
                   "swem_sha1": SWEM_SHA1, "born_in_chaos_sha1": CHAOS_SHA1,
                   "files": sorted(files), "status": "review candidate; not runtime accepted"})
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
