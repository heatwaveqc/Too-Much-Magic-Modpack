#!/usr/bin/env python3
"""Generate the experimental Overworld-only compatibility pack from exact local JARs."""
import argparse
import copy
import hashlib
import json
import zipfile
from pathlib import Path
from run_worldgen_cave_control import FILE, TECTONIC, LITHOSTITCHED, SHA512, TECTONIC_SHA512, LITHOSTITCHED_SHA512

LOW=-64
HIGH=-48
PACK="tmm-cave-router"
TARGET="data/infinity_cave/worldgen/noise_settings/overworld.json"
FIELDS={"barrier","fluid_level_floodedness","fluid_level_spread","lava","temperature","vegetation","continents","erosion","depth","ridges","initial_density_without_jaggedness","final_density","vein_toggle","vein_ridged","vein_gap"}

def choose(lo,hi,inside,outside):
    return {"type":"minecraft:range_choice","input":"minecraft:y","min_inclusive":lo,"max_exclusive":hi,"when_in_range":inside,"when_out_of_range":outside}

def gradient(start,end):
    return {"type":"minecraft:y_clamped_gradient","from_y":LOW,"to_y":HIGH,"from_value":start,"to_value":end}

def pair(op,a,b):
    return {"type":"minecraft:"+op,"argument1":a,"argument2":b}

def splice(deep,upper):
    # Branch selection outside the transition avoids evaluating the other provider.
    # Do not wrap the Y-dependent selection in a 2D cache.
    blended=pair("add",pair("mul",gradient(1,0),deep),pair("mul",gradient(0,1),upper))
    return choose(-4096,LOW,deep,choose(LOW,HIGH,blended,upper))

def make_settings(infinity,tectonic):
    if infinity["noise"]!={"min_y":-128,"height":384,"size_horizontal":1,"size_vertical":2} or tectonic["noise"]!={"min_y":-64,"height":384,"size_horizontal":1,"size_vertical":2}:
        raise ValueError("unreviewed noise range/cell settings")
    i=infinity["noise_router"];t=tectonic["noise_router"]
    if set(i)!=FIELDS or set(t)-FIELDS!={"preliminary_surface_level"} or not FIELDS<=set(t):
        raise ValueError("unreviewed router fields")
    for k in set(infinity)-{"noise","noise_router","surface_rule"}:
        if infinity[k]!=tectonic[k]:
            raise ValueError("unreviewed settings difference: "+k)
    # Preserve the exact holder identity and all other native settings. The extra
    # future-version preliminary_surface_level key is not part of the 1.21.1 router.
    result=copy.deepcopy(infinity)
    result["noise"]["height"]=448
    result["noise_router"]={k:splice(i[k],t[k]) for k in sorted(FIELDS)}
    ir=infinity["surface_rule"]["sequence"];tr=tectonic["surface_rule"]["sequence"]
    if len(ir)!=7 or len(tr)!=3 or ir[0]!=tr[0]:
        raise ValueError("unreviewed surface rule structure")
    if ir[0]["if_true"]["true_at_and_below"]!={"above_bottom":0}:
        raise ValueError("bedrock floor must be bottom-relative")
    cave_rules=ir[1:5]
    if not all(r["if_true"]["type"]=="minecraft:biome" and all(b.startswith("infinity_cave:") for b in r["if_true"]["biome_is"]) for r in cave_rules):
        raise ValueError("unreviewed custom cave material rules")
    # Retain exactly one bottom-relative floor; cave material rules are evaluated
    # only below the transition's upper edge. All other material rules remain Tectonic.
    below={"type":"minecraft:not","invert":{"type":"minecraft:y_above","anchor":{"absolute":HIGH},"surface_depth_multiplier":0,"add_stone_depth":False}}
    result["surface_rule"]={"type":"minecraft:sequence","sequence":[copy.deepcopy(tr[0]),{"type":"minecraft:condition","if_true":below,"then_run":{"type":"minecraft:sequence","sequence":copy.deepcopy(cave_rules)}},*copy.deepcopy(tr[1:])]}
    return result

def verify(path,digest):
    if hashlib.sha512(path.read_bytes()).hexdigest()!=digest: raise ValueError("exact pin mismatch "+path.name)
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None: raise ValueError("CRC failure "+path.name)

def read_settings(root):
    for name,digest in ((FILE,SHA512),(TECTONIC,TECTONIC_SHA512),(LITHOSTITCHED,LITHOSTITCHED_SHA512)):
        verify(root/name,digest)
    with zipfile.ZipFile(root/FILE) as z:
        infinity=json.loads(z.read("resourcepacks/infinity_cave/"+TARGET))
        dim=json.loads(z.read("resourcepacks/infinity_cave/data/minecraft/dimension_type/overworld.json"))
        if (dim["min_y"],dim["height"],dim["logical_height"])!=(-128,448,448): raise ValueError("unexpected extended dimension")
    with zipfile.ZipFile(root/TECTONIC) as z:
        path="data/minecraft/worldgen/noise_settings/overworld.json"
        tectonic=json.loads(z.read("resourcepacks/tectonic/"+path))
        # Reject conditional overlays which change this exact root rather than
        # silently claiming the base settings match all configurations.
        overlays=[n for n in z.namelist() if n.startswith("resourcepacks/tectonic/overlay.") and n.endswith("/"+path)]
        # Newer-format overlays are not active in MC 1.21.1. Native registry test
        # independently compares actual effective 1.21.1 Tectonic settings.
        reviewed={"overlay.26_1","overlay.26_2","overlay.clifftree","overlay.terratonic","overlay.terratonic_26_2"}
        if any(n.split("/")[2] not in reviewed for n in overlays):
            raise ValueError("unreviewed noise settings root overlay: "+str(overlays))
        # The 1.21.1 conditional overlays require Terralith or mr_clifftree.
        # The audit roster must exclude those providers; native parity is the
        # independent check that the effective upper router matches.
        from run_worldgen_cave_control import read_native_metadata, embedded_metadata
        mod_ids=set()
        for jar in root.glob("*.jar"):
            all_meta=[read_native_metadata(jar),*embedded_metadata(jar).values()]
            for meta in all_meta:
                mod_ids.update(m["modId"] for m in meta.get("mods",[]))
        if mod_ids & {"terralith","mr_clifftree","clifftree"}:
            raise ValueError("unsupported Tectonic conditional-overlay provider")
    return infinity,tectonic

def generate(root,output):
    infinity,tectonic=read_settings(root)
    settings=make_settings(infinity,tectonic)
    output.mkdir(parents=True,exist_ok=False)
    files={"pack.mcmeta":{"pack":{"pack_format":48,"description":"TMM experimental Infinity Cave / Tectonic router (exact pins only)"}},TARGET:settings}
    for name,value in files.items():
        p=output/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
    print("ROUTER_CANDIDATE "+json.dumps({"target":TARGET,"noise":settings["noise"],"transition":[LOW,HIGH],"files":{k:hashlib.sha256((output/k).read_bytes()).hexdigest() for k in files}},sort_keys=True))
    return settings

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mods",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();generate(a.mods,a.output)
