#!/usr/bin/env python3
"""One bounded, read-only native source proposal for TMM #1036.

No checkout of third-party executable code, no remote write, no full roster
download or game execution. Explicit donor paths and source semantics first,
then the canonical native Packwiz lock helper. Only proposed regular blobs
are exported for connector review and expected-head commit.
"""
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BEFORE="51730dba2cc97162a27f1130fd434dacccb81a83"
COIN_BASE="51c8326af08c74f19bee6376f899a6182cd40c28"
COIN="d45891eaba9ba100bcb5f67fc825054162965830"
ART="4b3ab492e9886218506c7ccbcf44364a2734950b"
MAIN="a4356c75168990844a667995d4b3ef162c294c08"
AUDIT="2be530861eb1c329c1758286b48d79a792e8e327"
ROUTER="kubejs/data/infinity_cave/worldgen/noise_settings/overworld.json"
ROUTER_SHA="d30134002105ac9f0d80e1fdd6ee6e5bec3bebf8b8c883ee86aa9be0c9d4c6ec"
CAVE_SHA="e96cb77cf8fb3ff1fa6af7bd08a57e5cad017be3917b91b3ecec781d5886f7c137d84a3e4f3bb90d2d7500e9ff2d678663dea3060fa803e024a439a26a4125a3"
CAVE_FILE="infinity_cave-0.7-NeoForge-1.21.1.jar"
CAVE_PIN="mods/infinity-cave.pw.toml"
REPORT="docs/qa/provider-refresh-20261204.json"
ART_SOURCE="manifest/quest_drafts/ars_nouveau.json"
ART_RUNTIME="manifest/quest_drafts/runtime/ars_nouveau_runtime.json"
ART_NAMES=("title","workshop","grove","elemental")
ART_PATHS=["kubejs/assets/tmm/textures/questpics/ars_nouveau/"+name+".png" for name in ART_NAMES]
COIN_PATHS=[
    "config/ProjectE/custom_emc.json",
    "config/bountiful/bounty_pools/tmm_culinary_rews.json",
    "config/bountiful/bounty_pools/tmm_fishing_rews.json",
    "config/bountiful/bounty_pools/tmm_hunting_rews.json",
    "config/ftbquests/quests/chapters/basic_progression.snbt",
    "config/ftbquests/quests/lang/en_us.snbt",
    "config/qshop/shops/tmm.json",
    "docs/MERCHANT-CURRENCY-523.md",
    "kubejs/data/replication/tags/item/cant_be_disintegrated.json",
    "kubejs/data/replication/tags/item/cant_be_scanned.json",
    "kubejs/data/replication/tags/item/skip_calculation.json",
    "kubejs/data/tmm/recipe/matter_values/adventurer_coin.json",
    "kubejs/server_scripts/bootstrap.js",
    "kubejs/startup_scripts/adventurer_coin.js",
    "manifest/adventurer-shop-policy.json",
    "manifest/bountiful-current-economy-review.json",
    "manifest/bountiful-live-pilot-integration.json",
    "manifest/emc-coverage-policy.json",
    "manifest/quest_content.json",
    "manifest/quest_content_resolved.json",
    "manifest/quest_shop_catalog.json",
    "manifest/resource-sale-pricing.json",
    "scripts/audit_emc_coverage.py",
    "scripts/generate_adventurer_shop.py",
    "scripts/test_generate_adventurer_shop.py",
    "scripts/verify_emc_coverage_audit.py",
]
def git(*args,check=True):
    return subprocess.run(["git",*args],cwd=ROOT,check=check,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
def sha(data):
    return hashlib.sha256(data).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):
    return json.loads((ROOT/path).read_text())
