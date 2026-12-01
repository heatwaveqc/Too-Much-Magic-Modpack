"""C2 single-server bounded origin and located Alex biome samples."""
import json
import re
import shutil
import subprocess
import time

TARGETS=("alexscaves:abyssal_chasm","alexscaves:magnetic_caves")
def parse_locate(text,biome):
    for line in text.splitlines():
        if biome not in line: continue
        match=re.search(r"\[\s*(-?\d+)\s*,\s*(?:-?\d+|~)\s*,\s*(-?\d+)\s*\]",line)
        if match and ("nearest" in line.lower() or "blocks away" in line.lower()):
            return tuple(map(int,match.groups()))
    return None

def bounds_for(x,z):
    cx,cz=x//16,z//16
    return (cx-4,cz-4,cx+4,cz+4)

def generate_alex(pilot,server,evidence,reader,block_census,router_candidate=False):
    # Same origin + targeted 8x8 samples, in one authorized fresh server.
    log=evidence/"server.log"; region=server/"world/region"
    state={"ready":False,"clean_exit":False,"samples":{}}
    with log.open("wb") as output:
        proc=subprocess.Popen(["bash","./run.sh","nogui"],cwd=server,stdin=subprocess.PIPE,stdout=output,stderr=subprocess.STDOUT)
        def send(command):
            if proc.poll() is not None: raise RuntimeError("server exited")
            proc.stdin.write((command+"\n").encode());proc.stdin.flush()
        def tail(offset=None):
            with log.open("rb") as f:
                f.seek(max(0,log.stat().st_size-256*1024) if offset is None else offset)
                return f.read().decode(errors="replace")
        def wait_coverage(bounds,seconds):
            deadline=time.monotonic()+seconds; next_save=0
            expected=(bounds[2]-bounds[0])*(bounds[3]-bounds[1])
            while time.monotonic()<deadline:
                if proc.poll() is not None: raise RuntimeError("server exited during generation")
                if shutil.disk_usage(server).free<3*1024**3: raise RuntimeError("disk guard")
                count=pilot.header_coverage(region,bounds)
                if count==expected: return count
                if time.monotonic()>=next_save:
                    send("save-all flush");next_save=time.monotonic()+30
                    pilot.progress(f"C2 header coverage {count}/{expected}")
                time.sleep(5)
            return pilot.header_coverage(region,bounds)
        try:
            deadline=time.monotonic()+900
            while time.monotonic()<deadline:
                if proc.poll() is not None: raise RuntimeError("server exited before ready")
                if re.search(r"Done \([0-9.,]+s\)!",tail()): state["ready"]=True;break
                time.sleep(2)
            if not state["ready"]: raise TimeoutError("startup timeout")
            send("datapack list enabled");send("seed");send(pilot.START)
            state["origin_headers"]=wait_coverage((-12,-12,12,12),900)
            send(pilot.STOP);send("save-all flush")
            # Locate from a fixed subterranean origin, then force-load a bounded
            # 16x16 chunk window via explicit block coordinates. No guesses about
            # pregenerator center coordinate units; verify saved full status later.
            for biome in TARGETS:
                # Preserve original search first. If it returns a definite miss,
                # sample two more fixed, widely separated origins in the same
                # fresh C3 world, without altering native biome configuration.
                origins=[(0,-32,0)]
                if router_candidate and biome=="alexscaves:abyssal_chasm":
                    origins.extend([(8192,-64,0),(-8192,-64,0)])
                pos=None; attempts=[]
                for x,y,z in origins:
                    start=log.stat().st_size
                    send(f"execute in minecraft:overworld positioned {x} {y} {z} run locate biome {biome}")
                    deadline=time.monotonic()+120
                    outcome="timeout"
                    while time.monotonic()<deadline:
                        if proc.poll() is not None: raise RuntimeError("server exited locating biome")
                        content=tail(start);pos=parse_locate(content,biome)
                        if pos is not None: outcome="located";break
                        if "Could not find" in content: outcome="not_found";break
                        if "Unknown biome" in content: outcome="unknown_biome";break
                        time.sleep(2)
                    attempts.append({"origin":[x,y,z],"outcome":outcome,"located":pos})
                    # A timed-out command might still be running; do not queue
                    # more searches or accidentally attribute late results.
                    if outcome!="not_found": break
                sample={"located":pos,"bounds":None,"headers":0,"locate_attempts":attempts}
                state["samples"][biome]=sample
                if pos is None or max(map(abs,pos))>100000: continue
                inner=bounds_for(*pos);outer=(inner[0]-4,inner[1]-4,inner[2]+4,inner[3]+4)
                sample["bounds"]=inner
                x0,z0,x1,z1=outer
                cmd=f"execute in minecraft:overworld run forceload add {16*x0} {16*z0} {16*x1-1} {16*z1-1}"
                send(cmd);sample["headers"]=wait_coverage(outer,360)
                send("save-all flush")
                send(f"execute in minecraft:overworld run forceload remove {16*x0} {16*z0} {16*x1-1} {16*z1-1}")
        finally:
            try:
                if proc.poll() is None:
                    send("save-all flush");send("stop");proc.wait(timeout=180)
            except (OSError,subprocess.TimeoutExpired,RuntimeError):
                proc.kill();proc.wait(timeout=30)
            state["clean_exit"]=proc.returncode==0
            (evidence/"execution.json").write_text(json.dumps(state,indent=2))
    origin=reader.census(region,pilot.INNER,pilot.BUFFER)
    (evidence/"region-census.json").write_text(json.dumps(origin,indent=2))
    failed=not state["clean_exit"] or not origin["complete"] or origin["outer_full_chunks"]!=origin["outer_expected_chunks"]
    for biome,sample in state["samples"].items():
        if sample["bounds"] is None: sample["verified"]=False;continue
        report=block_census(region,reader,tuple(sample["bounds"]))
        target=sum(row.get(biome,0) for row in report["biome_quarts_by_section"].values())
        sample["target_quarts"]=target
        sample["verified"]=report["complete"] and target>0
        name=biome.split(":")[1]
        (evidence/(name+"-block-census.json")).write_text(json.dumps(report,indent=2,sort_keys=True))
    (evidence/"alex-target-results.json").write_text(json.dumps(state["samples"],indent=2))
    print("ALEX_TARGETS "+json.dumps(state["samples"]),flush=True)
    return int(failed or not all(s.get("verified") for s in state["samples"].values()) or len(state["samples"])!=len(TARGETS))
