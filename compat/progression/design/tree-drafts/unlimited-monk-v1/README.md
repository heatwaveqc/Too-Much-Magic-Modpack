# Unlimited Monk — martial candidate, first implementation pass (#721)

**Non-shipping config candidate, for balance review and parser/runtime follow-up.** Based on exact Classic metadata #866 6a7d7c6806974a1e01d9a7f97e037bc8e777c580. Existing runtime and Classic draft unchanged; do not install this partial tree as the full Path. This branch originates at dev/progression 34ab79e76852f02be0ff6f878161862eaf999542; no stacked third live configuration PR. After UI/reassignment and magic integration, replay ONLY new Unlimited skills into both live/staged canonical Monk files, retaining current Classic effects and receipts. One final point for Grand Master of Flowers, 875 post-Classic paid ranks, 125 Classic ranks; provisional Martial Arts planning allocation 220, not approved cap.

## First ten implemented declarative nodes (124 one-point ranks)

All require the actual existing `tyr_progression:classic/unlimited_unlocked` receipt, not a UI phase check, and specify unarmored / empty-hand conditions. No purchase prerequisites outside graduation except relevant Classic skill links. Native attributes are additive; amounts in percentage attributes are fractions, not operation multipliers.

| Skill | Ranks | Per rank | Configured endpoint (before other gear/buffs) |
|---|---:|---|---|
| Flurry of Blows | 12 | +0.451 attack speed | 10.212 total with Classic 4.8 |
| Shattering Strike | 12 | +2.3 armor pierce | 27.6 |
| Rending Palm | 20 | +0.092 armor shred | 1.84 raw |
| Perfect Precision | 12 | +0.10125 crit chance | 1.265 with native .05 |
| Perfect Impact | 20 | +0.34015 crit multiplier | 8.303 with native 1.5 |
| Heavenly Kick | 5 | +1 block | 10 block radius, starts at 6 |
| Vampiric Palm | 18 | +1.794/18 life steal | 1.794 |
| Greater Reaping Palm | 7 | +1 Looting | 10 total with Classic 3 |
| Paralyzing Palm | 6 | +5 ticks over Classic | 60 ticks, first 35; rank_values are cumulative |
| Far-Reaching Palm | 12 | +5.9125/12 entity reach | 8.9125 total from base 3 |
| Total | 124 | 1 point each | 751 Unlimited ranks remain unallocated |