def write(path,data):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
def dump(path,data):
    write(path,(json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())
def show(ref,path):
    return git("show",ref+":"+path)
def blob(ref,path):
    out=git("ls-tree",ref,"--",path).decode().strip()
    if not out:return None
    mode,kind,digest=out.split("\t",1)[0].split()
    require(mode in ("100644","100755") and kind=="blob","Unexpected nonregular donor path: "+path)
    return digest
def patch(path,old,new):
    text=(ROOT/path).read_text()
    require(text.count(old)==1,"Expected unique patch context: "+path)
    write(path,text.replace(old,new).encode())
def fetch_pin(slug,dest):
    lock=tomllib.loads((ROOT/"mods"/(slug+".pw.toml")).read_text())
    d=lock["download"]
    require(d["url"].startswith(("https://cdn.modrinth.com/","https://edge.forgecdn.net/")),"Unexpected provider URL")
    with urllib.request.urlopen(urllib.request.Request(d["url"],headers={"User-Agent":"TMM-static-next-build-review"}),timeout=90) as f:
        data=f.read(250_000_001)
    require(len(data)<=250_000_000 and hashlib.new(d["hash-format"],data).hexdigest()==d["hash"],"Exact provider pin mismatch: "+slug)
    file=dest/lock["filename"];file.write_bytes(data)
    with zipfile.ZipFile(file) as z: require(z.testzip() is None,"Provider CRC failure: "+slug)
    return file
def copy_coin():
    for path in COIN_PATHS:
        require(blob(BEFORE,path)==blob(COIN_BASE,path),"Coin source conflict: "+path)
        require(blob(COIN,path) is not None,"Missing approved coin source: "+path)
        write(path,show(COIN,path))
        (ROOT/path).chmod(0o755 if git("ls-tree",COIN,"--",path).startswith(b"100755 ") else 0o644)
    q="scripts/validate_quests.py"
    patch(q,'len(qshop["tabs"]) == len(shop["categories"]) + 1','len(qshop["tabs"]) == len(shop["categories"]) + 2')
    patch(q,'{("BUY", "tmm:coin", 1, 1, "coins"), ("SELL", "tmm:coin", 1, 1, "coins")}', '{("BUY", "tmm:coin", 1, 1, "coins"), ("SELL", "tmm:coin", 1, 1, "coins"), ("BUY", "tmm:penny", 16, 1, "coins"), ("SELL", "tmm:penny", 16, 1, "coins")}')
    patch(q,'    offers = []\n    for category, tab in zip(shop["categories"], qshop["tabs"]):','''    scroll_tab=qshop["tabs"][-2]
    policy=json.loads((ROOT/"manifest/emc-coverage-policy.json").read_text())
    expected_scrolls=set(policy["non_transmutable_entitlement_exceptions"])
    ensure(scroll_tab["uuid"]=="tmm-curious-scrolls" and len(scroll_tab["entries"])==21,"Missing exact entitlement tab")
    ensure({e["item"]["item"] for e in scroll_tab["entries"]}==expected_scrolls,"Entitlement IDs drift")
    ensure(all(e["type"]=="BUY" and e["currency"]=="coins" and e["item"]["count"]==1 and 16<=e["price"]<=1024 for e in scroll_tab["entries"]),"Invalid entitlement trade")
    offers = []
    for category, tab in zip(shop["categories"], qshop["tabs"]):''')
    # Product Economy already accepts caller's effective currency value; do not
    # overwrite it with the obsolete hard-coded embedded DiamondStockPricing.
    patch("scripts/audit_emc_snapshot.py",
          "from audit_emc_coverage import analyze, emc_values, items, ROOT",
          "from audit_emc_coverage import analyze, emc_values, items, policy_exclusions, non_transmutable_exclusions, ROOT")
    patch("scripts/audit_emc_snapshot.py",
          '    exclusions = set(policy["explicitly_tiny_exceptions"])\n    exclusions.update(policy.get("non_transmutable_document_exceptions", []))\n    report = analyze(registry, mapped, exclusions)',
          '    report = analyze(registry, mapped, policy_exclusions(policy), non_transmutable_exclusions(policy))')
    p="tests/test_bountiful_distribution.py"
    patch(p,'self.assertEqual(listed,[("supplies",["bountiful:bountyboard",1,5])])','self.assertEqual(listed,[("supplies",["bountiful:bountyboard",1,20])])')
    patch(p,'self.assertEqual(entries[0]["price"],5)','self.assertEqual(entries[0]["price"],20)')
    patch(p,'self.assertEqual({x["id"]:x["emc"] for x in contents["entries"]},{"bountiful:decree":0,"bountiful:bounty":0,"tmm:coin":64})',
          '''values={x["id"]:x["emc"] for x in contents["entries"]}
        self.assertEqual(len(values),len(contents["entries"]))
        self.assertEqual({k:values[k] for k in ("bountiful:decree","bountiful:bounty","tmm:coin","tmm:penny")},{"bountiful:decree":0,"bountiful:bounty":0,"tmm:coin":16,"tmm:penny":1})
        policy=json.loads((ROOT/"manifest/emc-coverage-policy.json").read_text())
        self.assertEqual(len(policy["non_transmutable_entitlement_exceptions"]),21)
        self.assertTrue(all(values.get(k)==0 for k in policy["non_transmutable_entitlement_exceptions"]))''')
    # Regression: positive protected items must fail the completed snapshot,
    # not be treated as an ordinary approved zero-value exception.
    p="scripts/test_audit_emc_snapshot.py"
    patch(p,"    def test_source_sha_mismatch_is_rejected(self):",'''    def test_positive_protected_item_is_not_accepted(self):
        self.mapped["bountiful:bounty"]={"emc":16}
        self.status.update(mapped_positive=2,unmapped=2,unmapped_ids=["minecraft:glass_pane","modx:missing"])
        self.meta.update(mapped_positive=2,unmapped=2)
        self.write()
        report=validate(self.folder,SHA)
        self.assertEqual(report["positive_non_transmutable_exception_ids"],["bountiful:bounty"])
        self.assertFalse(report["complete"])

    def test_source_sha_mismatch_is_rejected(self):''')
    # Preserve all base prices. Multiplier remains the not-yet-released
    # standalone Economy's responsibility, not an eager x100 file rewrite.
    config=read("config/ProjectE/custom_emc.json")
    values={r["id"]:r["emc"] for r in config["entries"]}
    require(values["tmm:coin"]==16 and values["tmm:penny"]==1,"Coin anchor drift")
    policy=read("manifest/emc-coverage-policy.json")
    ids=set(policy["non_transmutable_entitlement_exceptions"])
    require(len(ids)==21 and all(values.get(x)==0 for x in ids),"Scroll zero anchor drift")
    for name in ("cant_be_scanned","cant_be_disintegrated","skip_calculation"):
        tag=read("kubejs/data/replication/tags/item/"+name+".json")
        require(tag=={"replace":False,"values":sorted(ids)} or (tag.get("replace") is False and set(tag["values"])==ids and len(tag["values"])==21),"Scroll tag drift")
    report=read(REPORT)
    report["economy_pack_configuration"]["coin"].update(current=16,status="staged base denomination from exact #890 donor; effective x100 activation and native acceptance pending",donor_head=COIN,scroll_ids=sorted(ids))
    dump(REPORT,report)
def restore_art():
    donor_design=json.loads(show(ART,ART_SOURCE))
    design=read(ART_SOURCE)
    for field in ("archetype","positions","art"):
        design["presentation"][field]=donor_design["presentation"][field]
    dump(ART_SOURCE,design)
    donor_runtime=json.loads(show(ART,ART_RUNTIME))
    runtime=read(ART_RUNTIME)
    require(len(runtime["quests"])==len(donor_runtime["quests"])==82,"Ars node count")
    donor={q["key"]:q for q in donor_runtime["quests"]}
    for q in runtime["quests"]:
        d=donor[q["key"]]
        require({k:v for k,v in q.items() if k!="position"}=={k:v for k,v in d.items() if k!="position"},"Ars semantics changed: "+q["key"])
        q["position"]=d["position"]
    runtime["validation"]["limitations"]=donor_runtime["validation"]["limitations"]
    dump(ART_RUNTIME,runtime)
    panels=design["presentation"]["art"]["panels"]
    require([p["key"] for p in panels]==list(ART_NAMES),"Unexpected art inventory")
    for path,panel in zip(ART_PATHS,panels):
        data=show(ART,path)
        require(sha(data)==panel["sha256"],"Artwork digest mismatch: "+path)
        require(data.startswith(b"\x89PNG\r\n\x1a\n") and list(struct.unpack(">II",data[16:24]))==panel["pixel_dimensions"],"Artwork dimensions mismatch")
        write(path,data)
    p="scripts/ars_quest_chapter.py"
    patch(p,"import re\nfrom pathlib import Path","import re\nimport struct\nfrom pathlib import Path")
    patch(p,"def projections(data, positions):",'''def art_images(positions):
    art=read(SOURCE.parent / "ars_nouveau.json")["presentation"]["art"]
    panels=art["panels"]
    require([p["key"] for p in panels]==["title","workshop","grove","elemental"],"Four original Ars panels required")
    lines=["\\timages: ["]
    for panel in panels:
        name=panel["key"]
        resource="tmm:textures/questpics/ars_nouveau/"+name+".png"
        require(panel["resource"]==resource,"Unexpected Ars image resource")
        file=ROOT/"kubejs/assets"/resource.replace(":","/",1)
        raw=file.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==panel["sha256"],"Ars art digest drift "+name)
        require(raw[:8]==b"\\x89PNG\\r\\n\\x1a\\n" and list(struct.unpack(">II",raw[16:24]))==panel["pixel_dimensions"],"Ars PNG dimensions drift "+name)
        x,y=panel["position"];w,h=panel["width"],panel["height"]
        require(w>0 and h>0,"Invalid Ars panel size")
        for key,node in positions.items():
            nx,ny=node["position"];size=node["size"]
            require(abs(x-nx)>=(w+size)/2 or abs(y-ny)>=(h+size)/2,"Ars panel overlaps quest "+key)
        lines.extend(("\\t\\t{",f'\\t\\t\\timage: {quote(resource)}',
                      f"\\t\\t\\tx: {x:.2f}d",f"\\t\\t\\ty: {y:.2f}d",
                      f"\\t\\t\\twidth: {w:.4f}d",f"\\t\\t\\theight: {h:.4f}d",
                      "\\t\\t\\trotation: 0.0d","\\t\\t}," if name!="elemental" else "\\t\\t}"))
    return "\\n".join([*lines,"\\t]"])+"\\n"


def projections(data, positions):''')
    patch(p,"f'\\timages: [ ]\\n\\torder_index: {chapter[\"order_index\"]}","f'{art_images(positions)}\\torder_index: {chapter[\"order_index\"]}")
    import ars_quest_chapter as compiler
    data,positions=compiler.source()
    author,resolved,layout,snbt,locale=compiler.projections(data,positions)
    for path,key,rows in (("manifest/quest_content.json","quests",author),
                          ("manifest/quest_content_resolved.json","quests",resolved),
                          ("manifest/quest_layouts.json","positions",layout)):
        current=read(path)
        before=[q for q in current[key] if q["chapter"]!="Ars Nouveau"]
        current[key]=compiler.replace_section(current[key],rows)
        require([q for q in current[key] if q["chapter"]!="Ars Nouveau"]==before,"Non-Ars drift "+path)
        dump(path,current)
    for path in ("config/ftbquests/quests/chapters/ars_nouveau.snbt","manifest/quest_drafts/runtime/ars_nouveau.snbt"):
        write(path,snbt.encode())
    require((ROOT/"manifest/quest_drafts/runtime/ars_nouveau_locale.snbt").read_text()==locale,"Unexpected locale change")
    compiler.check_installed()
    print("PASS restored original four panels and 82 approved layout nodes, no quest semantic changes",flush=True)
def terrain(artifact,td):
    archive=artifact.read_bytes()
    require(sha(archive)=="e0eba209d3b9c43934d6a75a8456d6cd7a5d7ebf2fac5830a5abc9a699917363","C3 evidence artifact mismatch")
    with zipfile.ZipFile(artifact) as z:
        raw=z.read("tmm-cave-router/data/infinity_cave/worldgen/noise_settings/overworld.json")
        require(sha(raw)==ROUTER_SHA,"Validated router bytes changed")
        prov=json.loads(z.read("provenance.json"))
        require(prov["router_candidate"] and not prov["metadata_repaired"] and prov["loader"]=="21.1.265","C3 provenance mismatch")
        native=json.loads(z.read("native-metadata.json"))
    pin='name = "Infinity Cave"\nfilename = "'+CAVE_FILE+'"\nside = "both"\n\n[download]\nurl = "https://cdn.modrinth.com/data/DEq97NAA/versions/6XJT5mi4/'+CAVE_FILE+'"\nhash-format = "sha512"\nhash = "'+CAVE_SHA+'"\n\n[update]\n[update.modrinth]\nmod-id = "DEq97NAA"\nversion = "6XJT5mi4"\n'
    require(not (ROOT/CAVE_PIN).exists() and not (ROOT/ROUTER).exists(),"Unexpected existing Infinity production files")
    write(CAVE_PIN,pin.encode())
    providers={}
    for slug in ("infinity-cave","tectonic","lithostitched","alexs-caves-continued","codxlib"):
        m=tomllib.loads((ROOT/"mods"/(slug+".pw.toml")).read_text())
        providers["mods/"+slug+".pw.toml"]={"filename":m["filename"],"hash-format":m["download"]["hash-format"],"hash":m["download"]["hash"]}
        require(m["filename"] in prov["mods_sha256"],"C3 provider identity differs: "+slug)
        f=fetch_pin(slug,td)
        require(sha(f.read_bytes())==prov["mods_sha256"][f.name],"C3 exact provider bytes differ: "+slug)
    # Native metadata is a scoped typo, not authority to alter the publisher JAR.
    require(native[CAVE_FILE]["license"]=="LPGE-3-only" and native["tectonic-3.0.28-neoforge-21.1.jar"]["license"]=="MIT","Unexpected exact-provider license metadata")
    # The project/version page explicitly labels Infinity LGPL-3.0-only.
    # Preserve source form and carry exact upstream notices and full licenses.
    tectonic=td/"tectonic-3.0.28-neoforge-21.1.jar"
    with zipfile.ZipFile(tectonic) as z:
        choices=[n for n in z.namelist() if any(x in n.rsplit("/",1)[-1].lower() for x in ("license","copying")) and not n.endswith("/")]
        notices=[z.read(n) for n in choices if b"Permission is hereby granted" in z.read(n)]
    require(notices,"Exact Tectonic MIT copyright/permission notice not found; rights review required")
    notice_root="kubejs/data/tmm/terrain_router_licenses/"
    write(notice_root+"TECTONIC-MIT.txt",notices[0])
    for name in ("LGPL-3","GPL-3"):
        write(notice_root+name+".txt",Path("/usr/share/common-licenses/"+name).read_bytes())
    write(notice_root+"NOTICE.txt",("""TMM combined Infinity Cave/Tectonic noise settings — modified 2026-11-30.
Infinity Cave 0.7 by Frozytime, LGPL-3.0-only (publisher metadata typo LPGE-3-only):
https://modrinth.com/mod/infinity-cave/version/6XJT5mi4
Tectonic 3.0.28 by Apollo, MIT:
https://modrinth.com/mod/tectonic
Combined JSON is provided in its editable source form under LGPL-3.0-only, retaining the Tectonic MIT notice.
Generator and complete modification recipe at immutable TMM audit revision:
https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/"""+AUDIT+"""/scripts/generate_worldgen_router_pack.py
Inputs: exact unmodified publisher jars in mods/ pins. No jar is redistributed.
Changes: extend Infinity noise height to 448; splice all 15 native router fields at -64..-48; retain four deep material rules and one bedrock floor, otherwise Tectonic.
C3 runtime evidence run 46548452453, artifact 15439477494. Actual KubeJS deployment order and full-pack fresh world remain untested.
""").encode())
    write(ROUTER,raw)
    roster=read("manifest/mods.json")
    row=next(x for x in roster["mods"] if x["id"]=="infinity-cave")
    require(not row["enabled_in_pack"],"Infinity already active")
    row.update(enabled_in_pack=True,packwiz_slug="infinity-cave",dependencies_verified=True,
        release_status="experimental_release",note="Owner-approved Dec 5 #830. Exact unmodified 0.7; isolated C0 loader and C1/C3 combined router accepted #837. Utilities picker selected; KubeJS scoped router exact C3 bytes. Full-pack effective holder/pack order and fresh-world gameplay pending. No metadata repair.")
    dump("manifest/mods.json",roster)
    target=read("manifest/next-qa-target.json")
    require("infinity-cave" not in target["required_mod_ids"],"Already required")
    target["required_mod_ids"]=sorted([*target["required_mod_ids"],"infinity-cave"])
    target["notes"].append("2026-12-05 #830/#837/#864/#833: Infinity Cave 0.7 required with exact accepted combined router and published Utilities picker. Original publisher JAR loaded in C0/C3; no metadata patch. Fresh-world full-pack effective holder/order and generation QA pending.")
    dump("manifest/next-qa-target.json",target)
    report=read(REPORT)
    audit=report["first_party_release_receipts"]["tmm_safe_spawn"]["worldgen_registry_audit"]
    audit["installed_router"]={"source_commit":AUDIT,"c1_run":46530625384,"c3_run":46548452453,"c3_artifact":15439477494,
        "archive_sha256":sha(archive),"path":ROUTER,"sha256":ROUTER_SHA,"providers":providers,
        "loader":"21.1.265","placement":"kubejs/data (pack-specific high-priority data override; effective order must be verified in fresh world)",
        "runtime_acceptance":False}
    dump(REPORT,report)
    # Inspect exact KubeJS and Replication native archives, not arbitrary new versions.
    kube=fetch_pin("kubejs",td)
    rep=fetch_pin("replication",td)
    with zipfile.ZipFile(kube) as z:
        names=[n for n in z.namelist() if n.endswith(".class") and any(k in n.lower() for k in ("packfinder","packresources","packrepository","resourcepack","datapack","packsource"))]
    print("KUBEJS_PACK_CLASSES",json.dumps(names),flush=True)
    with zipfile.ZipFile(rep) as z:
        names=[n for n in z.namelist() if n.endswith(".class") and any(k in n.lower() for k in ("tag","matter","scan","disintegrat","replicat"))]
        hits={}
        for key in ("cant_be_scanned","cant_be_disintegrated","skip_calculation"):
            hits[key]=[n for n in names if key.encode() in z.read(n)]
        print("REPLICATION_NATIVE_TAG_CONSTANTS",json.dumps(hits),flush=True)
    # Static resource registration is not actual scanning or production behavior.
    return [CAVE_PIN,ROUTER,*[notice_root+x for x in ("TECTONIC-MIT.txt","LGPL-3.txt","GPL-3.txt","NOTICE.txt")]]
def update_safe_spawn():
    path="scripts/verify_safe_spawn_release.py"
    old='''    # This audit covered a test-only provider, not an installed pack mod.
    for path in (root / "mods").glob("*.pw.toml"):
        metadata = tomllib.loads(path.read_text())
        if metadata.get("filename", "").lower().startswith(("infinity_cave", "infinity-cave")):
            raise ValueError("Infinity Cave installed; require fresh runtime provider review")'''
    new='''    # Historical test-only record remains unchanged. Production admission
    # is conditional on a separate exact C3 receipt, resource and provider locks.
    installed = audit.get("installed_router")
    candidates = []
    for path in (root / "mods").glob("*.pw.toml"):
        metadata = tomllib.loads(path.read_text())
        if metadata.get("filename", "").lower().startswith(("infinity_cave", "infinity-cave")):
            candidates.append(path)
    if installed:
        import hashlib
        if ([str(p.relative_to(root)) for p in candidates] != ["mods/infinity-cave.pw.toml"]
                or installed.get("source_commit") != "2be530861eb1c329c1758286b48d79a792e8e327"
                or installed.get("c1_run") != 46530625384 or installed.get("c3_run") != 46548452453
                or installed.get("c3_artifact") != 15439477494
                or installed.get("archive_sha256") != "e0eba209d3b9c43934d6a75a8456d6cd7a5d7ebf2fac5830a5abc9a699917363"
                or installed.get("path") != "kubejs/data/infinity_cave/worldgen/noise_settings/overworld.json"
                or installed.get("sha256") != "d30134002105ac9f0d80e1fdd6ee6e5bec3bebf8b8c883ee86aa9be0c9d4c6ec"
                or installed.get("loader") != "21.1.265"):
            raise ValueError("Missing exact production C3 route evidence")
        expected = installed["providers"]
        if set(expected) != PROVIDERS | {"mods/infinity-cave.pw.toml","mods/alexs-caves-continued.pw.toml","mods/codxlib.pw.toml"}:
            raise ValueError("Incomplete C3 provider evidence")
        if expected["mods/infinity-cave.pw.toml"] != {"filename":cave["filename"],"hash-format":"sha512","hash":cave["sha512"]}:
            raise ValueError("Production Infinity pin differs from tested original")
        for path,reviewed in expected.items():
            meta=tomllib.loads((root/path).read_text())
            if {"filename":meta["filename"],"hash-format":meta["download"]["hash-format"],"hash":meta["download"]["hash"]}!=reviewed:
                raise ValueError("C3 provider drift: "+path)
        resource=root/installed["path"]
        if not resource.is_file() or hashlib.sha256(resource.read_bytes()).hexdigest()!=installed["sha256"]:
            raise ValueError("Combined router resource missing or changed")
        rows=tomllib.loads((root/"index.toml").read_text())["files"]
        for name in [*expected,installed["path"]]:
            matches=[x for x in rows if x["file"]==name]
            if len(matches)!=1 or hashlib.sha256((root/name).read_bytes()).hexdigest()!=matches[0]["hash"]:
                raise ValueError("C3 resource or provider not indexed exactly: "+name)
        if tomllib.loads((root/"pack.toml").read_text())["versions"]["neoforge"]!=installed["loader"]:
            raise ValueError("C3 loader pin drift")
    elif candidates:
        raise ValueError("Infinity Cave installed without exact reviewed combined router")'''
    patch(path,old,new)
    p="tests/test_safe_spawn_release.py"
    patch(p,'            for name in ("tectonic.pw.toml", "lithostitched.pw.toml"):\n                (root / "mods" / name).write_bytes((ROOT / "mods" / name).read_bytes())',
          '''            audit=report["first_party_release_receipts"]["tmm_safe_spawn"]["worldgen_registry_audit"]
            paths=list(audit["providers"])
            if "installed_router" in audit:
                paths.extend(audit["installed_router"]["providers"])
                paths.extend([audit["installed_router"]["path"],"index.toml","pack.toml"])
            for name in set(paths):
                (root/name).parent.mkdir(parents=True,exist_ok=True)
                (root/name).write_bytes((ROOT/name).read_bytes())''')
    # Include active resources in old Safe Spawn trigger path filter.
    path=".github/workflows/safe-spawn-source-check.yml"
    text=(ROOT/path).read_text()
    text=text.replace("      - 'mods/tectonic.pw.toml'","      - 'mods/tectonic.pw.toml'\n      - 'mods/infinity-cave.pw.toml'\n      - 'mods/alexs-caves-continued.pw.toml'\n      - 'mods/codxlib.pw.toml'\n      - 'kubejs/data/infinity_cave/**'")
    write(path,text.encode())
def relock(additions,td):
    # Explicit reviewed membership only. The native helper computes ALL hashes.
    index=(ROOT/"index.toml").read_text()
    old_entries=tomllib.loads(index)["files"]
    existing={x["file"] for x in old_entries}
    require(not set(additions)&existing and len(additions)==len(set(additions)),"Duplicate reviewed additions")
    for path in sorted(additions):
        index+='\n[[files]]\nfile = '+json.dumps(path)+'\nhash = "'+'0'*64+'"\n'
        if path==CAVE_PIN:index+='metafile = true\n'
    write("index.toml",index.encode())
    git("add","-A")
    helper=td/"reconcile_packwiz_locks.py";helper.write_bytes(show(MAIN,"scripts/reconcile_packwiz_locks.py"))
    subprocess.run([sys.executable,str(helper),"--refresh"],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(helper),"--refresh","--apply"],cwd=ROOT,check=True)
    git("add","index.toml","pack.toml")
    now=tomllib.loads((ROOT/"index.toml").read_text())["files"]
    require({x["file"] for x in now}==existing|set(additions),"Unexpected installed membership delta")
