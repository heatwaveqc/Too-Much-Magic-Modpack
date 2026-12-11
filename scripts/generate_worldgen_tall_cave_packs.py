#!/usr/bin/env python3
"""Experimental tall cave composition; derive ephemeral packs from verified archives."""
import argparse
import copy
import json
import zipfile
from pathlib import Path
from generate_worldgen_router_pack import FIELDS, TARGET, make_settings, read_settings, verify
from run_worldgen_cave_control import FILE

LITHOSPHERE_SHA512 = "7dc6b4d03091c63dcaf238948120236c72c67167516ae0148c31d371e7d8776c6e62da5e6e8549397b20f78c39f8a4f4c77057eecf4bf135c1bf8da574b0444a"
DIMENSION = "data/minecraft/dimension_type/overworld.json"
UPPER = "data/minecraft/worldgen/noise_settings/overworld.json"

def generate(mods, lithosphere, output):
    infinity, tectonic = read_settings(mods)
    verify(lithosphere, LITHOSPHERE_SHA512)
    with zipfile.ZipFile(lithosphere) as jar:
        litho = json.loads(jar.read(UPPER))
        if any(n.startswith("overlay_1.21.5/") and n.endswith("/" + UPPER) for n in jar.namelist()):
            raise ValueError("unreviewed active Lithosphere noise root")
    with zipfile.ZipFile(mods / FILE) as jar:
        dimension = json.loads(jar.read("resourcepacks/infinity_cave/" + DIMENSION))
    # Reuse the established exact-cell, root and surface-rule review. The
    # Lithosphere-specific spawn target is deliberately retained for the upper
    # terrain; all other unexpected differences still fail the old guard.
    if litho["noise"] != {"min_y": -64, "height": 576, "size_horizontal": 1, "size_vertical": 2}:
        raise ValueError("unreviewed Lithosphere noise bounds")
    if set(litho["noise_router"]) != FIELDS:
        raise ValueError("unreviewed Lithosphere router fields")
    normalized = copy.deepcopy(litho)
    normalized["noise"]["height"] = 384
    normalized["noise_router"]["preliminary_surface_level"] = None  # ignored by 1.21.1 splice
    normalized["spawn_target"] = infinity["spawn_target"]
    combined = {
        "tectonic-caves": make_settings(infinity, tectonic),
        "lithosphere-caves": make_settings(infinity, normalized),
    }
    combined["lithosphere-caves"]["spawn_target"] = litho["spawn_target"]
    dimension["height"] = dimension["logical_height"] = 640
    for name, settings in combined.items():
        settings["noise"]["height"] = 640
        pack = output / name / "tmm-tall-cave-router"
        pack.mkdir(parents=True, exist_ok=False)
        files = {
            "pack.mcmeta": {"pack": {"pack_format": 48, "description": "Experimental tall cave router"}},
            TARGET: settings,
            DIMENSION: dimension,
        }
        for key, value in files.items():
            path = pack / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
        print(f"TALL_CAVE_CANDIDATE {name} min_y=-128 height=640")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mods", type=Path, required=True)
    parser.add_argument("--lithosphere", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    generate(args.mods, args.lithosphere, args.output)
