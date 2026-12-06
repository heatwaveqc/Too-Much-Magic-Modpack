"""Synthetic audit evidence checks, never certify an actual product release."""
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import verify_specialized_abi as v

class SpecializedAuditTest(unittest.TestCase):
    def test_variant_scope(self):
        self.assertEqual(v.scope("progression-e6b-ritual-abi","totemic")[1],["fenns_totemic"])
        with self.assertRaises(ValueError):
            v.scope("progression-e6b-ritual-abi","wrong")

    def test_reject_missing_drifted_or_failed_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"docs/qa").mkdir(parents=True)
            pin=root/"neovitae.pw.toml"
            pin.write_text('filename="neo.jar"\n[download]\nhash-format="sha512"\nhash="'+"a"*128+'"\n')
            source="b"*40
            key="progression-neo-well-damage-abi"
            record={"source_commit":source,"run":123,"job":456,"step":"Exact native audit",
                    "review_evidence":"https://github.com/heatwaveqc/Tyr-Progression/pull/13#issuecomment-1",
                    "providers":{"neovitae":{"filename":"neo.jar","hash-format":"sha512","hash":"a"*128}}}
            path=root/"docs/qa/provider-refresh-20261204.json"
            def write(receipt):
                path.write_text(json.dumps({"first_party_release_receipts":{"tyr_progression":{"specialized_abi":receipt}}}))
            def api(path):
                if path=="actions/runs/123":
                    return {"id":123,"head_sha":source,"status":"completed","conclusion":"success"}
                return {"id":456,"run_id":123,"status":"completed","conclusion":"success",
                        "steps":[{"name":"Exact native audit","conclusion":"success"}]}
            with patch.object(v,"verify_receipts",return_value={"tyr_progression":{"source_commit":source}}), patch.object(v,"pinned_paths",return_value={"neovitae":pin}):
                write({})
                with self.assertRaisesRegex(ValueError,"Missing exact"):
                    v.verify_record(root,key,api=api)
                write({key:record})
                v.verify_record(root,key,api=api)
                with self.assertRaisesRegex(ValueError,"not successful"):
                    v.verify_record(root,key,api=lambda _:{"id":123,"head_sha":"c"*40,"status":"completed","conclusion":"success"})
                pin.write_text(pin.read_text().replace("a"*128,"d"*128))
                with self.assertRaisesRegex(ValueError,"provider changed"):
                    v.verify_record(root,key,api=api)
    def test_replay_fails_closed_without_exact_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"docs/qa").mkdir(parents=True)
            (root/"docs/qa/provider-refresh-20261204.json").write_text(json.dumps({"first_party_release_receipts":{"tyr_progression":{}}}))
            with patch.object(v,"verify_receipts",return_value={"tyr_progression":{"source_commit":"b"*40}}):
                with self.assertRaisesRegex(ValueError,"Missing exact released-source replay"):
                    v.run_released_audit(root,"progression-neo-well-damage-abi")

    def test_replay_rejects_wrong_upgrade_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            pin=Path(tmp)/"goety.pw.toml"
            pin.write_text('filename="goety-new.jar"\n[download]\nhash-format="sha512"\nhash="'+"a"*128+'"\n')
            record={"upgrades":{"goety":{"filename":"goety-new.jar","sha256":"b"*64}}}
            with patch.object(v,"verify_upgrade_evidence"), patch("download_mods.fetch_verified",return_value=b"wrong"):
                with self.assertRaisesRegex(ValueError,"Selected upgrade differs"):
                    v.replay_provider_bytes({"goety":pin},["goety"],record,"c"*40)
if __name__=="__main__": unittest.main()
