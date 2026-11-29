"""Read-only exact-pin encounter research; no game boot or packaging."""
import hashlib, io, json, pathlib, re, subprocess, tempfile, tomllib, urllib.request, urllib.parse, zipfile
ROOT=pathlib.Path.cwd()
for folder in ["compat/progression/src/main", "compat/economy/src/main", "compat/worldgen/src/main", "kubejs", "config", "defaultconfigs"]:
    for p in (ROOT/folder).rglob("*"):
        if p.is_file() and p.suffix in {".java",".js",".mcfunction",".toml",".json",".snbt"}:
            s=p.read_text(errors="replace")
            for n,l in enumerate(s.splitlines(),1):
                if re.search(r"setDifficulty|Difficulty\.HARD|difficulty hard|difficulty easy|difficulty normal|world.?difficulty|theappearanceoftheNightmareStalker",l,re.I):
                    print("TMM_DIFFICULTY",str(p.relative_to(ROOT)),n,l[:350])
with tempfile.TemporaryDirectory() as tmp:
    for slug in ("born-in-chaos","mowzies-mobs"):
        pin=tomllib.loads((ROOT/f"mods/{slug}.pw.toml").read_text())
        cf=pin["update"]["curseforge"]
        num=cf["file-id"]
        fn=pin["filename"]
        suffix=f"/files/{num//1000}/{num%1000}/{urllib.parse.quote(fn,safe='')}"
        urls=[f"https://edge.forgecdn.net{suffix}",f"https://mediafilez.forgecdn.net{suffix}",f"https://cursemaven.com/curse/maven/{slug}-{cf['project-id']}/{num}/{slug}-{cf['project-id']}-{num}.jar"]
        raw=None
        for url in urls:
            try:
                data=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"TMM exact-pin QA/1.0"}),timeout=30).read()
                if hashlib.sha1(data).hexdigest()==pin["download"]["hash"]:
                    raw=data; break
                print("DOWNLOAD_HASH_MISMATCH",slug,url)
            except Exception as exc:
                print("DOWNLOAD_FAILURE",slug,url,str(exc))
        if raw is None:
            print("EXACT_BINARY_UNAVAILABLE",slug); continue
        print("EXACT_BINARY_VERIFIED",slug,len(raw),hashlib.sha1(raw).hexdigest())
        f=pathlib.Path(tmp)/f"{slug}.jar"; f.write_bytes(raw)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            names=z.namelist()
            for name in names:
                if name.endswith("/lang/en_us.json"):
                    lang=json.loads(z.read(name))
                    for k,v in lang.items():
                        if slug=="born-in-chaos" and re.search(r"gamerule|nightmare.stalker|world.*(age|day)|day.*(difficulty|spawn)|difficulty|chasing",k+" "+str(v),re.I):
                            print("LANG",k,str(v)[:300])
                if name.endswith(".json") and "/biome_modifier/" in name:
                    data=json.loads(z.read(name))
                    print("BIOME_MODIFIER",name,json.dumps(data,separators=(",",":"))[:800])
            if slug=="born-in-chaos":
                for name in names:
                    if not name.endswith(".class"): continue
                    b=z.read(name)
                    if any(x in b for x in (b"getDayTime",b"getDifficulty",b"theappearanceoftheNightmareStalker",b"theappearanceofthe_nightmare_stalker",b"NightmareStalkerSpawn",b"getDayCount",b"THEAPPEARANCEOFTHENIGHTMARESTALKER",b"getGameTime",b"dayTime",b"m_46468_",b"m_46467_",b"m_7292_",b"m_6106_")) or "GameRules" in name or ("/procedures/" in name and re.search(r"nightmare|day|time|spawn|world|tick|difficulty|slozh|den|noch",name,re.I)) :
                        if not any(x in name for x in ("/procedures/","GameRules","/entity/")): continue
                        cls=name[:-6].replace("/",".")
                        print("CLASS_MATCH",cls)
                        if "/procedures/" in name or "GameRules" in name:
                            out=subprocess.run(["javap","-p","-c","-classpath",str(f),cls],capture_output=True,text=True,timeout=25).stdout
                            lines=out.splitlines()
                            if "/procedures/" in name and "dayTime:()J" in out:
                                print("AGE_PROCEDURE", cls)
                                print("AGE_SIGNATURE", next((l.strip() for l in lines if "static " in l and " execute(" in l), "unknown"))
                                for i,l in enumerate(lines):
                                    if "dayTime:()J" in l:
                                        print("AGE_SITE", " | ".join(x.strip() for x in lines[max(0,i-2):i+7]))
                            if cls.endswith(("BadFeelingactivationProcedure","WarningSoundProcedure","NightmareStalkerNaturalnoieUsloviiePoiavlieniiaSushchnostiProcedure","MissionarySpawnProProcedure","LifestealerSpawnProProcedure","KrampusSpawnProProcedure")):
                                print("SELECTED_SIGNATURES",cls, " | ".join(l.strip() for l in lines if " execute(" in l or "onPlayer" in l))
                            # Context around time, difficulty and gamerule calls; avoid dumping full vendor code.
                            matches=[i for i,l in enumerate(lines) if re.search(r"getDayTime|getDifficulty|getGameRules|getBoolean|THEAPPEARANCEOFTHENIGHTMARESTALKER|theappearanceofthe|GameRules.register|String .*Spawn|String .*difficulty|String .*day|String .*nightmare|m_46468_|m_46467_|240000|24000|72000|360000|600000|1200000|2400000|MISSIONARYSPAWN|LIFESTEALERSPAWN|KRAMPUSSPAWN",l,re.I)]
                            keep=set(j for i in matches for j in range(max(0,i-2),min(len(lines),i+9)))
                            for i in sorted(keep)[:220]: print("ABI",lines[i])
            else:
                for name in names:
                    if name.endswith("ConfigHandler$Naga.class") or name.endswith("ConfigHandler$SpawnConfig.class"):
                        cls=name[:-6].replace("/",".")
                        out=subprocess.run(["javap","-p","-c","-classpath",str(f),cls],capture_output=True,text=True,timeout=25).stdout
                        print("NAGA_ABI",cls)
                        for l in out.splitlines()[:115]: print(l)
print("AUDIT_FINISHED")
