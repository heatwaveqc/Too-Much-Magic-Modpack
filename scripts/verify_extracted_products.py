#!/usr/bin/env python3
"""Pack-facing release transition checks for the coupled Economy/Progression cutover.

Source evidence and release identity must be reviewed independently. Archive
inspection is not proof of mixin plugin activation or gameplay acceptance.
"""
import argparse
import json
import re
import tomllib
import zipfile
from pathlib import Path
from first_party_runtime import ROOT, release_pins, selected, fetch_release_jar, verify_release_jar

PRODUCTS = {"tmm_economy": "heatwaveqc/Tyr-Economy", "tyr_progression": "heatwaveqc/Tyr-Progression"}
ENCHANTING = {"ApothicPersonalFilterMixin", "EidolonPersonalFilterMixin", "PortableEnchantingOpenMixin",
              "PortableEnchantingLegacyMenuMixin", "PortableEnchantingLegacyBooksMixin", "PortableAnvilOpenMixin"}
CORE = {"MxpArsResolverMixin","MxpIronsCastMixin","ForgeRitualManagerMixin",
        "MalumTotemRitualMixin","MalumGeasRitualMixin","AstralPlayerAttunementMixin"}
NEWBIE = {"InventoryReservationMixin","MonkFortuneMixin","HunterLootingMixin","HunterRareLootMixin","VirtualElytraItemExtensionMixin"}
FORMS = {"GoetyDracolichAcquisitionMixin","ForbiddenMagicDracolichAcquisitionMixin","DragonSurvivalDeathRepeatMixin",
         "BotaniaThermalilyFiftyEndoflamesMixin","BotaniaThermalilyNoCooldownMixin","NewbieVampireAcquisitionMixin",
         "NewbieWerewolfAcquisitionMixin","NewbieDragonAcquisitionMixin","MahouCatalystExchangeMixin"}
REVIEW_FIELDS = {"upstream_checks","provider_lock_parity","ownership_review","rights_review"}
HEX = re.compile(r"[0-9a-f]{64}")

def mode(root=ROOT):
    pins = release_pins(root)
    present = set(PRODUCTS) & pins.keys()
    if not present:
        return "legacy"
    if present != set(PRODUCTS):
        raise ValueError("Economy and Progression must be selected as a reviewed pair")
    if any(pins[mod]["repository"] != repo for mod,repo in PRODUCTS.items()):
        raise ValueError("Unexpected extracted product release repository")
    return "release"

def verify_receipts(root=ROOT):
    if mode(root) != "release":
        raise ValueError("Extracted product releases not selected")
    pins = release_pins(root)
    selected(root)  # enforce release metadata and absence of local build sources
    report = json.loads((root / "docs/qa/provider-refresh-20261204.json").read_text())
    library = pins["tyr_library"]
    for mod in PRODUCTS:
        receipt = report["first_party_release_receipts"][mod]
        if (any(receipt.get(k) != v for k,v in pins[mod].items()) or receipt.get("immutable") is not True
                or type(receipt.get("main_ci")) is not int or receipt["main_ci"] <= 0
                or type(receipt.get("staging_run")) is not int or receipt["staging_run"] <= 0
                or receipt.get("library_sha256") != library["sha256"]):
            raise ValueError("Unreviewed or mismatched extracted release receipt: "+mod)
        review = receipt.get("pack_cutover_review", {})
        # Links are evidence pointers, not boolean substitutes for independent review.
        if set(review) != REVIEW_FIELDS or any(not isinstance(v,str) or not v.startswith("https://github.com/") for v in review.values()):
            raise ValueError("Missing source/check/ownership/rights review evidence: "+mod)
    return pins

