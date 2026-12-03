#!/usr/bin/env python3
"""Compile registered, data-owned walkthrough chapters without rewriting unrelated chapters."""
from __future__ import annotations

import json
import hashlib
import math
import re
from pathlib import Path

try:
    from scripts.quest_text import quote_quest_text, validate_quest_locale
except ModuleNotFoundError:
    from quest_text import quote_quest_text, validate_quest_locale

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "manifest/quest_drafts/runtime"
QUESTS = ROOT / "config/ftbquests/quests"

ID_KEYS = ("quest_id", "task_id", "xp_reward_id", "item_reward_id", "command_reward_id")
ID_RE = re.compile(r"^[0-7][0-9A-F]{15}$")
LOCALE_KEY = re.compile(r"^\s*quest\.([0-9A-F]{16})\.(?:title|quest_desc):")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def replace_section(rows, additions, spec, runtime=False):
    CHAPTER = spec["chapter"]
    old = [q for q in rows if q["chapter"] == CHAPTER]
    require(len(old) in (spec["previous_runtime_count"] if runtime else spec["previous_authored_count"], spec["count"]), "Unexpected existing chapter section size")
    start = next((i for i, q in enumerate(rows) if q["chapter"] == CHAPTER), len(rows))
    return rows[:start] + additions + [q for q in rows[start:] if q["chapter"] != CHAPTER]


def source(spec):
    CHAPTER, slug, count = spec["chapter"], spec["slug"], spec["count"]
    data = read(SOURCE / (slug + "_runtime.json"))
    require(data["chapter"] == CHAPTER, "Runtime source chapter mismatch")
    quests = data["quests"]
    design = read(SOURCE.parent / (slug + ".json"))
    positions = design["presentation"]["positions"]
    require(len(quests) == len({q["key"] for q in quests}) == count, "Unexpected chapter lesson count")
    by_title = {q["title"]: q for q in quests}
    require(len(by_title) == count, "chapter title collision")
    require(len({tuple(q["position"]) for q in quests}) == count, "chapter coordinate collision")
    ids = [q[k] for q in quests for k in ID_KEYS if k in q]
    reserved = [x["id"] for x in data["reserved_item_reward_ids"]]
    require(len(set(ids + reserved)) == len(ids + reserved) and
            all(ID_RE.fullmatch(i) and int(i, 16) > 1 for i in ids + reserved),
            "Invalid or duplicate Chapter IDs, including reserved receipts")
    require({q["key"] for q in quests if "item" not in q["reward"]} == set(spec["xp_only_keys"]),
            "Only the explicitly deferred item rewards may be XP-only")
    require({q["key"] for q in quests if not q["depends"]} == {spec["entry_key"]}, "Disconnected chapter graph")
    task_ids = []
    item_refs = set()
    for q in quests:
        require(q["chapter"] == CHAPTER and q["optional"] and q["reward"]["xp"] > 0 and
                q["description"].strip(), f"Invalid authored lesson {q['key']}")
        require(q["position"] == positions[q["key"]]["position"] and q["icon"] == positions[q["key"]]["icon"],
                f"Presentation drift {q['key']}")
        if q["depends"]:
            p = by_title[q["depends"]]
            require(p["quest_id"] in q["teaching_parents"] and p["position"][0] < q["position"][0],
                    f"Non-forward primary dependency {q['key']}")
        reward, c = q["reward"], q["criterion"]
        item_refs.add(q["icon"])
        if "item" in reward:
            require("item_reward_id" in q and reward["count"] > 0, f"Invalid reward {q['key']}")
            item_refs.add(reward["item"])
        else:
            require("item_reward_id" not in q and set(reward) == {"xp"}, "Deferred reward must not emit an item")
        if c["type"] == "item":
            task_ids.append(c["id"])
            item_refs.add(c["id"])
        elif c["type"] == "item_any":
            require(len(c["ids"]) > 1 and len(c["ids"]) == len(set(c["ids"])) and c["count"] == 1,
                    f"Invalid item choice {q['key']}")
            expression = "ftbfiltersystem:or(" + "".join("ftbfiltersystem:item(" + i + ")" for i in c["ids"]) + ")"
            require(c["expression"] == expression, f"Choice expression drift {q['key']}")
            task_ids.extend(c["ids"])
            item_refs.update(c["ids"])
            item_refs.add("ftbfiltersystem:smart_filter")
        else:
            require(c["type"] in ("advancement", "checkmark"), f"Unknown task {q['key']}")
    require(len(task_ids) == len(set(task_ids)), "Duplicate chapter item objectives")
    require(not any(q["reward"].get("item") in task_ids for q in quests), "chapter reward/task collision")
    require(item_refs == set(data["all_item_references"]), "chapter item reference inventory drift")
    return data, positions


