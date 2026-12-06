#!/usr/bin/env python3
"""Populate a REVIEW-ONLY offer list from the real archived Thanksgiving EMC census.

Never fabricate a schema-2 shop snapshot or resolve unobserved runtime tags.
The review artifact now includes an owner-approved provisional stock proposal;
explicit source IDs only, historical assumptions labeled, no live config write.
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

def provisional_candidate(facts, values, policy, template):
    """Owner-approved partial stock; never write to the live config.

    The Thanksgiving archive predates the 100x runtime denomination. Require
    its 64-EMC coin as unit evidence before using historical mapped values.
    Fixed relic valuation and pre-approved existing stock are independent.
    No fabricated schema-2 facts, nested tag expansion or component variants.
    """
    if policy["coin_emc"] != 16 or policy["penny_emc"] != 1:
        raise ValueError("Provisional rollout requires the approved 16/1 base policy")
    historical_units_verified = values.get("tmm:coin") == 64
    provisional_values = dict(values) if historical_units_verified else {}
    for item, row in facts.items():
        if row.get("relic_template"):
            provisional_values[item] = 1024  # approved fresh template base EMC
    generated, audit = generate(facts, provisional_values, policy, template)
    # Do not infer scroll registry or EMC evidence from an archive that
    # predates scrolls. Carry forward the already-approved fixed tab exactly;
    # current registry/EMC/Replication acceptance remains independently required.
    legacy = {t["uuid"]: t for t in template["tabs"]}
    new_tabs = []
    generated_keys = set()
    old_entries = {(e["type"], e["item"]["item"]): e
                   for t in template["tabs"] for e in t["entries"]}
    for tab in generated["tabs"]:
        if tab["uuid"] in ("tmm-curious-scrolls", "tmm-currency"):
            continue
        entries = []
        for entry in tab["entries"]:
            key = (entry["type"], entry["item"]["item"])
            if key in generated_keys:
                raise ValueError("Duplicate provisional offer: " + str(key))
            generated_keys.add(key)
            # Keep established offer identity when replacing an old quote.
            entries.append({**entry, "uuid": old_entries.get(key, entry)["uuid"]})
        new_tabs.append({**tab, "entries": entries})
    held = []
    preserved = []
    decisions = {(r["direction"], r["item"]): r for r in audit}
    forbidden = {"excluded", "market_only", "progression_excluded",
                 "raw_metal_excluded", "not_ore_block", "component_review",
                 "acquisition_review", "ambiguous_dimension",
                 "duplicate_ore_variant"}
    for tab in template["tabs"]:
        if tab["uuid"] in ("tmm-curious-scrolls", "tmm-currency"):
            continue
        keep = []
        for entry in tab["entries"]:
            key = (entry["type"], entry["item"]["item"])
            if key in generated_keys:
                continue
            # Legacy ores/artifacts must satisfy the now-approved deduplication
            # and thematic gates; don't reintroduce them as fallback stock.
            decision = decisions.get(key, {})
            reason = decision.get("status")
            # A reviewed preferred ore already sold by the pack can retain
            # its existing approved price when historical EMC is missing.
            # No alternate ore family, raw metal or unverified gate fallback.
            preferred_ore = (tab["uuid"] == "tmm-ores"
                             and decision.get("category") == "ores"
                             and decision.get("ore_family")
                             and decision.get("dimension") in policy["dimensions"]
                             and reason in ("missing_emc", "no_valid_lot"))
            if preferred_ore:
                dimension = decision["dimension"]
                stage = policy["dimensions"][dimension]
                entry = dict(entry)
                entry.pop("requiredStages", None)
                entry.pop("requiredStageDescriptions", None)
                if stage:
                    entry["requiredStages"] = [stage]
                    entry["requiredStageDescriptions"] = [policy["dimension_labels"][dimension]]
            if (tab["uuid"] == "tmm-artifacts"
                    or (tab["uuid"] == "tmm-ores" and not preferred_ore)
                    or reason in forbidden):
                held.append({"item": key[1], "direction": key[0],
                             "reason": reason or "legacy_ore_or_template_review"})
                continue
            keep.append(entry)
            generated_keys.add(key)
            preserved.append({"item": key[1], "direction": key[0],
                              "price": entry["price"], "count": entry["item"]["count"]})
        if keep:
            new_tabs.append({**tab, "entries": keep})
    for key in ("tmm-curious-scrolls", "tmm-currency"):
        if key not in legacy:
            raise ValueError("Missing approved fixed tab: " + key)
        new_tabs.append(legacy[key])
    candidate = {**template, "tabs": new_tabs}
    ids = [e["uuid"] for t in new_tabs for e in t["entries"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate provisional offer UUID")
    return candidate, {
        "historical_unit_anchor_verified": historical_units_verified,
        "historical_coin_emc": values.get("tmm:coin"),
        "fixed_relic_template_emc": 1024,
        "legacy_preserved": preserved,
        "legacy_held": held,
        "generated_quote_count": sum(r["status"] in ("quoted", "gated_quote") for r in audit),
        "offer_count": len(ids),
        "tabs": {t["name"]: len(t["entries"]) for t in new_tabs},
        "offers": audit,
        "remaining_gates": ["Verify current provider/registry and Packwiz lock parity",
            "Verify scroll ownership and non-transmutability in the new product pair",
            "Recalibrate historical prices after the next authorized census",
            "Native gem variants remain held until exact component codec evidence",
            "Diamond rotation is opt-in and requires native runtime valuation",
            "Review active catalogue/quest parity before installing"]
    }


def preview(archive, out):
    with tempfile.TemporaryDirectory() as d:
        snapshot = Path(d)
        for name in ("items","emc","status","metadata"):
            (snapshot / (name+".json")).write_bytes(gzip.decompress((archive/(name+".json.gz")).read_bytes()))
        report = validate(snapshot)
        registry = items(snapshot/"items.json")
        values = emc_values(snapshot/"emc.json")
    policy = json.loads(POLICY.read_text())
    catalog = json.loads((ROOT/"manifest/quest_shop_catalog.json").read_text())
    receipt = catalog.get("provisional_receipt")
    template_path = ROOT / (receipt["legacy_template"] if receipt else "config/qshop/shops/tmm.json")
    template = json.loads(template_path.read_text())
    facts, unresolved, absent = explicit_policy_facts(registry)
    candidate, audit = generate(facts, values, policy, template)
    # Historical review remains distinct from the provisional stock proposal.
    provisional, rollout = provisional_candidate(facts, values, policy, template)
    if receipt:
        import hashlib
        expected = (json.dumps(provisional, indent=2) + "\n").encode()
        installed = (ROOT/"config/qshop/shops/tmm.json").read_bytes()
        if expected != installed or hashlib.sha256(expected).hexdigest() != receipt["shop_sha256"]:
            raise ValueError("Active provisional shop is not the reviewed deterministic historical candidate")
        if rollout["offer_count"] != receipt["offer_count"]:
            raise ValueError("Provisional offer count mismatch")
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
            "absent_policy_ids":absent,"diamond_price_preview":diamond,"offers":audit,
            "provisional_rollout":rollout,"provisional_shop_candidate":provisional}
    out.mkdir(parents=True,exist_ok=False)
    (out/"historical-shop-review.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps({k:data[k] for k in ("source_sha_label","captured_utc","registry_items",
        "positive_items","quoted_total","quoted_by_category","status_counts","diamond_price_preview")},indent=2))
    print("Absent explicit IDs:",len(absent),"Unresolved tag references:",len(unresolved))
    print("PROVISIONAL_ROLLOUT",json.dumps({k:v for k,v in rollout.items() if k not in ("offers","legacy_preserved","legacy_held")},sort_keys=True))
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
