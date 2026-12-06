#!/usr/bin/env python3
"""Populate a REVIEW-ONLY offer list from the real archived Thanksgiving EMC census.

Never fabricate a schema-2 shop snapshot, resolve unobserved runtime tags,
or install a shop. Explicit source IDs only; stack assumptions are labeled.
The live generator still requires a fresh same-invocation schema-2 export.
"""
from __future__ import annotations
import argparse
import collections
import gzip
import json
import tempfile
from pathlib import Path
from audit_emc_coverage import items, emc_values
from audit_emc_snapshot import validate
from generate_adventurer_shop import ROOT, POLICY, generate, quote

ARCHIVE = ROOT / "docs/qa/thanksgiving-2026-11-25/collection/emc"
TAG_ROOT = ROOT / "kubejs/data/tmm/tags/item/shop"
SINGLE = {"minecraft:mushroom_stew", "minecraft:beetroot_soup", "minecraft:rabbit_stew"}
SIXTEEN = {"minecraft:egg", "minecraft:honey_bottle"}

def explicit_policy_facts(registry):
    if not TAG_ROOT.is_dir() or not any(TAG_ROOT.rglob("*.json")):
        raise ValueError("Missing active pack-owned shop policy tags")
    tags = collections.defaultdict(set)
    unresolved = []
    absent = []
    for path in sorted(TAG_ROOT.rglob("*.json")):
        relative = path.relative_to(TAG_ROOT).with_suffix("").as_posix()
        for value in json.loads(path.read_text())["values"]:
            item = value if isinstance(value, str) else value["id"]
            if item.startswith("#"):
                unresolved.append({"policy_tag": relative, "reference": item})
            elif item in registry:
                tags[item].add("tmm:shop/" + relative)
            else:
                absent.append({"policy_tag":relative,"item":item})
    facts = {}
    for item, tag_set in tags.items():
        relic = bool(tag_set & {"tmm:shop/buy/relics","tmm:shop/buy/artifacts"})
        ore = "tmm:shop/buy/ores" in tag_set
        gear = "tmm:shop/buy/iron_gear" in tag_set
        # Review assumptions only, not actual runtime component/stack facts.
        # Nonvanilla ordinary items conservatively quote single lots.
        max_stack = (1 if relic or gear or item in SINGLE or not item.startswith("minecraft:")
                     else 16 if item in SIXTEEN else 64)
        facts[item] = {"tags":sorted(tag_set),"max_stack":max_stack,"food":False,
                       "spawn_egg":False,"block_item":ore,"relic_template":relic}
    return facts, unresolved, absent

def preview(archive, out):
    with tempfile.TemporaryDirectory() as d:
        snapshot = Path(d)
        for name in ("items","emc","status","metadata"):
            (snapshot / (name+".json")).write_bytes(gzip.decompress((archive/(name+".json.gz")).read_bytes()))
        report = validate(snapshot)
        registry = items(snapshot/"items.json")
        values = emc_values(snapshot/"emc.json")
    policy = json.loads(POLICY.read_text())
    template = json.loads((ROOT/"config/qshop/shops/tmm.json").read_text())
    facts, unresolved, absent = explicit_policy_facts(registry)
    candidate, audit = generate(facts, values, policy, template)
    # No shop JSON output: only review rows, explicitly historical.
    by_category = collections.Counter()
    status = collections.Counter()
    for row in audit:
        status[row["status"]] += 1
        if row["status"] in ("quoted","gated_quote"):
            by_category[row["direction"]+":"+row["category"]] += 1
    diamond = []
    for item in policy["diamond_stock"]["items"]:
        base = values.get(item,0)
        tiers = {}
        for mult in policy["diamond_stock"]["multipliers"]:
            q = quote(base*mult,1,"BUY",policy)
            tiers[str(mult)] = q[1] if q else None
        diamond.append({"item":item,"base_emc":base,"illustrative_prices_coins":tiers})
    data = {"review_only":True,"install_ready":False,
            "source_sha_label":report["source_sha_label"],
            "source_sha_verified":False,"captured_utc":report.get("captured_utc"),
            "registry_items":report["registry_items"],"positive_items":report["positive_items"],
            "snapshot_file_sha256":report["snapshot_file_sha256"],
            "assumptions":["Historical EMC values only; not current build",
                "Explicit checked-in policy IDs only; nested/common tags unresolved",
                "Vanilla stack caps assumed; nonvanilla singles; ore block and relic class inferred from explicit reviewed policy",
                "No gem variants or actual enchanted stacks; no live shop deployment"],
            "status_counts":dict(sorted(status.items())),
            "quoted_by_category":dict(sorted(by_category.items())),
            "quoted_total":sum(by_category.values()),"unresolved_tag_refs":unresolved,
            "absent_policy_ids":absent,"diamond_price_preview":diamond,"offers":audit}
    out.mkdir(parents=True,exist_ok=False)
    (out/"historical-shop-review.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps({k:data[k] for k in ("source_sha_label","captured_utc","registry_items",
        "positive_items","quoted_total","quoted_by_category","status_counts","diamond_price_preview")},indent=2))
    print("Absent explicit IDs:",len(absent),"Unresolved tag references:",len(unresolved))
    for row in audit:
        if row["status"] in ("quoted","gated_quote") and row["item"] in {
            "minecraft:deepslate_diamond_ore","minecraft:deepslate_iron_ore","minecraft:diamond",
            "minecraft:iron_ingot","minecraft:cooked_beef","artifacts:cloud_in_a_bottle","relics:chorus_staff"}:
            print("OFFER",json.dumps(row,sort_keys=True))
    return data

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,default=ARCHIVE)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    preview(a.archive,a.output_dir)