def render_images(spec, positions):
    """Render only explicitly packaged, source-owned decorative panels."""
    design = read(SOURCE.parent / (spec["slug"] + ".json"))
    panels = design["presentation"].get("art", {}).get("panels", [])
    records, bounds, seen = [], [], set()
    for panel in panels:
        if "resource" not in panel:
            continue
        resource = panel["resource"]
        require(re.fullmatch(r"tmm:textures/questpics/[a-z0-9_]+/[a-z0-9_.-]+\.png", resource)
                and resource not in seen, "Invalid or duplicate chapter image")
        seen.add(resource)
        path = ROOT / "kubejs/assets/tmm" / resource.removeprefix("tmm:")
        raw = path.read_bytes()
        require(raw.startswith(b"\x89PNG\r\n\x1a\n") and hashlib.sha256(raw).hexdigest() == panel["sha256"],
                "Missing or changed chapter artwork")
        require([int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big")] == panel["pixel_dimensions"],
                "Chapter artwork dimensions drift")
        x, y = panel["position"]
        w, h = panel["width"], panel["height"]
        require(all(math.isfinite(v) for v in (x, y, w, h)) and w > 0 and h > 0, "Invalid art bounds")
        def overlap(X, Y, W, H):
            return abs(x-X) < (w+W)/2 and abs(y-Y) < (h+H)/2
        for node in positions.values():
            require(not overlap(*node["position"], node["size"]+1, node["size"]+1), "Art overlaps quest node")
        require(not any(overlap(*b) for b in bounds), "Chapter art panels overlap")
        bounds.append((x, y, w, h))
        records.append(f'\t\t{{\n\t\t\timage: {quote(resource)}\n\t\t\tx: {x:.2f}d\n\t\t\ty: {y:.2f}d\n'
                       f'\t\t\twidth: {w:.4f}d\n\t\t\theight: {h:.4f}d\n\t\t\trotation: 0.0d\n\t\t}}')
    return "[\n" + ",\n".join(records) + "\n\t]" if records else "[ ]"


def projections(spec, data, positions):
    CHAPTER = spec["chapter"]
    quests = data["quests"]
    by_title = {q["title"]: q for q in quests}
    authored = []
    resolved = []
    loc = []
    blocks = []
    for q in quests:
        authored.append({k: q[k] for k in ("chapter", "title", "description", "criterion", "reward", "depends",
                                            "optional", "key", "position", "icon", "task_truth", "reward_status")})
        resolved.append({k: v for k, v in q.items() if k != "description"})
        qid = q["quest_id"]
        loc.extend((f"\tquest.{qid}.title: {quote_quest_text(q['title'])}",
                    f"\tquest.{qid}.quest_desc: [{quote_quest_text(q['description'])}]"))
        reward, c = q["reward"], q["criterion"]
        lines = ["\t\t{", f'\t\t\tid: {quote(qid)}', f'\t\t\ticon: {{ id: {quote(q["icon"])} }}']
        if q["depends"]:
            lines.append(f'\t\t\tdependencies: [{quote(by_title[q["depends"]]["quest_id"])}]')
        lines.append("\t\t\toptional: true")
        size = positions[q["key"]]["size"]
        if size != 1:
            lines.append(f"\t\t\tsize: {size:g}d")
        lines.extend(("\t\t\trewards: [",
                      f'\t\t\t\t{{ id: {quote(q["xp_reward_id"])}, type: "xp", xp: {reward["xp"]}, team_reward: false }}'))
        if "item" in reward:
            lines.append(f'\t\t\t\t{{ id: {quote(q["item_reward_id"])}, type: "item", item: {{ id: {quote(reward["item"])}, count: 1 }}, count: {reward["count"]}, team_reward: false }}')
        lines.extend(("\t\t\t]", "\t\t\ttasks: ["))
        if c["type"] == "item":
            task = f'type: "item", item: {{ id: {quote(c["id"])}, count: 1 }}, count: {c.get("count", 1)}L, consume_items: false'
        elif c["type"] == "item_any":
            task = f'type: "item", item: {{ id: "ftbfiltersystem:smart_filter", count: 1, components: {{ "ftbfiltersystem:filter": {quote(c["expression"])} }} }}, count: {c["count"]}L, consume_items: false'
        elif c["type"] == "advancement":
            task = f'type: "advancement", advancement: {quote(c["id"])}, criterion: ""'
        else:
            task = 'type: "checkmark"'
        x, y = q["position"]
        lines.extend((f'\t\t\t\t{{ id: {quote(q["task_id"])}, {task} }}', "\t\t\t]",
                      f"\t\t\tx: {x:.2f}d", f"\t\t\ty: {y:.2f}d", "\t\t}"))
        blocks.append("\n".join(lines))
    chapter = next(c for c in read(ROOT / "manifest/quest_chapters.json")["chapters"] if c["name"] == CHAPTER)
    header = ('{\n\tdefault_hide_dependency_lines: false\n\tdefault_quest_shape: "rsquare"\n\tfilename: "' + spec["slug"] + '"\n'
              f'\tgroup: {quote(chapter["group_id"])}\n\ticon: {{ id: {quote(spec["icon"])} }}\n\tid: {quote(chapter["chapter_id"])}\n'
              f'\timages: {render_images(spec, positions)}\n\torder_index: {chapter["order_index"]}\n\tprogression_mode: "flexible"\n\tquest_links: [ ]\n\tquests: [\n')
    snbt = header + "\n".join(blocks) + "\n\t]\n}\n"
    locale = "{\n" + "\n".join(loc) + "\n}\n"
    layout = [{"quest_id": q["quest_id"], "chapter": CHAPTER, "position": q["position"], "authored": True} for q in quests]
    validate_quest_locale(locale)
    return authored, resolved, layout, snbt, locale


def check_installed(spec):
    CHAPTER, slug = spec["chapter"], spec["slug"]
    data, positions = source(spec)
    authored, resolved, layout, snbt, locale = projections(spec, data, positions)
    for filename, key, expected in (("quest_content.json", "quests", authored),
                                    ("quest_content_resolved.json", "quests", resolved),
                                    ("quest_layouts.json", "positions", layout)):
        actual = read(ROOT / "manifest" / filename)[key]
        require([q for q in actual if q["chapter"] == CHAPTER] == expected, f"chapter projection drift: {filename}")
    for path, expected in ((QUESTS / "chapters" / (slug + ".snbt"), snbt),
                           (SOURCE / (slug + ".snbt"), snbt),
                           (SOURCE / (slug + "_locale.snbt"), locale)):
        require(path.read_text(encoding="utf-8") == expected, f"chapter generated source drift: {path.name}")
    ids = {q["quest_id"] for q in resolved}
    locale_rows = [l for l in (QUESTS / "lang/en_us.snbt").read_text(encoding="utf-8").splitlines()
                   if (m := LOCALE_KEY.match(l)) and m[1] in ids]
    require(locale_rows == locale.splitlines()[1:-1], "chapter live locale drift")
    print(f"PASS: {spec['count']} authored {CHAPTER} rows, stable projection and connected layout")


def apply(spec):
    CHAPTER, slug = spec["chapter"], spec["slug"]
    data, positions = source(spec)
    author_rows, resolved_rows, layout_rows, snbt, locale = projections(spec, data, positions)
    ap, rp, lp = [ROOT / "manifest" / f for f in ("quest_content.json", "quest_content_resolved.json", "quest_layouts.json")]
    author, resolved, layout = map(read, (ap, rp, lp))
    old = [q for q in resolved["quests"] if q["chapter"] == CHAPTER]
    new_by_id = {q["quest_id"]: q for q in resolved_rows}
    reserved = {x["id"] for x in data["reserved_item_reward_ids"]}
    require(len(old) in (spec["previous_authored_count"], spec["count"]), "Unexpected old chapter roster")
    placeholder_ids = set()
    if not old:
        chapter = next(c for c in read(ROOT / "manifest/quest_chapters.json")["chapters"]
                       if c["name"] == CHAPTER)
        legacy = (QUESTS / "chapters" / (slug + ".snbt")).read_text(encoding="utf-8")
        # Retain the original overview and its claim receipts on a one-placeholder migration.
        require(spec["previous_runtime_count"] == 1, "Unsupported placeholder migration")
        legacy_ids = set(re.findall(r'\bid: "([0-9A-F]{16})"', legacy)) - {chapter["chapter_id"]}
        placeholder = new_by_id.get(chapter["overview_quest_id"])
        require(placeholder is not None and placeholder["task_id"] == chapter["overview_task_id"],
                "Lost placeholder quest/task identity")
        # Identify the reward IDs by their actual legacy reward types, not just membership.
        legacy_xp = re.findall(r'\{\s*id: "([0-9A-F]{16})", type: "xp"', legacy)
        legacy_item = re.findall(r'\{\s*id: "([0-9A-F]{16})", type: "item"', legacy)
        require(legacy_xp == [placeholder["xp_reward_id"]] and len(legacy_item) == 1 and
                (legacy_item[0] == placeholder.get("item_reward_id") or legacy_item[0] in reserved),
                "Lost placeholder reward receipt")
        require(legacy_ids == {placeholder["quest_id"], placeholder["task_id"],
                               legacy_xp[0], legacy_item[0]} and legacy.count('type: "checkmark"') == 1,
                "Unsupported legacy placeholder shape")
        placeholder_ids.add(chapter["overview_quest_id"])
    for q in old:
        n = new_by_id.get(q["quest_id"])
        require(n is not None and n["task_id"] == q["task_id"] and n["xp_reward_id"] == q["xp_reward_id"],
                f"Lost legacy identity {q['quest_id']}")
        require(not q.get("item_reward_id") or q["item_reward_id"] == n.get("item_reward_id") or q["item_reward_id"] in reserved,
                f"Lost legacy item receipt {q['quest_id']}")
    other = [q for q in resolved["quests"] if q["chapter"] != CHAPTER]
    occupied = {q[k] for q in other for k in ID_KEYS if k in q}
    require(not occupied.intersection({q[k] for q in resolved_rows for k in ID_KEYS if k in q} | reserved),
            "Chapter IDs collide with another chapter")
    def items(q):
        c = q["criterion"]
        return [c["id"]] if c["type"] == "item" else c["ids"] if c["type"] == "item_any" else []
    chapter_tasks = {i for q in resolved_rows for i in items(q)}
    other_tasks = {i for q in other for i in items(q)}
    require(not chapter_tasks.intersection(other_tasks), "Chapter duplicates another chapter's item objective")
    require(not any(q["reward"].get("item") in chapter_tasks for q in other) and
            not any(q["reward"].get("item") in other_tasks for q in resolved_rows), "Cross-chapter reward shortcut")
    author["quests"] = replace_section(author["quests"], author_rows, spec)
    author["rules"][spec["rule_key"]] = spec["rule_text"]
    resolved["quests"] = replace_section(resolved["quests"], resolved_rows, spec)
    layout["positions"] = replace_section(layout["positions"], layout_rows, spec, runtime=True)
    layout["quest_count"] = len(layout["positions"])
    loc_path = QUESTS / "lang/en_us.snbt"
    prior = loc_path.read_text(encoding="utf-8").splitlines()
    old_ids = {q["quest_id"] for q in old} | placeholder_ids
    def is_old(line):
        m = LOCALE_KEY.match(line)
        return bool(m and m[1] in old_ids)
    require(sum(map(is_old, prior)) == 2 * len(old_ids), "Existing chapter locale entries missing")
    start = next(i for i, l in enumerate(prior) if is_old(l))
    merged_locale = "\n".join(prior[:start] + locale.splitlines()[1:-1] + [l for l in prior[start:] if not is_old(l)]) + "\n"
    validate_quest_locale(merged_locale)
    runtime = {QUESTS / "chapters" / (slug + ".snbt"): snbt, loc_path: merged_locale}
    outputs = {ap: dump(author), rp: dump(resolved), lp: dump(layout),
               SOURCE / (slug + ".snbt"): snbt, SOURCE / (slug + "_locale.snbt"): locale, **runtime}
    before = {path: path.read_bytes() if path.exists() else None for path in [*outputs, ROOT / "index.toml", ROOT / "pack.toml"]}
    try:
        for path, content in outputs.items():
            path.write_text(content, encoding="utf-8")
        # Existing reviewed source-authoring lock updater; no new pack membership or pins.
        try:
            from scripts.rebuild_quest_ui import update_packwiz
        except ModuleNotFoundError as exc:
            if exc.name != "scripts":
                raise
            from rebuild_quest_ui import update_packwiz
        update_packwiz(runtime)
        check_installed(spec)
    except Exception:
        for path, old_bytes in before.items():
            if old_bytes is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(old_bytes)
        raise


if __name__ == "__main__":
    import argparse
    from quest_chapter_registry import load_specs
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    spec = load_specs()[args.chapter]
    check_installed(spec) if args.check else apply(spec)
