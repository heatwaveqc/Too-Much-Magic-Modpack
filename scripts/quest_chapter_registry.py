"""Discover chapter-owned, reviewed walkthrough descriptors. Unregistered drafts stay inert."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load_specs(root=ROOT):
    chapters = {c["name"]: c for c in json.loads((root / "manifest/quest_chapters.json").read_text(encoding="utf-8"))["chapters"]}
    specs = {}
    for path in sorted((root / "manifest/quest_drafts/runtime").glob("*.chapter.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        name, slug = spec["chapter"], spec["slug"]
        if (spec["schema_version"] != 1 or name not in chapters or name in specs
                or not re.fullmatch(r"[a-z0-9_]+", slug)
                or path.name != slug + ".chapter.json"
                or chapters[name]["filename"] != slug + ".snbt"):
            raise ValueError(f"Invalid or duplicate chapter registration: {path.name}")
        if (type(spec["count"]) is not int or spec["count"] < 1
                or type(spec["previous_authored_count"]) is not int or spec["previous_authored_count"] < 0
                or type(spec["previous_runtime_count"]) is not int or spec["previous_runtime_count"] < 1
                or spec["previous_authored_count"] not in (0, spec["previous_runtime_count"])
                or (spec["previous_authored_count"] == 0 and spec["previous_runtime_count"] != 1)
                or len(set(spec["xp_only_keys"])) != len(spec["xp_only_keys"])):
            raise ValueError(f"Invalid chapter counts or reward exceptions: {path.name}")
        specs[name] = spec
    return specs
