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


## Third implementation pass — 2026-11-29

Same non-shipping candidate. 14 new nodes (7 Lightness, 7 Earthly), 190 provisional ranks. 37 Unlimited skills /523 ranks, 352 unallocated; final capstone separate. All previously authored nodes/arrays/fields unchanged, actual graduation receipt required for all new purchases. Prior 77dd73a all four applicable quick checks PASS, not a candidate parser test.

### Purification check — owner question
Verified existing Classic node tyr_progression:classic/purification in #866 and the live dev/progression config (the candidate copies it unchanged): Spiritual Journey, zero-point wither_trial automatic receipt, interval_ticks=10, empty exclusion list. ClassAbilities.java on dev/progression removes registered MobEffectCategory.HARMFUL instances every configured interval; leaves neutral/beneficial effects and active ordeal blindness intact. No protection from non-potion curse systems or instantaneous damage. Original inventory monk-original-21-gate-inventory-v1.json also records purification. No Unlimited duplicate, no cost/cadence change. Earlier design contemplated protected boss/system effects; empty list means no general exception for these presently. Runtime C: earned versus unearned, harmful vs beneficial/neutral, ordeal exception, modded registered harmful effects, continuous reapplication and any boss effect exclusions needed; no gameplay test run.

### Lightness Arts (92 ranks)
| Skill | Ranks | Endpoint |
|---|---:|---|
| Wind Step | 40 | 16.8665095227 walk attribute with Classic, before sprint/other mods |
| Heavenward Leap | 10 | 2.62 nominal jump impulse, not measured height |
| Flowing Water | 20 | 8.211 native swim speed multiplier |
| Ghost Step | 5 | 1.0 sneak ratio |
| Shadow Form | 10 | 17.5% of original native acquisition range remaining with Classic, subject to min 2 blocks / 5% floor and retaliation rules |
| Sixth Sense | 2 | 32 / 64 block radius, not additive to Classic |
| Cloud Riding | 5 | +0.1 glide_control_bonus, max existing thrust gain +0.004/tick at level pitch (25% improvement to .016 base) |

Wind/Leap/Flow are optional toggles default off; Classic remains when disabled. Raw movement witness deliberately extreme; no promise of actual blocks/s, anti-cheat compatibility, effective caps or fine-grained speed control. Need eventual selectable sub-rank throttle if owner wants fine control beyond off/on. Native swim attribute independent of water_movement_efficiency; verified NeoForge documentation and 1.21.1 upstream issue #1852 notes vertical fluid behavior beyond water, require actual pack test. Ghost ratio cap1; Shadow multiplicative (0.7*0.25) not additive; Sixth strongest radius plus existing 64-target limit and cooldown; Cloud caps at 0.1 control and existing 1.05 horizontal thrust cutoff. Nether Step omitted: Classic Soul Step already native III, PhysicalMasteryMath and SoulStep hard cap 3; no redundant ranks. New terrain-specific speed would be a distinct engine mechanic/owner decision. No extra Step Assist or fire/fall immunity ranks.

### Earthly Arts (98 ranks)
| Skill | Ranks | Endpoint |
|---|---:|---|
| Mountain Breaking Palm | 30 | 377.8971875 nominal break-speed factor with Classic |
| Heavenly Fortune | 10 | Fortune XIII with Classic III |
| Resonant Palm | 5 | 15 additional connected ore breaks + original (16 total maximum) |
| Shattering Palm | 3 | 3x3 / 5x5 / 7x7 eligible plane |
| Far-Reaching Hands | 10 | 13.225 raw block reach |
| Bountiful Harvest | 10 | 100% chance of one extra supported plain crop item |
| Worldly Fortune | 30 | 150.65 raw Luck before augments |

