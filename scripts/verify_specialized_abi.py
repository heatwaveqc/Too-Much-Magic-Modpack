#!/usr/bin/env python3
"""Preserve historical specialized ABI check scope across product extraction.

Old source selection executes the original script. Released selection requires
specific audited evidence for each scope, the exact selected provider pins,
and a successful upstream job/step at the release source commit. A generic
green module run, historical baseline audit or presence of a script is not
sufficient. Never compile or restore a retired donor.
"""
import argparse
import json
import re
import subprocess
import sys
import tomllib
from urllib.request import Request, urlopen
from first_party_runtime import ROOT
from verify_extracted_products import mode, verify_receipts
from verify_first_party_dependency_closure import pinned_paths

PRODUCT = "tyr_progression"
REPO = "heatwaveqc/Tyr-Progression"
AUDITS = {
    "progression-e4-payment-abi": [
        "e4_payment_abi_ci",
        {
            "": [
                "mahou-tsukai",
                "just-another-witchery-remake"
            ]
        }
    ],
    "progression-e5b-lich-abi": [
        "e5b_lich_abi",
        {
            "": [
                "goety",
                "jawr-forbidden-magic"
            ]
        }
    ],
    "progression-e5c-form-abi": [
        "e5c_form_abi",
        {
            "": [
                "dragon-survival",
                "just-another-witchery-remake"
            ]
        }
    ],
    "progression-e6a-ritual-abi": [
        "e6a_ritual_abi",
        {
            "": [
                "occultism",
                "forbidden-arcanus",
                "roots-classic"
            ]
        }
    ],
    "progression-e6b-ritual-abi": [
        "e6b_ritual_abi",
        {
            "enchanted": [
                "enchanted-witchcraft"
            ],
            "witchery": [
                "just-another-witchery-remake"
            ],
            "eidolon": [
                "eidolon-repraised"
            ],
            "totemic": [
                "fenns_totemic"
            ]
        }
    ],
    "progression-e6c-astral-malum-ritual-abi": [
        "e6c_astral_malum_ritual_abi",
        {
            "astral": [
                "astral-sorcery"
            ],
            "malum": [
                "malum"
            ],
            "gaze": [
                "gaze-a-malum-addon"
            ]
        }
    ],
    "progression-e6c-goety-ritual-abi": [
        "e6c_goety_ritual_abi",
        {
            "": [
                "goety",
                "goety-cataclysm"
            ]
        }
    ],
    "progression-e6c-primal-ritual-abi": [
        "e6c_primal_ritual_abi",
        {
            "": [
                "primal-magick"
            ]
        }
    ],
    "progression-neo-well-damage-abi": [
        "neo_well_damage_abi",
        {
            "": [
                "neovitae"
            ]
        }
    ],
    "progression-owned-damage-abi": [
        "owned_damage_abi",
        {
            "": [
                "mahou-tsukai",
                "astral-sorcery"
            ]
        }
    ],
    "progression-special-boss-abi": [
        "boss_encounter_abi",
        {
            "": [
                "neovitae",
                "voidscape",
                "twilight-forest",
                "the-bumblezone",
                "draconic-evolution"
            ]
        }
    ]
}

def read_api(path):
    req = Request("https://api.github.com/repos/"+REPO+"/"+path,
                  headers={"Accept":"application/vnd.github+json","User-Agent":"TMM-specialized-abi"})
    with urlopen(req,timeout=30) as response:
        return json.load(response)

def scope(audit, provider):
    script, groups = AUDITS[audit]
    if provider not in groups:
        raise ValueError("Unexpected provider audit variant")
    return script, groups[provider], audit+(":"+provider if provider else "")

def verify_record(root, audit, provider="", api=read_api):
    _, slugs, key = scope(audit,provider)
    pins = verify_receipts(root)
    pin = pins[PRODUCT]
    receipt = json.loads((root/"docs/qa/provider-refresh-20261204.json").read_text())["first_party_release_receipts"][PRODUCT]
    record = receipt.get("specialized_abi",{}).get(key)
    if not isinstance(record,dict) or record.get("source_commit")!=pin["source_commit"]:
        raise ValueError("Missing exact released-source specialized ABI evidence: "+key)
    for field in ("run","job"):
        if type(record.get(field)) is not int or record[field]<=0:
            raise ValueError("Missing upstream audit identity: "+key)
    if not isinstance(record.get("step"),str) or not record["step"].strip():
        raise ValueError("Missing specific upstream ABI step: "+key)
    evidence = record.get("review_evidence","")
    if not isinstance(evidence,str) or not evidence.startswith("https://github.com/"+REPO+"/"):
        raise ValueError("Missing independent scoped evidence review: "+key)
    selected = pinned_paths(root)
    providers = record.get("providers",{})
    if set(providers)!=set(slugs):
        raise ValueError("Specialized ABI provider scope differs: "+key)
    for slug in slugs:
        data = tomllib.loads(selected[slug].read_text())
        expected = {"filename":data["filename"],"hash-format":data["download"]["hash-format"],"hash":data["download"]["hash"]}
        if providers[slug]!=expected:
            raise ValueError("Pack provider changed since specialized ABI audit: "+slug)
    run=api("actions/runs/"+str(record["run"]))
    if (run.get("id")!=record["run"] or run.get("head_sha")!=pin["source_commit"]
            or run.get("status")!="completed" or run.get("conclusion")!="success"):
        raise ValueError("Upstream ABI run not successful at exact release source: "+key)
    job=api("actions/jobs/"+str(record["job"]))
    if (job.get("id")!=record["job"] or job.get("run_id")!=record["run"]
            or job.get("status")!="completed" or job.get("conclusion")!="success"
            or len([s for s in job.get("steps",[]) if s.get("name")==record["step"] and s.get("conclusion")=="success"])!=1):
        raise ValueError("Missing successful upstream ABI job/step: "+key)
    print("PASS: reviewed specialized ABI evidence",key,record["run"],record["job"])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit",choices=sorted(AUDITS))
    p.add_argument("provider",nargs="?",default="")
    args=p.parse_args()
    script,_,_=scope(args.audit,args.provider)
    if mode()=="legacy":
        subprocess.run([sys.executable,str(ROOT/"compat/progression/tools"/(script+".py"))]+([args.provider] if args.provider else []),cwd=ROOT,check=True)
    else:
        verify_record(ROOT,args.audit,args.provider)

if __name__=="__main__":
    main()
