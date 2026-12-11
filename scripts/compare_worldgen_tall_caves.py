#!/usr/bin/env python3
"""Compare independent native cave-provider control with two tall candidates."""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

KEY = ("seed", "x", "y", "z", "field")

def read(path, fields, value):
    result = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k] for k in fields)
            if key in result:
                raise ValueError(f"duplicate native sample {key}: {path.name}")
            result[key] = row[value]
    if not result:
        raise ValueError(f"empty sample set: {path.name}")
    return result

def compare(root):
    baseline = read(root / "cave-density-infinity.csv", KEY, "value")
    baseline_biomes = read(root / "cave-biomes-infinity.csv", KEY[:-1], "biome")
    report = {}
    for mode in ("tectonic-caves", "lithosphere-caves"):
        candidate = read(root / f"cave-density-{mode}.csv", KEY, "value")
        biomes = read(root / f"cave-biomes-{mode}.csv", KEY[:-1], "biome")
        if candidate.keys() != baseline.keys() or biomes.keys() != baseline_biomes.keys():
            raise ValueError(f"unmatched native sample keys: {mode}")
        changes = Counter()
        max_delta = {}
        signs = 0
        for key, raw in baseline.items():
            a, b = float(raw), float(candidate[key])
            if not math.isfinite(a) or not math.isfinite(b):
                raise ValueError(f"nonfinite native sample: {key}")
            field = key[-1]
            delta = abs(a-b)
            if delta > 1e-8:
                changes[field] += 1
                max_delta[field] = max(max_delta.get(field,0),delta)
            if field == "finalDensity" and (a > 0) != (b > 0):
                signs += 1
        report[mode] = {
            "samples": len(baseline), "changed_fields": dict(changes),
            "max_absolute_delta": max_delta,
            "final_density_sign_changes": signs,
            "biome_sample_changes": sum(biomes[k]!=v for k,v in baseline_biomes.items()),
            "baseline_biome_counts": dict(Counter(baseline_biomes.values())),
            "candidate_biome_counts": dict(Counter(biomes.values())),
            "deep_density_parity": not changes,
        }
    (root / "tall-cave-comparison.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for mode, result in report.items():
        print(f"TALL_CAVE_COMPARE {mode} density_parity={result['deep_density_parity']} "
              f"changed={sum(result['changed_fields'].values())}/{result['samples']} "
              f"sign_changes={result['final_density_sign_changes']} biome_changes={result['biome_sample_changes']}")
    # A changed cave router is a finding, not a compatibility pass. Retain the
    # full bounded report as the diagnostic artifact even on failure.
    return 0 if all(r["deep_density_parity"] and not r["biome_sample_changes"] for r in report.values()) else 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report",type=Path)
    raise SystemExit(compare(parser.parse_args().report))