Mining factor 49*7.7121875 is deliberately a provisional comparison of existing barehand baseline to independent Apothic multiplier, NOT the full enchanted tool maximum; Efficiency +6 on a sufficiently high existing enchantment and Haste require separate witness including effective loaded cap. Existing breakSpeed multiplies event speed by summed scale, hard caps 100000, native tool permissions independent. Luck, reach raw equipment witnesses; Fortune XIII provisional III+10 from Atlas, not a verified loaded enchantment cap. Crop handler only supports actual mature CropBlock and plain wheat/carrot/potato/beetroot drop; no fabricated modded yield, no duplicate component drops. Vein and radial exclusive toggle group, default off, sneak-only; no keybind. Native bulk path max distance 8 blocks, checks world border, loaded chunks, protection/claim guards, actual native harvest, block entities, cooldown; no extending these safety guards via reach stat. Native radial tag pickaxe/shovel, ore target #c:ores (native ore check also present). Need C test correct no-drop behavior, actual counts, claims, tool forms, Silk/Fortune, high speed prediction and multiplayer. Dynamic material permission above Diamond NOT implemented by these nodes: existing generator explicit excludes netherite, phase/gate and ID/receipt migration for an additional post-graduation capability graph require separate engine/registry design. No alteration to existing generation or graduation.

Evidence: exact Classic config and ClassAbilities, EffectRuntime, DangerSenseRuntime, SoulStep, MechanicalSpec, MiningUtilities, UtilityEffects and ActivationSpec at dev/progression 34ab79e. R2 Atlas independent movement/swim/mining/reach/luck witness, prior Classic vanilla benchmark. NeoForge upstream docs https://github.com/neoforged/Documentation/blob/main/docs/entities/attributes.md and 1.21.1 swim issue https://github.com/neoforged/NeoForge/issues/1852 corroborate registry/behavior, not loaded pack verification. Provisional rank increments and jump/crop endpoints are implementation proposals. No live tree/build/merge. Remaining magic/spiritual and engine gaps (Morgan, counter, saturation, Protection, higher harvest), exact 875 allocation and capstone. Keep candidate on same PR and reconcile approved #859/#866/#836 only at canonical application.


## Shattering Palm — owner-approved wall anchoring adjustment (2026-11-29)
Engine prerequisite #889 @ 3c5393081f2448afad384c92bacd9972e005bfff. Opt in with radial_mining.params.grounded_wall_anchor=true. Preserve 3 ranks, radius, cost, toggle group, cooldown and native safety checks. Grounded vertical wall: strike is centered horizontally and one row above bottom; relative Y -1..2r-1, width -r..r. Rank 1 unchanged; rank 2 shifts up one; rank 3 shifts up two. Floor/ceiling and airborne/flying walls centered. Server captures grounding at original native break, not delayed secondary execution. This is a strike-relative anchor, not an absolute floor guard on slopes or deliberately low targets. Prior #874 448b871 all four quick checks PASS. No new skills, point budget change or live config. Engine quick CI and in-world geometry acceptance required before canonical deployment.


## Fourth implementation pass — 2026-11-29

Magic and Spiritual disciplines added to the same non-shipping candidate. 6 paid magic skills /195 ranks, Enlightenment /18 ranks, free Elixir of Life /1 automatic node. Total 45 Unlimited nodes (44 paid), 736/875 purchased ranks, 139 unallocated; 125 Classic + 736 Unlimited + prospective one capstone = 862 of 1001. All prior 92 skills, original milestones and graduation receipt unchanged. The Elixir rite is a new provisional design proposal, not owner-final. Prior #874 3ffbfc0 and radial engine #889 3c53930 both 4/4 quick CI PASS.

### Cultivation: 195 provisional ranks
Exact #836 source c6ac0f4e346f8dcc193adb267e8a177488e67256: 31 Classic bindings (R6/W7/T2/P4/Q12); reuse only actual supported keys; 28 extended bindings plus beneficial-duration handler. Increments listed as additional Unlimited contributions, not gear-loaded final stats:
| Skill | Ranks | Additional contribution at mastery |
|---|---:|---|
| Boundless Reservoir | 40 | Ars/Iron +400 each, Psi +20000, Mahou/Roots +100% native |
| Eternal Wellspring | 40 | Ars +10, Iron +4, Psi +100, Aureal +10, Mahou/Roots +100% native |
| Perfect Efficiency | 20 | Goety +0.60 soul_discount, Neo Vitae +60 sigil_cost_reduction |
| Transcendent Potency | 40 | Ars +20 spell damage, Iron +2 spell power, Goety +200 potency |
| Arcane Mastery | 45 | all 12 actual Classic timing bindings +0.225 (combined +0.25) |
| Meditative Elixir | 10 | +20% finite beneficial MobEffect duration |

