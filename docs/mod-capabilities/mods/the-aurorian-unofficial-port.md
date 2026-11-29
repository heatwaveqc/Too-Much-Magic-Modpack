# The Aurorian (unofficial port) — complete native capability dossier

**Status: quest-source-ready / needs-review, 2026-11-28.** [Atlas #410](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410). Independent dimension dossier, no shared intake/quest/config/runtime edits. Native functionality presumed working; distinguish exact port implementation from older guide descriptions.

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
| movement | dimension portal, Slime Boots, Moon Shield charge, Levitation |
| ore_processing | smelting and salvage; guide's auto-smelt pickaxe not confirmed in current port |
| storage | Silentwood chest and bounded machine inventories; no general warehouse |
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
| permanent_pets | absent; no dedicated native tameable combat companion established |
| temporary_pets | absent |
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
| death_respawn | absent as independent capability; ordinary bed/anchor support |
| trade_economy | absent; no native dedicated trade system found |
| progression_tiers | actual key chain, loot scrapping, forged upgrades |

## 8. Next pass

Second pass: exact portal ignition/return, boss scaling/respawn and key/loot lock, complete item/Curio/enchant/effect numerical handlers, ore and structure logic, farming and machine component handling (forge preservation guide discrepancy), automation and claim restrictions. Final pass actionable map all15 criteria and separate11-domain rating. No capability rating yet, no gameplay/config/quest/balance/build changes. Current integration Packwiz index direct Aurorian-named path only pin; broad TMM rules can still apply. No implementation requested.

## 9. Second pass — exact compiled port mechanics (2026-11-28)

Reopened 18,751,922-byte Drive JAR; SHA512 3e545fd767812fde4f79be60200a20129f35007d48e7b7b6bf7717adf70da3baf2de2611962260605474507af9b9262b9b630f803a347afb00a5727a9302e63c matches current pin; zipfile.testzip None. Generated javap -p -c listings for120 item/block/registry/portal/event classes, plus verbose ItemRegistry bootstrap mappings, inspected targeted methods below and corresponding exact tags/enchant JSONs. This is not a claim every instruction in all120 listings was independently reviewed. §9 supersedes historical provisional descriptions. Native defaults, not effective loaded TMM settings.

### 9.1 Portal, navigation, multiplayer and repeatability

AurorianPortalShape.isValid: rectangular interior width2–21, height3–21; corner blocks optional as in guide minimum10 frames. AurorianPortalFrame.useItemOn accepts exact #theaurorian:portal_lighters = minecraft:flint_and_steel and silentwood_stick. Finds empty shape in X with alternate axis handled by shape helper; creates portal and sound. No durability/stack decrement in this frame handler (even a single Silentwood Stick accepted when interacting directly with frame). Separate SilentwoodStick.useOn on ordinary block requires mainhand plus second stick offhand and mayUseItemAt; places FIRE in empty adjacent block then shrinks both stacks1, even if adjacent space is occupied after permission check. Thus two sticks are a general fire-starting mechanism, not a required two-handed portal activation. AurorianPortal transition time0, destination Overworld if current Aurorian else Aurorian, destination level must exist. Teleporter findPortalAround radius64; createPortal search48 and fallback location logic. No guaranteed safe/claim-authorized arrival inferred; TMM dimension policy separate.

Dungeon Locator actual max damage30; selected dungeon stored in custom data (Runestone, Darkstone, Moontemple); sneak cycles, structureKey maps to exact three native structures. searchRadius returns2/6/4 respectively, passed to structure search, not a measured radius in blocks. No guaranteed successful locate. 
BossSpawnerBlockEntity.tick triggers near player within16, spawnBoss counts all Player entities in AABB from spawner center to offset(1,1,1) center inflated32, no explicit participant filter. Boss receives ensureBossEquipment for Keeper/Queen before scaling. If N>1, sets speed and attack base to previous attribute getValue*(1+.2N), maxHP to previous getValue*(1+.75N), sets health to max. N<=1 unchanged. Uses total count, not N−1; armor not scaled by this method. Native defaults:
| Players counted | Health multiplier | Keeper | Spider | Queen | Attack/speed multiplier |
|---|---:|---:|---:|---:|---:|
|1|1|175|160|200|1|
|2|2.5|437.5|400|500|1.4|
|3|3.25|568.75|520|650|1.6|
|4|4|700|640|800|1.8|
|5|4.75|831.25|760|950|2|
Values calculated from raw base HP, not live modded attribute cap; raw attack attribute not whole attack matrix. Successful spawn destroys spawner block with drops=false. No automatic boss respawn in this spawner; fresh dungeon exploration/other verified acquisition needed for a second Moon Queen trophy (both forge upgrades consume one). Loot personal to participants not demonstrated. This is distinct from Eternal Starlight native repeat encounters. Keyhole physical gate destruction and lockpick34% default as §2; exact key durability/locked chest reward matrix next pass.

### 9.2 Five actual Curios

Exact ItemRegistry bootstrap mappings #96/97/98/100/101 -> lambda static81/82/83/85/86, each BaseAurorianCurio, item stack1, necklace tag lists all five. Attribute modifiers use Curios-supplied resource location, not a universal blanket buff. 
| Item ID | Native modifiers |
|---|---|
| amulet_of_chroma | +2 max health ADD_VALUE; +.05 movement speed ADD_MULTIPLIED_BASE; +.1 knockback resistance ADD_VALUE |
| emerald_amulet | +.2 knockback resistance ADD_VALUE |
| keepers_amulet | +1 attack knockback ADD_VALUE |
| ruby_amulet | +4 max health ADD_VALUE |
| sapphire_amulet | +.1 movement speed ADD_MULTIPLIED_BASE |

Keeper amulet has actual gate recipe consumption; do not require player to surrender all alternatives, consider optional replacement from another boss. No slot expansion established, no assumption all five can be equipped at once or same IDs stack. Per #721 shared Curios not automatic Monk compensation. Acquisition tables and exact Chroma recipe/loot source final pass.

### 9.3 Two native enchantments

lightning max4, weight10, anvil1, supported enchantable/weapon, mainhand. lightning_resistance max1, weight5, anvil2, supported armor, head/chest/legs/feet. Exact EventsForge.handleLightningDamage on LivingDamageEvent.Pre, server only, source entity must LivingEntity. Reads source mainhand Lightning level L, counts target nonempty armor pieces U not in #theaurorian:lightning_immune and without Lightning Resistance. If L>0 multiplies event newDamage by 1+.5*min(U,L). Leather helmet/chest/legs/boots sole native immunity tag entries. L4 vs0/1/2/3/4 eligible armor pieces ->1/1.5/2/2.5/3x. No lightning bolt spawn, no distinct lightning damage source here, Resistance protects only that piece from counting, not blanket lightning immunity. Handler checks causing entity mainhand rather than direct melee projectile identity, so other attributed damage may qualify; no assumed guaranteed effective stacking with Apotheosis or other event order. 
Spectral.handleOnDamage uses source Player, counts worn #theaurorian:spectral_armor, chance .06*N default, one randomChanceOf roll. At four pieces24% (not 1−.94^4); removes first active nonbeneficial effect (including neutral), not all negative effects. Can qualify for player-attributed damage beyond melee, not passive cleansing. 
Moonstone.onItemDamage: subtract1 with configured .5 chance then add1 if level.isDay(), clamp>=0. For nominal cost1 at night expected.5, daytime1.5 (0/1 vs1/2). Not 50% reduction in all dimensions; no multiplying entire damage cost. Steel progression §4 native caps; final pass exact component/threshold comparison and eligible gear.

### 9.4 Equipment behavior, costs and port defects

| Item | Compiled handler evidence |
|---|---|
| Aurorianite Axe | mineBlock requires #minecraft:logs. Traversal neighboring offsets X/Z−1..1,Y0..1, discovery counter stop threshold256; direct destroyBlock(true) for visited positions, costs1 durability per visited block then base mineBlock. No exact256 harvested guarantee because discovery count and queued visits differ. Not unrestricted tree shape or claim protection. |
| Aurorianite Pickaxe | #c:ores triggers Haste II100t (5s); extra1 durability if effect added, then normal mineBlock. |
| Aurorianite Shovel | config radius1, resistance difference .15; direct multi-block break handler, exact geometry final pass. |
| Aurorianite Sword | right-click applies Levitation I60t to player and nearby eligible LivingEntity in inflated5 AABB, costs5 durability,600t cooldown. With offhand shield and not crouching falls back to base use. Not hostile-only or target-free flight. |
| Umbra Pickaxe | selected block in custom data, right-click costs15 durability, sneak clears, matching block destroy speed1.5x native config. |
| Umbra Greatsword | inventoryTick while held either hand continually refreshes Absorption I, Resistance I, Weakness I, Slowness II for120t each. Not timed activation/cooldown. Distinguish ongoing effect from independent shield effect. |
| Crystalline Sword | charged release after>19t, beam projectile velocity config2, damage config8, exact cost and hit handling final pass. |
| Living Divining Rod | server right-click AABB inflate18, applies Glowing120t (6s) to qualifying nearby living targets; 1 durability,120t cooldown. Not unrestricted 18-block exact spherical radar or through-wall guarantee; predicate detailed final pass. |
| Orb of Absorption | max durability250; offhand item with different damaged damageable mainhand item, both repair_all defaults false, repairs1 per inventoryTick invocation for cost1 orb durability. No explicit rate limiter, nominal20 repaired/s with one active callback per tick; not measured effective throughput. |
| Crystalline Shield | damageItem callback when shield offhand and different damaged mainhand item, adds1 to shield damage cost and repairs1 mainhand. Not free repair every tick while blocking. |
| Slime Boots | LivingFallEvent when worn and distance>3, pushes upward .75 and cancels event; not only reduced fall damage. Crouch jump boosts vertical motion, configured cooldown100t; exact jump/gear durability final pass. |
| Queen's Chipper | right-click explicit list Runestone/Darkstone/Moon Temple blocks (bricks, bars, gates/keyholes, lamps, pillars, stairs); direct server destroyBlock(pos,true) and1 durability. Includes gate/keyhole blocks, not just decorative bricks; no explicit local claim hook. |
| Keeper's Bow | full draw20t, obtains actual arrow ammo, calls shoot three times server side, then stopUsingItem; no ordinary release shot. Actual spread/ammo/durability semantics final pass; no promise3 independent effective projectiles given same drawn list. |

Both repair item tags exact #c:tools, #c:armors, #c:tools/shear; no Aurorian-only restriction. Native config false means tag-limited, not limited to mod's own tools. TMM special durability/economic restrictions may matter, no exploit observed.
**Crystalline Pickaxe discrepancy:** mineBlock branches to base immediately when not #c:ores OR level.isClientSide=false; treasure branch only when matching ores AND client side. Looks up #theaurorian:crystalline_pickaxe_treasure (no matching packaged item tag JSON found in exact archive), rolls config .2, extra durability and addFreshEntity. No server-authoritative autosmelt or bonus yield established from that handler; no packaged global loot modifier or server loot mixin identified (only client Level/Renderer mixins). Do NOT teach guide's automatic smelting as working; inspect remaining registered loot/enchantment paths in final pass or record specific port discrepancy. This is genuine source ambiguity/contradiction, not routine need to QA every mechanic.
**Moonlight Forge:** inspected AbstractCrafterBlockEntity tick/finishCraft dispatch, concrete finishCraft and MoonlightForgeRecipe; consumes original input and catalyst before setAndMergeStack of recipe.getResultItem. No component transfer in examined route, no server mixins in archive. Teach fresh unenchanted base gear by default; source-backed expectation that enchantments/damage/custom components are not preserved. Guide promise not supported. No changes.
CapabilityRegistry registers NeoForge block item handlers for Moonlight Forge/Scrapper, actual slot sided restrictions final pass; not FE. Silentwood chest native block entity exists, no general storage network.

### 9.5 Food and final-pass boundary

BaseAurorianTea uses fast DRINK animation, nutrition0, saturation0, stack16, returns container in finishUsingItem. Four actual registered teas: bright_bulb_tea Fire Resistance II600t; lavender_tea Resistance II600t; petunia_tea Strength II600t; silkberry_tea Regeneration II600t, probability1.0. This supersedes guide Lavender Seeds speed claim (no corresponding fifth tea registered). Do not award MXP solely from these effects or ignore TMM food policy. Other food/plant and animal specifics final pass. 
Remaining narrow closure: all named major gear/armor values, Umbra Shield and Moon Shield, Slime Boots jump, spiked/strange food, crop and sap operations, arrows, key/loot acquisition and native 18 Mirror nodes, exact auto-smelt/treasure and Steel component discrepancy checks, final all15 advancement instructional map and separate11-domain evaluation. Direct world mutations Axe/Shovel/Chipper/gates and portal/loot/boss scaling are specific TMM policy integration questions, not observed bypass. No gameplay, quest, balance, config, pin or build changes.

## 10. Final pass — remaining significant operating mechanics

Reopened mounted exact theaurorian-1.21.1-1.0.6.jar (18,751,922 bytes); SHA512 3e545fd767812fde4f79be60200a20129f35007d48e7b7b6bf7717adf70da3baf2de2611962260605474507af9b9262b9b630f803a347afb00a5727a9302e63c and ZIP CRC (testzip None) match pin. Generated javap -p -c for 102 selected item/registry/event/crop classes using local Java tools, inspected relevant methods and exact guide, loot, recipe, mirror data. Earlier provisional notes are historical, resolved or bounded below. No runtime tests performed.

### 10.1 Armor materials and equipment-local progression

MaterialTiers.makeArmorMaterial maps array order BOOTS, LEGGINGS, CHESTPLATE, HELMET. Exact material constructor data:
| Material | Helmet/chest/legs/boots | Raw armor sum if all four exist | Toughness/piece | Knockback resistance/piece | Enchantability |
|---|---|---:|---:|---:|---:|
| Cerulean |3/5/6/3|17|1|0|20|
| Aurorian Steel |4/8/7/4|23|1|.1|10|
| Spectral |4/6/6/4|20|0|0|25|
| Knight |3/5/6/3|17|0|0|5|
| Umbra |4/6/6/4|20|0|.2|20|
| Spiked |3/5/6/3|17|1|0|15|
| Aurorian Slime |1/3/2/1|7|0|0|20|

Do not invent full sets for partial material registries: Umbra/Spiked chestplates and Slime Boots are actual specialized pieces; the theoretical material sum does not mean four pieces craftable. Armor values raw before pack caps. Aurorian Steel full set raw toughness4/KB.4. Steel tool and armor damage callbacks route to AurorianSteel.onItemDamage; eligible already-enchanted stack chooses first upgradeable existing enchantment in native iteration order; +1 XP per callback (not per point of damage), integer custom_data xp, float multiplier at least1; isMaxXP compares integer XP converted to float >= base100*multiplier. Upgrades one level within Enchantment.getMaxLevel(), resets xp0 and multiplies by1.25 default. Exact first five thresholds ceil(100*1.25^n):100,125,157,196,245. No player XP, no new enchant creation, no evidence supports Apotheosis overcap. CUSTOM_DATA persistence verified, not automatic preservation when recycling/forging. 
UmbraChestplate.inventoryTick and SpikedChestplate.inventoryTick on server, only actual equipped chest stack: while crouching set Thorns III if lower; while standing remove Thorns entirely if present. Spiked additionally refreshes Slowness for10 ticks. This is direct enchantment component mutation, not a temporary attribute effect; existing manually applied Thorns may be erased on standing. Do not recommend enchanting valuable piece with Thorns. QA AUR-C07.
Spectral cleanse, Curio modifiers and Lightning IV exact in §9. No general shared Curios compensation for Monk assumed.

### 10.2 Remaining shield, mobility and weapons

Moon Shield: durability512; getUseDuration50t; finishUsingItem if player grounded and not crouching pushes horizontal look vector*4, cooldown10t. inventoryTick while held includes nearby knockback check using horizontal velocity >1.5 on either axis and 2.5-block lateral AABB, excludes self and other players when cannot harm player. Native behavior charge/movement/knockback, not permanent flight or guaranteed hit damage. No generic shield durability loss on charge in finishUsingItem.
Umbra Shield: use costs1 durability at activation, onUseTick overheat120t then stop and cooldown120t; while active moves wearer AABB inflated.7 in look direction, combat target predicate and igniteForSeconds(1) on targets each qualifying tick, sound/particles. Repeatedly refreshes fire in close frontal area, not long-range flamethrower or six-second fixed fire debuff. Slime Boots grounded crouch+jump adds1.25 vertical velocity, cooldown100t; fall event >3 cancels and pushes .75 upward, no durability decrement in examined handlers. 
Aurorianite Shovel uses hit face axis to choose flat (2r+1)^2 plane, default radius1 =>3x3 nominal, compares destroy speed difference .15 and shovel tag/correct tool, direct world destroy calls; individual durability and actual number of blocks depend on eligibility. No blanket guarantee protection hooks apply. 
Keeper's Bow onUseTick at full20t draw, actual ammo required, draw once; loops three shoot calls over same drawn list server side with projectile velocity3, inaccuracy6, critical flag at full draw, then stops. Native implementation intent triple shot, exact spawned projectile/ammo consumption and durability not guaranteed by loop alone because inherited shoot can mutate lists; no standard release shot. Use native ammo and inspect actual behavior if this matters to pack. Crystalline sword charge beam default8 damage and velocity2 (§9), Living Divining Rod and repair loops §9. 
Crystalline Pickaxe discrepancy remains: source path client-only treasure, absent packaged treasure tag, no authoritative autosmelt handler located; do not give credit for unverified ore conversion. Forge fresh output component discrepancy §9.4. 
Sticky Spiker/Webbing are actual throwable projectile items and corresponding registered entities; guide-supported poison/slow status use, not generic spell or farming system. Exact minor effect timing not needed for core progression. 

### 10.3 Native food, farming and loot

AurorianCropBlock extends vanilla CropBlock, mayPlaceOn allows exact Aurorian Farm Tile or vanilla Farmland; canSurvive only substrate check. Lavender and Silkberry seeds shapeless1 corresponding plant/fruit ->1 seed; ordinary grow/harvest, native sickles and plant fiber. Lavender bread three Lavender across row; jam four Silkberries (shaped/shapeless); sandwich jam+bread. Four teas native cup and repeated corresponding botanical ingredients; consult exact JEI recipe; actual 30s effects §9.5. Willow Sap converts existing Poison to Slowness with same duration/amplifier, removes Poison; fuel1600t. Strange Meat is reusable damageable food, use duration64t, finishUsingItem chooses uniformly one of Regeneration, Fire Resistance, Strength, Saturation, Haste at level I for6000t (5min), damages stack1, adds8 nutrition and .8 saturation modifier for Player. Actual effective duration of instantaneous Saturation semantics may differ; native calls FoodData.eat(8,.8) directly, not ordinary food component alone, relevant unified food policy audit (not automatically rewritten). No guaranteed TMM dietary effect, no score for unlimited food.
Actual named loot routes (candidate entries, not per-chest guarantees):
- Runestone common/uncommon/rare/epic: Aurorianite Scrap, Divining Rod, tools; Sapphire Amulet rare/epic; urn/ruins/ruined house tables contain Runestone Key. Keeper guaranteed separate amulet/loot key/trophy pools (default loot rules).
- Darkstone low/med/high: Umbra Scrap, Greatsword, Pickaxe, Shield, Spectral Silk, Spiked Chestplate, Strange Meat, Absorption Orb. Spider drops Dark Amulet and trophy.
- Moon Temple low/med/high: Crystalline Scrap, Sword/Pickaxe/Shield, Absorption Orb; high contains Moon Temple Key Fragment (weight1 entry, not guarantee each roll). Queen trophy.
- Amulet of Chroma shapeless combines Sapphire+Ruby+Emerald. Sapphire actual chest route above; no Ruby/Emerald loot-table entries found in exact archive; possible non-loot acquisition not established, do not make Chroma required without verifying sources. These Curio item stats still legitimate registered functionality.
- Spirit spectral silk, native Pig pork, Sheep mutton, Rabbit rabbit/hide, Dungeon Slime slime ball, Crystalline Sprite crystal, Hollow/Undead Knight/Moon Acolyte soulless flesh. Ordinary loot and native plant growth, no independent dedicated pet system. 
Mirror of Guidance actual18 node IDs, data/theaurorian/mirror_of_guidance/: aurorian(root) -> dungeons, ores, crafting, agriculture, passives; dungeons -> dungeon_runestone,dungeon_moon_temple,boss_loot,locator; dungeon_runestone -> dungeon_darkstone,aurorianite; dungeon_darkstone -> umbra; dungeon_moon_temple -> crystalline; ores -> ore_cerulean,ore_moonstone,ore_geode; aurorianite and umbra -> aurorian_steel. UI graph not proof physical prerequisites or entire recipe inventory. Use guide and JEI, prefer verified port data over guide. 

## 11. Instructional map — 34 proposed nodes

A actual native advancement ID (theaurorian:), I inventory/craft, O observable operation. 15 native progress IDs represented exactly once; alternative inventory OR kill criteria preserved in §6, native boss sequence taught without forcing duplicate team kill credit. Proposed nodes, not implemented quests/rewards.
| ID | Instruction and expected result | Evidence |
|---|---|---|
| AU01 | Craft portal frames and activate rectangular frame; enter Aurorian | A root |
| AU02 | Craft/open Patchouli guide if available and Mirror of Guidance | I/O |
| AU03 | Silentwood wood/sticks, stone tools and basic local crafting | I/O |
| AU04 | Collect Cerulean, Moonstone, Coal, Crystal; smelt resources | A geologist |
| AU05 | Make local furnace, learn chimney fuel-duration distinction | O |
| AU06 | Craft one sickle, harvest fiber/Lavender | A sickle |
| AU07 | Plant Lavender/Silkberry on farm tile or farmland; harvest | O |
| AU08 | Cook Lavender Bread | A lavenderbread |
| AU09 | Craft jam and optional sandwich | A silkberryjam |
| AU10 | Craft any native tea, learn four effects | A tea |
| AU11 | Willow sap poison conversion, native food and renewable materials | O |
| AU12 | Explore ruins/urns and get Runestone Key; craft Lockpicks | A lockpicks |
| AU13 | Craft Dungeon Locator, select Runestone and follow particles | I/O |
| AU14 | Open intended Runestone gates, recognize lockpick failure/durability | O |
| AU15 | Fight Keeper or obtain Keeper's Amulet, loot key and trophy | A liberated |
| AU16 | Explore Aurorianite gear and Sapphire Amulet; tree/mining/levitation | I/O |
| AU17 | Craft Darkstone Key using Keeper's Amulet | A darkstonekey |
| AU18 | Locate Darkstone, explore and fight Spider Mother or obtain Dark Amulet | A exterminated |
| AU19 | Umbra loot, Spectral Silk, chestplates and effects; Thorns warning | I/O |
| AU20 | Build Scrapper, fuel Crystal, compare fresh/worn input and overhead block | O |
| AU21 | Collect/craft any Aurorianite, Crystalline or Umbra ingot | A scrapper |
| AU22 | Moon Gem and Dark Amulet -> Moon Temple Key | A moontemplekey |
| AU23 | Enter Moon Temple, collect two cell fragments, craft Interior Key | O |
| AU24 | Fight Moon Queen or obtain trophy | A dethroned |
| AU25 | Crystalline gear and Orb repair; do not promise autosmelt pending QA | I/O |
| AU26 | Combine five materials into two Aurorian Steel ingots | A auroriansteel |
| AU27 | Craft Moonlight Forge, select high sky-exposed placement | A moonlightforge |
| AU28 | Forge fresh Moonstone/Cerulean base into tier upgrades; component warning | O |
| AU29 | Steel enchanted equipment, item-local XP and native max level | O |
| AU30 | Keeper's Bow trophy upgrade, full draw and ammo | I/O |
| AU31 | Moon Shield and Queen's Chipper trophy alternatives, separate trophies | I/O |
| AU32 | Slime Boots jump/fall, Moon Shield movement; safe fixture | O |
| AU33 | Lightning/Lightning Resistance, Spectral cleanse and optional Curios | I/O |
| AU34 | Return portal, revisit optional dungeons/materials and remaining guide nodes | O |

## 12. Research closure and QA handoff

[Separate evaluation](the-aurorian-unofficial-port-evaluation.md): 31/55, six independent domains, Substantial. Native significant capability research complete: 29 axes,34 instructional nodes,15 native advancement IDs,23 forge and55 scrapper recipes, five actual Curios, two native enchantments,18 Mirror nodes. Ordinary recipe and decorative variants, minor exact attack timing and uncertain optional Ruby/Emerald acquisition not prerequisites for source-ready chapter; distinguish known optional item stats from confirmed survival source. Do not silently credit guide-only auto-smelt or legacy Tinkers recipes. 
Owner specifically requested suspected discrepancies next QA: [#854](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/854), linked from comprehensive QA #274. AUR-A01 installed JAR/tags/config, C01 Forge component preservation, C02 pickaxe ore/treasure, C03 chimney fuel vs speed, C04 salvage, C05 protected-block tools, optional C06 scaling/trophy, C07 Thorns mutation. Native source findings not in-game PASS/FAIL. Candidate identity/authorization pending; all C NOT RUN. QA ledger pointer only, no build, game, implementation, balance, pin or quest changes.
