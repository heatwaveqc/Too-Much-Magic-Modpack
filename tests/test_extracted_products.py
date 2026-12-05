"""Offline transition invariants; synthetic release identity never claims real acceptance."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verify_extracted_products import mode, verify_product_jar, verify_receipts

class ExtractedProductsTest(unittest.TestCase):
    def test_atomic_pair(self):
        with patch("verify_extracted_products.release_pins",return_value={}):
            self.assertEqual(mode(),"legacy")
        with patch("verify_extracted_products.release_pins",return_value={"tmm_economy":{"repository":"heatwaveqc/Tyr-Economy"}}):
            with self.assertRaisesRegex(ValueError,"reviewed pair"):
                mode()
        with patch("verify_extracted_products.release_pins",return_value={"tmm_economy":{"repository":"heatwaveqc/Tyr-Economy"},"tyr_progression":{"repository":"heatwaveqc/Tyr-Progression"}}):
            self.assertEqual(mode(),"release")
        with self.assertRaises(ValueError):
            # Current legacy fixture must never be accepted as reviewed releases.
            with patch("verify_extracted_products.mode",return_value="legacy"):
                verify_receipts()

    def test_economy_archive_ownership(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar=Path(tmp)/"economy.jar"
            for case in ("valid","wrong_library","duplicate_recipe","transferred_mixin","bundled_library"):
                with zipfile.ZipFile(jar,"w") as z:
                    version="0.1.0" if case=="wrong_library" else "0.2.0"
                    z.writestr("META-INF/neoforge.mods.toml",'[[mods]]\nmodId="tmm_economy"\n[[dependencies.tmm_economy]]\nmodId="tyr_library"\ntype="required"\nside="BOTH"\nversionRange="['+version+']"\n[[mixins]]\nconfig="tmm_economy.mixins.json"\n')
                    names=["StoredResourceGuardMixin"]
                    if case=="transferred_mixin": names.append("PortableAnvilOpenMixin")
                    z.writestr("tmm_economy.mixins.json",json.dumps({"package":"test.mixin","mixins":names,"plugin":"io.github.heatwaveqc.tmm.economy.mixin.EconomyEnchantingMixinPlugin"}))
                    z.writestr("test/mixin/StoredResourceGuardMixin.class",b"fixture")
                    if case=="duplicate_recipe": z.writestr("data/tmm_economy/recipe/arcane_discrimination.json","{}")
                    if case=="bundled_library": z.writestr("io/github/heatwaveqc/tyr/library/Duplicate.class",b"fixture")
                pins={"tyr_library":{"tag":"v0.2.0"},"tmm_economy":{"filename":jar.name,"size":jar.stat().st_size,"sha256":hashlib.sha256(jar.read_bytes()).hexdigest()}}
                if case=="valid": verify_product_jar(jar,"tmm_economy",pins)
                else:
                    with self.assertRaises(ValueError): verify_product_jar(jar,"tmm_economy",pins)

if __name__=="__main__": unittest.main()
