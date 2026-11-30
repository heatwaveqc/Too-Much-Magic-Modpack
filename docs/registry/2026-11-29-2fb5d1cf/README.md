# Installed-build survey — November 29, 2026

**Runtime checkpoint recovered and indexed; native-material and whole-provider Luck research remain PARTIAL.** The final command still errored, but a complete valid 120,067-row checkpoint was saved first. No additional capture is requested. The helper and enable files have been removed; owner `/reload` unloads the in-memory command. No client was launched by this chat and no build was triggered. Unsupported fields remain explicit unknowns; this is not clean command completion or completion of every EQUIP-A01/LUCK-A01 research obligation.

Installed BUILD-MANIFEST: `2fb5d1cf11fb7c6e2ccaec5824c36698888ef956`, packaged baseline `a77d300d96a42ab229f41544c9c120e7cc2e0f38`. Research branch ancestry: current integration `a9ccb9783ba0c2677f9b68cff414aebcff5bccec`. Minecraft 1.21.1, installed NeoForge metadata 21.1.265; local inspection with Java 21 and Python 3.12. The installed build is older than current repository HEAD; source inclusion is never inferred from HEAD.

## Collected A evidence

| Inventory | Count / status |
| --- | --- |
| Top-level installed mod JARs | 258 |
| Archive containers including nested dependencies and vanilla | 400; exact SHA-256 and resolved native mod versions in [inventory.json](inventory.json) |
| Preserved resource/config/script sources | 102,030 |
| Static definition rows, retaining duplicate layers | 98,206 |
| Recipes / loot tables | 32,549 / 17,983 bundled definition rows; not effective RecipeManager totals |
| Enchantments / damage types / structures | 275 / 397 / 374 bundled definition rows |
| Compact namespace/capability shards | 572 plus [manifest](indexes/manifest.json), approximately 20.3 MB total |
| Equipment review rows | 1,996, covering all 1,826 observed damageable default stacks plus other material-name leads; 24 confirmed native-material candidates, one rejected native attachment, remaining entries unknown |
| Loot-table formula witnesses | 670 runtime-observed tables plus 198 bundled definitions; kept distinct |
| Broad native Luck-related class candidates | 1,926; symbol hits are not consumers |
| Recovered runtime capture | 120,067 rows; 27,125 items, 2,129 entity types, 230 fluids, 273 enchantments, 398 damage types, 378 structures, 28,437 recipes and 17,564 loot tables |

The raw, queryable SQLite database is retained separately at `C:/ChatGPT/Magic Minecraft Modpack/registry-artifacts/2026-11-29-2fb5d1cf/runtime-v1.sqlite` (522,231,808 bytes; exact checksum in inventory.json). The 116,368,941-byte original runtime JSON checkpoint, earlier static payload shards, scan snapshots and native disassemblies are alongside it. Runtime raw SHA-256: `920c2ca3d4c80a0724dc6d18afae677e824c6c20932208ed1af0f9e52f9abaae`. [Capture summary and field failures](runtime-capture-summary.json) preserve the actual coverage limits. The raw database includes upstream resources, translations and local configs and is **not publicly uploaded**. Remote agents can use these compact ID indexes and exact artifact hashes, or reproduce a warehouse when they have the matching binaries. See [pipeline and SQL guide](../README.md). No stale historical capture was relabeled as this build.

## EQUIP-A01 — issue #896

[equipment.json](equipment.json) retains every review row with unknown fields explicitly null and a 400-container native-review coverage inventory. Native exact-hash rules are reusable in `scripts/registry-audit-rules.json`; changed artifacts invalidate those findings.

| Exact ID | Verified native evidence | Proposed repair classification |
| --- | --- | --- |
| `aquaculture:gold_fishing_rod` | `AquaItems.lambda$static$1`: `Tiers.GOLD`, explicit durability 55 | Genuine gold equipment; include candidate |
| `aquaculture:gold_fillet_knife` | `AquaItems.lambda$static$17` and `ItemFilletKnife`: gold tier; constructor requests 24, but native TieredItem resets to tier uses **32**, confirmed at runtime | Genuine gold equipment; include candidate |
| `lavafishing:netherite_fishing_rod` | ModItems Netherite factory; ItemFishingRod derives AquaFishingRodItem and uses `int(2031 * .64)` = 1,299 | Genuine Netherite equipment; include candidate |
| `aquaculture:gold_hook` | Native HookItem only sets stack size 16 and holds a hook modifier; no native durability | Reject as independently repairable equipment, subject to runtime component-override check |

