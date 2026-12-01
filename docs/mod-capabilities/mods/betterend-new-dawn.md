# BetterEnd: New Dawn — exact-release Atlas, passes 1–2 (research in progress)

Tracks #410. Independent single-mod native research boundary following Twilight Forest family #957; no dependency on that PR's unmerged files. Writer: Atlas continuation, 2026-11-30. Target test/full-integration. Documentation only, no shared-index edits. Scope BetterEnd native progression, with libraries treated as providers, not independent quest chapters. YUNG's Better End Island is installed and relevant to main-island integration, not a BetterEnd addon progression system; Ender's Delight is food-workstream scope.

## Provenance and offline evidence

[Maintained Drive artifact](https://drive.google.com/file/d/1kaj09tmcFghT67l9bv2UJgB9QIVMYwB8/view), BetterEnd-21.0.39.jar, 97,734,709 bytes. Actually opened mounted /mnt/data/BetterEnd-21.0.39.jar with Python zipfile; computed SHA512 41cbcc3e104269ac9330747018a4e6a130647d4df598d59307f33520764f22146dfafdfcd3971cefb344d610e71f832f345c01370658374a553568af53a32257 matches current mods/betterend-new-dawn.pw.toml (CF1422294/9306604). zipfile.testzip() returned None. Metadata: mod ID betterend, Minecraft exactly1.21.1, NeoForge>=21.1.176, BCLib>=21.0.14, WorldWeaver (wover)>=21.0.16, WunderLib>=21.0.9. Manifest selected NeoForge21.1.265; actual pins BCLib21.0.26, WorldWeaver21.0.25, WunderLib21.0.10 meet declared minimums. Library bytes not opened this pass; their pins recorded for provider-dependent operations. YUNG Better End Island3.1.2 pinned and enabled; existing owner-directed fresh-End compatibility QA is separate, no worldgen or dragon fight acceptance claimed. No full roster build or game boot.

Actual archive census: 10,469 entries, 685 class files; 869 betterend namespace recipe JSONs: 482 shaped,127 shapeless,97 stonecutting,48 infusion,29 vanilla smithing_transform,29 smelting,21 bclib:smithing,20 blasting,8 bclib:alloying,8 campfire cooking. 891 advancement JSONs, 29 with display field, remaining 862 nondisplay (do not assume all are quests); 671 loot tables, 253 worldgen JSONs including27 biome and14 registered structure definitions,160 wover data JSONs,55 native tag JSONs,6 jukebox song definitions,2 enchantments. 25 Patchouli guide JSONs include locales, guidebook metadata; English has four categories and **two actual entries**, Eternal Ritual and Infusion Ritual. Native guide explicitly tells player how to use rituals, ordinary recipes via recipe viewer; installed Patchouli availability to reconcile, actual EMI/JEI integration classes present. No claim of loaded optional records or all entries active.

17 nonempty javap -c -p listings under /tmp/be1, org.betterx.betterend: rituals.InfusionRitual, rituals.EternalRitual, blocks.entities.EndStoneSmelterBlockEntity, blocks.basis.EndAnvilBlock, blocks.RespawnObeliskBlock, item.tool.EndHammerItem, item.material.EndArmorMaterial, item.material.EndArmorTier, item.CrystaliteArmor, item.CrystaliteElytra, item.ArmoredElytra, blocks.SilkMothHiveBlock, blocks.SilkMothNestBlock, entity.SilkMothEntity, registry.EndPortals, blocks.EndPortalBlock, mixin.common.EnderManMixin (selected methods inspected, not every line of every class). Relevant data paths below relative to data/betterend; namespace BE = betterend.

## First progression map: End entry, smithing and alloying

* Native root and enter_end advancement; actual portal to End is vanilla access unless TMM overrides. BetterEnd adds no new dimension in this census. Teach End survival and find resources in outer biomes; do not introduce a new TMM dragon gate. Existing Ender Dragon loot policy separate.
* Thallasium ore drops1–3 thallasium_raw before Fortune, Silk Touch yields ore. Standard furnace200t/blast100t ->1 ingot. Ender Ore drops Ender Shard; Amber Ore1–2 raw amber before Fortune; four raw amber ->1 amber gem. Locate native veins and crystal shards from aurora crystals (exact feature/harvest details next pass). Thallasium anvil recipe three blocks OR tile units +4 ingots; iron hammer can be crafted using4 iron ingots and2 sticks, no circular need for first BE hammer. 
* End Stone Smelter recipe uses4 thallasium ingots,2 end stone bricks,2 #wover:furnaces. Native block entity inventory exactly4 slots, two inputs (top slots0,1), fuel slot2 (side), bottom slots2,3. Actual WorldlyContainer capability interface; automation is process I/O, not independent general storage/routing. findRecipe checks AlloyingRecipeInput and ordinary cooking fallback; detailed priority, fuel and throughput need provider inspection. All eight alloying definitions:
| Recipe | Inputs | Output | Time field / XP |
|---|---|---|---|
| additional_iron |2 #betterend:alloying_iron (raw or ore/deepslate)|3 iron ingots| default omitted /2.1 |
| additional_gold |2 corresponding raw/ore tag|3 gold ingots| default /3 |
| additional_copper |2 corresponding raw/ore tag|3 copper ingots| default /3 |
| additional_netherite |2 ancient debris|3 netherite scrap|1000t /6 |
| thallasium_ingot_alloy |2 #betterend:thallasium_alloying (ore/raw)|3 thallasium ingots|default /2.1 |
| terminite_ingot |iron ingot + ender dust|1 terminite ingot|450t /2.5 |
| terminite_ingot_thallasium |thallasium ingot + ender dust|1 terminite ingot|450t /2.5 |
| aeternium_ingot |terminite ingot + netherite ingot|1 aeternium ingot|850t /4.5 |
Native 1.5x yield (not 2x), including ancient debris; actual elapsed time and fuel default not established until BCLib serializer/smelter code follow-up. Tags and live recipes may be affected by TMM. 
* Ender Dust: bclib:smithing ender_shard_to_dust, anvilLevel2, allowedTools #betterend:anvil_tool/iron, damage3, one shard -> dust. Terminite alloy has two valid routes, not required to spend Thallasium for all ingots. 21 bclib:smithing records. Thallasium level2 tools #iron (iron/gold/thallasium and higher nested), damage2 for plates/typical pickaxe head; Terminite level3 #diamond (diamond/terminite and higher), damage3 for plate/pickaxe; Aeternium level5 #netherite for most heads and plate, #diamond for sword blade, damage6. Thallasium/Terminite pickaxe heads explicitly inputCount3; Aeternium pickaxe head omits inputCount (do NOT infer one or three until BCLib codec inspected). Exact allowed tag nesting: iron -> diamond -> netherite -> aeternium. Other recipe damage/count variations to map next.
* Thallasium and Terminite anvil ordinary recipes (3 blocks/tile +4 ingots); Aeternium Anvil via smithing_transform of Terminite Anvil +Aeternium ingot and template. Native smithing assembly now uses templates, not old guide shapeless recipes. E.g. Thallasium/Terminite hammers base metal block + stick + handle_attachment template; Aeternium hammer head + leather-wrapped stick + leather_handle_attachment template. Aeternium armor upgrades use Terminite armor + forged Aeternium plate + plate_upgrade template; inspect per-piece quantities, vanilla smithing component preservation and stats in pass3.
* End Village chests/end_village_template_loot contains eight templates: handle_attachment, leather_handle_attachment, tool_assembly, thallasium_upgrade, terminite_upgrade, aeternium_upgrade, netherite_upgrade, plate_upgrade (all _smithing_template). Weighted entries, not guaranteed all per village. All eight have explicit copy recipes output2, consuming template+7 sticks or diamonds and central material. Handle copy7 sticks+diamond; tool_assembly7 sticks+iron block; Thallasium/Terminite upgrades7 sticks+respective ingot; Aeternium7 diamonds+lapis block; Netherite7 diamonds+netherrack; plate7 diamonds+iron ingot; leather handle7 diamonds+leather. Teach search village then duplicate before use; native progression parent edges not hard gates. Confirm other loot sources next.

## Infusion: nine pedestals, explicit directions, fixed enchantments

Native English Patchouli entries rituals/infusion_ritual and rituals/eternal_ritual and actual compiled InfusionRitual PEDESTALS_MAP. Craft center Infusion Pedestal (2 obsidian,2 ender pearls,1 Eye of Ender), eight ordinary pedestals (e.g. polished andesite +2 slabs ->2). Place center at(0,0), cardinal offsets(0,±3),(±3,0), diagonals(±2,±2), all same Y. Source map in world x/z order: (0,3),(2,2),(3,0),(2,-2),(0,-3),(-2,-2),(-3,0),(-2,2). Compass directions follow world coordinates; avoid rotating asymmetric recipes. Place catalysts according to native recipe (leave unused sockets empty), central input last or right click center to start (native guide). InfusionRitual.tick increments progress on valid recipe; at time clears contents of center and all eight pedestal inventories, places recipe.assemble result on center, resets. This is consumed material processing, not reusable catalyst or mana pool. Nearby players within strictly <16 blocks Euclidean distance from center position credited by native completion trigger; not necessarily performer or ownership. Teach collect result, not just possession of pedestal. Check item insertion and exact handling of extra/stacked input, cancellation, recipe matching and persistence next pass.

48 native infusion JSONs = 39 named book recipes (37 vanilla enchantment recipes +2 Resonance levels) and nine nonbook recipes:
| Recipe | Main ingredient | Catalysts | Native time |
|---|---|---|---:|
| enchanted_petal | Hydralux Petal |4 crystal shards, cardinals |75t|
| enchanted_membrane | Phantom Membrane |4 shards, cardinals |75t|
| runed_flavolite | polished Flavolite |4 shards, cardinals |100t|
| eternal_crystal | End Crystal |4 shards cardinal +4 Ender Shards diagonals|250t|
| crystalite_helmet | Terminite helmet |amber gem north,2 crystal shards east/west|150t|
| crystalite_boots | Terminite boots |same as helmet|150t|
| crystalite_leggings | Terminite leggings |amber north,3 shards east/south/west|225t|
| crystalite_chestplate | Terminite chestplate |amber north,4 shards diagonal|300t|
| crystalite_elytra | vanilla Elytra |amber north,4 diagonal shards,3 enchanted membranes E/S/W|500t|

All book IDs: aqua_affinity, bane_of_arthropods, blast_protection, channeling, depth_strider, efficiency, feather_falling, fire_aspect, fire_protection, flame, fortune, frost_walker, impaling, infinity, knockback, looting, loyalty, luck_of_sea, lure, mending, multishot, piercing, power, projectile_protection, protection, punch, quick_charge, resonance_1, resonance_2, respiration, riptide, sharpness, silk_touch, smite, soul_speed, sweeping, swift_sneak, thorns, unbreaking (suffix _book). All main input ordinary book; most have enchanted petal north and4 lapis diagonals, 3 remaining specific catalysts; exact component levels/times and input-count audit next pass. Mending I concrete recipe: petal north,4 lapis diagonals, experience bottles east/west, anvil south;375t. Resonance I: same frame and3 echo shards E/S/W,300t; Resonance II replaces south echo shard with Eternal Crystal,450t. Swift Sneak time500t, native fixed recipes not random enchanting. No claims about current loaded TMM recipe overrides or universal enchantment selection. Two native enchantments: End Veil I, supported head armor, min cost5/max41, anvil4, weight8, effect registered; description prevents anger from eye contact. Resonance II hammer tag #wover:tools/hammers, min20+15/lvl, max70+15/lvl, anvil4, weight2; native tooltip adjacent-block break, sneak single-block; actual area and permissions next pass. No vanilla Wind Burst recipe in 39. Compare targeted enchant recipes to Bumblezone and Apotheosis without treating all mods interchangeable.

## Eternal travel, recovery and armor

Native English Eternal Ritual entry: find ruined/intact End frame of Runed Flavolite with six pedestals; restore missing frame, place six Eternal Crystals, activate and travel End <-> Overworld. Last crystal triggers activation per guide. Compiled EternalRitual contains checkStructure/checkFrame/hasValidStructureFor, activatePortal, delayed finishActivation, disablePortal and targetWorldId, persisted tag state. New Dawn has explicit pending activation path; exact delay, retained crystals, destination pairing/safety and configurable keys require trace rather than assume legacy instantaneous portal. Six crystals cost 6 End Crystals+24 crystal shards+24 Ender Shards in native recipes, plus any repairs. No arbitrary interdimensional Waystone-style network inferred. Preserve pack-owned entry restrictions.
* Respawn Obelisk (native recipe4 Aurora Crystals +2 Eternal Crystals +3 Amber Blocks). Triple-block placement; useItemOn main hand held >=6 Amber Gems, sets server player's respawn position to current dimension/block, shrinks6 unless creative, displays confirmation; removal clears relevant spawn points via clearRespawnPoints. This is a real paid respawn setter, **not death prevention/inventory retention**. Verify respawn search mixins and dimensions allowed before stronger claim.
* Crystalite Armor and Crystalite Elytra infusion recipes include explicit attribute components. Crystalite helmet includes betterend:generic.blindness_resistance amount1, Crystalite Elytra chest armor amount6.6666665, toughness .96, knockback resistance .5. These are raw recipe components not necessarily added to material default; decode actual assemble/armor hooks before totals. Aeternium armored Elytra via smithing_transform Aeternium ingot +vanilla Elytra+template; actual durability, flight and attributes later. Native all_elytras advancement checks three variants; does not grant flight itself. 
* Six native creature locale IDs: cubozoa, dragonfly, end_fish, end_slime, shadow_walker, silk_moth; separate boats/chest boats. No native new boss established by this census. EnderManMixin/EndVeilEffect and armor interactions need code verification; no player shapeshift. 
* Silk Moth Hive recipe Tenanea planks/leaves +silk_moth_matrix. Hive randomTick code and moth return goal exist. Shear main hand at fullness3 -> resets0, emits 8–16 silk fibers and 1/4 chance of one silk moth matrix (actual useItemOn offsets0–223); renewable production and hive expansion, not owned companion or general logistics. Trace native nest acquisition, moth spawn/return/refill and silk recipes next. Foods include Blossom Berry, berry jellies, Shadow Berry, End Fish, cooked Bolux/Chorus Mushrooms. Crop classes, loot and placed features require habitat/growth/food values; no generic all-biome farming credit yet. 

## Native exploration registry
27 biome IDs: amber_land, blossoming_spires, chorus_forest, crystal_mountains, dragon_graveyards, dry_shrubland, dust_wastelands, empty_aurora_cave, empty_end_cave, empty_smaragdant_cave, flower_islets, foggy_mushroomland, glowing_grasslands, ice_starfield, jade_cave, lantern_woods, lush_aurora_cave, lush_smaragdant_cave, megalake, megalake_grove, neon_oasis, painted_mountains, shadow_forest, sulphur_springs, umbra_valley, umbrella_jungle, waterfall_ponds.
14 structures: end_bridge, end_lake, end_lake_normal, end_lake_rare, end_village, eternal_portal, giant_ice_star, giant_mossy_glowshroom, megalake, megalake_small, mountain, painted_mountain, small_island, sulphuric_cave. Seven structure JSON records in separate structure category are not additional worldgen registry structures. 10 named chest loot JSONs (biome, common, chorus_forest, end_village_bonus_loot, end_village_loot, end_village_template_loot, foggy_mushroomland, lantern_woods, shadow_forest, umbrella_jungle). Resource-to-biome and actual acquisition mapping next pass; no claim each landform has a dungeon boss. End Village native visit advancement UI parent all_the_biomes, not proof of physical visit gate.

## Displayed advancement coverage preview (29 IDs, not final instructional map)
root, enter_end, hammer, thallasium_anvil, thallasium_plate, thallasium_tool_head, thallasium_tool, thallasium_armor, terminite_anvil, terminite_plate, terminite_tool_head, terminite_tool, terminite_armor, aeternium_anvil, aeternium_hammer_head, aeternium_hammer, aeternium_plate, aeternium_tool_head, aeternium_tool, aeternium_armor, infusion, infusion_finished, portal, portal_on, portal_travel, all_elytras, all_the_biomes, all_the_templates, village. Native JSON requirements count: Thallasium/Terminite tool/head 5 criteria in one OR group, armor4 criteria one OR group. Aeternium tool/head5 criteria in5 separate AND groups, armor4 criteria4 AND groups despite description saying 'any'. Check exact trigger predicates and teach real conditions in final pass. All biomes27, all templates8, all Elytras3; preserve optional collection route rather than force as tech gate. 
   
## 29 factual axes — preliminary navigation
| Axis | Native evidence / further work |
|---|---|
| gear | Thallasium, Terminite, Aeternium, Crystalite, armored/Crystalite Elytra; stats next |
| movement | Elytra and Eternal Portals; boats/rafts; other mobility source check |
| ore_processing | 8 alloy recipes, hammer anvil 21 recipes, 1.5x native ore yield |
| storage | chests/barrels/chest boats, process slots; no meaningful generalized special storage established |
| crafting | 869 recipes; metallurgy and nine-pedestal infusion |
| logistics | smelter sided process I/O; no routing system evidenced |
| buffs | End Veil, armor blind resistance, food effects to inspect |
| external_compatibility | BCLib/Wover/WunderLib; EMI/JEI; YUNG actual island issue separate |
| mob_farming | Silk Moth nest/hive and renewable harvest, fish and other mobs to inspect |
| ore_generation | three ore resources in worldgen, not renewable ore generation yet |
| permanent_power | no innate personal rank system established |
| general_generation | renewable silk, plants, cultivation; exact sources next |
| direct_damage | weapon/tool families, hammer combat and effects to inspect |
| block_breaking | Resonance II and hammer; permissions and exact area next |
| permanent_pets | no owned persistent companion established |
| temporary_pets | no summons evidenced |
| defense | armor materials, crystalite modifiers, End Veil and blindness resistance |
| healing_recovery | food and respawn utility, no active death save established |
| debuff_control | End Veil prevents Enderman eye-contact aggression, other effects next |
| energy | fuel smelter, durability and ritual materials/time; no FE evidenced |
| automation_control | sided furnace, moth fullness, crop growth; no general control network evidenced |
| agriculture | native saplings, food crops, aquatic plants, silk; biome/growth details next |
| detection_information | world exploration and native advancements; no ore scanner established |
| equipment_augmentation | smithing templates, armor upgrade, fixed enchanted books |
| world_manipulation | portal frame/infusion; decorative materials, Resonance; no arbitrary building spell |
| world_content |27 biomes,14 structures,6 native creature IDs |
| death_respawn | paid Respawn Obelisk, no item retention established |
| trade_economy | village loot not proof of villager trading; actual trades to check |
| progression_tiers | metal anvils, tool assembly/templates, infusion, portal and equipment branches |

## Handoff
Status needs-research. Pass 1 exact binary census, native advancement inventory, first resource and tier graph, infusion geometry and 48 recipe IDs, actual paid obelisk and renewable silk. Pass 2 inspect BCLib exact smithing/alloy provider defaults and material economics, actual Eternal Ritual/frame/activation/linking and infusion matching/consumption/recipe components, guide availability. Pass 3 gear/armor/enchant/Resonance, creatures, crops and biome-resource/world loot, remaining significant mechanics; pass4 all29 displayed IDs and instructional DAG, separate eleven-domain evaluation (no premature classification). Native integration caveats: ore/EMC and smithing templates, End island compatibility already tracked, flight and death policy, optional library recipe behavior. No full game boot, gameplay modifications, or new owner design decisions.


## Pass 2 — exact provider recipe economics, infusion and Eternal Portal operation (2026-11-30)

Evidence: reopened mounted BetterEnd21.0.39 and [BCLib21.0.26](https://drive.google.com/file/d/1VD13lyywx1yiz2FDoq7xfoYWCJBDKPS1/view), 2,159,176 bytes. SHA512 for BE matches pass1; BCLib SHA512 0724010228a724c77b021676310e96e6d428a5df1f66890ee11b74ea1c2592bdaf9be250bcdbd0eb8bf4a1d4d0c5bddde06fca5ab5d6d700be19d0c86fe67bf2 matches mods/bclib-new-dawn.pw.toml. Both zipfile.testzip returned None. 37 successful nonempty javap -c -p listings under /tmp/be2 (33 initial plus PortalBuilder, AnvilBlockMixin, AeterniumAnvil, AnvilMenuMixin). Selected relevant methods reviewed. Actual 21 anvil, 8 alloy and 39 book JSON records read; recipe levels/times/costs resolved using exact provider codecs, not legacy Fabric wiki. Patchouli93 and EMI1.1.24 pinned on integration, no JEI pin at guessed mods/jei.pw.toml; native guide available as packaged assets plus EMI integration, do not claim observed client book UI. config/betterend/portals.json missing at exact integration path; default code below, not proof loaded server config.

### Smelter: operation, timing, fuel and output

* BCLib AlloyingRecipe.Serializer uses smelttime optional default350 ticks, experience default0. AlloyingRecipe.matches checks either ordering of the two input slots. EndStoneSmelterBlockEntity.findRecipe prioritizes valid alloying first; if none, exactly one occupied input (either slot) permits BLASTING first, SMELTING second. Both occupied with no alloy recipe -> no normal smelt; teach empty second slot for ordinary cooking. getSmeltTime uses exact alloy time; ordinary blasting time divided by1.5 and truncated, ordinary smelting time unchanged. Thus 100t blast nominal66t, not multiplied alloy yield for arbitrary recipes. Successful alloy output calls shrinkBoth, one of each input; ordinary cooking shrinks single input. Normal fuel and output capacity apply.
* All eight recipes: iron/gold/copper/thallasium 350t (17.5s), ancient debris1000t (50s), both Terminite450t (22.5s), Aeternium850t (42.5s). First five yield 3 from 2; latter three one from one of each. XP per recipe remains pass1 ledger, collected via output experience handler. No FE. 
* canUseAsFuel accepts explicitly registered fuel OR NeoForge ItemStack.getBurnTime(BLASTING)>=2000 ticks; getFuelTime uses registered override or BLASTING burn time. Native AVAILABLE_FUELS initialized empty, registerFuel API exists, no other BetterEnd class references that method found in class constant search. Recommend a high-burn-time fuel (coal block or other eligible item), not promise individual coal/charcoal qualifies. Fuel with low burn time is a real restriction. Actual loaded modded burn times/explicit external registrations are separate. Sided inputs top0,1; fuel side2; bottom2,3 subject to extraction checks; not a routing network.
* Ore/EMC implication: 1.5x native ore yield includes Ancient Debris and iron/gold/copper tags, not hypothetical auto-generated ore. TMM canonical ore gates/EMC valuations must preserve approved intent; no balance change authorized.

### Anvil and templates: exact recipe economics

BCLib AnvilRecipe.Serializer inputCount defaults1, damage defaults1, anvilLevel defaults1; allowedTools optional. AnvilMenuMixin filters matching recipes by actual anvil level >= required, chooses current/first, provides previous/next recipe buttons; ordinary anvil fallback remains if no special recipe. Put metal/ingredient and eligible hammer into the two anvil slots; pick desired matching output via arrows if multiple. Taking result shrinks input by exact inputCount and calls AnvilRecipe.craft, which debits hammer damage with hurtAndBreak unless creative. checkHammerDurability rejects current damage + required damage > max; exact equality allowed (may break). No XP debit in special onTake path (cancels ordinary onTake). Native anvil wear also applies: bcl_onTakeAnvilOutput lambda for BaseAnvilBlock has .1 chance branch; ordinary afterOnTake custom-anvil path .12 chance; no assumption two apply to same operation. BaseAnvilBlock max durability5 per destruction stage, AeterniumAnvil override12, stage0–2 then breaks; actual wear not deterministic fixed uses.

| Component | Thallasium input count | Terminite input count | Aeternium input count |
|---|---:|---:|---:|
| axe_head |3|3|1|
| pickaxe_head |3|3|1|
| hoe_head |2|2|1|
| shovel_head |1|1|1|
| sword_blade |1|1|1|
| forged_plate |1|1|1|
| hammer_head |none|none|1|
Thallasium six recipes level2/#iron/damage2 each; Terminite six level3/#diamond/damage3; Aeternium seven level5/#netherite/damage6 except sword_blade allowed #diamond. Every Aeternium forging output consumes exactly one ingot, not an omitted unknown or 3 ingots; higher material/tier requirements compensate. 19 component recipes plus ender_shard_to_dust and ender_pearl_to_dust =21. Both dust recipes level2/#iron, one input ->one dust, shard costs3 hammer durability, pearl costs5. Pearl is genuine alternate renewable input, not requirement to mine all Ender Ore. Special forging distinct from 29 vanilla smithing_transform recipes used for template assemblies and upgrades; no XP charge claim for ordinary repair/anvil actions. Teach actual forge UI and select desired output then use template/smithing table for gear; see pass1 eight template copy recipes. Ordinary recipe viewer suffices for full assembly shapes. No pack recipe modification.

### Infusion: matching, consumption, persistence and precise enchantments

InfusionRitual.isValid requires valid input entity and all eight catalyst entities; unused sockets need pedestal but empty item. PedestalBlockEntity.setItem splits exactly one item from supplied stack (not entire stack). InfusionRecipe.matches tests center ingredient and all eight catalysts independently in fixed array order, no rotation/permutation matching; unused slots use empty ingredient. checkRecipe each tick and resets if valid recipe no longer found; recipe/time/progress serialized, active holder recovered from live recipe manager. On completion clearContent clears center and catalysts, then assemble returns **copy of fixed recipe output**, setItem at center; not a smithing-style input component transfer. Do not promise preservation of existing enchantments, names or damage on Terminite gear/Elytra through Crystalite infusion. For valuable enchanted equipment teach use unenchanted base, enchant after infusion. Same-duration replacement edge in checkRecipe compares time (not recipe ID) while active; do not encourage swapping mid-ritual; no observed defect. Credit players <16 blocks at completion per earlier pass, not personal cast/kill receipt.

All 39 book definitions have fixed level I except Resonance II recipe. No Wind Burst. Common frame: all 38 book recipes other than swift_sneak share center ordinary book, north enchanted petal, four diagonal lapis; east/south/west additions below, '-' empty. Swift Sneak entire layout differs. Values are exact source recipe data, all catalyst items consumed. Output levels verified stored_enchantments components, no inferred max-level enchanting.
| Book recipe (suffix _book) | East | South | West | ticks |
|---|---|---|---|---:|
| aqua_affinity |prismarine crystals|prismarine crystals|prismarine crystals|300|
| bane_of_arthropods |fermented spider eye|iron ingot|fermented spider eye|300|
| blast_protection |obsidian|obsidian|obsidian|300|
| channeling |chain|heart of sea|chain|375|
| depth_strider |lily pad|End Lily seed|lily pad|300|
| efficiency |amber gem|amber gem|amber gem|300|
| feather_falling |feather|feather|feather|300|
| fire_aspect |blaze powder|magma cream|blaze powder|300|
| fire_protection |blaze rod|blaze rod|blaze rod|300|
| flame |blaze powder|spectral arrow|blaze powder|300|
| fortune |emerald|rabbit foot|emerald|300|
| frost_walker |-|ancient emerald ice|-|300|
| impaling |prismarine shard|iron sword|prismarine shard|300|
| infinity |spectral arrow|eternal crystal|spectral arrow|375|
| knockback |redstone|piston|redstone|300|
| looting |emerald|gold ingot|emerald|300|
| loyalty |eye of ender|heart of sea|eye of ender|375|
| luck_of_sea |emerald|fishing rod|emerald|300|
| lure |gold nugget|fishing rod|gold nugget|300|
| mending |XP bottle|anvil|XP bottle|375|
| multishot |arrow|spectral arrow|arrow|300|
| piercing |glowstone dust|spectral arrow|glowstone dust|300|
| power |amber gem|diamond sword|amber gem|300|
| projectile_protection |turtle scute|shield|turtle scute|300|
| protection |-|turtle helmet|-|300|
| punch |popped chorus fruit|spectral arrow|popped chorus fruit|300|
| quick_charge |quartz|glowstone dust|quartz|300|
| resonance_1 |echo shard|echo shard|echo shard|300|
| resonance_2 |echo shard|eternal crystal|echo shard|450|
| respiration |nautilus shell|nautilus shell|nautilus shell|300|
| riptide |lead|heart of sea|lead|375|
| sharpness |-|netherite scrap|-|300|
| silk_touch |cobweb|eternal crystal|cobweb|375|
| smite |sunflower|gold ingot|sunflower|300|
| soul_speed |soul sand or soil|soul sand or soil|soul sand or soil|300|
| sweeping |golden sword|iron sword|golden sword|300|
| thorns |cactus|cactus|cactus|300|
| unbreaking |diamond|diamond|diamond|300|
Swift Sneak I 500t: center book, N eternal crystal, NE/NW sculk vein, E/W sculk sensor, S sculk catalyst, SE/SW enchanted petal. No lapis in this recipe. These recipes are fixed named enchantments, not a generic selectable enchantment registry, so no inferred access to external enchantments or higher tiers. Mending/Soul Speed/Swift Sneak are real alternative treasure routes; check existing pack gating and EMC, not unauthorized blacklist. Nine nonbook recipes already in pass1, 48 total.

### Eternal Ritual: activation, travel and limits

* EternalRitual.PEDESTAL_POSITIONS in local frame axes: (-4,-5),(-4,+5),(-6,0),(+4,-5),(+4,+5),(+6,0); same elevation relative to configured center. This is a different six-pedestal shape from nine-pedestal infusion. Frame check uses PortalBuilder.FRAME_POSITIONS and Runed Flavolite. Repair generated ruin to actual shape; all six Eternal Pedestals must hold same valid key item, default Eternal Crystal. EndPortals.loadPortals config betterend/portals.json defaults one entry dimension minecraft:overworld, key betterend:eternal_crystal, color white. No evidence TMM adds extra entries. Six key crystals remain in pedestal inventories as active keys; unlike infusion no clearContent/debit in finishActivation. Removing a key/deactivating structure removes portal blocks via disablePortal on both ends. Remote pedestal client-item representation is not a second set of free collectible crystals.
* activatePortal records pending key and starting position derived from initiating entity's dimension scale/world border; schedules activation pedestal tick60 (3s at20TPS). finishActivation revalidates current key and full structure, cancels pending on mismatch; initializes destination, generates missing counterpart if needed, activates both ends, marks active, persists target/exit and pending state fields. Error branch logs creation error and removes affected portals. Native portal_on criterion fired in checkStructure after activation request, **before delayed completion**; not proof successful travel. Teach wait for visible active portal and actual travel criterion.
* **Important code boundary:** EndPortalBlock.getPortalDestination chooses End->Overworld, any other source->End in exact version, rather than reading arbitrary configured dimension from ritual. It computes coordinate-scaled world-border-clamped destination, invokes PortalBuilder.findPortalAround using Wover POI, native SPIRAL_SEARCH_RADIUS128. Portal generation search radius16; actual terrain suitability checks. Travel uses nearby active exit search, not guaranteed stored exclusive pair. If no exit found, returns null and logs error; no free emergency portal created by this travel method. Generation via activation separate. Configurable registry is not proof arbitrary destination travel works in this version. Multiple close portals may resolve via nearby search; exact Wover POI ordering not inspected. Do not promise nearest Euclidean choice, one-to-one routing or arbitrary dimension access.
* validate rejects passenger/vehicle entities and checks canUsePortal(false), so dismount before travel. Do not claim universal mob/vehicle transit. Existing Newbie gate, End island/respawn and claims interactions remain pack-owned. Potential source concern initPortal only assigns exit via createPortal Optional consumer when no nearby portal found; existing nearby POI branch warrants targeted source follow-up if reactivation fails, not established runtime error. No game boot.

### Pass 2 handoff
Core industry and ritual costs resolved with exact provider; 37 class listings and 21+8+39 data records, infusion fixed output vs input gear transfer, portal delayed activation and travel search documented. Remaining pass3: all material gear/armor and Elytra durability/stats, Resonance and End Veil exact hooks, creature/crop/silk/food loops, biome and world resource/loot routes; pass4 final 29 displayed advancement coverage and separate evaluation. WorldWeaver/WunderLib pins satisfy metadata; actual POI provider ordering and non-core worldgen mechanisms not inspected. No gameplay, quest/config/balance or build changes. Status needs-research.
