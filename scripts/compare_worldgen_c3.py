"""Matched C3/Tectonic-only WORLD_SURFACE comparison, no game launch."""
import json
import sys
from collections import Counter
from pathlib import Path

def compare(c3,tectonic,expected_columns=65536):
    a=c3["surface_world_surface"]; b=tectonic["surface_world_surface"]
    if not c3["complete"] or not tectonic["complete"] or a["errors"] or b["errors"]:
        raise ValueError("Incomplete surface evidence")
    aa=a["by_chunk"]; bb=b["by_chunk"]
    if set(aa)!=set(bb) or any(len(aa[k])!=len(bb[k]) for k in aa):
        raise ValueError("Unmatched coordinates")
    diffs=[(x-y,k,i) for k in sorted(aa) for i,(x,y) in enumerate(zip(aa[k],bb[k]))]
    if len(diffs)!=expected_columns: raise ValueError("Unexpected column count")
    ds=[d for d,k,i in diffs]
    outliers=sorted(diffs,key=lambda x:abs(x[0]),reverse=True)[:20]
    def coordinate(k,i):
        x,z=map(int,k.split(","))
        return [x*16+i%16,z*16+i//16]
    return {"columns":len(ds),"identical":ds.count(0),"mean_signed_delta":sum(ds)/len(ds),
            "mean_absolute_delta":sum(map(abs,ds))/len(ds),"max_absolute_delta":max(map(abs,ds)),
            "min_delta":min(ds),"max_delta":max(ds),"absolute_delta_histogram":dict(Counter(map(abs,ds))),
            "top_outliers":[{"xz":coordinate(k,i),"delta":d} for d,k,i in outliers],
            "limitation":"WORLD_SURFACE includes vegetation/structures; differences conflate Infinity Cave, Alex's Caves and fluid repair. Not a terrain-fidelity acceptance threshold."}

def main():
    root=Path(sys.argv[1])
    mode=sys.argv[4] if len(sys.argv)>4 else "c3"
    if mode not in ("c3","router-c1"): raise ValueError("Unsupported comparator mode")
    result={mode.replace("-","_")+"_exit":int(sys.argv[2]),"tectonic_only_exit":int(sys.argv[3])}
    try:
        a=json.loads((root/(mode+"/block-census.json")).read_text())
        b=json.loads((root/"tectonic-only/block-census.json").read_text())
        pa=json.loads((root/(mode+"/provenance.json")).read_text())
        pb=json.loads((root/"tectonic-only/provenance.json").read_text())
        for k in ("minecraft","loader","seed","bounds","buffer","tools"):
            if pa[k]!=pb[k]: raise ValueError("Unmatched provenance: "+k)
        for k,h in pb["mods_sha256"].items():
            if pa["mods_sha256"].get(k)!=h: raise ValueError("Unmatched common mod: "+k)
        if mode=="router-c1" and (pa.get("router_candidate") is not True or pb.get("router_candidate") is not False): raise ValueError("Incorrect router-candidate provenance")
        result["surface"]=compare(a,b)
        if mode=="router-c1": result["surface"]["limitation"]="WORLD_SURFACE includes vegetation/structures. Combined differences include Infinity and repaired aquifers as well as candidate router; compare historical repaired C1 separately."
    except (OSError,KeyError,ValueError) as e:
        result["error"]=str(e)
    (root/(mode+"-tectonic-comparison.json")).write_text(json.dumps(result,indent=2))
    print(("C3_TECTONIC_COMPARISON " if mode=="c3" else "ROUTER_C1_TECTONIC_COMPARISON ")+json.dumps(result),flush=True)
    return int("error" in result)

if __name__=="__main__": raise SystemExit(main())
