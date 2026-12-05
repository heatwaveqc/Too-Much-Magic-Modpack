#!/usr/bin/env python3
"""Check selected Utilities release and frozen upstream worldgen audit, no game boot."""
import argparse
import json
from pathlib import Path
import re
import tomllib
import zipfile

from first_party_runtime import ROOT, selected, release_pins, fetch_release_jar

MOD = "tmm_safe_spawn"
PROVIDERS = {"mods/tectonic.pw.toml", "mods/lithostitched.pw.toml"}


def selection(root=ROOT):
    directory, mod, jar = next(row for row in selected(root) if row[1] == MOD)
    pin = release_pins(root).get(mod)
    if pin is None and directory == root / "compat/worldgen":
        return "legacy", directory, jar, pin
    if (pin and directory == root / "compat/tyr-utilities"
            and pin["repository"] == "heatwaveqc/Tyr-Utilities"):
        return "release", directory, jar, pin
    raise ValueError("Unreviewed Safe Spawn selection; no fallback to donor compilation")


def verify_receipt(root, pin):
    report = json.loads((root / "docs/qa/provider-refresh-20261204.json").read_text())
    receipt = report["first_party_release_receipts"][MOD]
    if any(receipt.get(k) != v for k, v in pin.items()) or receipt.get("immutable") is not True:
        raise ValueError("Utilities release receipt does not match selected pin")
    audit = receipt["worldgen_registry_audit"]
    if (audit.get("source_commit") != pin["source_commit"]
            or audit.get("run") != receipt.get("main_ci")
            or type(audit.get("run")) is not int or audit["run"] <= 0
            or audit.get("job") != "tectonic-registry-check"
            or audit.get("conclusion") != "success"):
        raise ValueError("Missing exact successful upstream registry audit")
    if set(audit["providers"]) != PROVIDERS:
        raise ValueError("Missing reviewed worldgen provider pins")
    for path, expected in audit["providers"].items():
        metadata = tomllib.loads((root / path).read_text())
        actual = {"filename": metadata["filename"],
                  "hash-format": metadata["download"]["hash-format"],
                  "hash": metadata["download"]["hash"]}
        if actual != expected or actual["hash-format"] != "sha512" or not re.fullmatch(r"[0-9a-f]{128}", actual["hash"]):
            raise ValueError("Worldgen provider changed since upstream audit: " + path)
    cave = audit["test_only_infinity_cave"]
    if (not re.fullmatch(r"infinity_cave-[A-Za-z0-9._+-]+[.]jar", cave["filename"])
            or not re.fullmatch(r"[0-9a-f]{128}", cave["sha512"])):
        raise ValueError("Missing Infinity Cave test-only audit pin")
    # This audit covered a test-only provider, not an installed pack mod.
    for path in (root / "mods").glob("*.pw.toml"):
        metadata = tomllib.loads(path.read_text())
        if metadata.get("filename", "").lower().startswith(("infinity_cave", "infinity-cave")):
            raise ValueError("Infinity Cave installed; require fresh runtime provider review")
    return audit["run"]


def verify_contents(jar):
    with zipfile.ZipFile(jar) as z:
        names = z.namelist()
        required = {"io/github/heatwaveqc/tmm/worldgen/SafeSpawnMod.class",
                    "io/github/heatwaveqc/tmm/worldgen/mixin/RestoreInfinityFluidPickerMixin.class",
                    "tmm_worldgen.mixins.json"}
        if any(names.count(p) != 1 for p in required):
            raise ValueError("Missing or duplicate Safe Spawn runtime content")
        if any(p.endswith(("AuditHarnessMod.class", "TectonicRegistryControl.class", ".jar")) for p in names):
            raise ValueError("Test harness or nested JAR in Utilities release")
        mixins = json.loads(z.read("tmm_worldgen.mixins.json"))
        metadata = tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
        if (mixins.get("required") is not True
                or "RestoreInfinityFluidPickerMixin" not in mixins.get("mixins", [])
                or [m.get("config") for m in metadata.get("mixins", [])].count("tmm_worldgen.mixins.json") != 1):
            raise ValueError("Native Infinity Cave picker mixin not activated")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("mode", "verify"))
    args = parser.parse_args()
    mode, directory, jar, pin = selection()
    if args.action == "mode":
        print(mode)
        return
    if mode != "release":
        raise ValueError("Expected an explicitly selected Utilities release")
    run = verify_receipt(ROOT, pin)
    fetch_release_jar(directory, MOD, jar, pin)
    verify_contents(jar)
    print(f"PASS: exact Utilities artifact and pack provider parity with upstream audit {run}; no game boot")


if __name__ == "__main__":
    main()
