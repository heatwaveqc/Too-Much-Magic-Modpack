# Aquamirae + Aquamirae & Nouveau — first exact-binary Atlas pass

**Status: source-backed-partial / needs-research, 2026-11-28 (Phoenix).** [Atlas #410](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410). Combined adventure + bridge boundary; parent Ars Nouveau chapter not duplicated. No runtime, configuration, balance, quest or shared index changes.

## 1. Evidence and scope

Drive originals inspected with Python zipfile.testzip (None on each) and hashlib.sha1, matching current Packwiz locks:
| Artifact | Bytes | SHA1 |
|---|---:|---|
| aquamirae-neoforge-1.21.1-7.2.13.jar |26105694|9ecfe49fcdc9266d4e2d3c6a05b7374ebc5f6f45|
| aquamirae-nouveau-0.1.3-mc1.21.1-neoforge.jar |110796|932c37b798a04d13ca231d141d86590153e99fa3|
| ars_nouveau-1.21.1-5.13.5.jar |19874860|cdc946c63e1eb676f0e29e4640335c0ce68d7de3|

Pins mods/aquamirae.pw.toml (CF536254/9228645), aquamirae-nouveau.pw.toml (1767657/9470029), ars-nouveau.pw.toml (401955/9521184). Aquamirae ID aquamirae, OML, Minecraft[1.21.1,1.22), NeoForge>=21.1.150, Fragmentum>=5.3.0, GeckoLib>=4.8.0. Addon ID aquamirae_nouveau, MIT, Minecraft1.21.1, NeoForge[21.1.250,21.2), Ars Nouveau[5.13.1,6), Aquamirae[7.2.11,7.3), mandatory Ars Conflux[0.1.47,0.2). Current Conflux pin0.1.56 SHA1 97f3c31c624df19209db648e4fe6dd2e67e08d80 read from mods/ars-conflux.pw.toml; not yet rehashed or disassembled. 
Base archive1157 entries/421 classes;38 recipe JSONs,29 advancement JSONs (18 adventure,11 recipe unlocks),25 loot tables,6 structure definitions/5 sets, no actual custom biome definitions or new dimension, no enchantment JSONs. Addon97 entries/47 classes,12 glyph recipes, no native advancements or worldgen. Parsed exact recipes, all18 adventure criteria, loot entries, English localization, metadata and tags. Generated151 targeted javap -p -c listings of ability/item/entity/config/registry, Shipbreaker and addon classes (one basename collision for Ability disambiguated with separate full class-name invocation). Relevant excerpts inspected; not all methods exhaustively reviewed. Native defaults, not measured effective loaded TMM values. 

## 2. Adventure progression and native acquisition

Ice Maze is configured Overworld biome content, default minecraft:deep_frozen_ocean AND minecraft:deep_cold_ocean. Four biome tag files dynamically populated from CommonConfig (empty static ice_maze/has_blizzard values not evidence absent): blizzard targets #aquamirae:ice_maze, shipbreaker and water-freezing exemption likewise. No portal entry. Structures pirate_outpost,pirate_shelter,pirate_ship,shipwreck,surface/arch,surface/spiral. Configurable placement: pirate ship spacing35 separation10; other placements and feature counts next pass. Logbook narrative entries from pirate ships and shelters; frozen key and underground cargo progression. Native world features/creatures not global mob replacements inferred.
Shell Horn from maze_captain loot, not ordinary crafted recipe. CommonConfig use mode ICE_MAZE, search radius12, spawn offset−4, summon delay3s, cooldown5s. ShellHornItem.use server plays sound, imposes cooldown even when no valid pos, consumes one horn outside creative only if valid pos, schedules SummonEvent. Teach valid open Ice Maze area; exact spawn position predicates and delayed failure behavior next. Captain Cornelia config raw300HP,16 armor, attack base1 (weapon loadout matters), speed.2, .75 KB resistance, follow128, depths_fury/resilience2. Eel raw160–200HP,20 armor,8 attack; Maze Mother100HP/10 armor/5 attack; suspicious native movement_speed set(64) string for Maze Mother (do not assume effective value before attribute loader); Shellback30–50HP/10–20 armor. Actual attacks and phase/loadout next. Cornelia native loot includes Frozen Key, enchanted Salvager Helmet, Treasure Pouch and rare disc roll; Tidepiercer advancement says loot weapon from fallen Captain, not in ordinary table—trace equipment drop next. Frozen chest table includes Rune of Storm, Dagger of Greed, Treasure Pouches, Totem and ordinary treasure (candidate entries, not all guaranteed). Exact frozen lock and rune smithing serializer next pass.
Pirate/Treasure Pouch table single candidate weights Pirate empty70/fin20/Terrible template10; Treasure empty30 and seven weight10 entries (emerald, abyssal amethyst, void squid, cracked record, esca skewer, sea casserole, terrible template). Nested pool roll counts and stash use next; no unconditional per-pouch odds until full table and StashItem. Maze Mother drops Abyssal Amethyst candidate2–6, sharp bones6–24, prismarine crystals4–24; Eel loot includes fins8–16, bones12–24, spinefish8–16, dead sea scroll2–6, treasure pouches2–6 (weighted, not all guaranteed). Anglerfish Esca/Fins/Fang and echo candidates. Scyphoid jelly, Scuttler string/echo; check exact conditions. Do not require players to intentionally take lethal Shipbreaker hit.
Shipbreaker actual TickableEvent (not ordinary killable registered boss entity). Default spawning true, griefing false, cooldown30 and variance10/retry1 config fields (units verified next via scheduler). ShipbreakerEvent.killEntitiesNear uses custom damage source and Float.MAX_VALUE (3.4028235e38) damage attempt; surviving noncreative nonspectator ServerPlayer is recorded in event invulnerable UUID set and playerSurvived called. Not proof any ordinary armor can survive, nor proof no modded protection applies; damage source tags/actual defensive mechanism next. Separate encounter/survival advancements. Echo Compass = compass+4 Ship Graveyard Echo. inventoryTick client branch once20 ticks scans own expanded128 AABB, takes first matching entity, tracks dimension+position data component, removes when none. Matching entities dropped Echo items and Scuttlers carrying Echo; not general structure locator nor necessarily nearest. 
Dreadwake requires Maelstrom Vestige+4 Abyssal Amethyst+2 Echo+stick (pattern 322/212/023), source of Vestige and Shipbreaker rewards next pass. Native item component awakening thresholds250/500/1000 Abyssal Charges; exact earning and upper bound next.

## 3. Equipment branches and meaningful numerical mechanics

- Salvager: craft suit, waders, boots from leather, iron, Echo; Helmet from Cornelia loot. Full set supplies underwater air and prevents freezing in icy Ice Maze water (ability implementation present; actual event/conditions next).
- Terrible: upgrade iron armor with Terrible template + Fin at smithing table. Duplicate template using original+4 Angler Fang+4 Fin ->2. Terrible half-set attackers poisoned (4s base), full set damage in water grants Dolphin's Grace. Terrible Blade/Fang/Cleaver ordinary weapon crafts, Remnant Saber, Terrible Chakram (4 Angler Fang+4 Echo). Native set tier resolver conditions next.
- Abyssal: original Terrible template+4 Abyssal Amethyst+4 Echo ->1 Abyssal template, not free template duplication. Diamond armor+template+Amethyst smithing; alternate helmet Tiara = Totem+4 Abyssal Amethyst. Full set with Heaume provokes nearby monsters to target wielder; with Tiara fatal damage defers death for300s and reduces damage/attack speed by80% according to compiled variables; precise death effect/renewal/cleanup next, not immortality or revival. Half set negative effect grants stacking Strength for30s; cap and trigger next. Armor attribute values and set piece thresholds next.
| Weapon | Native ability data |
|---|---|
| Remnant Saber | damage versus Ice Maze creatures, base +10%, +0.1 percentage point per lifetime qualifying kill, cap +200%; default max after1900 kills if formula base+increment (inner variable and statistic next) |
| Terrible Blade | Poison I6s native config; killing poisoned enemies grants Regen II6s full ability |
| Terrible Fang | increased damage per missing heart, full ability doubles vs full health target; numeric caps next |
| Terrible Cleaver | injured bonus vs Ice Maze creatures, configured minimum25%; full critical chance/bonus next |
| Shatterblade | reduce maximum health5% per stack,12s,10 stack cap; full-stack weapon bonus4 damage |
| Shatterspike | armor−10% per stack,12s,5 cap; full-stack weapon bonus6 damage |
| Tidepiercer | underwater damage bonus2% per block below sea level, cap+200%; check exact depth clamp |
| Dagger of Greed | attacks villagers/pillagers can drop emerald, weapon break chance; precise rates next, TMM villager policy |
| Tempest Trident | Superconductor stack/chain lightning, duration and acquisition next |
| Jawbreaker | usable as food by spending durability, exact food and cost next |
| Dreadwake |250 charges +50% damage to enemies below half HP;500 charges executes targets below20% HP and releases3 homing shards;1000 charges shards split3, Weakness8s variable; damage gates and execution exclusions next |
| Terrible Chakram / Maze Rose | thrown returning native projectiles, Maze Rose monster homing; exact cooldown/durability/return next |

No generic mining tier or permanent player skill tree inferred. Raw reduction/bonus variables do not establish event order or guarantee effect on every target; code-level effect modifiers and actual ability resolution next pass.

## 4. Shellback, food and exploration utilities

Scuttler actual food Jellyfish Jelly, acquires stolen items; eating routine after>100 ticks calls finishUsingItem and increases base scale .25. Checks scale>3.5 every10 ticks and collision-free Shellback bounding box, evolves when possible. Exact initial scale distribution, theft and feed interaction next. Shellback addPassenger tames to first player if not already tame and sets persistence. Adult mobInteract supports up to2 saddles, shears remove saddle cost1 durability, actual passenger limits/control and owner gate next. Four chest part enum positions (front/back left/right) and dedicated attach/detach/inventory, precise slots and permissions next; portable mount storage rather than network. 
Seafood native recipes include raw Spinefish cooked via campfire/smelt/smoke, Esca Skewer, Poseidon Breakfast, Sea Stew; other food items Sea Casserole, Void Squid, Jellyfish Jelly, cooked/raw fish. Wisteria Niveis green dye, Oxyhelium ->2 sticks, Fin/Esca/Angler Fang/Sharp Bones materials, luminescent bubble/lamp. Actual effects (Fury/Resilience, freezing, air tank, food stats), renewable loops and TMM unified food interactions next. No broad crop, ore multiplier, FE system or trade loop established; Dagger of Greed specialized emerald acquisition distinct from shop.

## 5. Aquamirae & Nouveau: all12 native glyph recipes and configuration

Every glyph recipe type ars_nouveau:glyph, exp27 (raw parent recipe field, not asserted 27 levels), source gem + one named Aquamirae item -> glyph. Parent Scribe's Table operation consumes ingredients/XP per exact parent implementation next. Config Ability enum has13 entries but HEALTH_SHATTER has no recipe/localization and NativeAbilities.supports filters it; don't teach an unavailable Health Shatter glyph. Health Burst requires native Shatterblade debuff. 12 recipe-backed glyphs listed below; actual glyph tier/school and augment/cooldown rules next. Base mana charged via Conflux trigger quote (not total spell recipe mana). Base duration raw ticks converted20TPS, cooldownSeconds fields; aura recovery/active gate modifies effective recast. Default +10 mana per written Amplify (quote uses equivalence sum cast to long); Extend Time adds200 ticks per augment (subject to clamps). 
| Glyph suffix | Aquamirae ingredient | Mana | Base duration | Cooldown field | Native operation |
|---|---|---:|---:|---:|---|
| armor_shatter |shatterspike|40|12s|2s|10% armor reduction per stack, max5; stacking |
| armor_burst |shatterspike|20|—|3s|native full-stack damage6+bridge extra2=8 qualified damage |
| health_burst |shatterblade|15|—|3s|native full-stack damage4+bridge extra2=6 qualified damage |
| fury_of_the_depths |esca|60|30s|5s|buff against Ice Maze creatures, max5 |
| resilience_of_the_depths |cooked_spinefish|60|30s|5s|protection against Ice Maze creatures, max5 |
| abyssal_shard |dreadwake|80|—|2s|projectile replacement, Weakness, splits3; amplify |
| scyphoid_sting |jellyfish_jelly|40|3s|5s|Poison III+Blindness, Amplify up to Poison V |
| terrible_chakram |terrible_chakram|40|—|3s|returning poison projectile; Accelerate |
| maze_rose |maze_rose|50|—|5s|returning homing monster projectile; levitation; Accelerate |
| eel_roar |dead_sea_scroll|80|5s|30s|ally frontal repulsion, Slowness/Darkness |
| eel_bite |sharp_bones|140|5s|5s|Siphoning Bite: damage+poison, heals owner twice actual HP lost |
| cornelia_vortex |frozen_key|120|10s|45s|ally swirl/repel targets up to100 maxHP; +50 HP limit/Amplify |

NativeShatterBursts invokes actual parent full ability on zero-base DamageContext, adds config extra2 only when finite positive qualifying native result; no unconditional damage or ability to apply Health Shatter by spell. EelBiteGlyph actual pre/post getHealth and heal(2*positive loss), configurable base8 damage, Amplify bonus based on loaded parent Harm AMP_VALUE (fallback2). Base healing not guaranteed16 if damage mitigated or rejected. Eel Roar and Vortex actual CreatureAuraGlyph TriggerPaidGlyph, grant aura, config extra-second prepaid upkeep12/16 mana, max duration300/400 ticks (15/20s), minimum post-end recovery20/15s. Do not assert continuous ongoing debit from guide; exact prepayment, duration and cooldown computation next, validate Conflux API. Vortex base HP100 and Amplify50 actual CreatureAuraGlyph constants; targeting, geometry and ally filters next. Projectile form handlers and mixins use native entities and Conflux carrier system, not independent vanilla item duplication; exact projectile payload validation and school/tiers next. Acquisition tradeoff: Dreadwake and other expensive weapons are glyph ingredients; don't require destructive use of only copy without explaining alternative.
 
## 6. All18 native adventure advancement criteria

Prefix aquamirae:adventure/. Eleven recipe unlock advancements not campaign.
| ID | Criteria | Parent |
|---|---|---|
| root | inventory_changed (empty conditions despite criterion name crafting_table) | none |
| find_ice_maze | location #aquamirae:ice_maze | root |
| tame_shellback | tame_animal aquamirae:shellback | find_ice_maze |
| obtain_shell_horn | inventory horn | find_ice_maze |
| obtain_frozen_key | inventory key | obtain_shell_horn |
| obtain_pirate_pouch | inventory pouch | find_ice_maze |
| obtain_all_salvager_armor | inventory all four | obtain_frozen_key |
| obtain_rune_of_the_storm | inventory rune | obtain_all_salvager_armor |
| obtain_tidepiercer | inventory weapon | obtain_frozen_key |
| obtain_terrible_upgrade_smithing_template | inventory template | obtain_pirate_pouch |
| obtain_all_terrible_armor | inventory all four | obtain_terrible_upgrade_smithing_template |
| obtain_all_terrible_weapons | separate AND criteria Remnant Saber, Cleaver, Blade, Fang, Chakram | obtain_terrible_upgrade_smithing_template |
| obtain_abyssal_upgrade_smithing_template | inventory template | obtain_terrible_upgrade_smithing_template |
| obtain_all_abyssal_armor | inventory Heaume OR Tiara plus three other pieces | obtain_abyssal_upgrade_smithing_template |
| obtain_all_abyssal_weapons | separate AND Shatterblade, Shatterspike, Maze Rose | obtain_abyssal_upgrade_smithing_template |
| encounter_the_shipbreaker | aquamirae:shipbreaker_encounter | find_ice_maze |
| obtain_ship_graveyard_echo | inventory Echo | encounter_the_shipbreaker |
| survive_the_shipbreaker | aquamirae:shipbreaker_survival | encounter_the_shipbreaker |

Ancestry is instructional, not proof hard-coded material gating. Echo obtainable via other creature loot. Addon has zero native advancements; glyph learning and meaningful spell use teach via proposed lessons.

## 7. Preliminary all29 axes (combined family)

| Axis | Evidence |
|---|---|
| gear | Salvager/Terrible/Abyssal, alternate helmets, weapons/Dreadwake |
| movement | Shellback mount, aquatic armor/buffs |
| ore_processing | absent verified |
| storage | Shellback four chest parts, exact capacity next |
| crafting | smithing templates, rune serializer, weapons, glyphs |
| logistics | mobile chest mount, no general network |
| buffs | armor sets, Fury/Resilience, food and aura glyphs |
| external_compatibility | actual Ars/Conflux glyph bridge |
| mob_farming | natural sea creatures, no independent general farm |
| ore_generation | absent verified |
| permanent_power | player kill statistic saber bonus, item charge awakening |
| general_generation | native loot and materials; renewable loops next |
| direct_damage | multiple weapon effects and12-glyph bridge (not all damage glyphs) |
| block_breaking | Shipbreaker optional griefing false; no general player mining |
| permanent_pets | evolved and tamed Shellback |
| temporary_pets | absent established |
| defense | three armor sets, shatter and control, Resilience |
| healing_recovery | Siphoning Bite, poison kill regeneration, fatal deferral |
| debuff_control | Poison, Weakness, shatter, blindness, roar and vortex |
| energy | parent Ars mana and Dreadwake charges, no independent FE |
| automation_control | no native general automation |
| agriculture | local Wisteria and Oxyhelium, exact renewable loop next |
| detection_information | Echo Compass, logbooks |
| equipment_augmentation | smithing upgrades, native sets, glyph augment synergy |
| world_manipulation | regional ice, blizzard and optional Shipbreaker destruction |
| world_content | Ice Maze, six structures, Cornelia/Eel/Maze Mother and event |
| death_respawn | Tiara defers death, not verified permanent revival |
| trade_economy | Dagger emerald proc, no dedicated trading system |
| progression_tiers | actual gear, templates and charge tiers, 18 advancements |

## 8. Next pass

Exact armor attributes/piece resolver, Tiara death deferral and Shipbreaker source tags/loot/trigger/scheduler; native boss loadout and frozen key/rune smithing; full weapon/damage and Dreadwake charge gates; Shellback storage and ownership, Scuttler feed; food/stat/effect details; rehash Ars Conflux and trace addon actual glyph tiers/schools/costs, payload validation, mana prepayment/cooldown and compatible augments. Then final lesson map all18 native advancement IDs plus12 glyphs and separate capability breadth evaluation (avoid double counting parent Ars). Specific cross-mod concerns: player execution/death effect, direct data mutation/claim interactions and food system, no observed failures. No rating assigned or gameplay/build/config/quest changes.
