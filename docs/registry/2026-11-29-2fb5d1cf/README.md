# Installed-build survey — November 29, 2026

**PARTIAL: offline resource warehouse complete; current runtime registry and pack-wide native-consumer review pending.** The owner will run the staged capture after dinner. No client was launched and no build was triggered. This snapshot does not claim a comprehensive effective item registry or completion of EQUIP-A01/LUCK-A01.

Installed BUILD-MANIFEST: `2fb5d1cf11fb7c6e2ccaec5824c36698888ef956`, packaged baseline `a77d300d96a42ab229f41544c9c120e7cc2e0f38`. Research branch ancestry: current integration `a9ccb9783ba0c2677f9b68cff414aebcff5bccec`. Minecraft 1.21.1, installed NeoForge metadata 21.1.265; local inspection with Java 21 and Python 3.12. The installed build is older than current repository HEAD; source inclusion is never inferred from HEAD.

## Collected A evidence

| Inventory | Count / status |
| --- | --- |
| Top-level installed mod JARs | 258 |
| Archive containers including nested dependencies and vanilla | 400; exact SHA-256 and resolved native mod versions in [inventory.json](inventory.json) |
| Preserved resource/config/script sources | 102,029 |
| Static definition rows, retaining duplicate layers | 98,206 |
| Recipes / loot tables | 32,549 / 17,983 bundled definition rows; not effective RecipeManager totals |
| Enchantments / damage types / structures | 275 / 397 / 374 bundled definition rows |
| Compact namespace/capability shards | 387 plus [manifest](indexes/manifest.json), approximately 9.6 MB total |
| Gold/Netherite translation-key candidate IDs | 221; three confirmed native-material candidates, one rejected native attachment, 217 unresolved |
| Loot tables with nonzero standard Luck formula witnesses | 198 |
| Broad native Luck-related class candidates | 1,926; symbol hits are not consumers |
| Current runtime capture | NOT YET COLLECTED |

The raw, queryable SQLite database is retained separately at `C:/ChatGPT/Magic Minecraft Modpack/registry-artifacts/2026-11-29-2fb5d1cf/survey.sqlite` (226,590,720 bytes; exact checksum in inventory.json). Full payload shards, original scan snapshots and native disassemblies are alongside it. The raw database includes upstream resources, translations and local configs and is **not publicly uploaded**. Remote agents can use these compact ID indexes and exact artifact hashes, or reproduce a warehouse when they have the matching binaries. See [pipeline and SQL guide](../README.md). No stale historical capture was relabeled as this build.

## EQUIP-A01 — issue #896

[equipment.json](equipment.json) retains every candidate with unknown fields explicitly null and a 400-container native-review coverage inventory. Native exact-hash rules are reusable in `scripts/registry-audit-rules.json`; changed artifacts invalidate those findings.

| Exact ID | Verified native evidence | Proposed repair classification |
| --- | --- | --- |
| `aquaculture:gold_fishing_rod` | `AquaItems.lambda$static$1`: `Tiers.GOLD`, explicit durability 55 | Genuine gold equipment; include candidate |
| `aquaculture:gold_fillet_knife` | `AquaItems.lambda$static$17` and `ItemFilletKnife`: gold tier, `int(uses * .75)` = 24; native SwordItem | Genuine gold equipment; include candidate |
| `lavafishing:netherite_fishing_rod` | ModItems Netherite factory; ItemFishingRod derives AquaFishingRodItem and uses `int(2031 * .64)` = 1,299 | Genuine Netherite equipment; include candidate |
| `aquaculture:gold_hook` | Native HookItem only sets stack size 16 and holds a hook modifier; no native durability | Reject as independently repairable equipment, subject to runtime component-override check |

These are **static native defaults**, not observed current stack components or approved tags. Repair/Unbreaking inclusion does not confer Fortune, Looting, diamond-equivalent harvesting or offhand repair; those remain separate eligibility questions. The existing 18 vanilla draft IDs are not proof of complete modded coverage. All other providers/items, translated-name aliases, nonstandard IDs and component/material variants remain unreviewed pending the runtime census and native follow-through. No selectors or gameplay code were changed.

## LUCK-A01 — issue #274

[luck.json](luck.json) records every archive provider, native symbol candidates, exact JSON paths and all 198 nonzero formula witnesses with Luck 0/+5/+20 comparisons. Five providers have bounded reviewed positive findings; 395 remain unknown at whole-provider level. There are no asserted pack-wide negatives based on a failed text search. Installed data/loot-modifier/config/script layers are retained in SQLite, but enabled datapack order, script-generated tables and custom function behavior are not resolved by archive scanning.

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
| EQUIP-A01 | Partial technical evidence; this chat collects current runtime defaults next, then native candidate verification; Gilded owner reviews eventual selector proposals |
| LUCK-A01 | Partial technical evidence; this chat follows remaining native candidates/effective loot data; no balance change authorized |
| Owner design blockers | None for indexing/audits; no new skill design in scope |
| B capture | Ready for owner action in existing OP world: `/reload`, then `/tmm_registry_capture`; errors/coverage must be inspected |
| C gameplay | Not required to assert static formulas; actual loot behavior and equipment effects remain untested and are not PASS |

Validation: five offline regression tests pass (raw bytes/layers/tags; wrong-build and unknown handling; nested archive identity; deterministic shard bounds and semantic added/removed/changed diff), Python compilation, Node syntax and exact installed Rhino 85 parser pass. Real installed scan completed with no metadata/resource parse errors. The first live command loaded and reached enumeration but failed before an export was written; the generic command error hid its cause. The observer now reports exact failures and uses explicit JSON serialization. Successful getter/codec and command acceptance remain pending the retry. No full assembly, smoke, launcher package or new process was requested or executed.

Temporary helper is intentionally retained for the owner's pending capture. After collection: ingest into a fresh same-build warehouse; regenerate indexes and compact reports; hash-guarded cleanup via preparer, then owner `/reload`. Retain the review branch while that capture/review is pending; do not merge/retire it as a completed comprehensive survey yet.

### Live capture follow-up, November 29 evening

Two attempts loaded successfully and reached the native `Recipe` serialization class, then returned Minecraft's generic command error with no export, outer-catch error report or final serialization marker. This bounds the suspected failure to that stage; it does not establish a specific mod, exception type or codec defect. The next revision saves the registry and reloadable loot sections before recipe work, exports recipe IDs/types/default results through the previously used getter route, and quarantines generic `Recipe.CODEC`. Selected recipe resource JSON is captured separately; generated recipe internals unsupported by that route remain unknown. A progress file records the last completed stage. Node syntax and installed Rhino 85 parser pass; live retry pending. No gameplay fix or game restart was applied.
