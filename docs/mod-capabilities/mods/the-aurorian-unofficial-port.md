# The Aurorian (unofficial port) — first Atlas pass

**Status: source-backed-partial / needs-research, 2026-11-28.** [Atlas #410](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410). Independent dimension dossier, no shared intake/quest/config/runtime edits. Native functionality presumed working; distinguish exact port implementation from older guide descriptions.

## 1. Evidence and entry

Exact Drive file theaurorian-1.21.1-1.0.6.jar, 18,751,922 bytes. SHA512 3e545fd767812fde4f79be60200a20129f35007d48e7b7b6bf7717adf70da3baf2de2611962260605474507af9b9262b9b630f803a347afb00a5727a9302e63c matches [active Packwiz pin](../../../mods/the-aurorian-unofficial-port.pw.toml), Modrinth AsNDEFIl/8yOGgcWP. Python zipfile.testzip None; 2236 entries,317 classes. Metadata ID theaurorian, version1.21.1-1.0.6, MIT, NeoForge>=21.1.248, MC[1.21.1,1.22), Curios>=9.0.0+1.21.1 mandatory; CraftTweaker, Patchouli, TConstruct/Mantle optional. 224 current singular recipe records (84 shaped,41 shapeless,55 scrapper,23 moonlight_forge,11 smelting,8 blasting,1 smoking,1 campfire) plus26 plural-path legacy Tinkers integration records, not assumed loaded. 15 advancement JSONs,128 loot tables,142 tags,7 biomes,8 structure definitions,6 structure sets,1 dimension,2 enchantments. Parsed current recipe data, advancements, dimension/structure JSONs, boss loot, all56 English Patchouli entries and 18 Mirror of Guidance node JSON paths; targeted javap -p -c of CommonConfig, MaterialTiers, MoonlightForgeBlockEntity/Recipe, ScrapperBlockEntity, AurorianFurnaceBlockEntity, DungeonGateKeyHole, BossSpawnerBlockEntity, three boss classes, AurorianPortalShape and AurorianSteel. Remaining full handler details next pass.

Guide: Patchouli book recipe book+lapis+sapling, conditional mod_loaded patchouli, book component theaurorian:the_aurorian_guide. Native Mirror of Guidance recipe four Aurorian Portal Frames+glass, custom node browser independent of Patchouli. Guide can describe pre-port behavior; compiled evidence overrides it where inconsistent.

Entry: shapeless stone+white/blue/black dye ->1 Aurorian Portal Frame; alternate eight Aurorian Stone ->14 frames (smelt Aurorian Cobblestone). Guide describes rectangular Nether-like portal minimum10 frames, Flint and Steel ignition, two Silentwood Sticks in opposite hands as native alternate. Exact configured ignition tag/dimension, portal geometry/return, teleporter search and stick consumption next pass. No boss required to build initial frame. Dimension theaurorian:the_aurorian; exact dimension_type fixed_time18000, coordinate_scale1, skylight true, bed_works true, respawn_anchor_works true, min_y−64,height384, ambient_light.35. Eternal night relevant to forge, not guaranteed immunity to hostile mobs or TMM Newbie permission. All bare item/structure IDs below use theaurorian namespace.

## 2. Exploration and real dungeon gates

Seven biomes aurorian_forest, aurorian_forest_hills, aurorian_lakes, aurorian_overgrowth, aurorian_plains, aurorian_rough_forest, weeping_willow_forest. Eight structures graveyard, moon_temple, ruined_house, ruins_1, ruins_2, runestone_dungeon, umbra_tower, darkstone_dungeon. Actual major_dungeons structure set random_spread spacing32/separation31 chunks, equal weights for all three; guide's old X/Z axis description not assumed accurate for this port. Other sets ruins1/2 spacing30/separation22, graveyard32/24, umbra tower40/34, ruined house64/6. These are placement parameters, not guaranteed structures in each cell. CommonConfig enabled all dungeon/ruin/tower toggles by default; Runestone intermediate floors4 (range2–32, even enforced per config comment). Actual placement and dimension biome restrictions next pass.

First loop: Silentwood sticks/planks, tools and sickle; mine Aurorian Coal, Cerulean, Moonstone and Crystal, smelt ores; Cerulean armor/bucket, Moonstone gear. Ruins offer early furnace/loot. Dungeon Locator recipe4 cerulean nuggets+4 moonstone nuggets+Aurorian glass, guide sneak-use cycles targeted dungeon, use directional particles. Need actual locate range/target options. Local flora and sickle provide plant fiber needed in recipes.

| Dungeon | Gate and operations | Boss compiled base HP / armor / attack attribute | Native loot pools |
|---|---|---|---|
| Runestone | Lockpicks recipe3 Cerulean ingots+4 wooden rods; Runestone Keys found as loot, gate may accept lockpicks | Dungeon Keeper175 /4 /2; follow50 | Keeper's Amulet, Runestone Loot Key, Trophy Keeper |
| Darkstone | Keeper's Amulet+Crystal+Cerulean Nugget -> Darkstone Key | Spider Mother160 /2 /3; follow50 | Dark Amulet, Trophy Spider |
| Moon Temple | Dark Amulet+Crystal+Moon Gem -> Moon Temple Key; two Moon Temple Key Fragments+Moon Gem -> Moon Temple Interior Key | Moon Queen200 /8 /4; follow40, knockback resistance .85 | Trophy Moon Queen |

Three native ordinary boss loot tables contain independent single-entry pools as stated, no guaranteed personal-per-player reward distribution. Guide Moon Temple text incorrectly attributes Dark Amulet to Moon Queen; actual Spider loot and key recipe establish sequence. Two temple towers yield cell fragments per guide; Moon Gems on floating pillars. Gate keyhole useItemOn exact accepts registered key or lockpicks only when can_lockpick true; on server damages used item1 before lockpick success roll; default failure probability .66 (success .34 per eligible attempt), then scans cube ±3 (343 block positions), destroys matching dungeon_gates tag without drops. No claim protection assurance or arbitrary wall destruction. Exact key durability, loot chest locks and boss reset/repeatability next pass. Boss spawner near-player16 and player count AABB inflate32 in compiled class, CommonConfig boss_damage_per_player .2, boss_health_per_player .75, boss_speed_per_player .2; actual formula and count eligibility next pass. Raw solo attributes are not full attack damage or scaled multiplayer values.

## 3. Industry: furnace, Scrapper, Moonlight Forge

Aurorian Furnace craft eight #theaurorian:aurorian_stones. Chimney recipe6 stones+3 Cerulean ingots. **Port correction:** compiled AurorianFurnaceBlockEntity.getBurnDuration counts contiguous chimney blocks immediately above until first nonchimney, clamps count to config max10. Fuel duration multiplier max(1, (count/max)*2.5), then truncates to integer. This changes fuel duration, not smelting recipe time. 4 chimneys gives1×,6 gives1.5×,10 gives2.5×. Guide claims increased speed and separated chimneys; not supported by this exact override. Check other hooks in next pass before asserting global speed behavior. Aurorian Coal Nuggets guide claim one item fuel; verify actual fuel registration. 
Scrapper craft5 Cerulean ingots+3 stones+Aurorian Furnace. Three slots: fuel Crystal0, input1, output2. Every craft requires and consumes one Crystal item, even if decorative crystal block above. Base240t (12s), block directly above multiplies by .25 ->60t (3s); extra block has .25 chance of destruction with no drops per completion. Input always consumed; if damage/maxDamage<.25, guaranteed recipe output; otherwise probability of output =1−damage/maxDamage (all-or-nothing), subject to ModUtil.randomChanceOf. Thus at 50% remaining durability, 50% chance of full output; no fractional salvage. 55 recipes include iron/gold/cerulean armor/tools, Moonstone, Aurorian Steel, Aurorianite, Crystalline, Umbra loot. Examples iron chestplate48 iron nuggets, iron pickaxe18, lockpicks16 Cerulean nuggets, Absorption Orb8 Crystalline scrap, Living Divining Rod4 Aurorianite scrap, each typical rare forged tool6 corresponding scrap. Scrapping Aurorian Steel tools/armor6 steel nuggets. Recipe validity output fit checked. Native ingot craft9 matching scraps. One each Aurorianite, Crystalline, Umbra, Moonstone and Cerulean ingot ->2 Aurorian Steel ingots. No unlimited resource generation.
Moonlight Forge recipe Moon Gem+2 Moonstone Ingots+4 stones. Three slots item0,catalyst1,output2, requires clear sky above and Level.getTimeOfDay(1) strictly between .25 and .75. Craft duration floor(800/(1+4*clamp(Y,0,300)/300)) ticks. At Y0=800t40s, Y75=400t20s, Y150=266t13.3s, Y225=200t10s, Y300=160t8s. Aurorian fixed midnight natural fit. **Guide discrepancy:** guide promises transferred enchantments and durability; compiled finishCraft shrinks input and catalyst then uses recipe.getResultItem copy, no transfer in this method or recipe assemble. Do not promise preservation; check base crafter/event/mixin before final conclusion. 
All23 forge recipes:
- Aurorian Steel5 Moonstone tools (axe/hoe/pickaxe/shovel/sword)+steel ingot, four Cerulean armor pieces+steel ingot =9.
- Aurorianite Moonstone axe/pickaxe/shovel/sword + Aurorianite ingot =4.
- Crystalline Moonstone pickaxe/shield/sword + Crystalline ingot =3.
- Umbra Cerulean chestplate or Moonstone sword/pickaxe/shield + Umbra ingot =4.
- Keeper's Bow = Silentwood Bow+Keeper trophy; Moon Shield = Moonstone Shield+Moon Queen trophy; Queen's Chipper = Aurorian Steel Pickaxe+Moon Queen trophy =3. Both Moon Queen upgrades consume trophy, so repeated victory/alternative acquisition is important; do not assume one trophy yields both.

## 4. Equipment and special powers

Exact MaterialTiers constructor table (durability/mining speed/tier attack contribution/enchantability, not final weapon damage): Silentwood59/3/0/20; Aurorian Stone131/4.5/1.5/14; Cerulean150/7/2.5/20; Moonstone300/7/2.5/14; Aurorianite500/8/3/20; Crystalline500/8/3/20; Umbra500/8/3/20; Aurorian Steel1500/8.5/3.5/10; Moon Shield512/7/2.5/14. Not nine full tool sets. Armor material maps and actual per-item damage speed next pass.

Aurorian Steel actual onItemDamage increments item-local XP by1 per callback when already enchanted and a below-max enchant exists. On threshold increase selected existing enchant one level, only <= enchantment.getMaxLevel, reset XP and multiply required threshold multiplier1.25. Default initial threshold100, then125,156.25 etc (integer XP threshold comparisons, next pass exact ceiling/default custom component). Not creates new enchant or exceeds maximum, separate from vanilla XP/MXP. Need actual armor/tool callbacks and custom Apotheosis cap interaction next pass. 
Other guide-supported abilities, exact class and configuration where inspected:
| Item family | Ability / verified default or pending handler |
|---|---|
| Moonstone tools | chance .5 to take durability damage, config comment extra daytime damage; handler next |
| Aurorianite Axe | tree cutting; exact scope/claim handling next |
| Aurorianite Pickaxe | faster after mining ore; tag/counter next |
| Aurorianite Shovel | multi-block digging, config radius1 and resistance difference .15; actual shape and protection next |
| Aurorianite Sword | nearby levitation, guide30s cooldown; exact range/duration |
| Crystalline Pickaxe | ore auto-smelt and bonus nugget treasure chance.2 config; exact loot hook |
| Crystalline Shield | repairs item in other hand on block, config repairs_all false; actual whitelist and amount next |
| Crystalline Sword | charged beam, default beam damage8, velocity2; sprite beam separately2 |
| Orb of Absorption | offhand repairs mainhand, config repairs_all false; actual costs/interval |
| Living Divining Rod | nearby creature detection via glowing, range and cooldown next |
| Umbra Pickaxe | select block for speed multiplier1.5, selection cost15 durability; sneak clear |
| Umbra Shield | frontal fire while blocking; guide heat/cool6s each; exact |
| Umbra Greatsword | short Absorption/Resistance/Weakness/Slowness II, guide6s; actual cooldown |
| Spectral Armor | chance cleanse negative effects on attack, .06 per piece config (potential24% full set, verify aggregation) |
| Spiked Chestplate | crouch grants slowness/thorns per guide |
| Slime Boots | crouch boosted jump, fall mitigation; default100t jump cooldown |
| Keeper's Bow | automatic full-draw 3-arrow spread per guide; actual ammo/interval |
| Moon Shield | special shield, exact operation next |
| Queen's Chipper | harvest dungeon bricks; precise tag, claim implications next |
| Sticky Spiker / Webbing | throwable poison/slow; exact durations next |
| Strange Meat | very filling, random vanilla buff; exact effect table next |

Two native enchants lightning and lightning_resistance; numeric JSON and effect event next. Curios mandatory; actual native curio registry IDs/slots/loot and behavior next. Do not treat all magical items as Curios or add shared Curio effects to Monk compensation contrary #721.

## 5. Food, agriculture, utilities

Guide: sickle harvest Lavender/Petunia/Tall Grass plant fiber, Lavender seeds craftable and farmable, Petunia not farmable; Silkberry planted on farmland, jam and sandwiches; Indigo Mushroom cave bouncy blocks/Mushroom Crystal fruit light, stew; Aurorian Pig pork/bacon, sheep/rabbit native fauna; Spectral Silk from Spirit, rare Darkstone loot. Tea variants Lavender resistance, Lavender Seeds speed, Petunia strength, Silkberry regen. Weeping Willow Sap edible converts poison into slowness with same amplifier/duration and is fuel. Need exact food stats, effects, harvest/breeding and registration. Urns destructible loot source, no Silk Touch per guide. No independent pet summons, permanent innate skill tree, broad storage/transport or player resurrection established in first pass.

## 6. Actual 15 native advancements

| ID | Criteria (parent) |
|---|---|
| root | changed_dimension OR located in the_aurorian (none) |
| geologist | inventory Cerulean Ingot AND Aurorian Coal AND Moonstone Ingot AND Crystal (root) |
| sickle | any of three sickle IDs (root) |
| lavenderbread | inventory bread (sickle) |
| silkberryjam | inventory jam (sickle) |
| tea | inventory #theaurorian:tea (sickle) |
| lockpicks | inventory lockpicks (root) |
| liberated | kill Dungeon Keeper OR inventory Keeper's Amulet (lockpicks) |
| darkstonekey | inventory key (liberated) |
| exterminated | kill Dungeon Spider OR inventory Dark Amulet (darkstonekey) |
| moontemplekey | inventory key (exterminated) |
| dethroned | kill Moon Queen OR inventory trophy (moontemplekey) |
| scrapper | inventory any one of Aurorianite/Crystalline/Umbra ingots, NOT machine (geologist) |
| auroriansteel | inventory steel ingot (scrapper) |
| moonlightforge | inventory Moonlight Forge (scrapper) |

Parent ancestry is not hard-coded lock; boss reward inventory alternate criterion is explicit OR. No forced kills for players receiving traded trophies unless quest designer intentionally adds requirement.

## 7. Preliminary all29 axes

| Axis | Evidence |
|---|---|
| gear | tiered native equipment and23 forge upgrades |
| movement | dimension portal, boosted boots; precise mobility next |
| ore_processing | smelting, auto-smelt pickaxe, salvage |
| storage | bounded machine slots, no broad storage confirmed |
| crafting | forge, scrap metallurgy |
| logistics | no general item network established |
| buffs | tea, weapons, armor and Curios |
| external_compatibility | Curios, Patchouli, JEI; optional legacy TConstruct not counted |
| mob_farming | native animals/loot, no automated farm established |
| ore_generation | natural deposits only |
| permanent_power | item-local enchant leveling, not innate |
| general_generation | renewable crops, loot/salvage |
| direct_damage | special weapons, bows, beam, lightning |
| block_breaking | tiered tools, tree cut, area shovel, selected block mining |
| permanent_pets | not established |
| temporary_pets | not established |
| defense | specialized shields, armor, boots |
| healing_recovery | item repair, tea regen; not resurrection |
| debuff_control | spectral cleanse, sap, poison/slow/levitation |
| energy | crystals, moon exposure, furnace fuel, item XP; no FE |
| automation_control | machines, capability interfaces next |
| agriculture | native seeds, harvesting sickles, mushrooms |
| detection_information | Mirror/guide, locator, Living Divining Rod |
| equipment_augmentation | forge and self-leveling enchantments |
| world_manipulation | dungeon gate removal, specialized block harvesting |
| world_content |7 biomes,8 structures,3 boss progression |
| death_respawn | ordinary bed/anchor supported, no independent rescue established |
| trade_economy | no dedicated trade system confirmed |
| progression_tiers | actual key chain, loot scrapping, forged upgrades |

## 8. Next pass

Second pass: exact portal ignition/return, boss scaling/respawn and key/loot lock, complete item/Curio/enchant/effect numerical handlers, ore and structure logic, farming and machine component handling (forge preservation guide discrepancy), automation and claim restrictions. Final pass actionable map all15 criteria and separate11-domain rating. No capability rating yet, no gameplay/config/quest/balance/build changes. Current integration Packwiz index direct Aurorian-named path only pin; broad TMM rules can still apply. No implementation requested.
