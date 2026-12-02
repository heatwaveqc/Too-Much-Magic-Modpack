#!/usr/bin/env python3
"""Build and verify the explicitly selected first-party modules, never arbitrary JARs."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib
import tempfile
import sys
import zipfile
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest/first-party-runtime.json"

def release_pins(root=ROOT):
    """Immutable approved upstream release inputs, keyed by native mod ID."""
    rows = json.loads((root / "manifest/first-party-runtime.json").read_text())["modules"]
    pins = {}
    for row in rows:
        if "release" not in row:
            continue
        pin = row["release"]
        mod = row["mod_id"]
        if (not isinstance(pin, dict)
                or set(pin) != {"repository", "tag", "source_commit", "filename", "sha256", "size"}
                or not all(isinstance(pin[k], str) for k in ("repository", "tag", "source_commit", "filename", "sha256"))
                or not re.fullmatch(r"heatwaveqc/[A-Za-z0-9][A-Za-z0-9._-]*", pin["repository"])
                or not re.fullmatch(r"v[A-Za-z0-9][A-Za-z0-9._-]*", pin["tag"])
                or not re.fullmatch(r"[0-9a-f]{40}", pin["source_commit"])
                or not re.fullmatch(r"[0-9a-f]{64}", pin["sha256"])
                or type(pin["size"]) is not int or not 0 < pin["size"] <= 128 * 1024 * 1024
                or mod in pins):
            raise ValueError("Invalid or duplicate first-party release pin: " + mod)
        pins[mod] = pin
    return pins

def verify_release_jar(jar, pin):
    if (jar.name != pin["filename"] or not jar.is_file()
            or jar.stat().st_size != pin["size"]
            or hashlib.sha256(jar.read_bytes()).hexdigest() != pin["sha256"]):
        raise ValueError("Pinned upstream release JAR identity mismatch: " + str(jar))

def fetch_release_jar(directory, mod, jar, pin):
    """Fetch only one reviewed first-party release; never build retired sources."""
    url = ("https://github.com/" + pin["repository"] + "/releases/download/"
           + pin["tag"] + "/" + pin["filename"])
    jar.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pinned-release-", dir=jar.parent) as temp:
        staged = Path(temp) / jar.name
        with urlopen(Request(url, headers={"User-Agent": "TMM-first-party-runtime"}), timeout=90) as response:
            staged.write_bytes(response.read(pin["size"] + 1))
        verify_release_jar(staged, pin)
        validate_jar(staged, mod)
        validate_jar_license(directory, staged)
        os.replace(staged, jar)
    print("Verified upstream release: " + pin["repository"] + "@" + pin["tag"] + " " + pin["sha256"])

def selected(root=ROOT):
    data = json.loads((root / "manifest/first-party-runtime.json").read_text())
    if data.get("schema") != 1 or not data.get("modules"):
        raise ValueError("Missing runtime module selection")
    pins = release_pins(root)
    ids, dirs, result = set(), set(), []
    for row in data["modules"]:
        d, mod = row["directory"], row["mod_id"]
        if not re.fullmatch(r"compat/[a-z0-9-]+", d) or not re.fullmatch(r"[a-z][a-z0-9_]+", mod):
            raise ValueError("Unsafe module path or mod ID")
        if mod in ids or d in dirs or mod in {"tmm_monk", "tmm_mxp", "tmm_transformations"}:
            raise ValueError("Duplicate or retired module")
        ids.add(mod); dirs.add(d)
        directory = root / d
        props = dict(line.split("=", 1) for line in (directory / "gradle.properties").read_text().splitlines()
                     if "=" in line and not line.startswith("#"))
        if props.get("mod_id") != mod or not re.fullmatch(r"[a-zA-Z0-9._-]+", props.get("mod_version", "")):
            raise ValueError("Unexpected module metadata: " + d)
        jar = directory / "build/libs" / (mod + "-" + props["mod_version"] + ".jar")
        if mod in pins:
            if pins[mod]["filename"] != jar.name or pins[mod]["tag"] != "v" + props["mod_version"]:
                raise ValueError("Release pin diverges from module metadata: " + mod)
            if (directory / "src").exists() or (directory / "build.gradle").exists():
                raise ValueError("External release still has local build sources: " + mod)
        result.append((directory, mod, jar))
    return result

def validate_jar(jar, mod):
    if not jar.is_file():
        raise ValueError("Missing selected runtime JAR: " + str(jar))
    with zipfile.ZipFile(jar) as z:
        metadata = tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
        if [m["modId"] for m in metadata.get("mods", [])] != [mod]:
            raise ValueError("Wrong or duplicate declared mod IDs in " + jar.name)

def expected_license(directory):
    return "GPL-3.0-only" if directory.name == "traders-vengeance" else "MIT"

CALIBERARMS_MANIFEST = "META-INF/traders_vengeance/caliberarms/provenance.json"
CALIBERARMS_JAR_SHA256 = "88068f10a62af5af35b2e8256137cb5160ea5eb2cc8f42644a0fa42722931f90"

def caliberarms_asset_paths(directory):
    """The donor model, audio and separate MIT/CC0 notices must ship together."""
    root = directory / "src/main/resources"
    manifest = json.loads((root / CALIBERARMS_MANIFEST).read_text(encoding="utf-8"))
    expected_paths = {
        "META-INF/traders_vengeance/caliberarms/LICENSE.txt",
        "META-INF/traders_vengeance/caliberarms/CREDITS.md",
        "assets/traders_vengeance/models/item/npc_pistol.json",
        "assets/traders_vengeance/textures/item/gun/m1911.png",
        "assets/traders_vengeance/sounds.json",
        *(f"assets/traders_vengeance/sounds/guns/m1911/fire_{i}.ogg" for i in (1, 2)),
        *(f"assets/traders_vengeance/sounds/reload/pistol/{action}_{i}.ogg"
          for action, count in (("mag_in", 2), ("mag_out", 2), ("slide", 4))
          for i in range(1, count + 1)),
    }
    files = manifest.get("files", {})
    adapted = manifest.get("adapted_files", {})
    if (manifest.get("jar_sha256") != CALIBERARMS_JAR_SHA256
            or set(files) != expected_paths or not set(adapted) <= expected_paths):
        raise ValueError("Unreviewed Caliber Arms donor manifest")
    for path, source_hash in files.items():
        record = adapted.get(path)
        if record is not None and record.get("source_sha256") != source_hash:
            raise ValueError("Caliber Arms donor provenance mismatch: " + path)
        expected_hash = record["packaged_sha256"] if record else source_hash
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected_hash:
            raise ValueError("Caliber Arms packaged asset hash mismatch: " + path)
    return sorted(expected_paths | {CALIBERARMS_MANIFEST})

def validate_caliberarms_assets(directory, z):
    root = directory / "src/main/resources"
    for name in caliberarms_asset_paths(directory):
        if z.namelist().count(name) != 1 or z.read(name) != (root / name).read_bytes():
            raise ValueError("Missing, duplicate or inconsistent Caliber Arms resource: " + name)

MINIGUN_AUDIO_BLOBS = {
    "assets/traders_vengeance/sounds/minigun/minigun.ogg": "20b0041019891539b9df3473df7ab1c40ca93ec1",
    "assets/traders_vengeance/sounds/minigun/minigun_stop.ogg": "b81e9252251729ff50736258e07974b25afaf019",
    "assets/traders_vengeance/sounds/minigun/minigun_spinup.ogg": "aebb1dd5ffc561193f57e4ccfa0b07933659b3ed",
}

def validate_minigun_audio(directory, z):
    for name, expected in MINIGUN_AUDIO_BLOBS.items():
        data = (directory / "src/main/resources" / name).read_bytes()
        blob = hashlib.sha1(f"blob {len(data)}".encode() + bytes(1) + data).hexdigest()
        if blob != expected or z.namelist().count(name) != 1 or z.read(name) != data:
            raise ValueError("Missing or modified audited minigun recording: " + name)
    if any(name.endswith("/hud_init.ogg") for name in z.namelist()):
        raise ValueError("Uncleared third-party HUD audio must not be packaged")

def validate_jar_license(directory, jar):
    """Require the approved module-specific license and exact bundled notices."""
    expected_id = expected_license(directory)
    props = dict(line.split("=", 1) for line in (directory / "gradle.properties").read_text().splitlines()
                 if "=" in line and not line.startswith("#"))
    if props.get("mod_license") != expected_id:
        raise ValueError("Unexpected module license: " + str(directory))
    with zipfile.ZipFile(jar) as z:
        metadata = tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
        if metadata.get("license") != expected_id:
            raise ValueError("First-party JAR must declare " + expected_id + ": " + jar.name)
        economy = directory.name == "economy"
        prefix = "META-INF/" if economy else ""
        names = ("LICENSE", "THIRD_PARTY_NOTICES.md")
        if economy:
            names += ("ASSET-CREDITS.md", "BOTANIA-ASSET-LICENSE.md")
        for name in names:
            entry = prefix + name
            if z.namelist().count(entry) != 1:
                raise ValueError("Missing or duplicate " + name + " in " + jar.name)
            expected = (directory / name).read_bytes()
            if not expected or z.read(entry) != expected:
                raise ValueError("Missing or inconsistent notice " + name + " in " + jar.name)
        license_text = z.read(prefix + "LICENSE").decode()
        markers = (("MIT License", "Copyright (c)", "Permission is hereby granted",
                    "The above copyright notice", 'THE SOFTWARE IS PROVIDED "AS IS"', "SOFTWARE.")
                   if expected_id == "MIT" else
                   ("GNU GENERAL PUBLIC LICENSE", "Version 3", "TERMS AND CONDITIONS",
                    "Corresponding Source", "END OF TERMS AND CONDITIONS"))
        for required in markers:
            if required not in license_text:
                raise ValueError("Incomplete " + expected_id + " license in " + jar.name)
        if directory.name == "traders-vengeance":
            validate_caliberarms_assets(directory, z)
            validate_minigun_audio(directory, z)

def verify_trader_irons_pin(jar, root=ROOT):
    """Fail before server boot if packaged Trader dependency disagrees with the exact Iron's pin.

    The native loader reports 1.21.1-3.16.3, NOT the marketing version 3.16.3.
    An intentional Iron's upgrade must review the native ABI and update the exact range.
    """
    pin = tomllib.loads((root / "mods/irons-spells-n-spellbooks.pw.toml").read_text())
    match = re.fullmatch(r"irons_spellbooks-(1[.]21[.]1-[0-9]+[.][0-9]+[.][0-9]+)[.]jar", pin["filename"])
    if not match:
        raise ValueError("Unreviewed Iron's pinned filename: " + pin["filename"])
    expected = "[" + match.group(1) + "]"
    with zipfile.ZipFile(jar) as z:
        metadata = tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
    rows = [d for d in metadata.get("dependencies", {}).get("traders_vengeance", [])
            if d.get("modId") == "irons_spellbooks"]
    if len(rows) != 1 or rows[0].get("versionRange") != expected or rows[0].get("type") != "required" or rows[0].get("ordering") != "AFTER" or rows[0].get("side") != "BOTH":
        raise ValueError("Trader's Vengeance Iron's dependency must be required, BOTH, AFTER, exact native pinned range " + expected)
    print("PASS: compiled Trader's Vengeance requires exact native Iron's version " + expected)

def verify_packaging_inputs(addons, root=ROOT):
    expected = {jar.name: (directory, mod) for directory, mod, jar in selected(root)}
    pins = release_pins(root)
    if len(addons) != len(expected) or {p.name for p in addons} != set(expected):
        raise ValueError("Missing, extra or duplicate first-party runtime JAR selection")
    for jar in addons:
        directory, mod = expected[jar.name]
        validate_jar(jar, mod)
        validate_jar_license(directory, jar)
        if mod in pins:
            verify_release_jar(jar, pins[mod])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["build", "paths", "verify-smoke"])
    p.add_argument("--mods-dir", type=Path)
    args = p.parse_args()
    rows = selected()
    pins = release_pins()
    if args.action == "build":
        # All provider archives are first verified against their selected
        # Packwiz hashes. Keep them until *all* first-party JARs are built, so
        # one common gate can inspect every compiled dependency declaration.
        with tempfile.TemporaryDirectory(prefix="tmm-firstparty-closure-") as temp:
            mods = Path(temp) / "verified-mods"
            for directory, mod, jar in rows:
                if mod in pins:
                    fetch_release_jar(directory, mod, jar, pins[mod])
                elif mod == "tmm_economy":
                    subprocess.run([sys.executable, "-m", "unittest", "discover",
                                    "-s", str(directory / "tools"),
                                    "-p", "test_verify_client_dependency_closure.py", "-v"],
                                   cwd=ROOT, check=True)
                    subprocess.run([sys.executable,
                                    str(directory / "tools/fetch_compile_classpath.py"),
                                    str(mods)], cwd=ROOT, check=True)
                    subprocess.run(["gradle", "--no-daemon",
                                    f"-PtmmCompileModsDir={mods}", "clean", "build"],
                                   cwd=directory, check=True)
                    # Retain the focused Jade ABI/metadata test as a stricter
                    # subsystem-specific guard in addition to shared closure.
                    subprocess.run([sys.executable,
                                    str(directory / "tools/verify_client_dependency_closure.py"),
                                    "--module-jar", str(jar),
                                    "--provider-jar", str(mods / "Jade-1.21.1-NeoForge-15.10.6.jar"),
                                    "--pin", str(ROOT / "mods/jade.pw.toml")],
                                   cwd=ROOT, check=True)
                else:
                    subprocess.run(["gradle", "--no-daemon", "clean", "build"],
                                   cwd=directory, check=True)
                validate_jar(jar, mod)
                validate_jar_license(directory, jar)
                if mod == "traders_vengeance":
                    verify_trader_irons_pin(jar)

            # Source tests alone cannot prove loader acceptance. Verify each
            # compiled module against the real native versions in the pinned,
            # hash-verified provider JARs *before* any authorized full smoke.
            subprocess.run([sys.executable, "-m", "unittest", "discover",
                            "-s", str(ROOT / "tests"),
                            "-p", "test_first_party_dependency_closure.py", "-v"],
                           cwd=ROOT, check=True)
            pairs = Path(temp) / "native-dependencies.tsv"
            subprocess.run([sys.executable,
                            str(ROOT / "scripts/verify_first_party_dependency_closure.py"),
                            "--providers-dir", str(mods), "--pairs-out", str(pairs)],
                           cwd=ROOT, check=True)
            environment = dict(os.environ, TMM_DEPENDENCY_PAIRS=str(pairs))
            subprocess.run(["gradle", "--no-daemon", "-p",
                            str(ROOT / "tools/dependency-closure"), "run"],
                           cwd=ROOT, env=environment, check=True)
    elif args.action == "paths":
        paths = [jar for _, _, jar in rows]
        verify_packaging_inputs(paths)
        print(os.pathsep.join(str(p) for p in paths))
    else:
        if args.mods_dir is None:
            p.error("--mods-dir required")
        expected = {jar.name for _, _, jar in rows}
        actual = {j.name for j in args.mods_dir.glob("*.jar") if j.name.startswith("tmm_") or j.name.startswith(("traders_vengeance-", "traders_vengence-")) or j.name in expected}
        if actual != expected:
            raise ValueError(f"Smoke custom JAR mismatch: missing={expected-actual}, extra={actual-expected}")
        for directory, mod, jar in rows:
            dest = args.mods_dir / jar.name
            validate_jar(dest, mod)
            validate_jar_license(directory, dest)
            if mod in pins:
                verify_release_jar(jar, pins[mod])
                verify_release_jar(dest, pins[mod])
            if hashlib.sha256(jar.read_bytes()).digest() != hashlib.sha256(dest.read_bytes()).digest():
                raise ValueError("Smoke JAR bytes differ: " + jar.name)
        print("Verified exact selected runtime JARs: " + ", ".join(sorted(expected)))

if __name__ == "__main__":
    main()
