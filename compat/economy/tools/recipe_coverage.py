#!/usr/bin/env python3
"""Read-only census of the Oracle Index SQLite registry export.
Observed recipe type and matching static ID are evidence, not proof of valuation.
No static recipe is executed or converted automatically.
"""
import argparse
import json
import sqlite3
from pathlib import Path

def report(path):
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        rows = db.execute("""
            WITH runtime AS (
                SELECT registry_id, COALESCE(json_extract(payload_json,'$.type.value'),
                       '<unknown>') AS recipe_type
                FROM entries WHERE registry='recipe' AND evidence='runtime'
            ), static AS (
                SELECT DISTINCT registry_id FROM entries
                WHERE registry='recipe' AND evidence='static'
            )
            SELECT recipe_type, COUNT(*), COUNT(static.registry_id)
            FROM runtime LEFT JOIN static USING(registry_id)
            GROUP BY recipe_type ORDER BY recipe_type
        """).fetchall()
        return [{"type": kind, "runtime_rows": count, "matching_static_id_rows": matched}
                for kind, count, matched in rows]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.registry), indent=2))

if __name__ == "__main__":
    main()