Native resource stat reference units copied from CORE-MAGIC-HANDLERS-2026-11-27.md, classic 100% reference. These are proposed progression endpoints, not measured optimized spell gear maxima. MahouResourceSkills LIMIT=2 and RootsResourceMath LIMIT=2 allow combined Classic1+Unlimited1 (=3x native baseline where positive); no overcap filler. JAWR capacity contribution limit1 and form-specific recovery constraints, Eidolon exact frost potency cap1 already reached by Classic; deliberately no duplicate advanced bonus for these. Respect native floors/attribute limits and possible overlap with Core, #836's active provider matrix; no widening to machinery, world resources, magic XP, generic spell power, global discount or ritual duration. Goety/Neo 90% is raw configured combined attribute target, not proof native price scales exactly; verify native caps and actual debit. Timing +0.25 means provider contribution not universal 25% shorter; NativeTimingMath caps at .95, positive floors remain. No additional Quickening stat duplication. Provider-aware preview, per-provider QA and exact #836 integration still needed.

### Spiritual Journey
Enlightenment 18 purchased ranks, same original 100,150,...950 total invested-rank schedule (verified legacy-monk-before-classic-v1.json), additionally actual Classic graduation. First effectively available at 125 invested; last at 950, before 1000-rank mastery. Per rank -0.001 growth for tyr_progression:mxp, no retrospective level changes and no reduction on fixed awards; default 1.020 -> 1.002 subject to native floor/other modifiers. Legacy skill ID has no migration in candidate; existing Classic has no Enlightenment. Verify paid receipt gates and respec behavior.

Elixir of Life restored as free single automatic reward. Provisional rite Golden Nectar: after actual Classic graduation, consume an enchanted golden apple, grants zero XP/points. Existing ProgressionApi.recordConsumedFood emits food_consumed for genuine vanilla apple completion; do not use one-time food_discovered for gate. First subsequent actual approved beverage binds permanently until Path reset. Preserve historical ElixirSpec/ElixirRuntime exact params: 10 fixed MXP per verified serving, +6 saturation capped by food, Regeneration II 5s and Absorption I 120s, replaces ordinary meditative serving award, blocks other saturation and tagged ordinary beneficial effects after binding, removes existing restricted buffs at first bind, leaves protected and harmful effects (Purification independently removes harmful effects). Kombucha/blood wine excluded. No custom binding command, no automatic reset on relog. Candidate rite is my proposed unlock, NOT final agreed late timing; if owner wants threshold e.g. 700 invested points before rite, use additional reusable conditional achievement receipt support, not fake rank requirement or late eligibility masking a granted node. Existing mastery_completion only permits one receipt per path. Existing tag/protected policy does NOT block all possible modded beneficial effects. Perfect Metabolism must respect ElixirRuntime lock, no bypass of exclusive saturation. C verify actual food event, bind first subsequent allowed drink, same beverage vs other, fixed award, buff restriction/protected third eye, respec/logout/clone, all supported beverage IDs and infinite-use dedicated adapter. No duplicate rewards. No active code or live config.

### Budget / outstanding scope
164 martial +169 body +92 lightness +98 earthly +195 magic +18 spiritual =736. Remaining 139 not automatically spent; reserve for Adamantine endpoint revision, Flowing Counter, Perfect Metabolism, additional Protection, meaningful reallocation and any approved gaps. 875 advanced total, 1000 purchased pre-capstone, 1 final separate. Grand Master of Flowers has no placeholder effect or node yet. Exact-balance review, native caps, dedicated candidate parser validation and dependencies #859/#866/#836/#889 still outstanding. Candidate contains 100 authored skills (55 Classic,45 Unlimited; one new free node), new rite only, original mechanical arrays untouched. No full build or runtime acceptance.


## Owner approval and remaining allocation review — 2026-11-29
Owner explicitly approves fourth checkpoint Cultivation (195 points) and Spiritual Journey (18 paid + free Golden Nectar rite) as authored at b534f6a26dc505737e98fd4c20c7af6fed4d7186; preserve exact values, original Enlightenment gates and free Elixir policy. No balance change to those approved nodes. Prior exact head 4/4 quick workflows PASS; still non-shipping, requires actual parser/provider/combined gameplay checks. Older "provisional" language for this scope is superseded by owner decision. Existing 736/875 allocation, 139 unspent; 125 Classic and separate 1-point capstone.