The three positive modded defaults are now also runtime-observed; the hook remains a static native rejection corroborated by its nondamageable default. They are not approved gameplay tags. Runtime armor-material holder keys additionally establish Aether gold/Netherite gloves and Cataclysm Monstrous Helm as native-material candidates, plus the eight vanilla armor pieces. Ten vanilla tools are supported by exact-version native registration and observed defaults. All 24 positive rows, remaining candidates and runtime per-provider item/damageable counts are in equipment.json. Repair/Unbreaking inclusion does not confer Fortune, Looting, diamond-equivalent harvesting or offhand repair; those remain separate eligibility questions. The existing 18 vanilla draft IDs are not proof of complete modded coverage. The registry ID/durability census is available. Material tiers for tools remain unknown because the first probe called an unavailable getClass method; a future-source fix removes that call, but no new live capture was requested. Native follow-through and component/material variants remain unfinished. No selectors or gameplay code were changed.

## LUCK-A01 — issue #274

[luck.json](luck.json) records every archive provider, native symbol candidates, exact JSON paths and all 868 static/runtime nonzero formula witnesses with Luck 0/+5/+20 comparisons. Six providers have bounded reviewed positive findings; 394 remain unknown at whole-provider level. There are no asserted pack-wide negatives based on a failed text search. Installed data/loot-modifier/config/script layers and runtime-serialized effective tables are retained in SQLite. 17,561 of 17,564 loot tables serialized successfully; three codec failures remain unknown. Runtime recipes have IDs/types/default results; generic recipe internals and selected resource-pack JSON remain uncollected.

Vanilla 1.21.1 control, checked against the local mapped NeoForge source cache and installed client resource definitions:

- `LootPoolSingletonContainer.EntryBase.getWeight(L)` = `max(floor(weight + quality * L), 0)`.
- `LootPool.addRandomItems` makes `rolls.getInt(context) + floor(bonus_rolls.getFloat(context) * L)` draws. Zero quality and zero bonus mean these two mechanisms alone do not respond to Luck; custom functions/conditions/modifiers still need review.
- Native FishingHook passes `rod luck + player.getLuck()` to its fishing context. RandomizableContainer supplies player Luck when it generates a table with a player present. Already generated inventory does not reroll when Luck changes. Automation with no player/context is a different case.

Actual bundled `minecraft:gameplay/fishing`, Aquaculture lava/nether pools, Lava Fishing lava/nether pools and Nether Depths lava/nether pools use the familiar conditional category weights:

| Category | weight / quality | L=0 | L=5 | L=20 |
| --- | --- | ---: | ---: | ---: |
| Junk | 10 / -2 | 10 | 0 | 0 |
| Treasure | 5 / +2 | 5 | 15 | 45 |
| Fish | 85 / -1 | 85 | 80 | 65 |

These are selection weights, not unconditional probabilities. Treasure conditions such as open water and mod-specific eligibility remain relevant. Full references, including nested conditional entries, are in luck.json. The helper distinguishes the player's generic Luck attribute from Luck of the Sea, hook luck, Fortune and Looting; those may contribute through different native paths.

Aquaculture's `AquaFishingBobberEntity.retrieve` and Nether Depths' `LavaFishingBobberEntity.retrieve` explicitly pass `this.luck + player.getLuck()` into native fishing LootParams. Lava Fishing has nonzero-quality tables and inherits Aquaculture's rod class, but its exact inherited bobber selection path remains unresolved; its potion named Luck is not proof of consumption.

Apotheosis has a **custom** consumer: `GenContext.forPlayer` reads player Luck, `LootController.hasPositiveWeight` passes it into `TieredWeights.getWeight`, and `TieredWeights$Weight.getWeight(float)` returns `weight + Math.round(luck * quality)`. This differs from vanilla floor/clamp. The actual `apotheosis:epic` rarity resource's Ascent weights are 100 with quality 5, giving **100 / 125 / 200** at Luck 0/+5/+20. World tier, affix/category eligibility and generation route still constrain outcomes. Placebo's separate `ILuckyWeighted.wrap` uses `max(0, weight + int(luck * quality))`; do not substitute either formula for the other.

Other native getLuck call paths were located in Improvable Skills TreasureSandDropLootTableItem, Lootr's fillers, Gateways rewards, Ars helpers and other providers. These remain candidate/context-forwarding evidence until the called tables/functions and originating player context are traced. Structure mods with only quality-zero tables are not automatically global negatives: Lootr, Apotheosis injection or other wrappers can still alter generated outcomes. Dynamic loot modifiers, archaeology/excavation and remaining custom mod implementations are unfinished research.

## Current handoff ledger

