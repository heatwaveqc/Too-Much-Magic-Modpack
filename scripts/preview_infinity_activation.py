#!/usr/bin/env python3
"""Temporary read-only native candidate preview. No game, no downloads/builds."""
import base64, json, subprocess, sys, tempfile, tomllib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="13b7395c366c97c0d3a34fb0d2f9bff87ecc89f3"
MAIN="272dd597661cc6396b7f108779482e6c40f17a20"
def git(*args): return subprocess.check_output(["git",*args],cwd=ROOT)
def req(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads((ROOT/p).read_text())
def dump(p,x): (ROOT/p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+"\n")
req(git("rev-parse","HEAD^").decode().strip()==BASE,"Unexpected preview parent")
req(not git("status","--porcelain").strip(),"Dirty preview")
contract=read("manifest/infinity-compat.json")
req(contract["enabled"] is False,"Already active")
contract["enabled"]=True
contract["expected_semantic_sha256"]="4cce18979a8ffc44339a748e35b6e2079499ec93d2491db89b8aa356d457f878"
m=read("manifest/mods.json"); q=read("manifest/next-qa-target.json")
idx=(ROOT/"index.toml").read_text(); old={x["file"] for x in tomllib.loads(idx)["files"]}
added={"mods/infinity-cave.pw.toml":True,"config/tyr-infinity-compat.json":False,"config/tmm-curious-layout.json":False}
req(not set(added)&old and not any((ROOT/p).exists() for p in added),"Unexpected prior membership")
row=next(row for row in contract["providers"] if row["slug"]=="infinity-cave")
(ROOT/"mods/infinity-cave.pw.toml").write_text('name = "Infinity Cave"\nfilename = '+json.dumps(row["filename"])+'\nside = "both"\n\n[download]\nurl = '+json.dumps(row["url"])+'\nhash-format = "sha512"\nhash = "'+row["sha512"]+'"\n\n[update]\n[update.modrinth]\nmod-id = "DEq97NAA"\nversion = "6XJT5mi4"\n')
entry=next(x for x in m["mods"] if x["id"]=="infinity-cave")
req(entry["desired"] and not entry["enabled_in_pack"],"Unexpected prior decision")
entry.update(enabled_in_pack=True,dependencies_verified=True,packwiz_slug="infinity-cave",release_status="verified_release",note="Owner-approved original publisher pin #830. Static native range anomalous; #833 C0 run 46107620393 and C3 run 46548452453 loaded unmodified original on 1.21.1/21.1.265. No metadata override. Utilities 0.1.2-dev exact five-provider C3 native registry audit 47570994911 and immutable public verification 47573605186. Generate locally in memory, no distributed derived router. Full-roster fresh-world/client/server acceptance still pending.")
req("infinity-cave" not in q["required_mod_ids"],"Already required")
q["required_mod_ids"]=sorted(q["required_mod_ids"]+["infinity-cave"])
q["candidate_artifacts"].append(dict(id="infinity-cave",provider="modrinth",project_id="DEq97NAA",version_id="6XJT5mi4",filename=row["filename"]))
q["notes"].append("2026-12-05 #830: exact original Infinity Cave 0.7, native C3 generation via Utilities 0.1.2-dev; loader-range anomaly superseded by actual unmodified C0/C3 runtime evidence #833. Fresh-world QA pending.")
dump("manifest/mods.json",m);dump("manifest/next-qa-target.json",q);dump("manifest/infinity-compat.json",contract)
dump("config/tyr-infinity-compat.json",contract)
dump("config/tmm-curious-layout.json",dict(schema=1,enabled=True))
report=read("docs/qa/provider-refresh-20261204.json")
rec=report["first_party_release_receipts"]["tmm_safe_spawn"]["worldgen_registry_audit"]["local_generation"]
rec["runtime_activation"]="selected original five pins and indexed both-side config; full-roster acceptance pending"
report["utilities_pack_configuration"]["infinity_cave"]={"config":"config/tyr-infinity-compat.json","semantic_sha256":contract["expected_semantic_sha256"],"upstream_native_run":47570994911,"original_loader_run":46107620393}
report["economy_pack_configuration"]["curious_layout"]={"config":"config/tmm-curious-layout.json","schema":1,"enabled":True,"hold":"Paired immutable Progression and Economy runtime selection required; no mixed installation."}
dump("docs/qa/provider-refresh-20261204.json",report)
for p,meta in added.items():
    idx+='\n[[files]]\nfile = '+json.dumps(p)+'\nhash = "'+'0'*64+'"\n'+('metafile = true\n' if meta else '')
(ROOT/"index.toml").write_text(idx)
git("add","-A")
with tempfile.TemporaryDirectory() as td:
    helper=Path(td)/"reconcile_packwiz_locks.py"
    helper.write_bytes(git("show",MAIN+":scripts/reconcile_packwiz_locks.py"))
    subprocess.run([sys.executable,str(helper),"--refresh"],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(helper),"--refresh","--apply"],cwd=ROOT,check=True)
git("add","index.toml","pack.toml")
req({x["file"] for x in tomllib.loads((ROOT/"index.toml").read_text())["files"]}==old|set(added),"Unexpected membership")
subprocess.run([sys.executable,"scripts/validate.py"],cwd=ROOT,check=True)
subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-p","test_safe_spawn_release.py","-v"],cwd=ROOT,check=True)
sys.path.insert(0,str(ROOT/"scripts"))
from verify_qa_inventory import target_report
report=target_report(ROOT)
req(report["target"]==258 and report["pinned"]==258 and not any(report[k] for k in ("missing","unreviewed_additions","missing_first_party","unreviewed_first_party")),"QA roster mismatch")
paths=git("diff","--cached","--name-only","-z").decode().strip("\0").split("\0")
req(set(paths)==set(added)|{"manifest/mods.json","manifest/next-qa-target.json","manifest/infinity-compat.json","docs/qa/provider-refresh-20261204.json","index.toml","pack.toml"},"Unexpected delta")
print("TMM_PREVIEW_TREE "+git("write-tree").decode().strip(),flush=True)
for i,p in enumerate(paths):
    raw=(ROOT/p).read_bytes(); blob=git("hash-object",p).decode().strip()
    chunks=[raw[x:x+6000] for x in range(0,len(raw),6000)]
    print("TMM_BLOB_RECORD "+json.dumps(dict(n=i,path=p,blob=blob,chunks=len(chunks),mode="100644"),separators=(",",":")),flush=True)
    for n,c in enumerate(chunks): print(f"TMM_BLOB_DATA {i} {n} "+base64.b64encode(c).decode(),flush=True)
print("TMM_PREVIEW_COMPLETE "+str(len(paths)),flush=True)
