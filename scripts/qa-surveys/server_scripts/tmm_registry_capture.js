// QA ONLY: optional manual capture. Not packaged or installed automatically.
// Uses the existing suite's explicit opt-in and reduced build manifest.
ServerEvents.commandRegistry(event => {
  let C = Java.loadClass('net.minecraft.commands.Commands');
  event.register(C.literal('tmm_registry_capture').requires(s => s.hasPermission(2)).executes(ctx => {
    try {
    JsonIO.write('kubejs/export/tmm-registry-progress.json',{phase:'command_started'});
    let config = JsonIO.read('kubejs/config/tmm-surveys.json');
    if (!config || config.enabled !== true) throw Error('QA surveys are not explicitly enabled');
    let build = JsonIO.read('kubejs/config/tmm-survey-build.json');
    if (!build || !/^[a-f0-9]{40}$/.test(String(build.integration_commit))) throw Error('Missing exact build SHA');
    let server = ctx.getSource().getServer();
    let cls = name => Java.loadClass(name);
    let R = cls('net.minecraft.core.registries.BuiltInRegistries');
    let J = cls('com.mojang.serialization.JsonOps').INSTANCE;
    let ops = cls('net.minecraft.resources.RegistryOps').create(J, server.registryAccess());
    let parse = value => JSON.parse(String(value));
    let encode = (codec, value) => parse(codec.encodeStart(ops, value).getOrThrow());
    let probe = fn => { try { return {status: 'observed', value: fn()}; }
      catch (e) { return {status: 'unknown', reason: String(e)}; } };
    let result = {schema: 'tmm-registry-capture/1', build_sha: String(build.integration_commit),
      captured_utc: String(cls('java.time.Instant').now()), entries: [], errors: [], coverage: {},
      limits: ['Default stacks only; component variants are not an enumerated registry.',
        'Unknown codec/getter failures remain explicit. Not gameplay acceptance.']};
    let checkpoint = phase => {
      JsonIO.write('kubejs/export/tmm-registry-progress.json',{phase:phase,entries:result.entries.length,errors:result.errors});
      JsonIO.write('kubejs/export/tmm-registry-capture.json',JsonIO.parseRaw(JSON.stringify(result)));
    };
    let codecs = {
      enchantment: () => cls('net.minecraft.world.item.enchantment.Enchantment').DIRECT_CODEC,
      damage_type: () => cls('net.minecraft.world.damagesource.DamageType').CODEC,
      'worldgen/structure': () => cls('net.minecraft.world.level.levelgen.structure.Structure').DIRECT_CODEC,
      loot_table: () => cls('net.minecraft.world.level.storage.loot.LootTable').DIRECT_CODEC
    };
    let registries = {};
    let visit = (name, registry) => {
      if (registries[name]) return;
      registries[name] = true;
      let kind = name.replace(/^minecraft:/, '');
      if (kind === 'worldgen/structure') kind = 'structure';
      let count = 0;
      registry.entrySet().forEach(entry => {
        let value = entry.getValue();
        let row = {registry: kind, id: String(entry.getKey().location()), value: {tags: []}};
        row.value.tags_observation = probe(() => {
          registry.wrapAsHolder(value).tags().forEach(t => row.value.tags.push(String(t.location())));
          row.value.tags.sort(); return true;
        });
        try { if (kind === 'item') {
          let stack = value.getDefaultInstance();
          row.value.display_name = probe(() => String(stack.getHoverName().getString()));
          row.value.default_stack = probe(() => encode(cls('net.minecraft.world.item.ItemStack').CODEC, stack));
          row.value.default_components = probe(() => encode(cls('net.minecraft.core.component.DataComponentMap').CODEC,stack.getComponents()));
          row.value.durability_observation = probe(() => Number(stack.getMaxDamage()));
          if (row.value.durability_observation.status === 'observed') row.value.durability = row.value.durability_observation.value;
          row.value.equipment_slot_observation = probe(() => String(value.getEquipmentSlot()));
          if (row.value.equipment_slot_observation.status === 'observed') row.value.equipment_slot = row.value.equipment_slot_observation.value;
          row.value.tier = probe(() => ({class: String(value.getTier().getClass().getName()), name: String(value.getTier()),
            uses: Number(value.getTier().getUses()), speed: Number(value.getTier().getSpeed()),
            attack_damage_bonus: Number(value.getTier().getAttackDamageBonus()),
            enchantability: Number(value.getTier().getEnchantmentValue()),
            repair_ingredient: encode(cls('net.minecraft.world.item.crafting.Ingredient').CODEC,value.getTier().getRepairIngredient())}));
          row.value.armor_material = probe(() => String(value.getMaterial().unwrapKey().get().location()));
          row.value.food_observation = probe(() => {
            let food = stack.get(cls('net.minecraft.core.component.DataComponents').FOOD);
            return food == null ? null : encode(cls('net.minecraft.world.food.FoodProperties').DIRECT_CODEC, food);
          });
          if (row.value.food_observation.status === 'observed') row.value.food = row.value.food_observation.value;
          row.value.attributes = probe(() => encode(cls('net.minecraft.world.item.component.ItemAttributeModifiers').CODEC,
            stack.get(cls('net.minecraft.core.component.DataComponents').ATTRIBUTE_MODIFIERS)));
        } else if (kind === 'entity_type') {
          row.value.display_name = probe(() => String(value.getDescription().getString()));
          row.value.category = probe(() => String(value.getCategory().getName()));
        } } catch (e) { row.value.read_error = String(e); }
        let codec = codecs[name.replace(/^minecraft:/, '')];
        row.value.native_value = codec ? probe(() => encode(codec(),value)) : {status:'unknown', reason:'No generic value codec for this registry; ID/tags captured'};
        result.entries.push(row); count++;
      });
      result.coverage[name] = {entries: count, status: 'enumerated'};
    };
    let safeVisit = (name, registry) => {
      try { visit(name,registry); }
      catch(e) { result.errors.push(name+': '+e); result.coverage[name]={status:'partial',reason:String(e)}; }
    };
    try { R.REGISTRY.entrySet().forEach(e => safeVisit(String(e.getKey().location()),e.getValue())); }
    catch (e) { result.errors.push('Built-in registries: '+e); }
    try { server.registryAccess().registries().forEach(e => safeVisit(String(e.key().location()),e.value())); }
    catch (e) { result.errors.push('Dynamic registries: '+e); }
    checkpoint('built_in_and_dynamic_registries_saved');
    try {
      let key = cls('net.minecraft.core.registries.Registries').LOOT_TABLE;
      server.reloadableRegistries().getKeys(key).forEach(id => {
        let tableKey = cls('net.minecraft.resources.ResourceKey').create(key,id);
        let table = server.reloadableRegistries().getLootTable(tableKey);
        result.entries.push({registry:'loot_table',id:String(id),value:{native_value:probe(() => encode(cls('net.minecraft.world.level.storage.loot.LootTable').DIRECT_CODEC,table))}});
      });
    } catch(e) { result.errors.push('Effective reloadable loot tables: '+e); }
    checkpoint('reloadable_loot_tables_saved');
    try {
      server.getRecipeManager().getRecipes().forEach(holder => {
        let recipe=holder.value();
        result.entries.push({registry:'recipe',id:String(holder.id()),value:{
          type:probe(() => String(R.RECIPE_TYPE.getKey(recipe.getType()))),
          output:probe(() => encode(cls('net.minecraft.world.item.ItemStack').CODEC,
            recipe['getResultItem(net.minecraft.core.HolderLookup$Provider)'](server.registryAccess()))),
          native_value:{status:'unknown',reason:'Generic Recipe.CODEC execution quarantined after two aborted live captures; selected recipe resources captured separately'}
        }});
      });
    } catch (e) { result.errors.push('Effective recipes: '+e); }
    checkpoint('effective_recipe_ids_saved');
    // ResourceManager returns the selected top resource. Preserve all source stack layers offline too.
    try {
      ['loot_table','recipe'].forEach(directory => {
      server.getResourceManager().listResources(directory, p => String(p).endsWith('.json')).forEach((id,resource) => {
        let reader = resource.openAsReader();
        try {
          let element = cls('com.google.gson.JsonParser').parseReader(reader);
          result.entries.push({registry:directory+'_resource',id:String(id).replace(':'+directory+'/',':').replace(/\.json$/,''),
            value:{json:parse(element),source_pack:String(resource.sourcePackId()),evidence:'selected_resource_not_runtime_generated_table'}});
        } finally { reader.close(); }
      });
      });
    } catch(e) { result.errors.push('Selected loot resources: '+e); }
    // Deterministic sorting belongs to the offline indexer. Preserve capture order here.
    console.info('TMM_REGISTRY_CAPTURE_SERIALIZING entries='+result.entries.length+' errors='+result.errors.length);
    JsonIO.write('kubejs/export/tmm-registry-capture.json', JsonIO.parseRaw(JSON.stringify(result)));
    ctx.getSource().sendSuccess(() => cls('net.minecraft.network.chat.Component').literal('Registry survey written; review errors and coverage before claiming completeness.'), false);
    return 1;
    } catch(e) {
      try { JsonIO.write('kubejs/export/tmm-registry-capture-error.json',{error:String(e)}); } catch(ignored) {}
      console.error('TMM_REGISTRY_CAPTURE_FAILED '+String(e));
      ctx.getSource().sendFailure(Java.loadClass('net.minecraft.network.chat.Component').literal('Registry capture failed: '+String(e)));
      return 0;
    }
  }));
});