Remaining design proposal (NOT approved, not configured):
| Slice | Additional ranks | Candidate endpoint / reason |
|---|---:|---|
| Adamantine Palm extension reserve | 30 | 70 total ranks if needed, max attainable Morgan + enchant/gem evidence still required; no artificial 5M assumption |
| Invulnerability extension | 14 | raw virtual EPF 48 (Classic16 + existing4 +28), native unpierced cap85% at34, excess relevant only against pierce/shred; provider-aware engine extension |
| Soul-Piercing Palm | 12 | 27.6 native Protection pierce (separate from armor pierce) |
| Heaven-Rending Palm | 10 | .7475 native Protection shred (separate from armor shred) |
| Mountain-Splitting Strike | 15 | .2875 native current HP damage, physical eligible hit; boss/other native limits verified before live |
| Golden Body | 10 | .2875 native overheal; absorption limited to half HP, not passive additional max health |
| Flowing Counter | 10 | counter after actual direct melee dodge; chance or power ranks only after trigger/cooldown/attribution design |
| Perfect Metabolism | 10 | intrinsic saturation recovery; cannot bypass bound personal Elixir, no potion effects |
| Thunder Ward | 8 | 64% lightning-specific reduction from independent R2 witness |
| Gathering Aura | 10 | toggle bounded item/XP attraction, 1 block/rank, existing magnet handler (32 cap, crouch disables, ownership/guards) |
| Mountain Stride | 10 | toggle step height toward 16.79 raw native benchmark, verify collision and ability to select comfortable settings, preserve Classic step assist |
| Total | 139 | hypothetical exact allocation, 875 Unlimited and 1000 pre-capstone |
Source: docs/mod-capabilities/mods/apotheosis.md R2, artifact-family-final-evaluation.md, relics-numerical-ledger.md, reliquified-artifacts-numerical-ledger.md, draconic-evolution.md, enigmatic-legacy-plus.md, astral-sorcery.md, projecte.md, corail-tombstone.md, #330 flight policy. Independent numerical targets, not simultaneous equipment, not verified loaded caps. Other worthwhile comparison gaps: native physical typed DR 62%, projectile DR 51% (Classic catches arrows, not all projectiles), cold/fire bonus damage (exclusive builds, already mage theme), vanilla XP gain (avoid stacking/competing with MXP), automatic smelting/ore transformation (keep mod processing), mob capture (Hunter/gear), wall phasing/time rewind (Relics). Do not blindly duplicate Curios or every mod's feature. If reserve changes, prioritize physical/projectile defense over filler. Step height and current-HP damage especially require owner review. Current-HP strike may trivialize bosses; native caps and TMM boss immunity are not to be bypassed. Gold Body and existing Vampiric Palm share native healing events; verify absorption limit and healing interactions.

Qualitative zero-point / capstone candidates, not additional purchased ranks: permanent creative flight already owner-approved post-Chaos Guardian #330; absent in current candidate, must restore legitimate boss-gated grant rather than silently bypass via capstone. Recommend Grand Master of Flowers final 1-point transcendence requires all 1000 purchased ranks, actual Chaos Guardian and free rites (owner decision exact requirements), provides persistent qualified flight (or preserve separate free flight challenge if capstone not chosen) and finite cooldown cheat death, spiritual not equipment: Draconic Chaotic Undying comparator 20HP restore, +100 shield boost/120s, 45s recharge, 20M OP charge, 3 invuln ticks; Enigmatic Cube lethal intercept, Astral Phoenix Blessing, Tombstone Poppet, Relics Ghostly Mantle all support death-prevention fantasy, not unlimited immortality. Propose a rechargeable lethal intercept at most once per 60s, restore 25% max HP, short grace window, no void/admin kill/explicit bypass interception, no duplicate simultaneous rescue or death XP. Exact effect and cooldown remain owner decision; generic engine capability required. Do not grant unconditional resurrection, invincibility or dimension teleport by default. Consider finite personal shield (DE/Pastel) or time rewind/phasing as alternative rather than stacking all three. Reinstating old Blink contrary to earlier removal requires new approval. Separate unpriced higher material challenges unchanged. Another important non-stat gap: Apotheosis world-tier advancement gates require equipped gear; armorless Monk alternative evidence of equivalent mastery needs a separate policy decision, no forced cursed route or fake equipment. Existing Curios remain usable subject to normal progression, not every item ability must be innate.
