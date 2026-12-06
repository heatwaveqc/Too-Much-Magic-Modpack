#!/usr/bin/env python3
"""Read-only preview of approved #954 residual and exact active pack audit."""
import base64, json, re, subprocess, sys, tempfile, tomllib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="be7e88b61f6332316c79919bb7f58fb2c9f85f88"
DONOR="b90c7a6e0aa0288ae9108e3469f6a2c4ea4119b0"
MAIN="272dd597661cc6396b7f108779482e6c40f17a20"
def git(*args): return subprocess.check_output(["git",*args],cwd=ROOT)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def load(p): return json.loads((ROOT/p).read_text())
def dump(p,x): (ROOT/p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+"\n")
require(git("rev-parse","HEAD^").decode().strip()==BASE,"Unexpected preview parent")
require(not git("status","--porcelain").strip(),"Dirty checkout")
index=tomllib.loads((ROOT/"index.toml").read_text())
indexed={x["file"] for x in index["files"]}
target="kubejs/data/tmm/pe_custom_conversions/apotheosis_materials.json"
raw=git("show",DONOR+":"+target)
before=load(target); after=json.loads(raw)
require(after["values"]["before"][:-1]==before["values"]["before"],"Unexpected material anchors")
want={"type":"projecte:item","id":"apotheosis:sigil_of_malice","emc_value":1179648}
require(after["values"]["before"][-1]==want and after["values"]["after"]==[want],"Unapproved donor delta")
(ROOT/target).write_bytes(raw)
policy="manifest/emc-coverage-policy.json"
p=load(policy)
d=json.loads(git("show",DONOR+":"+policy))
require(d["non_transmutable_trophy_exceptions"]==["apotheosis:sigil_of_supremacy"],"Wrong trophy decision")
require("non_transmutable_trophy_exceptions" not in p and len(p["non_transmutable_entitlement_exceptions"])==21,"Unexpected policy changes")
p["non_transmutable_trophy_exceptions"]=d["non_transmutable_trophy_exceptions"]
p["coverage_target"]+=" and the explicit Supremacy combat trophy"
p["exception_policy"]+=" Supremacy (apotheosis:sigil_of_supremacy) is an owner-approved earned-only, non-transmutable trophy (#954); no positive EMC."
p["balancing_and_hazards"].append("Malice remains positive at 1,179,648 base EMC before/after; Supremacy must remain zero or absent. Native Economy ApprovedExclusionsMapper owns zero mapping; runtime burn/learn/output denial remains QA.")
dump(policy,p)
fixture="scripts/verify_emc_coverage_audit.py"
f=(ROOT/fixture).read_text()
anchor='print("PASS: all ordinary items require positive EMC; exact protected documents/entitlements must have zero or absent EMC")'
require(f.count(anchor)==1,"Fixture drift")
(ROOT/fixture).write_text(f.replace(anchor,'''trophy="apotheosis:sigil_of_supremacy"
malice="apotheosis:sigil_of_malice"
assert trophy in protected and malice not in exceptions
for scale in (1,100):
    assert mod.analyze({trophy,malice},{malice:1179648*scale},exceptions,protected)["complete"]
    bad=mod.analyze({trophy,malice},{trophy:scale,malice:1179648*scale},exceptions,protected)
    assert not bad["complete"] and bad["positive_non_transmutable_exception_ids"]==[trophy]
    assert not mod.analyze({trophy,malice},{},exceptions,protected)["complete"]
material=json.loads((ROOT/"kubejs/data/tmm/pe_custom_conversions/apotheosis_materials.json").read_text())
for timing in ("before","after"):
    assert [x["emc_value"] for x in material["values"][timing] if x.get("id")==malice]==[1179648]
print("PASS: protected documents, entitlements and Supremacy must have zero or absent EMC; Malice remains positive")'''))
# Scan actual indexed sources, not donor trees. Preserve exact base anchors.
conversions=sorted(x for x in indexed if "/pe_custom_conversions/" in x and x.endswith(".json"))
scripts=sorted(x for x in indexed if re.fullmatch(r"kubejs/(server_scripts|startup_scripts|client_scripts)/.+\.js",x))
def walk(x):
    if isinstance(x,dict):
        if "emc_value" in x: yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
rows=[]
for path in conversions:
    anchors=list(walk(load(path)))
    for row in anchors:
        value=row["emc_value"]
        if type(value) is int and value>0:
            require(value<=((2**63-1)//100),"Unrepresentable mapped anchor "+path)
    rows.append({"path":path,"anchors":len(anchors),"positive_integer_anchors":sum(type(x["emc_value"]) is int and x["emc_value"]>0 for x in anchors),"special_values":sorted({str(x["emc_value"]) for x in anchors if type(x["emc_value"]) is not int or x["emc_value"]<=0})})
hits=[]
for path in scripts:
    lines=[{"line":i,"text":l[:220]} for i,l in enumerate((ROOT/path).read_text().splitlines(),1) if re.search(r"\bemc\b|EMCMappingHandler|IEMCProxy|setEmc|consumeEmc|projecte|projectexpansion",l,re.I)]
    if lines: hits.append({"path":path,"lines":lines})
report="docs/qa/emc-denomination-source-audit-20261205.json"
dump(report,{"schema":1,"base":BASE,"donor":DONOR,"released_economy_source":"30f2601b832d8c9fb715c3423854d86943109404","approved_residual":"Malice before/after base 1179648, Supremacy explicit zero trophy; retain existing scroll/doc exclusions, no donor Java","conversion_scan":rows,"script_count":len(scripts),"script_hits":hits,"limitations":"Indexed source scan and numeric bound only; not full provider native census or mapping/gameplay proof."})
git("add","-A")
with tempfile.TemporaryDirectory() as td:
    helper=Path(td)/"reconcile_packwiz_locks.py"
    helper.write_bytes(git("show",MAIN+":scripts/reconcile_packwiz_locks.py"))
    subprocess.run([sys.executable,str(helper),"--refresh"],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(helper),"--refresh","--apply"],cwd=ROOT,check=True)
git("add","index.toml","pack.toml")
require({x["file"] for x in tomllib.loads((ROOT/"index.toml").read_text())["files"]}==indexed,"Unexpected installed membership change")
subprocess.run([sys.executable,"scripts/validate.py"],cwd=ROOT,check=True)
subprocess.run([sys.executable,fixture],cwd=ROOT,check=True)
paths=git("diff","--cached","--name-only","-z").decode().strip("\0").split("\0")
require(set(paths)=={target,policy,fixture,report,"index.toml","pack.toml"},"Unexpected delta")
print("TMM_EMC_SCAN "+json.dumps({"conversion_files":len(rows),"anchors":sum(x["anchors"] for x in rows),"scripts":len(scripts),"script_hits":hits},separators=(",",":")),flush=True)
print("TMM_PREVIEW_TREE "+git("write-tree").decode().strip(),flush=True)
for i,p in enumerate(paths):
    raw=(ROOT/p).read_bytes(); blob=git("hash-object",p).decode().strip()
    chunks=[raw[x:x+6000] for x in range(0,len(raw),6000)]
    print("TMM_BLOB_RECORD "+json.dumps(dict(n=i,path=p,blob=blob,chunks=len(chunks),mode="100644"),separators=(",",":")),flush=True)
    for n,c in enumerate(chunks): print(f"TMM_BLOB_DATA {i} {n} "+base64.b64encode(c).decode(),flush=True)
print("TMM_PREVIEW_COMPLETE "+str(len(paths)),flush=True)
