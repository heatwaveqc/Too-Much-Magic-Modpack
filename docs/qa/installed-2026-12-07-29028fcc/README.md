# Installed-build A checks — December 7, 2026

Owner requested A checks on the loaded pack. Frozen snapshot `29028fcccd2c78cbcf744cfd04609f7148b4df68`, baseline `1b0b51b5691b065fecc138ad7446ed530ba8ae51`, authorized Prism run [47894849258](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/actions/runs/47894849258). This is an independent installed-client audit; the earlier server result is not rerun here. No build, Minecraft launch, reload, live-world modification or gameplay test was initiated.

## Results

| Existing worksheet case | Result | Evidence and scope |
|---|---|---|
| A01 artifact identity | PASS | 265/265 installed client JARs match packaged hashes; independent seven released first-party SHA256/size matches; 264 unique top-level native IDs, no duplicate provider. |
| A02 assembly/CI/smoke | PRIOR EVIDENCE | #274 attempt-eleven receipt links exact successful Prism/server/client-installer evidence. Not rerun and not new client gameplay acceptance. |
| A03 roster | PASS, installed bytes | 258 indexed pins plus seven first-party JARs. Progression 0.1.3-dev, Economy 0.1.1-dev, Utilities 0.1.3-dev, Library 0.2.0, Trader 0.1.1-dev, Garden 0.1.0-dev, Prefab 0.1.0-dev. Exact origins/hashes in findings.json. |
| A04/A13 Progression | PARTIAL | Exact released Progression and path resources present (Hunter 75 skill entries, Monk 118). Old Classic/Tyz source checklist is not the current acceptance specification. Runtime enrollment, command permissions and effects remain B/C. |
| A05 log repair matrix | FAIL/PARTIAL | Scripts load 13/13 with zero startup errors; 28,357 recipes reported; no fatal-mixin, invalid-unbound-key, known EMI plugin ABI or ProjectE mapping failure detected by existing matrix. Expanded scan finds the defects below; the narrow parser's zero recipe_failures does not establish a clean resource reload. |
| A06 food/EMC/effective registry | BLOCKED | No current same-build capture found. Do not reuse previous-world census or infer EMC correctness from a loaded world. |
| A07 starter/quest config | PASS, bounded static | 45 installed chapters / all 330 quest IDs preserved; quest source validator passes. 694 indexed runtime resources present; 623 byte-identical, 71 native-rewritten/different. All packaged TOML leaf values preserved. GUI, once-only claims, contents and rewards remain manual acceptance. |
| A08 inclusion | PARTIAL | Installed first-party release selection and indexed resources verified. This does not certify every independent ready handoff or future unmerged feature. |
| A09 historical evidence | PRESERVED | Earlier ledgers and observations not overwritten or promoted. |
| A10 offline regression | PARTIAL/FAIL | 27 initial command groups. Corrected installed-provider audit passes after explicitly including released extras. Portable subset: 305/306 PASS, 0 errors, 0 runner skips; 17 platform-dependent cases explicitly excluded and listed separately. Remaining failure is stale generated FEATURE-CHECKLIST.md. Original full discovery: 323 tests, 3 failures / 9 errors, retained locally; Windows cannot run Linux process-group/symlink fixtures faithfully. |
| A11 creature registry | BLOCKED, complete census | Unique installed providers verified; no new runtime entity/capture/blood-capacity census generated. |
| A12 density | SOURCE/CONFIG ONLY | Existing static fixtures pass; no new seed/terrain certification. Safe Spawn failure below prevents claiming that feature PASS. |

Additional passing source checks cover Packwiz/hash chain, quests, retirement, unified Progression, silver/materials/diets, ProjectE gates/EMC audit source, roster, key defaults, trader stock, Gateways, starter repairs, client links, CC/Iesnium, build guards, Seasoned Fish, five Reactive mock groups and all 23 Node QA-survey/parchment tests. Mock Reactive success is explicitly contradicted by the real Rhino failure below.

## Observed defects and follow-up