def emit(td):
    # Existing donor blobs can be referenced directly; export only novel
    # source blobs. Large text deltas use exact zero-context Git patches
    # against a named immutable base. Raw chunks are base64 for lossless
    # connector transfer, not generated/hand-edited lock metadata.
    names=git("diff","--cached","--name-only","-z").decode().strip("\0").split("\0")
    tree=git("write-tree").decode().strip()
    print("TMM_PREVIEW_TREE "+tree,flush=True)
    records=[]
    for n,path in enumerate(names):
        row=git("ls-files","-s","--",path).decode().strip().split("\t")[0].split()
        require(row[0] in ("100644","100755") and row[2]=="0","Nonregular or unresolved proposed path")
        sha1=row[1]; data=(ROOT/path).read_bytes()
        record={"n":n,"path":path,"mode":row[0],"blob":sha1,"sha256":sha(data),"size":len(data)}
        if any(blob(ref,path)==sha1 for ref in (BEFORE,COIN,ART)):
            record["kind"]="existing"
            payload=b""
        elif len(data)>100_000 and path.startswith("manifest/") and blob(BEFORE,path):
            base=COIN if path in COIN_PATHS else BEFORE
            record.update(kind="patch",base=base)
            payload=git("diff","--cached","--no-ext-diff","--no-color","--text","-U0",base,"--",path)
        else:
            record["kind"]="raw"
            payload=data
        chunks=[payload[i:i+6000] for i in range(0,len(payload),6000)]
        record["chunks"]=len(chunks)
        records.append(record)
        print("TMM_BLOB_RECORD "+json.dumps(record,separators=(",",":")),flush=True)
        for i,chunk in enumerate(chunks):
            print(f"TMM_BLOB_DATA {n} {i} "+base64.b64encode(chunk).decode(),flush=True)
    (td/"proposal.json").write_text(json.dumps({"tree":tree,"files":records},indent=2)+"\n")
    print("TMM_PREVIEW_COMPLETE "+str(len(records)),flush=True)
