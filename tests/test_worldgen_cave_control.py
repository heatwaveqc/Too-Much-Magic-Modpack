import sys
import io
import json
import tempfile
import zipfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_worldgen_cave_control import decode,section_counts,surface_heights,dependency_closure,C1_PINS,TECTONIC,LITHOSTITCHED,embedded_metadata

class CaveControlTests(unittest.TestCase):
    def test_aquifer_screen_rejects_flooding_and_missing_hook(self):
        from run_worldgen_aquifer_candidate import assess_candidate
        s={"complete":True,"blocks_by_y":{-128:{"bedrock":65536},-88:{"air":238780,"lava":1435}}}
        level={"WorldGenSettings":{"dimensions":{"minecraft:overworld":{"generator":{"settings":"infinity_cave:overworld"}}}}}
        self.assertTrue(assess_candidate(s,level,"TMM_CAVE_PICKER_RESTORED")["screen_pass"])
        self.assertFalse(assess_candidate(s,level,"")["screen_pass"])
        s["blocks_by_y"][-88]={"air":26,"lava":270202}
        self.assertFalse(assess_candidate(s,level,"TMM_CAVE_PICKER_RESTORED")["screen_pass"])
    def test_c1_dependency_closure(self):
        def meta(mod_id, deps=()):
            return {"mods":[{"modId":mod_id}],"dependencies":{mod_id:list(deps)}}
        tectonic=meta("tectonic",[{"modId":"lithostitched","type":"required","side":"BOTH","versionRange":"[1.8.1,)"}])
        with self.assertRaises(ValueError):
            dependency_closure({"tectonic.jar":tectonic},True)
        result=dependency_closure({"tectonic.jar":tectonic,"lithostitched.jar":meta("lithostitched")},True)
        self.assertEqual(result["mod_ids"]["lithostitched"],"lithostitched.jar")
        self.assertEqual({p[0] for p in C1_PINS},{TECTONIC,LITHOSTITCHED})
    def test_dependency_closure_rejects_unknown_transitive(self):
        meta={"mods":[{"modId":"library"}],"dependencies":{"library":[{"modId":"missing","type":"required","side":"SERVER"}]}}
        with self.assertRaisesRegex(ValueError,"library -> missing"):
            dependency_closure({"lib.jar":meta},False)
    def test_client_only_does_not_block_server(self):
        meta={"mods":[{"modId":"library"}],"dependencies":{"library":[{"modId":"client","type":"required","side":"CLIENT"}]}}
        self.assertEqual(dependency_closure({"lib.jar":meta},False)["declared_required_server_dependencies"],[])
    def test_jarjar_declared_provider(self):
        child=io.BytesIO()
        with zipfile.ZipFile(child,"w") as z:
            z.writestr("META-INF/neoforge.mods.toml",'[[mods]]\nmodId="apollib"\nversion="1.1.6"\n')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"outer.jar"
            nested="META-INF/jarjar/apollib.jar"
            with zipfile.ZipFile(path,"w") as z:
                z.writestr(nested,child.getvalue())
                z.writestr("META-INF/jarjar/metadata.json",json.dumps({"jars":[{"path":nested}]}))
            metadata=embedded_metadata(path)
            self.assertEqual(metadata["outer.jar!"+nested]["mods"][0]["modId"],"apollib")
            metadata["tectonic.jar"]={"mods":[{"modId":"tectonic"}],"dependencies":{"tectonic":[{"modId":"apollib","type":"required"}]}}
            self.assertIn("apollib",dependency_closure(metadata,False)["mod_ids"])
    def test_alex_target_parser(self):
        from run_worldgen_alex_target import parse_locate,bounds_for
        self.assertEqual(parse_locate("The nearest alexscaves:abyssal_chasm is at [-17, -45, 1234] (1234 blocks away)","alexscaves:abyssal_chasm"),(-17,1234))
        self.assertIsNone(parse_locate("Could not find biome","alexscaves:abyssal_chasm"))
        self.assertEqual(bounds_for(-17,1234),(-6,73,2,81))
    def test_single(self):
        self.assertEqual(decode(["x"],None,64,1),["x"]*64)
    def test_non_spanning(self):
        palette=list(range(17))
        values=[i%17 for i in range(64)]
        data=[sum(x<<(5*j) for j,x in enumerate(values[i:i+12])) for i in range(0,64,12)]
        self.assertEqual(decode(palette,data,64,4),values)
    def test_invalid(self):
        for palette,data in [([],None),(["a","b"],[2]),(["a","b"],None)]:
            with self.assertRaises(ValueError): decode(palette,data,16,4)
    def test_surface_heights(self):
        values=[0,1,65,192,448]+[128]*251
        data=[sum(x<<(9*j) for j,x in enumerate(values[i:i+7])) for i in range(0,256,7)]
        self.assertEqual(surface_heights(data)[:5],[-129,-128,-64,63,319])
    def test_tectonic_only_surface(self):
        values=[0,1,64,128,384]+[128]*251
        data=[sum(x<<(9*j) for j,x in enumerate(values[i:i+7])) for i in range(0,256,7)]
        self.assertEqual(surface_heights(data,-64,319)[:5],[-65,-64,-1,63,319])
    def test_matched_comparator(self):
        from compare_worldgen_c3 import compare
        def sample(vals):
            return {"complete":True,"surface_world_surface":{"by_chunk":{"0,0":vals},"errors":[]}}
        result=compare(sample([100,101,102,103]),sample([100,100,104,103]),expected_columns=4)
        self.assertEqual(result["identical"],2)
        self.assertEqual(result["mean_absolute_delta"],0.75)
        self.assertEqual(result["max_absolute_delta"],2)
        with self.assertRaises(ValueError): compare(sample([100]),sample([100,101]),expected_columns=2)
    def test_deep_section(self):
        layers,bio=section_counts({"Y":-8,"block_states":{"palette":[{"Name":"minecraft:lava"}]},
                                  "biomes":{"palette":["infinity_cave:test"]}})
        self.assertEqual(layers[-128],{"lava":256})
        self.assertEqual(layers[-113],{"lava":256})
        self.assertEqual(bio,{"infinity_cave:test":64})
if __name__=="__main__": unittest.main()
