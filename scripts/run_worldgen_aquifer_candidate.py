"""Audit-only C1 aquifer experiment. No production installation or game launch."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

MOD_ID = "tmm_cave_picker_audit"
JAR_NAME = "tmm_cave_picker_audit-0.1.0-dev.jar"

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
    tectonic = disassembly.get("dev.worldgen.tectonic.mixin.NoiseBasedChunkGeneratorMixin","")
    infinity = disassembly.get("com.frozy.infinity_cave.mixin.NoiseBasedChunkGeneratorMixin","")
    if not all(token in tectonic for token in ("globalFluidPicker","HeightLimits.minY","bipush        10","getPath","String overworld")) or "bipush        -123" not in infinity:
        raise ValueError("exact pinned fluid-picker conflict signature drift")
    return {"fluid_picker_disassembly":disassembly,"codec_class":codecs[0],"registration_string_evidence":found,
            "top_level_fluid_picker_symbol_references":picker,
            "limitations":"Constant-pool evidence only, not proof of registration or mixin application; nested jars not scanned here."}

def stage_candidate(server,evidence,mods,lithostitched,candidate_jar=None):
    hooks=verify_pinned_hooks(mods,lithostitched)
    report={"hooks":hooks,"candidate_jar":None}
    if candidate_jar is not None:
        if candidate_jar.name!=JAR_NAME: raise ValueError("wrong candidate filename")
        with zipfile.ZipFile(candidate_jar) as z:
            names=set(z.namelist())
            if z.testzip() is not None or not {
                "META-INF/neoforge.mods.toml","tmm_cave_picker_audit.mixins.json",
                "io/github/heatwaveqc/tmm/cavepicker/mixin/RestoreInfinityFluidPickerMixin.class",
                "io/github/heatwaveqc/tmm/cavepicker/mixin/FluidPickerAccessor.class"} <= names:
                raise ValueError("candidate JAR identity/integrity failure")
            import tomllib
            native=tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
            if [m["modId"] for m in native["mods"]]!=[MOD_ID]:
                raise ValueError("unexpected candidate mod ID")
        dest=mods/JAR_NAME
        shutil.copy2(candidate_jar,dest)
        digest=hashlib.sha256(dest.read_bytes()).hexdigest()
        if digest!=hashlib.sha256(candidate_jar.read_bytes()).hexdigest():
            raise ValueError("candidate copy hash mismatch")
        report["candidate_jar"]={"name":JAR_NAME,"sha256":digest}
    (evidence/"aquifer-candidate-static.json").write_text(json.dumps(report,indent=2))
    print("AQUIFER_CANDIDATE_STATIC "+json.dumps(report),flush=True)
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

def assess_candidate(summary,level,server_log):
    """Conservative same-seed acceptance screen; final playability still needs review."""
    settings=level.get("WorldGenSettings",{}).get("dimensions",{}).get("minecraft:overworld",{}).get("generator",{}).get("settings")
    deep={k:sum(row.get(k,0) for y,row in summary["blocks_by_y"].items() if -128<=int(y)<-64)
          for k in ("air","lava","water","bedrock","other")}
    floor=summary["blocks_by_y"].get(-128,summary["blocks_by_y"].get("-128",{})).get("bedrock",0)
    gates={"candidate_applied":"TMM_CAVE_PICKER_RESTORED" in server_log,
           "infinity_settings":settings=="infinity_cave:overworld",
           "full_depth_census":summary["complete"],
           "floor_intact":floor==65536,
           "air_restored":deep["air"]>=int(238780*.8),
           "lava_bounded":deep["lava"]<=1435*3}
    return {"deep":deep,"gates":gates,"screen_pass":all(gates.values()),
            "limitations":"C0-based screening thresholds, not proof of Tectonic-only surface fidelity or intentional local biome fluids. Review matched surface and biome data."}