The conventional sword/shield witnesses are deliberately independent objectives, not a simultaneous optimized gear set. Offhand bow alternative is not chosen for this draft. All exact balance endpoints, counts and names for split stats are proposals for owner review, not assumed final. Kick 10-block radius (within handler's 16 hard limit), stun 60 ticks (existing handler cap), Looting 10 (Atlas bow witness, not loaded maximum) are deliberate candidate endpoints, not claimed max equipment. Effective loaded attribute and enchantment caps, Curios, conditions, and native provider behaviors still need QA. Reuse native damage and loot rules, not duplicate handlers. Attribute modifiers are active with empty main hand and no armor; verify ranged/indirect spell/offhand leakage and activation update cadence before live installation. Preview currently displays percentage attributes with raw add_value fractions; polish units in engine separately if needed.

## Two martial targets not implemented yet

- Adamantine Palm: base ordinary sword witness 284.122335; Morgan witness formula (X+48)*1.725*2.941225 excluding enchantments. Mahou Atlas native global safety cap 5,000,000 is NOT the verified attainable innate cap or actual equipped base X; no tracked Mahou config in integration tree d99be05201a267432f328b7efffd9baa085f3099. Existing melee_bonus incoming handler clamps bonus+incoming to 1,000,000 and adds after native charged attack calculations, so may not share native Apothic critical multiplication / cooldown semantics. Need loaded Mahou tier maximum, item damage semantics, AttributeFix and event ordering; design separate shared engine work if necessary. Do not silently cap at a million or use arbitrary damage.
- Flowing Counter: existing counter_attack is anonymous magic damage (bounded to 100 and not native fist hit) on hostile direct melee received; not the proposed martial counter. Determine desired trigger/damage/recovery and use shared reusable handler, prevent recursion and unintended XP/loot. No Thorns.

Remaining martial provisional allocation 96 points if 220 target retained; no filler ranks. Other discipline budgets 225/100/100/212/18 were provisional; re-evaluate all to reach precisely 875 plus capstone. No new Classic gates, capstone effect, XP rates, or reset policy.

## Evidence and validation

- [Apotheosis Atlas R2](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/docs/mod-capabilities/mods/apotheosis.md), exact pinned 1.21.1 ApothicAttributes 2.11.0; [witness calculation](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410#issuecomment-7173919013).
- [Mahou Atlas](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/docs/mod-capabilities/mods/mahou-tsukai.md), native 1.36.31; [1.21 upstream attribute declarations](https://github.com/Shadows-of-Fire/Apothic-Attributes/blob/1.21/src/main/java/dev/shadowsoffire/apothic_attributes/api/ALObjects.java) corroborate registry names/base, not a substitute for exact JAR.
- PathJson max 100 ranks, rank_values support stunning_strike; ProgressionMath requires actual milestones for purchases; FlyingKick selects largest radius; StunningStrike selects strongest duration, max 60 ticks; NativeLootBonuses sums contributions and uses highest max_total. EffectRuntime generic attribute resolution and native melee clamp inspected at 6a7d7c6806974a1e01d9a7f97e037bc8e777c580.
- A structural validation: 65 unique authored nodes; 55 unchanged Classic nodes; 28 Classic paid skills / 125 points; ten new paid nodes / 124 points; all 10 graduation-gated one-point ranks. Original mastery gate preserved, no full build. Candidate lives under design, not auto-loaded, so ordinary CI does not by itself prove this fixture parses. Require exact engine parser test of candidate and real gate negative/positive, verify native attribute IDs and caps, no leaking weapon/arrow/spell benefit, no duplicate stun/kick, Looting scope, save/respec and UI phase inspector on authorized candidate. Do not modify ClassicCandidateTest's fixed 125-point assertion against Classic-only draft.


## Second implementation pass — 2026-11-28

Same PR and non-shipping JSON. **333 provisional one-point Unlimited ranks in 23 skills; 542 remain.** Original 65 nodes and every existing gate/field preserved byte-for-byte structurally; new nodes appended only. Filename martial-candidate.json retained for existing links, now multi-discipline. No live config update. First checkpoint exact 2bbd7d8 all four quick checks PASS; this did not load the candidate.

### Adamantine Palm (40-rank conventional baseline candidate)
Native attack_damage +6.603058375/rank, +264.122335 at mastery. Native base 1 + contribution + Classic Iron Palm's 19 incoming flat damage = nominal 284.122335 full-charge noncritical, before other effects. Native attribute applies before vanilla charge and Apothic crit on the native portion; Classic's 19 uses existing event hook and does not necessarily share multipliers. This avoids pushing the legacy melee_bonus path higher toward its 1M clamp. It does NOT solve Morgan equivalence: endpoint and rank count provisional, replace this same skill's schedule before live release if evidence supports larger value. Native effective attack attribute limit, event ordering, offhand/spell exposure and Classic flat bonus clamp still require QA. No duplicate damage skill.

### Tempering the Body (169 provisional ranks)

| Skill | Ranks | Endpoint including Classic where appropriate |
|---|---:|---|
| Diamond Body | 40 | 1238.360620875 armor raw |
| Adamantine Bones | 9 | 30 toughness; default Apothic 60% bypass resistance ceiling |
| Invulnerability | 2 | 20 virtual Protection points, not immunity |
| Boundless Vitality | 40 | 1103.59704 HP raw |
| Unmovable Mountain | 6 | 100% knockback resistance |
| Immortal Flesh | 12 | 8 nominal HP/s before healing received |
| Inner Harmony | 20 | 3.1625x healing received |
| Blast Ward | 10 | 57.75% native explosion tag stage reduction |
| Spellward | 10 | 58.2395% exact minecraft:magic stage reduction |
| Alchemical Ward | 10 | 58.2395% exact minecraft:indirect_magic stage reduction |
| Withering Ward | 5 | 50% exact minecraft:wither stage reduction |
| Dragonbreath Ward | 5 | 50% exact minecraft:dragon_breath stage reduction |

Source: R2 Atlas raw independent armor/HP/healing witnesses and default mitigation formula. Toughness raw witness 211.2642 is not selected: bypass resistance caps at toughness 30 in default ALCombatRules. Raw knockback witness 10.695 exceeds functional 1.0; no filler. Armor and HP endpoints are raw not runtime guarantees; loaded AttributeFix caps unresolved, verify before actual integration. Health change on load/armor/Path switch must not duplicate free healing; coordinate #846/#853. Regeneration endpoint 8 HP/s and exact wither/breath wards 50% are explicit balance proposals, not measured equipment maxima. Broad native magic witness reused as narrow exact-type ward target, not a claim of equivalent coverage. Existing damage_multiplier applies before later mitigation, so multiplicative composition; no catch-all damage multiplier or void immunity. All defense effects require no armor but do not require an empty hand, consistent with Classic. No new fire/fall perks.

### Revised engineering/decision queue
- Perfect Evasion: no node in this candidate. Classic already grants 30% direct dodge vs independently optimized R2 .2875. Additional evasion requires an explicit above-equipment goal; no redundant ranks or second independent Apothic dodge roll.
- Invulnerability: VirtualProtectionMixin caps earned virtual EPF at 20 even with Apotheosis installed. Classic provides 16; two useful +2 ranks staged. Actual native Apothic cap 34 unpierced; raw witness 48 potentially useful against pierce. Need provider-aware extension in shared engine with fallback 20 in vanilla, bypass tests and precise source/version check; then expand this same skill rather than create another. Do not claim 85% from current 20 points.
- Perfect Metabolism: existing hunger_efficiency only reduces exhaustion; status_pulse would introduce potion effects and is not the desired intrinsic saturation grant. Need generic configurable periodic saturation restoration respecting food/diet, Feign Death and lifecycle, no passive status icon. Do not code an approximation in Path data.
- Flowing Counter: recommend a counter following a verified successful direct-melee dodge against an eligible hostile in reach and line of sight, using native physical player-attributed attack, separate configurable short recovery, no recursive counter/area cascade, no extra keybind. On-hit reflection is rejected as Thorns-like. Exact proc/cooldown/rank effect requires owner design; shared engine handler separate. No existing anonymous magic counter substituted.
- Morgan: native 1.36.31 exact packwiz pin and Atlas reconfirmed; no tracked effective Mahou/AttributeFix configuration. Attempt to retrieve pinned JAR for independent tier-list check failed, no verified maximum loaded innate cap. Obtain actual server config or exact binary evidence; native safety cap not an attainable TMM benchmark. Ordinary damage candidate above is not a final Morgan target. Native charged attack and crit pipeline must be validated before live.
- Budget: provisional martial 164, body 169, total 333 /875. 542 unallocated; do not fill with ineffective ranks or assume 220/225 lane targets fixed. Separate capstone 1. Next Lightness/Earthly and magic after these decisions; reconcile #836. No new live mechanics or build.
