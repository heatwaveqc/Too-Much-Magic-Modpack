import hashlib
import io
import zipfile
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_qa_inventory import inventory, target_report, for_side, verify_directory, verify_unique_native_ids


def jar_bytes(mid=None, nested=False):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as jar:
        if mid:
            jar.writestr(zipfile.ZipInfo("META-INF/neoforge.mods.toml"), f'[[mods]]\nmodId="{mid}"\nversion="1"\n')
        else:
            jar.writestr(zipfile.ZipInfo("META-INF/MANIFEST.MF"), "Manifest-Version: 1.0\n")
        if nested:
            jar.writestr(zipfile.ZipInfo("META-INF/jarjar/library.jar"), jar_bytes("nested_library"))
    return buffer.getvalue()


class InventoryTest(unittest.TestCase):
    def test_reviewed_assembly_pins_match_current_pack_without_downloads(self):
        from pin_next_test_mods import DRAGON_FILE_ID, verify_existing_pins
        root = Path(__file__).resolve().parents[1]
        verify_existing_pins(root)
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            (fixture / "mods").mkdir()
            for mod_id in ("dragon-survival", "comforts", "colorful-hearts"):
                name = f"mods/{mod_id}.pw.toml"
                (fixture / name).write_bytes((root / name).read_bytes())
            dragon = fixture / "mods/dragon-survival.pw.toml"
            dragon.write_text(dragon.read_text().replace(
                f"file-id = {DRAGON_FILE_ID}", f"file-id = {DRAGON_FILE_ID + 1}"))
            with self.assertRaisesRegex(ValueError, "Dragon Survival assembly pin differs"):
                verify_existing_pins(fixture)

    def test_native_duplicate_even_with_different_filenames(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            a, b = root / "old.jar", root / "new.jar"
            a.write_bytes(jar_bytes("same"))
            b.write_bytes(jar_bytes("same"))
            with self.assertRaisesRegex(ValueError, "Duplicate native mod provider same"):
                verify_unique_native_ids([a, b])

    def test_dual_metadata_prefers_neoforge_like_actual_aquaculture_delight(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "aquaculturedelight-1.2.0-neoforge-1.21.1.jar"
            with zipfile.ZipFile(path, "w") as jar:
                jar.writestr("META-INF/neoforge.mods.toml",
                             '[[mods]]\nmodId="aquaculturedelight"\nversion="1.2.0"\n')
                jar.writestr("META-INF/mods.toml",
                             '[[mods]]\nmodId="aquaculturedelight"\nversion="1.1.0"\n')
            result = verify_unique_native_ids([path])
            self.assertEqual(result["native_ids"], {"aquaculturedelight": path.name})
            self.assertEqual(result["dual_metadata_neoforge_selected"], [path.name])
            other = Path(directory) / "different-name.jar"
            other.write_bytes(jar_bytes("aquaculturedelight"))
            with self.assertRaisesRegex(ValueError, "Duplicate native mod provider aquaculturedelight"):
                verify_unique_native_ids([path, other])

    def test_inactive_legacy_ids_do_not_create_phantom_neoforge_collisions(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "dual.jar", Path(directory) / "other.jar"
            with zipfile.ZipFile(a, "w") as jar:
                jar.writestr("META-INF/neoforge.mods.toml", '[[mods]]\nmodId="active"\n')
                jar.writestr("META-INF/mods.toml", '[[mods]]\nmodId="other"\n')
            b.write_bytes(jar_bytes("other"))
            self.assertEqual(verify_unique_native_ids([a, b])["native_ids"],
                             {"active": a.name, "other": b.name})

    def test_invalid_active_descriptor_never_falls_back_to_legacy(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.jar"
            with zipfile.ZipFile(path, "w") as jar:
                jar.writestr("META-INF/neoforge.mods.toml", 'not valid toml')
                jar.writestr("META-INF/mods.toml", '[[mods]]\nmodId="valid"\n')
            with self.assertRaises(ValueError):
                verify_unique_native_ids([path])

    def test_duplicate_descriptor_member_still_rejected(self):
        import warnings
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ambiguous.jar"
            for location in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                with zipfile.ZipFile(path, "w") as jar:
                    for name in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                        jar.writestr(name, '[[mods]]\nmodId="valid"\n')
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", UserWarning)
                        jar.writestr(location, '[[mods]]\nmodId="other"\n')
                with self.assertRaisesRegex(ValueError, "Ambiguous native metadata"):
                    verify_unique_native_ids([path])

    def test_legacy_only_preserves_conservative_duplicate_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "legacy.jar", Path(directory) / "native.jar"
            with zipfile.ZipFile(a, "w") as jar:
                jar.writestr("META-INF/mods.toml", '[[mods]]\nmodId="legacy"\n')
            result = verify_unique_native_ids([a])
            self.assertEqual(result["legacy_only_metadata_audit"], [a.name])
            b.write_bytes(jar_bytes("legacy"))
            with self.assertRaisesRegex(ValueError, "Duplicate native mod provider legacy"):
                verify_unique_native_ids([a, b])

    def test_library_containers_are_reported_without_false_top_level_duplicate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            a, b = root / "library.jar", root / "mod.jar"
            a.write_bytes(jar_bytes(nested=True))
            b.write_bytes(jar_bytes("main_mod", nested=True))
            result = verify_unique_native_ids([a, b])
            self.assertEqual(result["native_ids"], {"main_mod": "mod.jar"})
            self.assertEqual(result["no_top_level_metadata"], ["library.jar"])
            self.assertEqual(result["nested_archive_owners"], ["library.jar", "mod.jar"])

    def test_invalid_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jar"
            path.write_bytes(b"not a zip")
            with self.assertRaisesRegex(ValueError, "not a JAR"):
                verify_unique_native_ids([path])

    def test_missing_wrong_bytes_and_side(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "mods").mkdir()
            (root / "manifest").mkdir()
            rows, entries = [], []
            for mid, side in (("dragon", "both"), ("hearts", "client"), ("serveronly", "server")):
                rows.append({"id": mid, "desired": True, "enabled_in_pack": True})
                pin = root / "mods" / (mid + ".pw.toml")
                h = hashlib.sha256(jar_bytes(mid)).hexdigest()
                pin.write_text(f'filename = "{mid}.jar"\nside = "{side}"\n[download]\nhash-format = "sha256"\nhash = "{h}"\n')
                entries.append(f'[[files]]\nfile = "mods/{mid}.pw.toml"\nmetafile = true\nhash = "{hashlib.sha256(pin.read_bytes()).hexdigest()}"\n')
            index = root / "index.toml"
            index.write_text('hash-format = "sha256"\n' + "\n".join(entries))
            (root / "pack.toml").write_text('[index]\nfile = "index.toml"\nhash-format = "sha256"\nhash = "' + hashlib.sha256(index.read_bytes()).hexdigest() + '"\n')
            (root / "manifest/mods.json").write_text(json.dumps({"mods": rows + [{"id":"missing", "desired":True, "enabled_in_pack":False}]}))
            (root / "manifest/first-party-runtime.json").write_text('{"modules":[{"mod_id":"custom"}]}')
            target = {"schema":1, "required_mod_ids":["dragon","hearts","serveronly","missing"],"required_first_party_mod_ids":["custom"]}
            (root / "manifest/next-qa-target.json").write_text(json.dumps(target))
            self.assertEqual(target_report(root)["missing"], ["missing"])
            with self.assertRaises(ValueError):
                target_report(root, True)
            target["required_mod_ids"].remove("missing")
            (root / "manifest/next-qa-target.json").write_text(json.dumps(target))
            target_report(root, True)
            mods = root / "installed"
            mods.mkdir()
            extra = root / "custom.jar"
            extra.write_bytes(jar_bytes("custom"))
            server = for_side(inventory(root), "server", [extra])
            self.assertEqual({x["filename"] for x in server}, {"dragon.jar","serveronly.jar","custom.jar"})
            self.assertEqual({x["filename"] for x in for_side(inventory(root),"client")}, {"dragon.jar","hearts.jar"})
            for name in ("dragon","serveronly","custom"):
                (mods / (name + ".jar")).write_bytes(jar_bytes(name))
            verify_directory(mods, server)
            (mods / "dragon.jar").unlink()
            with self.assertRaises(ValueError):
                verify_directory(mods, server)
            (mods / "dragon.jar").write_bytes(b"incorrect")
            with self.assertRaises(ValueError):
                verify_directory(mods, server)
            (mods / "dragon.jar").write_bytes(jar_bytes("dragon"))
            (mods / "hearts.jar").write_bytes(jar_bytes("hearts"))
            with self.assertRaises(ValueError):
                verify_directory(mods, server)
            (root / "mods/dragon.pw.toml").unlink()
            with self.assertRaises(ValueError):
                inventory(root)


if __name__ == "__main__":
    unittest.main()
