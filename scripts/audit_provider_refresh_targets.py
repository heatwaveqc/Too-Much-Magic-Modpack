#!/usr/bin/env python3
"""Bounded changed-JAR audit: no full roster, game, install, or credentials."""
import hashlib,json,pathlib,tempfile,tomllib,urllib.request,urllib.parse,zipfile
from concurrent.futures import ThreadPoolExecutor
ROOT=pathlib.Path(__file__).resolve().parents[1]
data=json.loads((ROOT/"docs/qa/provider-refresh-20261204.json").read_text())
rows=[r for r in data["selected"] if r["verification"]=="pending"]
assert len(rows)<=20
HOSTS={"cdn.modrinth.com","edge.forgecdn.net","mediafilez.forgecdn.net","media.forgecdn.net"}
MAX=256*1024*1024
class Restricted(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        u=urllib.parse.urlparse(newurl)
        if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password:
            raise ValueError("unapproved redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def audit(r):
    row={k:r[k] for k in ("slug","provider","project","version")}
    row["filename"]=r["to"]
    try:
        u=urllib.parse.urlparse(r["url"])
        if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password:
            raise ValueError("unapproved origin")
        hashes={k:hashlib.new(k) for k in ("sha1","sha256","sha512")}
        total=0
        with tempfile.TemporaryFile() as f:
            req=urllib.request.Request(r["url"],headers={"User-Agent":"TMM-bounded-update-audit/1.0"})
            with urllib.request.build_opener(Restricted()).open(req,timeout=40) as src:
                while chunk:=src.read(1024*1024):
                    total+=len(chunk)
                    if total>MAX: raise ValueError("JAR size exceeds bound")
                    for h in hashes.values(): h.update(chunk)
                    f.write(chunk)
            actual={k:h.hexdigest() for k,h in hashes.items()}
            if any(actual.get(k)!=v for k,v in r["hashes"].items()): raise ValueError("advertised digest mismatch")
            f.seek(0)
            with zipfile.ZipFile(f) as z:
                names=z.namelist()
                native=[n for n in ("META-INF/neoforge.mods.toml","META-INF/mods.toml") if n in names]
                if len(native)!=1 or names.count(native[0])!=1 or z.getinfo(native[0]).file_size>512*1024:
                    raise ValueError("missing/ambiguous/oversized native metadata")
                d=tomllib.loads(z.read(native[0]).decode("utf-8"))
                if not d.get("mods"): raise ValueError("native mod IDs absent")
                row.update(status="hash_verified_native_metadata_read",bytes=total,hashes=actual,mods=d["mods"],dependencies=d.get("dependencies",{}))
    except Exception as e:
        row.update(status="audit_hold",reason=type(e).__name__+": "+str(e)[:180])
    return row
if __name__=="__main__":
    import sys
    with ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(audit,rows))
    pathlib.Path(sys.argv[1]).write_text(json.dumps({"baseline":data["baseline"],"survey_head":data["survey_head"],"rows":results,"limit":"No ABI/reverse closure or runtime acceptance"},indent=2,sort_keys=True)+"\n")
    for r in results: print(r["slug"],r["status"],json.dumps(r.get("hashes",{}),sort_keys=True),r.get("reason",""))
    print("verified",sum(r["status"]=="hash_verified_native_metadata_read" for r in results),"of",len(results))
