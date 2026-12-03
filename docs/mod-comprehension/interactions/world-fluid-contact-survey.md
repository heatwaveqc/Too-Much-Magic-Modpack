# World-fluid contact and generation — exploratory research

Status: **needs-research / candidate**. Owner request 2026-12-02: investigate only; no reaction, architecture, gameplay balance, new mod, config or build approval. Writer: fluid-contact research chat; parent Atlas #410. Independent review boundary: cross-provider world-fluid behavior, not existing blood-transfer or progression work. Shared integration writer owns index reconciliation.

## Baseline and evidence
- Integration source inspected at `3b624a852564d814e68fdba3bd0a052eebba7885`; TMM policy main `c0a03136733145ca92b4373048a0e129e3a4976b`; shared governance `a9bc0c3964e2560493c2d8fdd066dc743d418057`.
- [Installed registry survey](../../registry/2026-11-29-2fb5d1cf/README.md), actual build `2fb5d1cf11fb7c6e2ccaec5824c36698888ef956`, Minecraft 1.21.1 / NeoForge 21.1.265, 2026-11-29 capture. Source HEAD is not this installed build.
- [Fluid ID index](../../registry/2026-11-29-2fb5d1cf/indexes/capability/fluid/0000.json): 230 runtime rows, 24 namespaces, manifest SHA-256 `76e6adb23e5cb6008f9ef960838d5bc53f685b0d88c5b088de8c07e12a123601`. Counted actual JSON rows grouped by namespace; all rows report runtime evidence. This is a registry identity census, not a verified count of source families, placeable blocks or world reactions. Source/flowing pairs, internal-only fluids and minecraft:empty are included. Do not treat similar names as aliases.
- [Full registry warehouse](../../registry/README.md) and snapshot README point to private archived SQLite; no fresh capture required for the initial survey. Existing block, item and fluid records and exact JAR provenance are reusable. Inspect archived payload coverage before requesting any supplemental capture. Native callbacks may not appear in a registry export at all.

| Namespace | Registered IDs | Namespace | Registered IDs |
|---|---:|---|---:|
| alexscaves | 4 | astralsorcery | 2 |
| brewinandchewin | 38 | cocktailsdelight | 54 |
| embers | 44 | eternal_starlight | 2 |
| evilcraft | 4 | extrabotany | 2 |
| goety | 6 | hexerei | 7 |
| irons_spellbooks | 16 | mahoutsukai | 2 |
| minecraft | 7 | neovitae | 6 |
| pastel | 8 | reliquary | 2 |
| sauce | 2 | sons_of_sins | 2 |
| the_bumblezone | 6 | theaurorian | 6 |
| theurgy | 2 | voidscape | 2 |
| wardentools | 2 | witchery | 4 |
| **Total** | **230** | | |

## Known precedents (not fresh in-world tests)
| Interaction | Evidence / limitations |
|---|---|
| Water + lava | Native vanilla cobblestone/stone/obsidian depending on flow, source and geometry; retain controls. |
| Liquid Starlight + water | Packed Ice, documented in [Astral Atlas](../mods/astral-sorcery.md). |
| Liquid Starlight + lava | Sand, sometimes Aquamarine Shale, same Atlas; exact trigger, probability and consumption still to inspect. |
| EvilCraft placed blood | Full sources can dry into Hardened Blood; nearby water and rain affect drying, per [canonical blood design](../../CANONICAL-BLOOD-FLUID-DESIGN-2026-11-15.md). Drying is not a two-fluid generation recipe. Preserve native progression. |
| Ordinary blood unification | Established external canonical evilcraft:blood, Hexerei internal native identity; #508/#557 and canonical design. Not full universal runtime normalization, and not a new contact system. Special blood and non-fluid resources are distinct. |
| Cobblegen Galore | 0.2.9 integration pin, SHA1 d08c1d93e7918eebed6e405d0680d11d33c80bf6; #120 machine generation precedent. Verify exact schema before proposing automation parity. |

Searches of current TMM issues/PRs and integration tree, plus default-branch code search in TMM, Tyr Utilities and Library for FluidInteractionRegistry/FluidPlaceBlockEvent, did not identify an established pack-wide reaction table. This is bounded negative search evidence, not an exhaustive third-party binary audit. No direct source/JAR audit or gameplay test in this pass.

## Next research slice
1. Use the existing fluid index and archived payload/block/item joins to classify every registered ID: source/flowing relationship (verify native identity), actual world block, bucket/placement/pickup support, tag membership, internal-only or unknown, provenance, owning artifact. Keep canonical blood variants distinct until proved; include Sons of Sins blood and all special fluids. A registered ID is not necessarily placeable.
2. Prioritize exact installed native behavior for Astral, EvilCraft, Alex's Caves, Pastel, Bumblezone, Goety, Neo Vitae, Hexerei, Embers, Extra Botany, Mahou, Theurgy, Aurorian, JAWR and void/corruption fluids. Investigate native contact handlers, fluid flow/update methods and any NeoForge FluidInteractionRegistry registrations, including third-party binary evidence. Retrieve only required pinned JARs through the documented private Drive route if existing evidence is insufficient. Record all examined scopes, positive/unknown/negative separately.
3. Map reaction direction, adjacency/geometry, source vs flowing, result(s), input consumption, probability/cooldown, dimension/temperature, native conflicts, repeatability and renewable resource/EMC/gate implications. Treat machine recipes as separate channels. Produce a compact derived matrix with exact IDs and evidence links, not a competing registry source of truth.
4. Investigate NeoForge 1.21.1 native FluidInteractionRegistry / fluid placement hooks and extension ownership (Library reuse check, Utilities candidate, pack data candidate). Verify exact-version hook reach and compatibility before any architecture proposal. No global polling or gameplay modifications authorized.
5. Only if archived evidence cannot establish necessary fields, propose a targeted fluid/block mapping export in a future authorized QA capture; not a new full export by default. Runtime contact verification later requires separately authorized disposable-world tests (source/flow combinations, adjacency, chunk unload/reload, claims, existing generation, bounded update costs). No build or gameplay acceptance claimed.

Examples for discussion only: blood + lava could create a new blood-themed stone; blood + starlight might yield a magical material. No output IDs, costs, direction, chances or reactions approved. Do not add these to recipes, code, quests or QA inclusion registers.

## Handoff
This document only, no runtime/Packwiz changes, no new installed artifacts or capture. Initial ID census complete; placeability, native reactions, architecture and balance remain research. No implementation-ready slice or gameplay acceptance case yet. Next action: existing warehouse lookup and targeted native inspection, then return findings for owner decision. Keep PR draft while researching. 