1. **A05.Reactive — FAIL.** At 12:22:27 client-log time, `Chest filter disabled until script reload ... TypeError: Cannot find function equals in object primalmagick:static_book.` Exact installed `kubejs/server_scripts/zz_reactive_loot_books.js` matches frozen source; line 38 calls `stack.getItem().equals(...)`. The Node mock models `.getItem()` as an object with `.equals`, so it does not cover the observed Rhino representation. Route to existing Reactive/#801 repair lineage; do not treat five mock groups as native acceptance. No repair or reload applied.
2. **A05.Tooltip — FAIL, nonfatal observed exception.** `ConcurrentModificationException` at `HashMap.computeIfAbsent` -> Curios 9.6.1 `SlotAttribute.getOrCreate` -> Malum 1.8.2 Elaborate Brooch attribute modifiers -> Curios tooltip -> Primal Magick 6.0.7 asynchronous `ArcaneSearchRegistry` tooltip indexing. Stack identifies participants, not a proved single owner or fix. No crash inferred from the handled EventBus exception.
3. **A12.SafeSpawn — FAIL / vanilla fallback.** Utilities 0.1.3-dev logged `TIME_BUDGET_EXHAUSTED`, 3,159 tile probes, `NOT CERTIFIED`, retaining vanilla spawn. Pack/effective TOML settings agree, including surface mode and 60,000 ms budget. Follow existing Utilities #32; bounded completion is not successful safe-spawn selection.
4. **A05.RecipeJSON — FAIL, shipped-resource provenance.** Five Oak's Delight 1.0.9 cleaver JSONs (flint, iron, golden, diamond, netherite) are literally zero bytes in the installed hash-verified upstream JAR. Each logged twice. Not a viewer-only recipe omission and not an installed-file hash mismatch.
5. **A05.LootTags — FAIL/PARTIAL.** 14 distinct loot tables rejected across Cocktails Delight, Oreganized, Goety Cataclysm, Psi Tweaks, Hexerei and Caverns & Chasms. Examples include obsolete `random_chance_with_looting` / `looting_enchant`, absent Mekanism component references, and removed Oreganized silver. Tag failures include `minecraft:rabbit_food` and `einsargen:enchantable/echo_strike`. Exact IDs/counts are in findings.json; no bulk override or upstream fix inferred.
6. **A10.Checklist — FAIL, documentation generation.** `test_feature_checklist...test_markdown_is_deterministically_generated` fails on frozen source. Generated Markdown is out of sync with canonical feature JSON; preserve historical acceptance and regenerate in its owning source workstream. The obsolete Tyz validator failure is recorded as stale checklist applicability, not a request to restore retired code.

## Remaining acceptance

Current food/EMC/recipe/creature exports, Hunter/Monk commands/effects, starter claims/Tome, GUI, rendering, actual crafting and gameplay remain pending their existing B/C criteria. No need to repeat unchanged earlier accepted mechanics merely because this is a new build. Current log evidence proves a world login and resource activity, not manual acceptance of these mechanics.

Raw client logs, saves, player names/UUIDs/coordinates, downloaded JARs and upstream assets are excluded. Compact machine evidence and exact file hashes are included. Full local diagnostics remain outside the repository.

## A05.Healing — owner-reported missing natural healing

Owner live command confirms foodSaturationLevel 9.536743E-7f; saved snapshot independently matches, food=20, naturalRegeneration=true, no active effects, ordinary human paths only, and no saved healing modifiers. Saved health changed only from 0.4762981 to 0.4763534 during investigation. Installed Minecraft 1.21.1 FoodData.tick selects saturation>0/full-food fast branch and heals min(saturation,6)/6 every ten ticks, excluding normal 1HP/80-tick fallback. At this epsilon the float simulation yields only 0.00001788 HP/minute. Installed Puffish modifier hooks were checked: zero base healing/regeneration bonus is not a zero multiplier.

Finding: confirmed tiny positive saturation state, consistent with observed effectively stalled natural healing; origin of the residual is unknown. Suggested one-time diagnostic workaround: /effect give @s minecraft:saturation 1 0 true, then observe ordinary healing. This replenishes food/saturation rather than directly setting health. No command was executed by this agent; successful recovery and permanent repair remain pending. Do not disable regeneration or alter player attributes as an ad-hoc fix. No raw save/player identity is published.

### Healing follow-up — saturation refill did not clear the remainder

Owner reports roughly half a heart recovered then stopped, with the same live 9.536743E-7f remainder. New save independently shows health 1.6430503, food 20, saturation 9.5367431640625e-7, exhaustion 0.3012333. Adding integer saturation preserves this fractional float residue (float32: (epsilon+2)-1-1 == epsilon), so the first workaround was incomplete. Native FoodData clears saturation to exact zero only when exhaustion crosses its threshold and subtraction is clamped; epsilon-sized healing produces exhaustion too slowly to reach that threshold. Next controlled diagnostic proposed: one-second vanilla Hunger amplifier40 (41*0.005 exhaustion each tick, about4.1 total) to cross the current4.0 threshold once, then read back saturation and observe ordinary hunger-based healing. Not executed by agent; recovery remains pending. No evidence yet establishes which food/mod first generated the residue.
