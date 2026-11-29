"""Audit-only C1 aquifer experiment. No production installation or game launch."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

PACK_NAME = "tmm-infinity-tectonic-aquifer"
PACK_ROOT = Path(__file__).resolve().parents[1]/"tests/fixtures/worldgen/infinity-tectonic-aquifer"
TARGETS = {"infinity_deep_floodedness.json":("fluid_level_floodedness",-1),
           "infinity_deep_lava_noise.json":("lava",0)}
MODIFIER_DIR = "data/tmm/lithostitched/worldgen_modifier"

def validate_pack(root=PACK_ROOT):
    expected={"pack.mcmeta"}|{MODIFIER_DIR+"/"+n for n in TARGETS}
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    if actual!=expected: raise ValueError("unexpected candidate resources")
    meta=json.loads((root/"pack.mcmeta").read_text())
    if meta["pack"]["pack_format"]!=48: raise ValueError("wrong 1.21.1 pack format")
    for name,(target,value) in TARGETS.items():
        data=json.loads((root/MODIFIER_DIR/name).read_text())
        expected_modifier={"type":"lithostitched:wrap_noise_router","priority":2000,
            "dimension":"minecraft:overworld","target":target,
            "wrapper_function":{"type":"minecraft:range_choice","input":"minecraft:y",
                "min_inclusive":-123,"max_exclusive":-54,"when_in_range":value,
                "when_out_of_range":{"type":"lithostitched:wrapped_marker"}}}
        if data!=expected_modifier: raise ValueError("unexpected modifier contract: "+name)
    return {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(actual)}

def verify_pinned_hooks(mods, lithostitched):
    """Static check of exact staged artifact, not a codec/runtime execution."""
    needles=(b"wrap_noise_router",b"wrapped_marker",b"wrap_aquifers")
    found={n.decode():[] for n in needles}
    picker={}
    with zipfile.ZipFile(mods/lithostitched) as jar:
        classes=[n for n in jar.namelist() if n.endswith(".class")]
        for n in classes:
            data=jar.read(n)
            for token in needles:
                if token in data: found[token.decode()].append(n)
        codecs=[n for n in classes if n.endswith("/WrapNoiseRouterModifier.class")]
        if len(codecs)!=1: raise ValueError("missing unique exact WrapNoiseRouterModifier class")
        codec=jar.read(codecs[0])
        if not all(s in codec for s in (b"dimension",b"target",b"wrapper_function")):
            raise ValueError("pinned Lithostitched codec contract mismatch")
        if not found["wrap_noise_router"] or not found["wrapped_marker"]:
            raise ValueError("expected pinned registration strings missing")
    for file in sorted(mods.glob("*.jar")):
        with zipfile.ZipFile(file) as jar:
            hits=[]
            for n in jar.namelist():
                if n.endswith(".class"):
                    data=jar.read(n)
                    terms=[s.decode() for s in (b"createFluidPicker",b"computeSubstance",b"globalFluidPicker") if s in data]
                    if terms: hits.append({"class":n,"references":terms})
            if hits: picker[file.name]=hits
    disassembly={}
    for file,hits in picker.items():
        for hit in hits:
            if "globalFluidPicker" not in hit["references"] and "createFluidPicker" not in hit["references"]:
                continue
            cls=hit["class"][:-6].replace("/",".")
            proc=subprocess.run(["javap","-p","-c","-classpath",str(mods/file),cls],
                                capture_output=True,text=True,timeout=30)
            if proc.returncode: raise ValueError("javap failed for "+cls)
            disassembly[cls]=proc.stdout[:18000]
    return {"fluid_picker_disassembly":disassembly,"codec_class":codecs[0],"registration_string_evidence":found,
            "top_level_fluid_picker_symbol_references":picker,
            "limitations":"Constant-pool evidence only, not proof of registration or mixin application; nested jars not scanned here."}

def stage_candidate(server,evidence,mods,lithostitched):
    digests=validate_pack()
    hooks=verify_pinned_hooks(mods,lithostitched)
    report={"pack":PACK_NAME,"sha256":digests,"hooks":hooks}
    (evidence/"aquifer-candidate-static.json").write_text(json.dumps(report,indent=2))
    print("AQUIFER_CANDIDATE_STATIC "+json.dumps(report),flush=True)
    dest=server/"world/datapacks"/PACK_NAME
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(PACK_ROOT,dest)
    if validate_pack(dest)!=digests: raise ValueError("staged pack mismatch")
    return report

def diagnose_picker(server,evidence):
    """Record narrow transformed method evidence, not Minecraft class files."""
    p=server/".mixin.out/class/net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator.class"
    report={"exported":p.is_file(),"methods":[]}
    if p.is_file():
        proc=subprocess.run(["javap","-p","-c",str(p)],capture_output=True,text=True,timeout=30)
        report["javap_exit"]=proc.returncode
        method=None
        for line in proc.stdout.splitlines():
            if line.startswith("  ") and not line.startswith("    ") and "(" in line:
                method=None
                if re.search(r"createFluidPicker|modifyFluidPicker|lambda.*FluidPicker",line,re.I):
                    method={"signature":line.strip(),"relevant_instructions":[]}
                    report["methods"].append(method)
            elif method is not None and re.search(r"\b(?:bipush|sipush|invoke\w+|getstatic|ifeq|ifne|if_icmp\w+)\b",line):
                method["relevant_instructions"].append(line.strip())
    (evidence/"fluid-picker-diagnostic.json").write_text(json.dumps(report,indent=2))
    print("AQUIFER_PICKER_DIAGNOSTIC "+json.dumps(report),flush=True)

def assess_candidate(summary,level):
    """Conservative same-seed acceptance screen; final playability still needs review."""
    enabled=level.get("DataPacks",{}).get("Enabled",[])
    deep={k:sum(row.get(k,0) for y,row in summary["blocks_by_y"].items() if -128<=int(y)<-64)
          for k in ("air","lava","water","bedrock","other")}
    floor=summary["blocks_by_y"].get(-128,summary["blocks_by_y"].get("-128",{})).get("bedrock",0)
    gates={"candidate_enabled":"file/"+PACK_NAME in enabled,
           "full_depth_census":summary["complete"],
           "floor_intact":floor==65536,
           "air_restored":deep["air"]>=int(238780*.8),
           "lava_bounded":deep["lava"]<=1435*3}
    return {"deep":deep,"gates":gates,"screen_pass":all(gates.values()),
            "limitations":"C0-based screening thresholds, not proof of Tectonic-only surface fidelity or intentional local biome fluids. Review matched surface and biome data."}
