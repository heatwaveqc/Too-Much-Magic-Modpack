#!/usr/bin/env python3
"""Read-only exact two approved publisher pin preview; no assembly or game."""
import base64, hashlib, json, subprocess, sys, tempfile, tomllib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="9ca743aa6263cda631719cbafe25ed62889880dc"
MAIN="a4356c75168990844a667995d4b3ef162c294c08"
ROWS=[
 dict(id="inkbound",name="Inkbound: A Mystcraft Remake",category="magic",version="1.0.2",native="1.0.2",filename="Inbound-1.0.2-Neoforge-1.21.1.jar",project_id=1715082,file_id=9829878,sha512="5bb900f48115eb0dfcbf5adfe5c8759f9501df86c1cc17a354f0daecffa364c22858b93998fe3c23981b31e7a5a111ca79200d78ace0f422c8c4492bbdecbce1",sha1="b2546209e3a95e0bb133ed858801b0c4c6d2f93b",source="https://www.curseforge.com/minecraft/mc-mods/inkbound-a-mystcraft-remake/files/9829878",note="Owner approved #905. Exact JAR audit 47547832579: MC [1.21.1,1.21.2), NeoForge [21.1.100,), Modonomicon [1.120.7,), optional client JEI [19.0,). No new dependency or JEI installation; existing Modonomicon 1.123.2. #906 Age persistence, new author deletion, limits, travel, material exclusions and EMI QA pending."),
 dict(id="einsargen",name="Einsargen",category="magic",version="1.1.9",native="1.1.8",filename="einsargen-1.21.1-neoforge-1.1.9.jar",project_id=1748434,file_id=9746090,sha512="fdb7d66fa3d876b55c7e96c005a01e3370cfecebf3e50b0441a11a89a543134c7d0943f0e514acaa9dd3d7c20034e2c7b9beb25b6e02a76d0a80befc64756633",sha1="7082d138e5a7949d9972613b424543d403f72aef",source="https://www.curseforge.com/minecraft/mc-mods/einsargen/files/9746090",note="Owner approved #898. Exact JAR audit 47547832579: publisher file 1.1.9 declares native 1.1.8; preserve actual original bytes. MC [1.21.1,1.22), NeoForge [21.1,), no additional declared dependencies or JarJar. Native accessory, blood, dimensions, minions, boss, EMC and multiplayer QA pending. No duplicate standalone Necronomicon.")
]
def git(*args):
 return subprocess.check_output(["git",*args],cwd=ROOT)
def req(ok,msg):
 if not ok: raise ValueError(msg)
def read(p): return json.loads((ROOT/p).read_text())
def dump(p,x): (ROOT/p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+"\n")
req(git("rev-parse","HEAD^").decode().strip()==BASE,"Unexpected preview parent")
req(not git("status","--porcelain").strip(),"Dirty preview")
m=read("manifest/mods.json"); q=read("manifest/next-qa-target.json")
idx=(ROOT/"index.toml").read_text(); old={x["file"] for x in tomllib.loads(idx)["files"]}
added=set()
for row in ROWS:
 slug=row["id"];path="mods/"+slug+".pw.toml"
 req(not (ROOT/path).exists() and path not in old and slug not in q["required_mod_ids"] and all(x["id"]!=slug for x in m["mods"]+m["excluded"]),"Duplicate "+slug)
 pin=f'name = {json.dumps(row["name"])}\nfilename = {json.dumps(row["filename"])}\nside = "both"\n\n[download]\nhash-format = "sha512"\nhash = "{row["sha512"]}"\nmode = "metadata:curseforge"\n\n[update]\n[update.curseforge]\nfile-id = {row["file_id"]}\nproject-id = {row["project_id"]}\n'
 (ROOT/path).write_text(pin)
 idx+='\n[[files]]\nfile = '+json.dumps(path)+'\nhash = "'+'0'*64+'"\nmetafile = true\n'
 added.add(path)
 m["mods"].append(dict(id=slug,name=row["name"],category=row["category"],desired=True,version=row["version"],release_status="verified_release",source=row["source"],enabled_in_pack=True,dependencies_verified=True,curseforge_project_id=row["project_id"],candidate_file_id=row["file_id"],packwiz_slug=slug,note=row["note"]+" Publisher reference only; All Rights Reserved; no JAR bytes redistributed."))
 q["required_mod_ids"].append(slug)
 q["candidate_artifacts"].append(dict(id=slug,provider="curseforge",project_id=row["project_id"],file_id=row["file_id"],filename=row["filename"]))
q["required_mod_ids"].sort()
q["notes"].append("2026-12-05 #905/#898: owner-approved Inkbound 1.0.2 and Einsargen publisher 1.1.9 (native 1.1.8), exact publisher artifact audit run 47547832579. Both-side native declared dependency ranges satisfied; no JAR redistribution. Next authorized fresh-world QA required.")
dump("manifest/mods.json",m);dump("manifest/next-qa-target.json",q)
dump("docs/qa/inkbound-einsargen-pins-20261205.json",dict(schema=1,audit_run=47547832579,audit_job=145760395686,source=BASE,rows=ROWS,qa="offline declared dependency closure only; actual runtime and provider installer untested"))
(ROOT/"index.toml").write_text(idx)
git("add","-A")
with tempfile.TemporaryDirectory() as td:
 helper=Path(td)/"reconcile_packwiz_locks.py";helper.write_bytes(git("show",MAIN+":scripts/reconcile_packwiz_locks.py"))
 subprocess.run([sys.executable,str(helper),"--refresh"],cwd=ROOT,check=True)
 subprocess.run([sys.executable,str(helper),"--refresh","--apply"],cwd=ROOT,check=True)
git("add","index.toml","pack.toml")
req({x["file"] for x in tomllib.loads((ROOT/"index.toml").read_text())["files"]}==old|added,"Unexpected installed membership")
subprocess.run([sys.executable,"scripts/validate.py"],cwd=ROOT,check=True)
sys.path.insert(0,str(ROOT/"scripts"))
from verify_qa_inventory import target_report
report=target_report(ROOT)
req(report["target"]==257 and report["pinned"]==257 and not any(report[k] for k in ("missing","unreviewed_additions","missing_first_party","unreviewed_first_party")),"QA roster mismatch")
paths=git("diff","--cached","--name-only","-z").decode().strip("\0").split("\0")
req(set(paths)==added|{"manifest/mods.json","manifest/next-qa-target.json","docs/qa/inkbound-einsargen-pins-20261205.json","index.toml","pack.toml"},"Unexpected delta")
print("TMM_PREVIEW_TREE "+git("write-tree").decode().strip(),flush=True)
for i,p in enumerate(paths):
 raw=(ROOT/p).read_bytes()
 blob=git("hash-object",p).decode().strip()
 chunks=[raw[x:x+6000] for x in range(0,len(raw),6000)]
 print("TMM_BLOB_RECORD "+json.dumps(dict(n=i,path=p,blob=blob,chunks=len(chunks),mode="100644"),separators=(",",":")),flush=True)
 for n,c in enumerate(chunks): print(f"TMM_BLOB_DATA {i} {n} "+base64.b64encode(c).decode(),flush=True)
print("TMM_PREVIEW_COMPLETE "+str(len(paths)),flush=True)