def main():
    require(not git("status","--porcelain").strip(),"Preview requires clean exact checkout")
    git("merge-base","--is-ancestor",BEFORE,"HEAD")
    for ref in (BEFORE,COIN_BASE,COIN,ART,MAIN,AUDIT):
        subprocess.run(["git","cat-file","-e",ref+"^{commit}"],check=True,cwd=ROOT)
    # Explicit source intent: all donor paths checked against their old base.
    with tempfile.TemporaryDirectory(prefix="tmm-native-proposal-") as tmp:
        td=Path(tmp)
        copy_coin()
        restore_art()
        # Separate the reviewed coin/artwork changes from the unresolved router rights review.
        additions=list(ART_PATHS)
        additions.extend(p for p in COIN_PATHS if p.startswith("kubejs/data/replication/tags/"))
        relock(additions,td)
        # No strict build hold bypass. Current legacy Economy overlap remains
        # intentionally blocked; check the other target inventory fields.
        subprocess.run([sys.executable,"scripts/validate.py"],check=True)
        emit(td)
        subprocess.run([sys.executable,"scripts/validate_quests.py"],check=True)
        subprocess.run([sys.executable,"scripts/validate_ars_quest_pilot.py"],check=True)
        subprocess.run([sys.executable,"scripts/build_bountiful_live_pilot.py","--verify","--current-economy"],check=True)
        subprocess.run([sys.executable,"-m","unittest","discover","-s","scripts","-p","test_audit_emc_snapshot.py"],check=True)
        subprocess.run([sys.executable,"-m","unittest","discover","-s","scripts","-p","test_generate_adventurer_shop.py"],check=True)
        subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-p","test_bountiful_distribution.py"],check=True)
        from verify_qa_inventory import target_report
        report=target_report()
        require(not any(report[k] for k in ("missing","unreviewed_additions","missing_first_party","unreviewed_first_party")),"QA roster mismatch")
        from verify_safe_spawn_release import verify_receipt
        from first_party_runtime import release_pins
        verify_receipt(ROOT,release_pins()["tmm_safe_spawn"])
        print("PASS native source proposal only; no repository write, game or full build.",flush=True)
if __name__=="__main__": main()
