#!/usr/bin/env python3
"""Read-only census of the Oracle Index SQLite registry export.
Observed recipe type and matching static ID are evidence, not proof of valuation.
No static recipe is executed or converted automatically.
"""
import argparse
from collections import Counter
import json
import sqlite3
from pathlib import Path

def report(path):
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        # Two linear scans avoid an expensive unindexed join on large exports.
        static_ids = {row[0] for row in db.execute(
            "SELECT registry_id FROM entries WHERE registry='recipe' AND evidence='static'")}
        counts, matches = Counter(), Counter()
        for recipe_id, kind in db.execute("""
            SELECT registry_id, COALESCE(json_extract(payload_json,'$.type.value'),'<unknown>')
            FROM entries WHERE registry='recipe' AND evidence='runtime'
        """):
            counts[kind] += 1
            matches[kind] += recipe_id in static_ids
        return [{"type": kind, "runtime_rows": counts[kind], "matching_static_id_rows": matches[kind]}
                for kind in sorted(counts)]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.registry), indent=2))

if __name__ == "__main__":
    main()
