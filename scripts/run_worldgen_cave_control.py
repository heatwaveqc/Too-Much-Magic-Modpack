#!/usr/bin/env python3
"""First authorized, isolated, original Infinity Cave control. No pack assembly or repair."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tomllib
import urllib.error
import zipfile

TOOLS = "990c97ce355aac191419354809ab013efddb10f0"
FILE = "infinity_cave-0.7-NeoForge-1.21.1.jar"
URL = "https://cdn.modrinth.com/data/DEq97NAA/versions/6XJT5mi4/" + FILE
SHA512 = "e96cb77cf8fb3ff1fa6af7bd08a57e5cad017be3917b91b3ecec781d5886f7c137d84a3e4f3bb90d2d7500e9ff2d678663dea3060fa803e024a439a26a4125a3"
INNER = (-8, -8, 8, 8)
BUFFER = 4
TECTONIC = "tectonic-3.0.28-neoforge-21.1.jar"
TECTONIC_URL = "https://cdn.modrinth.com/data/lWDHr9jE/versions/n4iyW7aB/" + TECTONIC
TECTONIC_SHA512 = "e07b9cb54f078b7bf74c925c5cebd6643f0b4c210b8f94474e68659b69468ece7d61432f70eafe7abaa1dfa798e4638aad297987c121dc127588c2623b7f7a81"

LITHOSTITCHED = "lithostitched-1.8.1-neoforge-21.1.jar"
LITHOSTITCHED_URL = "https://cdn.modrinth.com/data/XaDC71GB/versions/cZu4cHY3/" + LITHOSTITCHED
LITHOSTITCHED_SHA512 = "6c02b8b269269d5aa84cb03bf824a1b5d52838e806c2fec8727eb4049925592dac9bb65c996858751fbb722f22ac59c4be09860e1f01e8f7b97c95be3faf7a57"
C1_PINS = ((TECTONIC, TECTONIC_URL, TECTONIC_SHA512),
           (LITHOSTITCHED, LITHOSTITCHED_URL, LITHOSTITCHED_SHA512))

ALEX = "alexscaves-1.1.2-neoforge+1.21.1.jar"
CODXLIB = "codxlib-1.5.1-neoforge+1.21.1.jar"
C2_PINS = ((ALEX,"https://cdn.modrinth.com/data/cO2CvXug/versions/wSeCJMlI/alexscaves-1.1.2-neoforge%2B1.21.1.jar","5682a99122d65df204d76e56795b5d11940fb4a387fe3b605f69086ce9bd7f94887d5b1f7bc3d7aeb709f644360edfc9f29c4cb7d7d016731f92e8bf931e21bc"),
           (CODXLIB,"https://cdn.modrinth.com/data/6oyMM4yX/versions/FW5ZWCXm/codxlib-1.5.1-neoforge%2B1.21.1.jar","d3b71224c1514c9b055c3a73e07cc7c4c240b02a99f1e05f8a9d67b1007a56f3b87b2e4a2b3df55760202896b8f550602af8b7bd4cf691a8c73672d28826fc70"))
# Exact tracked config contents from integration d99be05201a267432f328b7efffd9baa085f3099.
ALEX_CONFIG = {"forlorn_hollows":"{\n  \"disabled_completely\": false,\n  \"distance_from_spawn\": 650,\n  \"alexscaves_rarity_offset\": 4,\n  \"continentalness\": [\n    0.4,\n    1\n  ],\n  \"depth\": [\n    0.3,\n    1.5\n  ],\n  \"dimensions\": [\n    \"minecraft:overworld\"\n  ]\n}\n","magnetic_caves":"{\n  \"disabled_completely\": false,\n  \"distance_from_spawn\": 400,\n  \"alexscaves_rarity_offset\": 0,\n  \"continentalness\": [\n    0.4,\n    1\n  ],\n  \"depth\": [\n    0.2,\n    1.5\n  ],\n  \"dimensions\": [\n    \"minecraft:overworld\"\n  ]\n}\n"}

def read_native_metadata(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("JAR CRC failed: " + path.name)
        return tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())

def embedded_metadata(path):
    """Discover actual NeoForge JarJar-declared nested mod archives, not arbitrary ZIPs."""
    result = {}
    def visit(z, label, depth):
        if depth > 5:
            raise ValueError("nested dependency depth exceeded")
        name = "META-INF/jarjar/metadata.json"
        if name not in z.namelist():
            return
        for entry in json.loads(z.read(name))["jars"]:
            nested = entry["path"]
            info = z.getinfo(nested)
            if info.file_size > 64*1024*1024:
                raise ValueError("nested dependency too large: " + nested)
            with zipfile.ZipFile(io.BytesIO(z.read(info))) as child:
                if child.testzip() is not None:
                    raise ValueError("nested JAR CRC failed: " + nested)
                child_label = label + "!" + nested
                metadata = "META-INF/neoforge.mods.toml"
                if metadata in child.namelist():
                    result[child_label] = tomllib.loads(child.read(metadata).decode())
                visit(child,child_label,depth+1)
    with zipfile.ZipFile(path) as z:
        visit(z,path.name,0)
    return result

def dependency_closure(metadata, tectonic):
    """Check top-level server mod IDs; NeoForge validates actual version ranges at boot."""
    owners = {}
    for filename, meta in metadata.items():
        for mod in meta["mods"]:
            mod_id = mod["modId"]
            if mod_id in owners:
                # NeoForge selects among bundled copies of the same library.
                # Keep all actual providers, but reject two loose copies.
                prior = owners[mod_id]
                if "!" not in prior and "!" not in filename:
                    raise ValueError("duplicate loose mod ID: " + mod_id)
                if "!" not in filename:
                    owners[mod_id] = filename
            else:
                owners[mod_id] = filename
    if tectonic and not {"tectonic","lithostitched"} <= owners.keys():
        raise ValueError("C1 must include Tectonic and Lithostitched")
    available = set(owners) | {"minecraft","neoforge"}
    required = []
    for filename, meta in metadata.items():
        for owner, deps in meta.get("dependencies", {}).items():
            for dep in deps:
                if dep.get("side","BOTH").upper() == "CLIENT":
                    continue
                if dep.get("type") != "required" and dep.get("mandatory") is not True:
                    continue
                target = dep["modId"]
                if target not in available:
                    raise ValueError(f"missing required server dependency: {owner} -> {target}")
                required.append({"owner":owner,"target":target,"range":dep.get("versionRange",""),"source":filename})
    return {"mod_ids":owners,"declared_required_server_dependencies":required,
            "limitations":"Checks required IDs including JarJar-declared embedded providers; exact version selection, optional hooks and runtime linkage are validated by NeoForge and the server run."}

def stage_c1_pins(mods, download, pins=C1_PINS):
    for name, url, digest in pins:
        download(url, mods/name)
        if hashlib.sha512((mods/name).read_bytes()).hexdigest() != digest:
            raise ValueError("exact pin mismatch: " + name)
        read_native_metadata(mods/name)

def surface_heights(data,min_y=-128,max_y=319):
    # WORLD_SURFACE stores first air above highest non-air, relative to min_y.
    height=max_y-min_y+1
    values=decode(list(range(height+1)),data,256,(height).bit_length())
    return [v+min_y-1 for v in values]

def worldgen_inventory(path):
    with zipfile.ZipFile(path) as jar:
        return {n:hashlib.sha256(jar.read(n)).hexdigest() for n in jar.namelist()
                if n.endswith(".json") and "/data/" in "/"+n and
                any(k in n for k in ("/worldgen/noise_settings/","/worldgen/density_function/","/dimension/","/dimension_type/","/worldgen/world_preset/"))}

def decode(palette, data, size, min_bits):
    if not palette:
        raise ValueError("empty palette")
    if len(palette) == 1:
        if data:
            raise ValueError("unexpected single-entry storage")
        return [palette[0]] * size
    bits = max(min_bits, (len(palette)-1).bit_length())
    per = 64 // bits
    if data is None or len(data) != (size+per-1)//per:
        raise ValueError("invalid non-spanning palette storage length")
    mask = (1 << bits)-1
    out = []
    for i in range(size):
        index = (data[i//per] >> ((i%per)*bits)) & mask
        if index >= len(palette):
            raise ValueError("invalid palette index")
        out.append(palette[index])
    return out

def category(name):
    if name in ("minecraft:air","minecraft:cave_air","minecraft:void_air"):
        return "air"
    if name in ("minecraft:lava","minecraft:water","minecraft:bedrock"):
        return name.split(":")[1]
    return "other"

def section_counts(section):
    states = section["block_states"]
    blocks = decode([x["Name"] for x in states["palette"]], states.get("data"),4096,4)
    biome = section["biomes"]
    biomes = decode(biome["palette"],biome.get("data"),64,1)
    y0=16*section["Y"]
    layers={y0+y:dict(Counter(category(n) for n in blocks[y*256:(y+1)*256])) for y in range(16)}
    return layers, Counter(biomes)

def inspect_jar(path):
    if hashlib.sha512(path.read_bytes()).hexdigest()!=SHA512:
        raise ValueError("original publisher SHA512 mismatch")
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("JAR CRC failed")
        meta=tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
        mods=meta["mods"]
        deps=[d for d in meta["dependencies"]["infinity_cave"] if d["modId"]=="minecraft"]
        if len(mods)!=1 or mods[0]["modId"]!="infinity_cave" or mods[0]["version"]!="0.7" or len(deps)!=1 or deps[0]["versionRange"]!="[1.21,1.21.1)":
            raise ValueError("unexpected native identity/range")
        return {"mod":mods[0],"dependencies":meta["dependencies"],"sha512":SHA512}

def census_blocks(region, reader, bounds=INNER, min_section=-8, max_section=19):
    # Reuse bounded Anvil reading and retain long arrays which the structure-only
    # parser intentionally discards. Do not modify frozen tooling on disk.
    base=reader.NBT
    class PaletteNBT(base):
        def value(self,t,depth=0):
            if t==12:
                n=self.integer()
                raw=self.read(n*8)
                return [int.from_bytes(raw[i:i+8],"big") for i in range(0,len(raw),8)]
            return super().value(t,depth)
    reader.NBT=PaletteNBT
    errors=[]; seen=set(); layers=defaultdict(Counter); biomes=defaultdict(Counter); sections=Counter(); surface={}; surface_errors=[]
    try:
        for path in sorted(region.glob("r.*.*.mca")):
            for x,z,chunk in reader.read_region(path,bounds,errors):
                if chunk.get("Status") not in ("minecraft:full","full"): continue
                if (x,z) in seen:
                    errors.append({"chunk":[x,z],"error":"duplicate full chunk"}); continue
                seen.add((x,z))
                try:
                    surface[f"{x},{z}"]=surface_heights(chunk["Heightmaps"]["WORLD_SURFACE"],16*min_section,16*max_section+15)
                except (KeyError,ValueError,TypeError) as e:
                    surface_errors.append({"chunk":[x,z],"error":str(e)})
                for s in chunk.get("sections",[]):
                    sy=s.get("Y")
                    if not isinstance(sy,int) or not min_section<=sy<=max_section or "block_states" not in s or "biomes" not in s: continue
                    try:
                        values,bio=section_counts(s)
                        sections[sy]+=1
                        biomes[sy].update(bio)
                        for y,counts in values.items(): layers[y].update(counts)
                    except (KeyError,ValueError,TypeError) as e:
                        errors.append({"chunk":[x,z],"section":sy,"error":str(e)})
    finally:
        reader.NBT=base
    expected=(bounds[2]-bounds[0])*(bounds[3]-bounds[1])
    missing={str(y):expected-sections[y] for y in range(min_section,max_section+1) if sections[y]!=expected}
    heights=[v for row in surface.values() for v in row]
    return {"surface_world_surface":{"columns":len(heights),"min":min(heights,default=None),"max":max(heights,default=None),"mean":sum(heights)/len(heights) if heights else None,"histogram":dict(Counter(heights)),"by_chunk":surface,"errors":surface_errors,"definition":"Highest non-air block, including vegetation and structures; not bare ground."},"full_chunks":len(seen),"expected_chunks":expected,"sections_by_y":dict(sections),
            "missing_or_duplicate_sections":missing,"blocks_by_y":dict(layers),"biome_quarts_by_section":dict(biomes),
            "errors":errors,"complete":len(seen)==expected and not missing and not errors,
            "limitations":["Other includes solid and non-fluid non-air blocks; not collision solidity.",
                           "Absent sections are unknown, not assumed air; counts are saved blocks, not predicted aquifer coverage."]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tools",required=True,type=Path)
    p.add_argument("--work",required=True,type=Path)
    p.add_argument("--authorized",action="store_true")
    p.add_argument("--tectonic",action="store_true",help="Exact TMM Tectonic and Lithostitched pins")
    p.add_argument("--alex",action="store_true",help="Exact Alex and CodxLib pins")
    p.add_argument("--tectonic-only",action="store_true",help="Matched Tectonic and Lithostitched without Infinity or Alex")
    p.add_argument("--aquifer-candidate",action="store_true",help="Isolated C1 exact fluid-picker correction; requires --tectonic")
    p.add_argument("--candidate-jar",type=Path,help="Locally built audit-only fluid-picker mod")
    p.add_argument("--router-candidate",action="store_true",help="Stage experimental scoped noise settings; requires verified aquifer correction")
    p.add_argument("--pins-only",action="store_true",help="Download only isolated exact audit JARs and validate declared dependency IDs; never boot")
    a=p.parse_args()
    if a.router_candidate and (not a.aquifer_candidate or a.pins_only): p.error("router candidate requires actual corrected C1/C3 runtime")
    if a.tectonic_only and (a.tectonic or a.alex or a.aquifer_candidate): p.error("Tectonic-only is a separate control")
    if a.tectonic and a.alex and not a.aquifer_candidate: p.error("C3 requires the verified fluid-picker correction")
    if a.aquifer_candidate and not a.tectonic: p.error("candidate requires exact C1 roster")
    if a.aquifer_candidate and not a.pins_only and a.candidate_jar is None: p.error("runtime candidate requires freshly built JAR")
    if a.candidate_jar is not None and (not a.aquifer_candidate or a.pins_only): p.error("unexpected candidate JAR")
    if not a.authorized and not a.pins_only: p.error("explicit control authorization required")
    tools=a.tools.resolve();sys.path.insert(0,str(tools/"scripts"))
    import run_worldgen_pilot as pilot
    import audit_worldgen_regions as reader
    if pilot.read_output(["git","rev-parse","HEAD"],tools)!=TOOLS: raise ValueError("wrong reviewed tooling")
    work=a.work.resolve();work.mkdir(parents=True,exist_ok=False)
    evidence=work/"evidence";evidence.mkdir()
    server=work/"server";server.mkdir()
    mods=server/"mods";mods.mkdir()
    pilot.progress("download exact isolated audit roster")
    if not a.tectonic_only:
        pilot.download(URL,mods/FILE)
        jar=inspect_jar(mods/FILE)
        (evidence/"original-metadata.json").write_text(json.dumps(jar,indent=2))
    pilot.download(pilot.PREGEN_URL,mods/pilot.PREGEN,pilot.PREGEN_SHA)
    try:
        pilot.download(pilot.CARBON_URL,mods/pilot.CARBON,pilot.CARBON_SHA)
    except urllib.error.HTTPError as e:
        if e.code not in (403,404): raise
        pilot.download(pilot.CARBON_URL.replace("edge.forgecdn.net","mediafilez.forgecdn.net"),mods/pilot.CARBON,pilot.CARBON_SHA)
    expected={pilot.PREGEN,pilot.CARBON}
    if not a.tectonic_only: expected.add(FILE)
    if a.tectonic or a.tectonic_only:
        stage_c1_pins(mods,pilot.download)
        expected.update(name for name,_,_ in C1_PINS)
        (evidence/"worldgen-resource-inventory.json").write_text(json.dumps({n:worldgen_inventory(mods/n) for n in sorted(expected) if n in (FILE,TECTONIC,LITHOSTITCHED)},indent=2))
    if a.alex:
        stage_c1_pins(mods,pilot.download,C2_PINS)
        expected.update(name for name,_,_ in C2_PINS)
        config=server/"config"/"alexscaves_biome_generation"
        config.mkdir(parents=True)
        for name,content in ALEX_CONFIG.items():
            (config/(name+".json")).write_text(content)
        (evidence/"alex-config.json").write_text(json.dumps(ALEX_CONFIG,indent=2))
    if {f.name for f in mods.iterdir()}!=expected: raise ValueError("unexpected roster")
    if a.aquifer_candidate:
        from run_worldgen_aquifer_candidate import stage_candidate,JAR_NAME
        stage_candidate(server,evidence,mods,LITHOSTITCHED,a.candidate_jar)
        if a.candidate_jar is not None: expected.add(JAR_NAME)
    if {f.name for f in mods.iterdir()}!=expected: raise ValueError("unexpected corrected roster")
    metadata={name:read_native_metadata(mods/name) for name in sorted(expected)}
    for name in sorted(expected):
        metadata.update(embedded_metadata(mods/name))
    (evidence/"native-metadata.json").write_text(json.dumps(metadata,indent=2,default=str))
    closure=dependency_closure(metadata,a.tectonic or a.tectonic_only)
    if a.tectonic_only and ({'infinity_cave','alexscaves'} & closure['mod_ids'].keys()):
        raise ValueError('contaminated Tectonic-only control')
    if a.alex and not {"alexscaves","codxlib"} <= closure["mod_ids"].keys():
        raise ValueError("C2 expected native mod IDs missing")
    (evidence/"dependency-closure.json").write_text(json.dumps(closure,indent=2))
    print("CAVE_DEPENDENCY_CLOSURE "+json.dumps(closure),flush=True)
    if a.pins_only: return 0
    if a.router_candidate:
        from generate_worldgen_router_pack import generate,PACK
        generate(mods,server/"world"/"datapacks"/PACK)
        shutil.copytree(server/"world"/"datapacks"/PACK,evidence/PACK)
    installer=server/"installer.jar"
    installer_sha=pilot.download(f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{pilot.LOADER}/neoforge-{pilot.LOADER}-installer.jar",installer)
    pilot.run(["java","-jar","installer.jar","--installServer"],server,900)
    installer.unlink()
    (server/"eula.txt").write_text("eula=true\n")
    (server/"user_jvm_args.txt").write_text("-Xms2G\n-Xmx6G\n"+("-Dmixin.debug.export=true\n-Dmixin.debug.export.filter=net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator\n" if a.aquifer_candidate else ""))
    (server/"server.properties").write_text(
        f"server-ip=127.0.0.1\nserver-port=25565\nlevel-name=world\nlevel-seed={pilot.SEED}\n"
        "level-type=minecraft:normal\nonline-mode=true\nwhite-list=true\nenforce-whitelist=true\n"+
        ("initial-enabled-packs=vanilla,mod_data,infinity_cave,tectonic,file/tmm-cave-router\n" if a.router_candidate else "")+
        "enable-rcon=false\nenable-query=false\nview-distance=6\nsimulation-distance=4\n"
        "max-tick-time=-1\nspawn-protection=0\ngenerate-structures=true\n")
    pilot.INNER=INNER;pilot.BUFFER=BUFFER;pilot.RADIUS=12
    pilot.START="pregen start gen radius tmm_audit SQUARE 0 0 12 minecraft:overworld NORMAL_GEN"
    (evidence/"provenance.json").write_text(json.dumps({"mode":"tectonic-only" if a.tectonic_only else "infinity-tectonic-alex-aquifer-candidate" if a.alex and a.aquifer_candidate else "infinity-cave-tectonic-aquifer-candidate" if a.aquifer_candidate else "infinity-cave-alex" if a.alex else "infinity-cave-tectonic" if a.tectonic else "original-infinity-cave-control","minecraft":"1.21.1",
        "loader":pilot.LOADER,"tools":TOOLS,"seed":pilot.SEED,"bounds":INNER,"buffer":BUFFER,
        "generation_command":pilot.START,"installer_sha256":installer_sha,
        "mods_sha256":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in mods.iterdir()},
        "metadata_repaired":False,"router_candidate":a.router_candidate},indent=2))
    # If the original artifact is rejected, generate raises with server.log and
    # execution.json preserved. Never silently repair, retry or advance the matrix.
    try:
        if a.alex:
            from run_worldgen_alex_target import generate_alex
            result=generate_alex(pilot,server,evidence,reader,census_blocks,router_candidate=a.router_candidate)
        else:
            result=pilot.generate(server,evidence,900,False)
    finally:
        if a.aquifer_candidate:
            from run_worldgen_aquifer_candidate import diagnose_picker
            diagnose_picker(server,evidence)
    summary=census_blocks(server/"world/region",reader,min_section=-4 if a.tectonic_only else -8)
    (evidence/"block-census.json").write_text(json.dumps(summary,indent=2,sort_keys=True))
    print("CAVE_CONTROL "+json.dumps({k:v for k,v in summary.items() if k not in ("blocks_by_y","biome_quarts_by_section","errors","surface_world_surface")}),flush=True)
    level=reader.NBT(gzip.decompress((server/"world/level.dat").read_bytes())).root()["Data"]
    gen=level.get("WorldGenSettings",{}).get("dimensions",{}).get("minecraft:overworld",{})
    (evidence/"effective-overworld.json").write_text(json.dumps({"generator":gen,"datapacks":level.get("DataPacks")},indent=2))
    deep=Counter()
    for y in range(-128,-64): deep.update(summary["blocks_by_y"].get(y,{}))
    surface=summary["surface_world_surface"]
    print("CAVE_DEEP "+json.dumps(dict(deep)),flush=True)
    print("CAVE_SURFACE "+json.dumps({k:v for k,v in surface.items() if k not in ("by_chunk","histogram")}),flush=True)
    print("CAVE_GENERATOR "+json.dumps({"settings":gen.get("generator",{}).get("settings"),"datapacks":level.get("DataPacks")}),flush=True)
    if a.router_candidate and "file/tmm-cave-router" not in level.get("DataPacks",{}).get("Enabled",[]):
        raise ValueError("router candidate not enabled in saved world")
    if a.tectonic_only:
        if gen.get("generator",{}).get("settings")!="minecraft:overworld" or "tectonic" not in level.get("DataPacks",{}).get("Enabled",[]):
            raise ValueError("Tectonic-only effective generator/datapack mismatch")
    if a.aquifer_candidate:
        from run_worldgen_aquifer_candidate import assess_candidate
        assessment=assess_candidate(summary,level,(evidence/"server.log").read_text(errors="replace"))
        (evidence/"aquifer-candidate-assessment.json").write_text(json.dumps(assessment,indent=2))
        print("AQUIFER_CANDIDATE_ASSESSMENT "+json.dumps(assessment),flush=True)
        result=int(bool(result) or not assessment["screen_pass"])
    return int(bool(result) or not summary["complete"] or bool(surface["errors"]) or surface["columns"]!=summary["expected_chunks"]*256)

if __name__=="__main__": raise SystemExit(main())