| Slice | State / owner / next action |
| --- | --- |
| Reusable warehouse, lossless source retention, normalized query tables, indexes, semantic build diffs | Source implemented by this QA chat; unit/syntax/static verification recorded below; reviewed PR targets full integration |
| EQUIP-A01 | Runtime defaults collected; 24 native-material positives, one rejection, remaining native verification unknown; Gilded owner reviews eventual selector proposals |
| LUCK-A01 | Effective tables recovered; parchment dynamic injection and native Luck formulas verified; remaining custom code research unknown; no balance change authorized |
| Owner design blockers | None for indexing/audits; no new skill design in scope |
| B capture | Checkpoint recovered despite final failure; **do not rerun**. Helper removed; owner only `/reload` to unload |
| C gameplay | Not required to assert static formulas; actual loot behavior and equipment effects remain untested and are not PASS |

Validation: six offline regression tests pass (raw bytes/layers/tags; wrong-build and unknown handling; nested archive identity; deterministic shard bounds and semantic added/removed/changed diff), Python compilation, Node syntax and exact installed Rhino 85 parser pass. Real installed scan completed with no metadata/resource parse errors. The first live command loaded and reached enumeration but failed before an export was written; the generic command error hid its cause. The observer now reports exact failures and uses explicit JSON serialization. Successful getter/codec and command acceptance remain pending the retry. No full assembly, smoke, launcher package or new process was requested or executed.

Temporary helper and enable files were removed after recovering the checkpoint. The original raw capture is preserved separately and indexed in a fresh warehouse; full SQLite integrity check passed. The source now writes bounded 128-row capture shards with a small checkpoint manifest, avoids the optional ResourceManager traversal that followed the last saved checkpoint, and removes the unsupported tier getClass call. These future-source changes pass syntax/fixture checks only and were **not installed or rerun**. The current snapshot stays tied to the original monolithic capture. Retain the PR branch for review and remaining research; no merge or retirement requested.

## Recovered dynamic Luck consumer: Improvable Skills

`org.zeith.improvableskills.custom.LootTableLoader.inspectLootTables` handles HammerLib `DataPackRegistryLoadEvent`; `loadTable` adds a `parchment_fragment` pool to eligible `chests/` paths when enabled and not blocked. Exact installed bytecode sets an empty entry weight 10 and a parchment entry weight 1, quality 60, with one roll. This injection explains why bundled-only scanning missed most observed Luck consumers.

In the runtime `aether:chests/dungeon/bronze/bronze_dungeon` table, the pool is unconditional, so parchment weights at context Luck 0/+5/+20 are **1 / 301 / 1,201**; the corresponding one-pool selection probabilities are **9.09% / 96.78% / 99.17%**. These are native observations/formula evaluations, not a balance recommendation or unconditional probability for all chest loot. Context origin, native config and excluded tables still matter. The exact-hash rule, resource/pool witness and comparisons are cached for future builds.

## Capture limits and performance correction

Three runs ended with Minecraft's generic command error. The third saved the complete valid checkpoint at `effective_recipe_ids_saved` before the later failure. No specific Java exception is established by the logs; earlier attribution to generic Recipe.CODEC was only a stage-based suspicion, and the later abort occurred after recipe IDs had been saved. Repeated whole-dataset serialization caused excessive load and was inappropriate for this live command. The replacement source streams shards and does not repeat the optional post-checkpoint resource traversal. No further capture was requested.

Current field coverage: all 27,125 item names/tags observed; 27,040 full default-component maps serialized, 85 unknown; 27,123 attribute-component maps observed, two unknown; 27,122 food getters observed, three unknown. All 27,125 tier probes are unknown because getClass was unavailable. Raw fields, failure reasons and per-registry counts are retained; zero top-level checkpoint errors is not a complete-field PASS.

### Owner-authorized follow-up export

The owner clarified that another full export is welcome and the previous slowdown was performance feedback. The revised collector was staged for their existing world: 64-row/5 ms cooperative tick batches, 128-row/256 Ki-character shard targets, small checkpoints, independent tier probes, native enum material identity and effective NeoForge attribute getter. Exact codec JSON text is retained alongside parsed views. Three scheduler fixtures, Node syntax and Rhino parsing pass; this revision still awaits its live export. The recovered snapshot above remains unchanged and separately archived. No client launch or new build is authorized or performed.

The first tick-stream startup returned `TypeError: queue is not a function, it is undefined` before enumeration. This was reproduced offline with the installed Rhino 2101.2.7-build.85: a function declaration inside `try` was undefined at the callback. Replacing it with an explicit `let queue = (...) => ...` fixes the reproducer. The complete production collector now executes startup and 200 fixture rows through bounded ticks in the actual Rhino engine; the fixture failed with the previous source and passes after the fix. Node scheduler and Python warehouse tests also pass. This establishes the scoping correction, not live Minecraft API acceptance; corrected helper restaged for owner retry.
