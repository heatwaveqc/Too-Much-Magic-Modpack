#!/usr/bin/env python3
"""One exact #804 artifact intake. No checkout/execution of donor code, no shared-ref writes."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile
import native_packwiz_merge as native
import reconcile_packwiz_locks as locks

REPO="heatwaveqc/Too-Much-Magic-Modpack"
BASE="b7f2d001e32fb75cbe9b5ce6f8edba0d419ac0f7"
DONOR="444604278581aea30b2e53fa04eb2bad03bc7a5e"
ARTIFACT=15291613746
RUN=46216036517
DIGEST="6731ebfd07ebbf6c7933ec2eede0d4d21753b4a0da0c37ec46d6708e58df0eb2"
BRANCH="integration/candidate/prefab-assets-804-b7f2d001"
COMMAND="/prefab-intake "+BASE+" "+DONOR+" "+DIGEST
NAMES=set("adventurers_inn arcane_forge arcane_sanctum castaways_retreat celestial_observatory chromatic_manor dark_citadel dwarven_foundry elven_garden farmers_homestead hearthkeeper mages_academy sanguine_temple spirit_shrine summoners_lodge witch_cottage witchs_manor wizards_tower".split())
PREFIX="config/tyr_prefab/"
NOTICES={"licenses/arcane-forge-MIT.txt","licenses/hearthkeeper-MIT.txt"}

def api(path,raw=False):
    b=subprocess.check_output(["gh","api","repos/"+REPO+path],timeout=90)
    return b if raw else json.loads(b)

def verify_live():
    if api("/git/ref/heads/test/full-integration")["object"]["sha"]!=BASE: raise ValueError("pack base moved")
    p=api("/pulls/852")
    if p["state"]!="open" or p["draft"] or p["head"]["sha"]!=DONOR or p["base"]["ref"]!="test/full-integration" or p["head"]["repo"]["full_name"]!=REPO: raise ValueError("donor lease changed")
    run=api("/actions/runs/"+str(RUN))
    if run["head_sha"]!=DONOR or run["conclusion"]!="success" or run["head_repository"]["full_name"]!=REPO: raise ValueError("source run changed")
    a=api("/actions/artifacts/"+str(ARTIFACT))
    if a["expired"] or a["name"]!="tyr-prefab-converted-catalog-candidate" or a["workflow_run"]["id"]!=RUN or a["workflow_run"]["head_sha"]!=DONOR or a["digest"]!="sha256:"+DIGEST: raise ValueError("artifact identity mismatch")

def contents(raw):
    if len(raw)>2*1024*1024 or locks.digest(raw)!=DIGEST: raise ValueError("artifact digest mismatch")
    expected={PREFIX+n+".gz" for n in NAMES}|{PREFIX+"houses.json","conversion-report.json"}|NOTICES
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.infolist())!=len(expected) or set(z.namelist())!=expected or any(i.file_size>2*1024*1024 for i in z.infolist()) or z.testzip(): raise ValueError("invalid archive layout")
        data={n:z.read(n) for n in expected}
    catalog=json.loads(data[PREFIX+"houses.json"])
    report=json.loads(data["conversion-report.json"])
    if catalog["schema"]!=1 or report["status"]!="OFFLINE_CONVERSION_ONLY": raise ValueError("bad catalog/report")
    houses={r["id"].removeprefix("tmm:"):r for r in catalog["houses"]}
    reports={r["id"]:r for r in report["houses"]}
    if len(catalog["houses"])!=18 or len(report["houses"])!=18 or set(houses)!=NAMES or set(reports)!=NAMES: raise ValueError("wrong house set")
    for n in NAMES:
        a,b=houses[n],reports[n]
        payload=data[PREFIX+n+".gz"]
        if a["id"]!="tmm:"+n or a["file"]!=n+".gz" or locks.digest(payload)!=a["sha256"] or a["sha256"]!=b["native_sha256"] or len(payload)!=b["compressed_bytes"]: raise ValueError("house digest: "+n)
        with gzip.GzipFile(fileobj=io.BytesIO(payload)) as g:
            expanded=g.read(b["expanded_bytes"]+1)
        if len(expanded)!=b["expanded_bytes"]: raise ValueError("expanded length: "+n)
    if sum(r["entries"] for r in reports.values())!=568149 or sum(r["block_entities"] for r in reports.values())!=2096: raise ValueError("conversion census changed")
    # Keep original notices with the installed catalog; retain report as source evidence.
    result={n:v for n,v in data.items() if n.startswith(PREFIX)}
    result.update({PREFIX+n:data[n] for n in NOTICES})
    result["docs/qa/TYR-PREFAB-804-conversion-report.json"]=data["conversion-report.json"]
    return result

def prepare(data):
    cache={}
    entries,pack=native.snapshot(BASE,cache)
    rows=native.tree_entries(BASE)
    if any(n in rows for n in data): raise ValueError("existing catalog path; no overwrite")
    installed={n:v for n,v in data.items() if n.startswith(PREFIX)}
    if set(installed)&set(entries): raise ValueError("already indexed")
    entries.update({n:{} for n in installed})
    hashes=native.blobs(rows,set(entries)-set(installed),cache)
    hashes.update({n:locks.digest(v) for n,v in installed.items()})
    lines=['hash-format = "sha256"','']
    for n,meta in sorted(entries.items()):
        lines+=["[[files]]","file = "+json.dumps(locks.valid_path(n),ensure_ascii=False),'hash = "'+hashes[n]+'"']
        lines += [k+" = "+str(meta[k]).lower() for k in sorted(meta)]
        lines.append("")
    index=("\n".join(lines)+"\n").encode()
    data.update({"index.toml":index,"pack.toml":locks.render_pack(pack,index)})
    with tempfile.TemporaryDirectory() as tmp:
        env=dict(os.environ,GIT_INDEX_FILE=str(Path(tmp)/"index"))
        native.git("read-tree",BASE,env=env)
        for n,v in sorted(data.items()):
            oid=native.git("hash-object","-w","--stdin",input=v).stdout.strip().decode()
            native.git("update-index","--add","--cacheinfo","100644",oid,n,env=env)
        tree=native.git("write-tree",env=env).stdout.strip().decode()
    actual=set(native.git("diff","--name-only","-z",BASE,tree).stdout.decode().split("\0"))-{""}
    if actual!=set(data) or native.snapshot(tree,cache)[0]!=entries: raise ValueError("unexpected final tree")
    return tree,locks.digest(index),len(entries)

def main():
    p=argparse.ArgumentParser();p.add_argument("--preview",action="store_true");args=p.parse_args()
    if os.environ.get("GITHUB_REPOSITORY")!=REPO: raise ValueError("wrong repository")
    if not args.preview:
        event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        if os.environ.get("GITHUB_EVENT_NAME")!="issue_comment" or os.environ.get("GITHUB_REF")!="refs/heads/main" or event["issue"]["number"]!=975 or event["issue"].get("pull_request") or event["comment"]["body"]!=COMMAND or event["comment"]["user"]["login"]!="heatwaveqc" or event["comment"]["author_association"]!="OWNER" or event["sender"]["login"]!="heatwaveqc": raise ValueError("unauthorized exact intake command")
    verify_live()
    tree,digest,count=prepare(contents(api("/actions/artifacts/"+str(ARTIFACT)+"/zip",raw=True)))
    verify_live()
    receipt={"base":BASE,"donor":DONOR,"artifact":ARTIFACT,"archive_sha256":DIGEST,"tree":tree,"index_sha256":digest,"indexed_files":count,"published":False}
    if not args.preview:
        native.git("config","user.name","TMM artifact intake")
        native.git("config","user.email","integration-candidate@users.noreply.github.com")
        head=native.git("commit-tree",tree,"-p",BASE,input=b"Intake exact reviewed #804 native house assets and notices\n").stdout.strip().decode()
        ref="refs/heads/"+BRANCH
        native.git("-c","credential.helper=","-c","credential.helper=!gh auth git-credential","push","--force-with-lease="+ref+":","https://github.com/"+REPO+".git",head+":"+ref)
        if api("/git/ref/heads/"+BRANCH)["object"]["sha"]!=head: raise ValueError("ref readback mismatch")
        receipt.update(published=True,branch=BRANCH,head=head)
        verify_live()
    print(json.dumps(receipt,indent=2))
    (Path(os.environ["RUNNER_TEMP"])/"prefab-intake.json").write_text(json.dumps(receipt,indent=2)+"\n")
if __name__=="__main__":main()