def checked_mixins(z, metadata, name, required, client=()):
    if [m.get("config") for m in metadata.get("mixins", [])].count(name) != 1 or z.namelist().count(name) != 1:
        raise ValueError("Missing or duplicate mixin declaration: "+name)
    cfg = json.loads(z.read(name))
    if not set(required) <= set(cfg.get("mixins", [])) or not set(client) <= set(cfg.get("client", [])):
        raise ValueError("Missing reviewed mixin coverage: "+name)
    prefix = cfg["package"].replace(".","/") + "/"
    for item in set(required) | set(client):
        if z.namelist().count(prefix+item.replace(".","/")+".class") != 1:
            raise ValueError("Missing or duplicate mixin class: "+item)
    return cfg

def verify_product_jar(jar, mod, pins):
    verify_release_jar(jar,pins[mod])
    with zipfile.ZipFile(jar) as z:
        metadata = tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode())
        if [m["modId"] for m in metadata["mods"]] != [mod]:
            raise ValueError("Unexpected extracted product native ID")
        expected = "["+pins["tyr_library"]["tag"].removeprefix("v")+"]"
        library = [d for d in metadata["dependencies"][mod] if d["modId"] == "tyr_library"]
        if len(library)!=1 or library[0].get("type")!="required" or library[0].get("side")!="BOTH" or library[0].get("versionRange")!=expected:
            raise ValueError("Extracted product Library dependency differs from selected release")
        if any(n.startswith("io/github/heatwaveqc/tyr/library/") and n.endswith(".class") for n in z.namelist()):
            raise ValueError("Bundled duplicate Library classes")
        if mod == "tyr_progression":
            from verify_progression_contracts import verify_archive
            verify_archive(z)
            checked_mixins(z,metadata,"tyr_progression_mxp.mixins.json",CORE)
            checked_mixins(z,metadata,"tyr_progression.mixins.json",NEWBIE)
            cfg=checked_mixins(z,metadata,"tmm_transformations.mixins.json",FORMS,
                    {"DracolichModelLoadMixin","DracolichDragonModelMixin","DracolichGlowLayerMixin","DracolichArmorLayerMixin"})
            if cfg.get("plugin")!="io.github.heatwaveqc.tmm.transformations.mixin.DracolichMixinPlugin":
                raise ValueError("Missing reviewed transformation plugin")
            checked_mixins(z,metadata,"tyr_progression_enchanting.mixins.json",ENCHANTING)
            for path in ("io/github/heatwaveqc/tyr/progression/enchanting/EnchantingModule.class",
                         "io/github/heatwaveqc/tyr/progression/core/ProgressionApi.class",
                         "data/tmm_economy/recipe/arcane_discrimination.json"):
                if z.namelist().count(path)!=1:
                    raise ValueError("Missing or duplicate Progression resource: "+path)
        else:
            cfg=checked_mixins(z,metadata,"tmm_economy.mixins.json",{"StoredResourceGuardMixin"})
            if ENCHANTING & (set(cfg.get("mixins",[])) | set(cfg.get("client",[]))):
                raise ValueError("Economy still declares transferred enchanting mixins")
            if cfg.get("plugin")!="io.github.heatwaveqc.tmm.economy.mixin.EconomyEnchantingMixinPlugin":
                raise ValueError("Missing reviewed early Economy activation policy")
            # Utilities donors may remain declared but disabled through that plugin.
            # Its exact source and tests must be reviewed in the ownership receipt;
            # class/declaration presence alone cannot prove activation.
            if z.namelist().count("data/tmm_economy/recipe/arcane_discrimination.json"):
                raise ValueError("Duplicate Economy-owned Arcane Discrimination recipe")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("mode","verify"))
    a=p.parse_args()
    if a.action=="mode":
        print(mode());return
    pins=verify_receipts()
    for directory, mod, jar in selected():
        if mod in PRODUCTS:
            fetch_release_jar(directory,mod,jar,pins[mod])
            verify_product_jar(jar,mod,pins)
    print("PASS: reviewed extracted release pair, Library range, archive ownership and mixin coverage; runtime acceptance pending")

if __name__=="__main__":
    main()
