# The Aether — second exact-binary Atlas pass

**Status: source-backed-partial / needs-research, 2026-11-29.** [Atlas #410](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/410). Independent adventure dimension survey. Documentation only.

## 1. Evidence and scope

Drive file aether-1.21.1-1.5.10-neoforge.jar, 40,223,909 bytes, SHA512 4b004daed6d09362646e204f068dee28e80523e705e862778036c492775672071ca9cc95f9574a842f34d2e058b46138c6154c6a2f251dcdad7a8803907dad46 matches mods/aether.pw.toml Modrinth YhmgMVyu/K5X5qMwG. Python hashlib.sha512 and zipfile.testzip (None), 5080 entries including935 class files. Metadata aether1.5.10, Minecraft[1.21.1,1.21.2), NeoForge>=21.1.72; assets ARR/code LGPL3. Bundled jarjar Cumulus Menus2.0.7, Nitrogen Internals1.1.25, Wisp Forest Accessories1.1.0-beta.48+1.21.1. Not ordinary Curios. No claim effective loaded dependency version solely from bundle metadata.
368 singular recipe JSONs:130 shaped,14 shapeless,40 stonecutting,5 smelting,4 blasting,1 smithing_transform,97 aether:repairing,10 enchanting,9 freezing,3 incubation,37 placement_conversion,6 swet_ball_conversion,4 item_placement_ban,3 block_placement_ban,2 icestone_freezable,2 accessory_freezable,1 ambrosium_enchanting. 343 advancement JSONs, 30 nonrecipe,313 recipe unlocks,191 loot tables,83 item tags,4 biomes,4 structure definitions,3 structure sets,1 dimension, no native enchantment JSONs. Generated31 javap -p -c class listings (/tmp/aether) including boss, altar/freezer/incubator, materials, accessory slots, ability hooks, LifeShardItem and AetherPlayerAttachment. Selected methods inspected, not all methods in every listing. Native defaults, not measured loaded TMM values.

## 2. Entry, exploration, early resource tiers

Aether portal: ordinary Glowstone frame activated with water, native portal shape/forcer classes present; exact geometry, eligible ignition, return/fall transfer and TMM dimension authorization next. Dimension aether:the_aether, min_y0,height256,coordinate_scale1,skylight true,bed_works true,respawn_anchor_works false, not fixed-time. Four biomes skyroot_forest/woodland/meadow/grove. 
Local early loop: Skyroot wood, wooden tools, Holystone, Ambrosium Shards (torches/fuel), Zanite Gemstones, Icestone, Gravitite Ore. Ore/loot tags and generation next. Book of Lore native crafted item and lore-entry advancement, not separate Patchouli book. Teach inspect representative item lore before dungeon.
Structure sets random_spread: Bronze spacing6 separation5 triangular, exclusion zone4 chunks from silver_and_gold_dungeons; shared Silver/Gold spacing36 separation24 weights3:1; large_aercloud spacing6 separation3. These are actual placement inputs not guaranteed dungeon per grid. No claim surface density from parameters alone. 
Tier constructor (durability/mining speed/attack contribution/enchantability; final weapon stats separate):
| Tier | Uses | Speed | Attack contribution | Enchantability |
|---|---:|---:|---:|---:|
|Skyroot|59|2|0|15|
|Holystone|131|4|1|5|
|Zanite|250|6|2|14|
|Gravitite|1561|8|3|10|
|Valkyrie|1561|8|3|10|
|Flaming/Lightning/Holy|502|8|3|10|
|Vampire|2031|8|3|10|
|Pig Slayer|200|6|2|10|
|Hammer of Kingbdogz|250|6|2|14|
|Candy Cane|32|12|0|22|
Native Skyroot/stone/iron/diamond incorrect-tool tags for tiers, not new harvest levels beyond diamond. Skyroot double-drop candidate, Holystone tool hook calls dropAmbrosium, Zanite hook invokes increaseSpeed based on stack, Gravitite tool/armor gravity behavior and Valkyrie reach next exact ability pass. No guarantee every block doubles, no arbitrary ore generation.

## 3. Dungeon branches, keys and rewards

| Dungeon | Native boss base HP | Actual native entity loot |
|---|---:|---|
| Bronze | Slider400, follow64 |1 Bronze Dungeon Key,7–9 Carved Stone|
| Silver | Valkyrie Queen500, attack13.5, follow28 |1 Silver Dungeon Key,1 Golden Sword|
| Gold | Sun Spirit500, speed.35 |1 Gold Dungeon Key,1 Sun Altar|

Keys match dungeon treasure chest, actual consumption and protection/room reset next. Advancement ancestry Bronze→Lance loot→Silver→Regeneration Stone→Gold is not hard-coded access predicate. 
Slider.damage logic checks PICKAXE_DIG ability or #aether:slider_damaging_items (native #minecraft:pickaxes), optional Quark pickarang/flamerang projectile tag. Teach appropriate pickaxe, not ordinary sword or all magic damage immunity by assumption; exact allowed source and fight activation next. Silver Queen interaction checks 10 Victory Medals and shrink branch; collect medals through Valkyrie challenges before initiating queen. Sun Spirit uses frozen state and ice projectiles; return ice attack as intended mechanic, exact vulnerability window and damage next. No assertion actual TMM magic-only Monk pickaxe ability compatibility; source checks relevant.
Bronze reward chest has one Neptune nested gear roll, one treasure nested roll,1–2 gummy nested rolls,3–5 mixed gear rolls (Zanite, Shield of Repulsion, Cloud Staff, Phoenix Bow, Flaming Sword, Agility Cape, Lance, Hammer, Sentry Boots, Neptune etc) and4–15 ammo/block rolls. Silver reward includes Valkyrie gear, Regeneration Stone, Angelic Stone, cape alternatives and additional loot. Gold one treasure nested roll,5–8 gear rolls (Iron Bubble, Vampire Blade, Pig Slayer, Life Shard, Gravitite, chainmail, Ice accessories etc),4–20 healing/food rolls,0–4 cold/block rolls. Candidate weighted entries, not guaranteed every reward per chest or per player. Exact nested treasure item list and special weapons next. Sun Altar controls time candidate; actual block interaction/permission and dimension limit next.

## 4. Machines and permanent health

### Altar
Craft 8 Holystone +1 Zanite. Three-slot furnace-like machine: input, fuel, output. Fuel data map aether:altar_fuel: Ambrosium Shard250t, Ambrosium Block2500t. Data-map extension point, no FE. 10 enchanting recipes:
| Input | Output | Ticks | Nominal shard fuel equivalents |
|---|---|---:|---:|
|Gravitite Ore|Enchanted Gravitite|750|3|
|Cold Aercloud|Golden Aercloud|1000|4|
|Golden Dart|Enchanted Dart|50|.2|
|Golden Dart Shooter|Enchanted Dart Shooter|750|3|
|Blue Berry|Enchanted Berry|250|1|
|Holystone|Healing Stone|500|2|
|Skyroot Poison Bucket|Skyroot Remedy Bucket|500|2|
|Quicksoil|Quicksoil Glass|250|1|
|accepted_music_discs tag|Aether Tune disc|500|2|
|Strad disc|Chinchilla disc|500|2|

Fuel equivalents describe burn capacity, not exact individual-operation bill (whole fuel items and remaining burn). 97 explicit repair recipes across vanilla and Aether gear, fixed recipe duration rather than proportional damage. AbstractAetherFurnaceBlockEntity output route copies input component patch when output item same or output in SAVE_NBT_IN_RECIPE, then if same item resets damage to0. **Full repair preserves existing item components/enchantments.** Sample wooden250t (12.5s), stone500t (25s), gold300t (15s), iron/Zanite750t (37.5s), diamond/Gravitite1500t (75s), netherite2000t (100s), bows/crossbows etc separate recipe times. Diamond pickaxe nominal6 shards; netherite armor8; exact eligible item inventory from JSON, not every modded item. No XP cost or Mending needed for same-item recipe path established beyond fuel; actual experience/automation/stacked component handling next. Potential cross-mod economy (durability transfer, repairable TMM gear), no new recipe approval.

### Freezer
Craft5 Holystone+1 Icestone+3 Skyroot Planks. Fuel Icestone400t, slab200t, stairs/wall400t. Nine recipes: water bucket tag→ice200t, lava bucket tag→obsidian200t, ice→packed ice300t, packed→blue ice500t, cold→blue aercloud400t, Skyroot leaves→crystal leaves500t, freezable ring/pendant tags→Ice Ring/Pendant800t each, Chinchilla→High disc500t. Output container return branch in shared base; exact bucket container and temporary vs permanent freeze behavior next. Icestone block itself has water→ice and lava→obsidian recipe types; Ice accessories source fluid conversion only (level0), separate ability. No general-purpose cold FE.

### Incubator
Craft8 Holystone+1 Ambrosium Torch. Fuel torch500t; all3 egg incubation recipes1000t (50s, nominal2 torches). Result entity aether:moa with Hungry1,IsBaby1,PlayerGrown1 and native type. Feed Aechor Petals, grow and saddle; exact feed count, hunger timing and riding/ownership next.
| Moa type | Maximum jumps (data) | Speed | Raw spawn chance field |
|---|---:|---:|---:|
|Blue|3|.155|100|
|White|4|.155|50|
|Black|8|.155|25|
Raw spawn_chance not percentage; selection algorithm next. Multiple air jumps not creative flight. Phyg and Flying Cow mounts, parachutes, aercloud travel, full Valkyrie and cape flight mechanics next.

### Life Shards
Gold dungeon reward candidate, right-click LifeShardItem when not creative and count<limit consumes shard, increments AETHER_PLAYER attachment lifeShards, server config maximum_life_shards default10. AetherPlayerAttachment.getLifeShardHealthAttributeModifier returns ADD_VALUE 2*count. **+2 maximum HP per shard, +20 HP default cap, ordinary vanilla20→40 before other modifiers.** Serialized player attachment and copyOnDeath confirmed in §10.2. No automatic Monk compensation decision; this is separate permanent power, relevant to progression balance.

## 5. Native accessory system and gear

AetherAccessorySlots.registerSlots uses Wisp Forest Accessories UniqueSlotBuilderFactory, conditional !use_default_accessories_menu. Six unique namespaced slot types and 8 total player positions:
| Native slot | Count | Actual item tag members |
|---|---:|---|
|aether:gloves_slot|1|Leather, Chainmail, Iron, Golden, Diamond, Netherite, Zanite, Gravitite, Neptune, Phoenix, Obsidian, Valkyrie gloves|
|aether:ring_slot|2|Iron, Golden, Zanite, Ice rings|
|aether:pendant_slot|1|Iron, Golden, Zanite, Ice pendants|
|aether:cape_slot|1|Red, Blue, Yellow, White, Swet cape; Invisibility Cloak, Agility Cape, Valkyrie Cape|
|aether:shield_slot|1|Shield of Repulsion|
|aether:accessory_slot|2|Golden Feather, Regeneration Stone, Iron Bubble|

Predicates refer to exact aether:accessories_* tags; allowEquipFromUse true. Bundled Accessories rather than Curios data/slot definitions. Important separate Curios unification workstream: native slot registrations may not obey a Curios-only starting inventory/slot purchase policy; inspect actual compatibility/default-menu setting before assuming they unify. No slot renaming/changes made. 
Native equipment routes: Zanite wear-dependent tools/armor/ring/pendant; Gravitite ore processed in altar, levitating blocks and jump/fall ability; Neptune aquatic; Phoenix heat/fire and conversion to Obsidian; Valkyrie long-reach tools and flight; Sentry Boots fall protection; exact five-piece armor/gloves and accessory stats next. Cloud Staff summons minions (AetherPlayerAttachment cloud minion sync method), Hammer projectile cooldown config50t (2.5s), Golden/Poison/Enchanted darts/shooters, Flaming/Lightning/Holy/Vampire swords, Pig Slayer, Valkyrie Lance, Phoenix Bow, Lightning Knife. Actual native item classes and loot/recipe routes identified; all numerical effect hooks, resource/durability and limits next.

## 6. World utilities, food and restrictions

Ambrosium enchant grass→enchanted Aether grass (single recipe), native Aechor Petal prevention advancement; Swet Ball six dirt/grass conversion recipes depend on biome/block recipe conditions. Placement conversion 37 records include torch/fire-like/candle/Jack o'Lantern ultracold behavior, four item and three block bans. Do not assume universal torch ban in other dimensions. Exact config and tags next. Food/utility classes HealingStoneItem, GummySwetItem, WhiteAppleItem, SkyrootPoison/Remedy/Milk/Mob buckets, Golden Amber and Blue Berries. Skyroot bucket doubling/capacity semantics, healing and food numbers, native mobs breeding/shearing and crop growth next. Aether sky-fall transfer behavior not yet traced; do not equate void fall with normal player resurrection.

## 7. All30 nonrecipe advancement IDs and native predicates

| ID | Trigger / parent |
|---|---|
|the_aether|changed_dimension / none|
|enter_aether|changed_dimension / the_aether|
|read_lore|aether:lore_entry / enter_aether|
|loreception|aether:lore_entry / read_lore|
|zanite|inventory / enter_aether|
|craft_altar|inventory / zanite|
|icestone|inventory / craft_altar|
|ice_accessory|ring/pendant inventory criteria / icestone|
|enchanted_gravitite|inventory / craft_altar|
|gravitite_armor|5 gear inventory criteria / enchanted_gravitite|
|bronze_dungeon|kill Slider / enchanted_gravitite|
|lance_loot|inventory / bronze_dungeon|
|hammer_loot|inventory / bronze_dungeon|
|zephyr_hammer|player_killed_entity / hammer_loot|
|silver_dungeon|kill Queen / lance_loot|
|regen_stone|inventory / silver_dungeon|
|valkyrie_loot|9 gear inventory criteria / silver_dungeon|
|valkyrie_hoe|item_used_on_block / valkyrie_loot|
|gold_dungeon|kill Sun Spirit / regen_stone|
|phoenix_armor|5 inventory criteria / gold_dungeon|
|obsidian_armor|5 inventory criteria / phoenix_armor|
|aether_sleep|slept_in_bed / gold_dungeon|
|blue_aercloud|enter_block / enter_aether|
|mount_phyg|started_riding / blue_aercloud|
|obtain_egg|inventory / blue_aercloud|
|incubate_moa|aether:incubation_trigger / obtain_egg|
|black_moa|started_riding / incubate_moa|
|obtain_petal|inventory / obtain_egg|
|prevent_aechor_petal_spawning|enchant_grass OR/AND place_flower conditions, exact requirements next / obtain_petal|
|prevent_swet_spawning|item_used_on_block / prevent_aechor_petal_spawning|

Inventory multi-criterion requirements and detailed item predicates to parse in second pass; no inference that ancestry is hard mechanical gate. Final map all30 native IDs exactly once.

## 8. Preliminary all29 axes

| Axis | Evidence |
|---|---|
| gear | five-piece armor/gloves, native tool tiers, dungeon weapons/accessories |
| movement | portals, Moa air jumps, Phyg/Flying Cow, aerclouds, parachutes, Valkyrie candidates |
| ore_processing | Altar Gravitite1:1, normal smelting |
| storage | chest/treasure/ordinary machine slots, no general network |
| crafting | Altar, Freezer, Incubator, specialized conversions |
| logistics | ordinary sided machine inventory candidate, no broad network |
| buffs | accessories, native equipment and foods |
| external_compatibility | bundled Accessories, data maps/tags, optional Quark projectile tags |
| mob_farming | native fauna/eggs and incubator, no independent general farm |
| ore_generation | natural ore, Holystone bonus resource |
| permanent_power | Life Shards +20 default cap, serialized and copied on death |
| general_generation | native crops/animal drops and tool bonus |
| direct_damage | darts, specialized weapons, bosses, minions |
| block_breaking | tiered tools, Gravitite movement and Valkyrie reach candidate |
| permanent_pets | Moa and native mount ownership |
| temporary_pets | Cloud Staff two shoulder minions, 180s lifetime |
| defense | armor sets, shield/capes, slow fall and fire abilities |
| healing_recovery | food, Regeneration Stone, Vampire Blade, full repair |
| debuff_control | poison/remedy, specialized weapons |
| energy | Ambrosium/Icestone/torch burn resources, no FE |
| automation_control | furnace-like machines, exact I/O next |
| agriculture | Skyroot trees, berries, grass conversions, livestock |
| detection_information | Book of Lore, dungeon exploration |
| equipment_augmentation | component-preserving repair, armor transitions |
| world_manipulation | freeze, block movement, Sun Altar candidate |
| world_content | dimension,4 biomes,3 dungeon families |
| death_respawn | ordinary bed plus falling transfer candidate, Life Shards not resurrection |
| trade_economy | no native independent trading system identified |
| progression_tiers | tiered ores/gear, boss keys,30 native advancements |

## 9. Next pass

Resolve exact boss vulnerability and activation/reset/chest keys, Sun Altar time authority, native lore and loot routes, armor and all accessory effect numerical values, player Life Shard persistence and actual slot integration, portal and sky-fall, mounts/air jumps and taming, Cloud Staff cap and lifetime, food/Swet Ball and Skyroot bucket economy, tool bonus tags and claim interactions, actual machine automation. Final all30 advancement instructional map and separate editorial breadth evaluation. No rating yet. No gameplay, config, quest, balance, worldgen or build changes.

## 10. Second pass — native mechanics from exact compiled classes

2026-11-29. Reopened mounted aether-1.21.1-1.5.10-neoforge.jar, exact SHA512 in §1 and ZIP CRC None. Generated 97 selected javap -p -c listings (ability listeners, weapons, armor, accessories, dimension hooks, attachments, bosses, Moa, CloudMinion, portal and Sun Altar), plus AetherConfig$Server, EquipmentUtil and LevelUtil. Relevant methods reviewed; not every method in every listing. No game process or gameplay. Current pin verified unchanged. Earlier provisional findings superseded below.

### 10.1 Boss activation and damage conditions

Slider.canDamageSlider rejects ordinary damage in Peaceful. For a LivingEntity direct source, if dungeon tracker present, attacker must be inside room interior. Mainhand must perform NeoForge ItemAbilities.PICKAXE_DIG OR belong to SLIDER_DAMAGING_ITEMS OR isCorrectToolForDrops(Carved Stone). Last branch broader than pickaxe tag. Projectile branch checks owner LivingEntity, room and accepted projectile tag; do not presume arbitrary projectile spell qualifies. Slider.hurt separately permits DamageTypeTags.BYPASSES_INVULNERABILITY, otherwise requires accepted attacker and successful superclass hurt. Starts encounter on first successful qualifying hit when not fighting, slows current motion*.75 and tracks aggro. Teach actual pickaxe; Monk empty-hand harvest must be reconciled with actual ItemStack predicates rather than assuming magic fist qualifies.
ValkyrieQueen interaction requires non-Peaceful and inventory.countItem(VICTORY_MEDAL)>=10. Calls readyUp then removes exactly10 medals across inventory menu stacks. Ordinary dialogue/arena challenge, not consumption of ten medals per attack. Medal collection from native Valkyries; precise room reset/chest behavior final.
SunSpirit.isInvulnerableTo: unless frozen, rejects damage not tagged BYPASSES_INVULNERABILITY or aether:is_cold. While frozen rejects damage unless causing entity LivingEntity and not SunSpirit. Successful server hurt from direct IceCrystal with living causing entity and surviving boss sets frozen true and duration175t (8.75s), spawns one FireMinion targeting attacker. Return its ice crystal and attack during vulnerable window; other cold damage may hurt without invoking exact freeze branch. No arbitrary damage amount inferred. Reflected crystal base damage and key chest consumption final. Cross-mod cold damage tag integration, not evidence other ice spells automatically freeze boss.

### 10.2 Life Shards, sets, flight and accessories

AetherDataAttachments AETHER_PLAYER builder.serialize(AetherPlayerAttachment.CODEC).copyOnDeath(); player attachment handles respawn and reapplies transient unique MAX_HEALTH modifier every server update by removing previous same-ID and adding count*2 ADD_VALUE. Count serialized, native death copies attachment. Durable earned maxHP through ordinary death/rejoin, not lost with equipment, not additive stacking each tick. Config default maximum_life_shards10, cap+20; external progression max-health policy separate.
EquipmentUtil.hasArmorSet requires exact helmet/chest/legs/boots and, if SERVER.require_gloves true (native default true), matching glove item found in Accessories. All full-set lesson prerequisites include gloves; false permits four armor pieces. Relevant to TMM slot purchase work. Wisp Forest Accessories positions in §5 separate API, not automatically controlled by Curios. No slot changes.
- ValkyrieArmor.handleFlight checks full set, Player, not vanilla abilities.flying. Jump held airborne increments attachment flightTimer up to52t, first3 timer ticks before powered vertical update, subsequent modifier+.25 up to nominal max15; active when timer>2 and <52, setDeltaMovement(current X,.025*flightModifier,current Z). 52t total timer (2.6s nominal; powered portion shorter), vertical velocity ramp, not creative or indefinite flight. Releasing jump resets modifier1 but not timer; on ground OR in fluid resets timer0 and modifier1. Reset server aboveGroundTickCount while ability active. Realized height depends on physics/input. No permission to remove native flight.
- GravititeArmor.boostedJump requires full set and grounded player with isGravititeJumpActive, push(0,1,0); keybind activation, not continuous flight.
- NeptuneArmor.boostWaterSwimming requires full set and water/bubble; player submerge length +.1/t capped1, input-relative acceleration .04*DepthStrider-derived boost*submerge length, additional vertical movement when swimming/rising/crouching. Not fixed total swim speed multiplier. Exact Depth Strider curve and Phoenix cooling/conversion final.
- GoldenFeatherItem and ValkyrieCapeItem both invoke SlowFallAccessory.handleSlowFall and allowWalkingOnSnow TRUE. SlowFall requires y velocity<=−.06, not grounded, fall-flying, in fluid or sneaking, gravity>.0075; multiply vertical velocity*.6, call checkSlowFallDistance and reset aboveGroundTickCount. Hold sneak to descend faster. Cape not full armor flight.
- Regeneration Stone tick heals1HP when damaged and tickCount%50==0 (half-heart/2.5s per equipped item tick, nominal .4HP/s). No duration/cost in examined tick. Multiple copies and loaded slot availability not guaranteed.
- Iron Bubble sets air supply30 every tick while underwater, sustains air rather than Water Breathing or topping to300.
- Agility Cape +.5 STEP_HEIGHT ADD_VALUE.
- Zanite ring/pendant handleMiningSpeed multiplies incoming speed by (1.4+damage/(3*maxDamage)); fresh1.4x, worn approaches1.733x per invocation. Stacking/cost and full Zanite tool/armor formulas final.
- Shield of Repulsion checks ProjectileImpactEvent entity target, #aether:deflectable_projectiles and equipped Accessories item; player stationary condition includes movement flag or exact horizontal/vertical rest conditions. Not generic spell immunity or guaranteed during movement; exact durability/tag list final.
- Invisibility Cloak toggle native key mapping syncs enabled state; server balance_invisibility_cloak default false. If enabled, attackedWithInvisibility gate temporarily clears equipment invisibility; actual AI visibility and attack cooldown final. Not automatically identical to vanilla potion or guaranteed no hostile aggro.
- Vampire Blade player heal deferred via attachment handleVampireHealing heals1HP server when flag set then clears. Exact hit gates final.
Full armor raw material maps, tools and weapon detail final.

### 10.3 Summons, Moa and emergency descent

CloudStaffItem durability60. Right-click only when player's attachment cloudMinions list empty creates two CloudMinions, left/right, costs1 durability outside instabuild. No per-shot durability in inspected swing handler. Existing minions plus crouch right-click sets each lifespan0 (dismiss); ordinary right-click while list nonempty no extra pair. Constructor life3600t=180s, decrements per entity tick, discards at<=0, follows owner shoulder/rotation. Staff swing checks player isHitting and cooldown, flags both shouldShoot; while at shoulder each produces one CloudCrystal on activation with yaw offset±2 degrees, follows aim. Config cloud_staff_cooldown40t(2s) outside creative; no assumption actual hit damage or all shots connect. Temporary support, not permanent pets or autonomous mob farm. Owner death removal; crystal damage next.
Moa.mobInteract server: player-grown baby, hungry, amountFed<3, item in native Moa food tag -> consume1 unless creative, increment feed count, set growth age via switch, hungry false; at three feedings baby false. Aechor Petal route through tag, wait for hungry cue; not eight feeds. Player-grown mature Moa ride/saddle route, native sit/follow item branch toggles sitting or following UUID, costs1 durability of control item; exact item/permissions final. Jump and incubation §4.
AetherPlayerAttachment.activateParachute skips creative, sneaking, Elytra flight and passengers; falling vertical velocity<−1.5 and inventory contains deployable_parachutes -> selects first ParachuteItem in main inventory, creates corresponding entity below player, deploys. Carry emergency parachute and don't sneak if relying on automatic activation. Manual activation/reuse and dimension fall behavior final.

### 10.4 Portal and Sun Altar authority

AetherPortalBlock.getLevelPortalTransitionTime uses vanilla gamerules RULE_PLAYERS_NETHER_PORTAL_CREATIVE_DELAY or DEFAULT_DELAY depending on player's invulnerable ability, min1 tick players; nonplayers0. Destination uses LevelUtil.destinationDimension/returnDimension rather than fixed source assumption; target ServerLevel must exist, coordinate scale/world border clamp, exit portal routine. Default frame entry §2; exact config dimension values, shape, water bucket, fall transfer and placement restrictions final.
SunAltarBlock.useWithoutItem server: sun_altar_whitelist false default. If enabled requires permission level4 OR SunAltarWhitelist membership. Native sun_altar_dimensions defaults [aether:the_aether]; sync_aether_time false. With sync enabled, Overworld and Aether both allowed plus configured list. Cannot open control when dimension attachment reports eternal day, displays in_control message; otherwise opens time selection screen. Actual packet update and Sun Spirit eternal-day release next. Shared-world multiplayer authority; no time control config changes approved.

### 10.5 Remaining final-pass scope

Verify dungeon key unlock/reset, portal frame creation/fall and dimension defaults, time-setting packet and eternal-day release, Moa ride/jump/egg and Aerbunny, numerical armor material tables, remaining accessory/weapon/tool values, native food/grass/Swet and machine sided automation. Final all30 advancement lesson map and separate editorial evaluation. No claim runtime failure; specific integration interactions Curios vs Accessories/glove gate, Monk Slider empty-hand checks, Life Shards innate HP, cold/flight policy. No gameplay, config, quest, balance or build changes.
