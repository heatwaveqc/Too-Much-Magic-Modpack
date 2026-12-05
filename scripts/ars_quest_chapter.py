#!/usr/bin/env python3
"""Compatibility entry point for the registered Ars chapter compiler."""
try:
    from scripts import quest_chapter as compiler
    from scripts.quest_chapter_registry import load_specs
except ModuleNotFoundError:
    import quest_chapter as compiler
    from quest_chapter_registry import load_specs

def spec():
    return load_specs()["Ars Nouveau"]

def source():
    return compiler.source(spec())

def projections(data, positions):
    return compiler.projections(spec(), data, positions)

def check_installed():
    return compiler.check_installed(spec())

def apply():
    return compiler.apply(spec())

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check_installed() if args.check else apply()
