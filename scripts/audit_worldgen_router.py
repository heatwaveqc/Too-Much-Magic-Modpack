#!/usr/bin/env python3
"""Offline exact-pin resource graph inventory. No Minecraft execution."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from collections import Counter
from run_worldgen_cave_control import FILE, TECTONIC, LITHOSTITCHED, SHA512, TECTONIC_SHA512, LITHOSTITCHED_SHA512

def read_pack(jar, prefix):
    data={}
    with zipfile.ZipFile(jar) as z:
        assert z.testzip() is None
        for name in sorted(z.namelist()):
            if name.startswith(prefix+"data/") and name.endswith(".json"):
                path=name[len(prefix+"data/"):]
                data[path]=json.loads(z.read(name))
    return data

def references(node):
    if isinstance(node,str) and ":" in node and not node.startswith("#"):
        yield node
    elif isinstance(node,dict):
        for key,value in node.items():
            if key!="type": yield from references(value)
    elif isinstance(node,list):
        for value in node: yield from references(value)

def df_key(path):
    ns,tail=path.split("/",1)
    prefix="worldgen/density_function/"
    if tail.startswith(prefix): return ns+":"+tail[len(prefix):-5]
    return None

def graph(root, functions):
    seen=set(); unknown=set(); stack=list(references(root))
    while stack:
        key=stack.pop()
        if key in seen or key in unknown: continue
        if key not in functions:
            unknown.add(key); continue
        seen.add(key)
        stack.extend(references(functions[key]))
    return {"defined":sorted(seen),"external_or_non_density":sorted(unknown)}

def selectors(node,path=""):
    if isinstance(node,dict):
        if node.get("type") in ("minecraft:y_clamped_gradient","minecraft:range_choice","minecraft:interpolated","minecraft:cache_2d","minecraft:flat_cache","minecraft:noise"):
            typ=node["type"]
            if typ in ("minecraft:y_clamped_gradient","minecraft:range_choice"):
                yield {"path":path,"node":node}
        for k,v in node.items(): yield from selectors(v,path+"/"+k)
    elif isinstance(node,list):
        for i,v in enumerate(node): yield from selectors(v,path+"/"+str(i))

def main(root,out):
    root=Path(root);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for name,expected in [(FILE,SHA512),(TECTONIC,TECTONIC_SHA512),(LITHOSTITCHED,LITHOSTITCHED_SHA512)]:
        if hashlib.sha512((root/name).read_bytes()).hexdigest()!=expected:
            raise ValueError("pin mismatch "+name)
    i=read_pack(root/FILE,"resourcepacks/infinity_cave/")
    t=read_pack(root/TECTONIC,"resourcepacks/tectonic/")
    assert i and t
    ik="infinity_cave/worldgen/noise_settings/overworld.json"
    tk="minecraft/worldgen/noise_settings/overworld.json"
    a,b=i[ik],t[tk]
    funcs_i={df_key(k):v for k,v in i.items() if df_key(k)}
    funcs_t={df_key(k):v for k,v in t.items() if df_key(k)}
    router_a=a["noise_router"];router_b=b["noise_router"]
    fields=sorted(router_a.keys()|router_b.keys())
    conflicts={k for k in funcs_i.keys()&funcs_t.keys() if funcs_i[k]!=funcs_t[k]}
    combined={**funcs_t,**funcs_i}
    report={"noise": {"infinity":a["noise"],"tectonic":b["noise"]},
      "top_level_differences":sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)),
      "router":{k:{"equal":k in router_a and k in router_b and router_a[k]==router_b[k],"infinity_present":k in router_a,"tectonic_present":k in router_b,"infinity":graph(router_a.get(k),combined),"tectonic":graph(router_b.get(k),combined)} for k in fields},
      "density_conflicts":sorted(conflicts),
      "shared_resource_conflicts":sorted(k for k in i.keys()&t.keys() if i[k]!=t[k]),
      "infinity_resources":len(i),"tectonic_resources":len(t),
      "limitations":"Base-pack JSON only; overlays, external vanilla/other-mod resources and native runtime transforms may change effective resolution. External strings are not necessarily density IDs. No candidate pack or runtime validation."}
    (out/"router-report.json").write_text(json.dumps(report,indent=2))
    (out/"router-inputs.json").write_text(json.dumps({"infinity":a,"tectonic":b,"infinity_density":funcs_i,"tectonic_density":funcs_t},indent=2))
    (out/"height-selectors.json").write_text(json.dumps({"infinity":list(selectors(a))+[{"function":k,"selectors":list(selectors(v))} for k,v in funcs_i.items()],"tectonic":list(selectors(b))+[{"function":k,"selectors":list(selectors(v))} for k,v in funcs_t.items()]},indent=2))
    (out/"dimension-and-preset.json").write_text(json.dumps({k:v for k,v in i.items() if "/dimension/" in k or "/dimension_type/" in k or "/world_preset/" in k},indent=2))
    with zipfile.ZipFile(root/TECTONIC) as z:
        (out/"tectonic-pack-metadata.json").write_text(json.dumps({n:json.loads(z.read(n)) for n in z.namelist() if n.endswith("pack.mcmeta")},indent=2))
    with zipfile.ZipFile(root/LITHOSTITCHED) as z:
        classes=[n[:-6].replace("/",".") for n in z.namelist() if n.endswith(".class") and any(x in n.lower() for x in ("noiserouter","wrapnoise","wrappedmarker","modifier","densityfunction"))]
        (out/"lithostitched-class-inventory.json").write_text(json.dumps(classes,indent=2))
    print("ROUTER_HEADER "+json.dumps({k:v for k,v in report.items() if k!="router"}))
    for k,v in report["router"].items():
        print("ROUTER_FIELD "+json.dumps({"field":k,"equal":v["equal"],"infinity":router_a.get(k) if k not in router_a or isinstance(router_a[k],(str,int,float)) else "inline","tectonic":router_b.get(k) if k not in router_b or isinstance(router_b[k],(str,int,float)) else "inline","infinity_defs":len(v["infinity"]["defined"]),"tectonic_defs":len(v["tectonic"]["defined"])}))
    print("ROUTER_AUDIT PASS (static only)")
if __name__=="__main__":
    main(*sys.argv[1:])
