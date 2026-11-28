# Goety Cataclysm — exact-binary first Atlas pass

**Status: source-backed-partial / needs-research, 2026-11-28.** [Atlas #410](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410). Separate addon survey, not a replacement for Goety or Cataclysm parent dossiers. No shared index, runtime, configuration, quest or balance changes.

## 1. Evidence and dependency boundary

Exact Drive file goety_cataclysm-1.21.1-1.8.4.jar, 1,826,641 bytes, SHA512 45e390fb44ea7aa6b5f81b95b57ca224489a527a66167de1bdcf9a53c71cb5a54f6d29b69fa30b3f342e853c30bee677cf2c3701d141edf76b0be8515b6b6b60 matches [active pin](../../../mods/goety-cataclysm.pw.toml) Modrinth YwmuwbXi/gv1JY0TU. Python zipfile.testzip None;1334 entries,439 classes. Metadata ID goety_cataclysm, version1.21.1-1.8.4, ARR, Polarice3, Minecraft[1.21.1,1.22), NeoForge>=21.1, Goety>=3.1.4, Cataclysm>=3.31 mandatory. Current parent pins Goety3.2.3 SHA512 372e59756123de38cc30a521f776f885a52f5317bbde1b95452a6be9dcc6efca8c9d717e4f534b19e21ffbc18d6d071775f3e30929de0b6f6f5e9cb6b520ae74 and Cataclysm3.33 SHA512 289f6e8364a6e432f34803a47cff8381899a1df0fdc675170323b43fd1c09579b1320d8b4e0de5df65c609b738d450c13c89e240d6d79f607888da26b7724947. Parent pins read from repository; not rehashed parent binaries this pass. [Earlier comprehension profile](../../mod-comprehension/mods/goety-cataclysm.md) noted public master source Minecraft1.20.1 mismatch and release label mismatch. Exact 1.21.1 archive now removes that earlier class-inspection blocker. Do not infer runtime acceptance or replace binary data with older source. 
61 singular recipe JSONs =49 goety:ritual,11 shaped,1 shapeless. 28 focus recipes (24 ritual,4 shaped),13 thrall rituals,11 conversion rituals,1 Fabricator ritual,8 material/block crafts. 12 advancement JSONs,9 loot tables,55 tag records,51 English Black Book entries and15 categories,364 Patchouli JSON paths across locales. Parsed all recipes, advancement predicates, loot tables and guide entries; javap -p -c on GCSpellConfig, GCAttributesConfig, GCMobsConfig, FabricatorBlockEntity. Configuration numbers below are exact native defaults, not measured effective cast costs, damage, caps or loaded TMM config. Follow-up actual cast/ownership/parent interface needed. Bare addon IDs use goety_cataclysm namespace.

## 2. Progression and material gates

Goety Black Book → Cataclysm categories: Crafts, Focuses (Abyss, Geomancy, Necromancy, Nether, Storm, Void, Wind), Mutations, Summons, World/Bestiary. Existing Goety altar, focus, wand/staff, Soul Energy, research and ritual setup required. No independent magic resource or skill tree. Four shaped focuses (Amethyst Cluster, Ashen Breath, Void Rune, Water Spear) bypass ritual craft but still depend on Goety casting. Basic necroturgy servants rely on Black Steel/heads, bones and ectoplasm. Later Cataclysm boss items and research unlock major conversions.
- Abyss Essence native injected Leviathan loot table gives4; exact GCLootInject event registration and loaded table semantics next pass. Shaped recipe 4 crying obsidian+4 obsidian+1 Abyss Essence ->2: seeded repeatable duplication, not from zero. Parent boss access not necessarily mandatory for every player if sharing items. Do not confuse essence duplication with endless generation of all boss loot.
- Mechanized Iron Block =5 iron ingots+4 redstone dust. Netherite Plating =4 netherite ingots+4 blaze rods+obsidian. Primordial Essence shapeless ancient metal block + plating + sniffer egg + nautilus shell. 
- Void Stone =8 Void Jaws+obsidian. Void Crystal =4 Void Jaws+4 amethyst gems+obsidian. Void Lantern =4 Void Jaws+4 glowstone dust+obsidian. Void Mold =4 diamonds+4 obsidian+Void Crystal ->4. Native craft outputs Cataclysm blocks for first three, addon mold for fourth.

## 3. Complete focus recipe and initial cast-configuration ledger

Recipe activation consumed/parent transaction rules next pass. Encoded soulCost and duration are parent ritual fields, not actual cast cost or elapsed time. All24 ritual recipes have goety:craft. Four shaped focus recipes have no ritual fields. Cast configuration (cost, Time/Duration, cooldown in raw ticks/parameters, base damage field) from GCSpellConfig; actual interpretation/charge stage/staff, potency and max-health scaling follow-up. A dash means not a matching field, not zero.
| Focus | Craft type / activation item (namespace where needed) | Ritual soulCost/duration | Cast cost/time/cooldown | Damage config |
|---|---|---|---|---|
| abyssal_beam | deep / goety:updraft_focus |1/10|32/80/400|10 + HP field .1|
| abyssal_mine | deep / goety:biomine_focus |1/10|16/70/800|radius1|
| abyssal_orb | deep / goety:electrocute_focus |1/10|16/90/400|4, radius1|
| amethyst_cluster | shaped / empty focus + crab shell/meat |—|32/50/240|12|
| ashen_breath | shaped / fire breath focus + blackstone/magma |—|16/25/200|4, chargeup0|
| battlefield | necroturgy / quaking focus |1/30|128/—/250|10|
| cursed_cairn | necroturgy / cursed grave focus |1/10|32/60/100|Elite Draugr|
| cursed_grave | necroturgy / rotting focus |1/10|24/60/100|Draugr|
| cursed_tomb | necroturgy / cursed grave focus |1/10|48/100/1200|Royal Draugr|
| death_laser | storm / thunderbolt focus |1/30|128/40/200|5; HP field5 (units not yet established)|
| desert_crush | magic / teeth focus |1/10|64/70/160|18|
| desert_raid | necroturgy / animation core |1/10|16/60/100|Koboleton|
| earth_shake | geoturgy / quaking focus |1/10|48/16/160|8|
| extinct_flame | expert_nether / lavaball focus |5/10|64/70/300|6/8 soul/10 abyss|
| flare_bomb | expert_nether / magma bomb focus |5/10|32/60/120|7|
| kakourgos | deep / animation core |1/10|8/60/100|Urchinkin|
| kyria | deep / animation core |1/10|64/20/900|Cindaria|
| lightning_spear | storm / water spear focus |1/30|64/27/80|14, area4, HP field .04|
| polemistis | deep / rotting focus |1/10|32/60/100|Octo Host|
| sandstorm | sky / cyclone focus |1/10|32/55/500|7|
| storm_serpent | storm / animation core |1/30|128/—/350|16|
| sunken_current | deep / sunken swell focus |1/10|32/20/600|Deepling Brute|
| sunken_swell | deep / hunting focus |1/10|24/60/100|Deepling|
| sunken_tribune | deep / sunken swell focus |1/10|24/100/1200|Deepling Caster|
| thunder_rage | storm / monsoon focus |1/30|64/—/350|continuous cast, guide HP scaling with staff|
| void_rune | shaped |—|12/0/160|7|
| void_vortex | end / wind core |1/10|64/50/280|radius2|
| water_spear | shaped / bouncy bubble focus + lacrima/dripstone |—|12/0/50|8|

Guide and recipe family mapping for summon focus names to GCSpellConfig fields; check exact GCItems constructor mapping and methods in second pass. All focus filenames end _focus. Examples exact ingredient gates: Abyssal Beam also Abyss Essence, Athame, phantom membrane, ectoplasm, amethyst block, Prisma Beam Focus; Death Laser also Laser Gatling, two Mechanized Iron Blocks, Mech Eye, Discharge Focus; Battlefield also Biting Focus, Cursium upgrade template, Soul Render; Extinct Flame Ignitium Ingot, ectoplasm, ender pearl, blaze rod; Thunder Rage and Storm Serpent need storm route, exact ingredient matrix next pass. Do not add percentage damage fields together without handler semantics; DeathLaserHPDamage5 is not 500% damage. 
Guide supports Abyssal mines/orbs and beam, crystal cluster, ash breath/blindness, phantom battlefield, laser, crushing area, explosive/area fire, water and lightning spears, storm cloud, storm serpent, continuous thunder rage, void runes/vortex and orbiting sandstorms. Matching staff upgrades counts/behavior; exact conditions next. AbyssalBeamGriefing=false, ExtinctFlameGriefing=false native config.

## 4. Permanent servant recipes and transformations

13 native goety:summon_tamed recipes, parent ownership and permanent duration contract to reconcile with Goety3.2.3; recipe display goety:jei_dummy/none is proxy, not actual loot item. 
| Summoned entity | Activation | Ritual type / cost/duration | Notable pedestal gate |
|---|---|---|---|
| aptrgangr | Aptrgangr Head | necroturgy5/30 |4 black steel blocks,4 bones|
| cindaria_servant | Water Spear Focus | deep1/10 |lacrima,obsidian|
| clawdian | Essence of the Storm | deep1/10 |2 chitin claws,2 lacrima,2 blessed crab meat,2 crab shells|
| deepling_angler_servant | fishing rod tag | deep1/10 |Abyss Essence,ender pearl|
| deepling_servant | Coral Spear | deep1/10 |Abyss Essence,ender pearl|
| draugr_servant | Black Steel Ingot | necroturgy1/10 |ectoplasm,rotten flesh,bone,leather|
| elite_draugr_servant | crossbow tag | necroturgy1/10 |same +Black Steel Ingot|
| hippocamtus | Azure Sea Shield | deep1/10 |4 lacrima,2 prismarine,gold block,coral|
| koboleton_servant | Koboleton Bone | necroturgy1/10 |bone,ancient metal nugget,Khopesh|
| the_prowler | Mech Eye | forge1/30 |wither skull,Wither Assault Shoulder Weapon,Meat Shredder,2 mechanized blocks|
| royal_draugr_servant | Black Steel Targe | necroturgy5/30 |ectoplasm,rotten flesh,bone,leather,black steel,gold|
| urchinkin_servant | Pufferfish | deep1/10 |pufferfish,kelp|
| zombie_amethyst_crab | amethyst block tag | necroturgy10/10 |repeated crab meat and shells|

All eleven conversion JSONs:
| Input entity tag (short name) → output | Activation | Craft / cost/duration | Research |
|---|---|---|---|
| baby_leviathan → leviathan | Aging Cream | deep10/10 |terminus|
| goety:blazes → ignited_berserker | Dying Ember | expert_nether5/10 |bygone|
| deepling_servants → deepling_brute_servant | Coral Bardiche | deep1/10 |—|
| deepling_servants → deepling_priest_servant | Athame | deep1/10 |—|
| deepling_servants → deepling_warlock_servant | Athame | deep1/10 |—|
| draugrs → draugr_necromancer_servant | Necro Cape | necroturgy5/30 |buried|
| drowned_servants → drowned_host_servant | Ink Sac | deep1/10 |—|
| koboletons → kobolediator | Kobolediator Skull | necroturgy10/10 |—|
| koboletons → wadjet | Ancient Spear | necroturgy10/10 |—|
| modern_remnants → ancient_remnant | Necklace of the Desert | necroturgy10/10 |terminus|
| goety:wildfires → ignited_revenant | Burning Ashes | expert_nether5/10 |bygone|

**Census correction to older profile:** exact current listing contains11 conversion rows, not10. Thus 61 total =49 rituals (24 focus+13 thrall+11 convert+1 Fabricator),12 nonritual (4 focus+8 materials). All except Draugr necromancer use goety:convert_tamed; necromancer goety:convert_complete_tamed. Research field and entity tags explicit, not necessarily wild mob eligibility. Parent ritual owner predicates and conversion output persistence next. Ancient Remnant activation is Necklace of Desert in actual recipe, not Aging Cream despite guide prose. Leviathan and Remnant consume Primordial Essences and boss-themed items; exact pedestal lists next. 

## 5. Native default servant attributes and caps

GCAttributesConfig gives health/armor/damage parameters, not final per-hit or all phase coefficients. 
| Entity family | HP | Armor | Damage config | GCSpellConfig cap where present |
|---|---:|---:|---|---|
| Draugr Necromancer |50|5|5|parent rules |
| Deepling |26|0|4|32|
| Deepling Angler |30|0|4|not isolated|
| Deepling Brute |60|8|5|8|
| Deepling Priest / Warlock |45|0|4|caster4 (verify shared count)|
| Lionfish |12|0|2|not isolated|
| Coral Golem |110|5|11|4|
| Coralssus |160|5|10|2|
| Watcher |25|5|5 melee/7 ranged|16|
| Prowler |160|10|14 melee/5 missile|2|
| Koboleton |25|0|3|32|
| Kobolediator |180|10|14|2|
| Wadjet |150|5|11|2|
| Ancient Remnant |450|12|25|1|
| Ignited Revenant |80|12|6 melee/5 ranged|2|
| Ignited Berserker |65|8|7.5|2|
| Draugr |28|3|4|32|
| Elite Draugr |32|3|5 melee/0 ranged field|16|
| Royal Draugr |30|5|5|16|
| Aptrgangr |160|10|18 melee/8 axe|2|
| Cindaria |60|0|7 melee/ranged|8|
| Clawdian |225|12|16|2|
| Hippocamtus |85|15|10|4|
| Symbiocto |16|0|3 melee/ranged|not isolated|
| Urchinkin |12|0|3|32|
| Zombie Amethyst Crab |200|10|13|not isolated|
| Ender Golem |150|12|10|2|
| Netherite Monstrosity |600|12|25|guide shared Redstone cap|
Leviathan and Drowned Host not independent entries in inspected config; exact attributes from class/parent next. SummonDown raw fields 300 for Deepling/caster/Draugr/Elite/Royal/Koboleton/OctoHost,150 Brute/Cindaria,120 Urchinkin. Do not assume these are actual life durations without parent spell method. OctoHostLimit16. Config caps are not proof permanent/temporary share same limit or global loaded/unloaded counts. 
GCMobsConfig: Deepling/Coralssus moisture loss enabled; Symbiocto water breathing enabled; owned Leviathan/Netherite Monstrosity/Ancient Remnant griefing false; Monstrosity spawn lava true; recovery item drop toggles Ignited Revenant Helm, Berserker Soul, Kobolediator Warrior Spirit, Prowler Core, Wadjet Arcane Spirit true; Ignited Helm on Blaze instead of Wildfire false; Deepling Angler catchTime12000; Draugr Necromancer spawn weight5 min/max1. Need actual resource fishing mechanism and safety integration, no blanket claim-safe proof.

## 6. Artifice, constructed servants and recovery

Fabricator = Goety forge ritual, activation Fireball Focus, cursed cage + Witherite Ingot + two Mechanized Iron Blocks + anvil, soulCost1,duration30. Compiled FabricatorBlockEntity extends parent TrainingBlockEntity, calls inherited tick/startTraining, forces WATCHER_SERVANT variant; fuel exact Mechanized Iron Block. maxTrainAmount()=5; summonLimit scans current ServerLevel.getAllEntities, counts alive WatcherServants whose resolved owner object equals resolved block owner; config16. This is a loaded-level cap check, not proof global persistent quota. Guide wand/staff toggles target-near-only and crouch patrol/follow mode. Parent training duration, actual queue count5 interpretation, redstone/hopper and payment next. No general item factory or FE system.
Constructs guide (compiled mold classes present, geometry exact next pass): Coral Golem Animation Core on central Copper Block, any coral; Coralssus Animation Core on central Coral, same type Fire/Horn/Tube; Ender Golem Animation Core on central Void Stone, obsidian/obsidian bricks, void mold and warred research; Netherite Monstrosity Infernal Forge on central Reinforced Redstone Block, blackstone except gilded variant, netherite plating, terminus research. Guide describes cheaper owner-bound skull/head revival structures for latter two. Ender Golem loot table void core, Netherite Monstrosity table16–24 Lava Power Cells (actual owned drop handling crucial, not a proven renewable farm). Injected hostile Ender Golem Skull table player kill + legacy random_chance_with_looting .025 +.01/looting level; 1.21.1 decoder and actual injection next. 
Recovery item classes ArcaneSpirit, DraugrSoulJar, GCRemnantSkull, IgnitedHelm, IgnitedSoul, MechanizedCore, WarriorSpirit; exact owner data/death and host replacement rules next. Guide repair: Ender Golem Void Stone/Runes; Netherite Monstrosity netherite blocks/lava bucket/power cell/soul fire; Prowler iron ingots/blocks; Watcher iron ingots; Coral Golem coral, Coralssus matching coral; undead bones/Necro Cape, Leviathan fish/Abyss Robe. These are native guide claims, not all independently traced. No player resurrection.

## 7. All12 native advancement IDs

root uses minecraft:tick, not mechanical unlock. craft_fabricator inventory Fabricator. Remaining10 minecraft:summoned_entity type predicates: convert_ancient_remnant, convert_kobolediator, convert_leviathan, convert_wadjet, summon_aptrgangr, summon_clawdian, summon_coralssus, summon_ender_golem, summon_netherite_monstrosity, summon_prowler. All parent root. Preserve actions, distinguish research prerequisites and actual recipe/construct trigger from advancement ancestry. 

## 8. Preliminary29 axes

| Axis | Evidence disposition |
|---|---|
| gear | focus items, recovery items, parent casting gear; no new ordinary armor progression identified |
| movement | servant movement, potential Leviathan riding/teleport; player transportation not established |
| ore_processing | absent new processor |
| storage | no general storage identified |
| crafting | material crafts and Goety ritual extensions |
| logistics | no broad item routing |
| buffs | parent robe interactions and servant support |
| external_compatibility | deliberate Goety/Cataclysm bridge |
| mob_farming | angler catchTime and Fabricator; actual output/ownership next |
| ore_generation | absent demonstrated |
| permanent_power | parent research and persistent servants, no innate new skill tree |
| general_generation | seeded essence duplication, potential servant production/loot |
| direct_damage | 28 focus families, powerful servants |
| block_breaking | optional spell/servant griefing defaults false |
| permanent_pets | ritual servants, four construct molds, trained Watchers and conversions |
| temporary_pets | summon focus classes and caps, exact duration next |
| defense | combat guardians and support |
| healing_recovery | material repair, robe healing, owner-bound revival |
| debuff_control | guide blindness/wet/poison/control, actual handlers next |
| energy | parent Soul Energy, no new independent FE |
| automation_control | Fabricator training modes, parent interface |
| agriculture | no new broad system established |
| detection_information | Black Book, combat target acquisition |
| equipment_augmentation | focus/staff synergy, no universal augments |
| world_manipulation | constructs, optional terrain damage/lava |
| world_content | hostile Draugr Necromancer, parent structures and loot additions |
| death_respawn | servant recovery only, no independent player revival |
| trade_economy | no native general trade |
| progression_tiers | parent research, Cataclysm loot and servant transformations |

## 9. Next pass

Reopen exact Goety3.2.3 and Cataclysm3.33 parents as necessary to resolve altar transaction, focus mappings, staff modifiers and actual damage/HP fields, summon lifetime/cap, Fabricator training cost/time and modes, four mold patterns and revival items/ownership, large servant attack/repair, Angler fishing, Symbiocto support, spawn/loot injection and actual boss item provenance. Current integration index direct addon pin only plus parent quest/config paths; no assumption generic overrides absent. Then final instructional map and separate editorial evaluation, no duplicate parent capabilities. No rating yet; no build or gameplay needed for source closure unless specific unresolved interaction remains. 
