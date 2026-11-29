package io.github.heatwaveqc.tmm.economy.encounters;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Natural spawn policy only. No summon, structure, spawner or command interception. */
public final class EncounterEvents {
    private static final String REQUIRED = "tmm_economy:encounter_minimum";
    private static final String TIER = "tmm_economy:encounter_tier";
    private static final double RADIUS_SQ = 128 * 128;
    private static final java.util.List<TagKey<EntityType<?>>> TIERS = java.util.List.of(
        tag("haven"), tag("frontier"), tag("ascent"), tag("summit"), tag("pinnacle"));
    private static final TagKey<EntityType<?>> NATIVE_RATE = tag("native_rate");
    private EncounterEvents() {}
    private static TagKey<EntityType<?>> tag(String path) {
        return TagKey.create(Registries.ENTITY_TYPE, ResourceLocation.parse("tmm:encounters/" + path));
    }
    public static void register() {
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, EncounterEvents::onFinalize);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, EncounterEvents::onTarget);
        NeoForge.EVENT_BUS.addListener(EncounterEvents::onEntityTick);
        NeoForge.EVENT_BUS.addListener(EncounterEvents::onPlayerTick);
    }
    private static boolean real(ServerPlayer p) {
        return p.isAlive() && !p.isSpectator() && !p.isCreative() && !(p instanceof FakePlayer);
    }
    public static int lowestNearby(ServerLevel level, double x, double y, double z) {
        int lowest = -1;
        for (ServerPlayer p : level.players()) {
            if (!real(p) || p.distanceToSqr(x, y, z) > RADIUS_SQ) continue;
            int tier = ApotheosisEncounterBridge.effectiveTier(p);
            lowest = lowest < 0 ? tier : Math.min(lowest, tier);
            if (lowest == 0) break;
        }
        return lowest;
    }
    static int recordedTier(net.minecraft.world.entity.Entity e) {
        return e.getPersistentData().contains(TIER) ? e.getPersistentData().getInt(TIER) : -1;
    }
    private static int required(EntityType<?> type) {
        for (int i = TIERS.size() - 1; i >= 0; i--) if (type.is(TIERS.get(i))) return i;
        return 0;
    }
    private static boolean managed(EntityType<?> type) {
        return type.getCategory() == MobCategory.MONSTER &&
            !BuiltInRegistries.ENTITY_TYPE.getKey(type).getNamespace().equals("minecraft");
    }
    private static double chance(EntityType<?> type) {
        // Native weight overrides already handle Born in Chaos common mobs and Naga.
        return type.is(NATIVE_RATE) ? 1.0 : 0.5;
    }
    private static void onFinalize(FinalizeSpawnEvent event) {
        if (event.getSpawnType() != MobSpawnType.NATURAL || event.isSpawnCancelled()) return;
        Mob mob = event.getEntity();
        if (!managed(mob.getType())) return;
        int minimum = required(mob.getType());
        int tier = lowestNearby(event.getLevel().getLevel(), event.getX(), event.getY(), event.getZ());
        if (!EncounterPolicy.allowSpawn(minimum, tier, chance(mob.getType()), mob.getRandom().nextDouble())) {
            event.setSpawnCancelled(true);
            return;
        }
        // Persist only the provenance of newly accepted natural spawns, not deliberate encounters.
        mob.getPersistentData().putInt(REQUIRED, minimum);
        mob.getPersistentData().putInt(TIER, tier);
    }
    private static boolean mayTarget(Mob mob, ServerPlayer target) {
        if (!mob.getPersistentData().contains(REQUIRED)) return true;
        boolean retaliation = mob.getLastHurtByMob() == target
            && mob.tickCount - mob.getLastHurtByMobTimestamp() <= 200;
        return EncounterPolicy.allowTarget(mob.getPersistentData().getInt(REQUIRED),
            ApotheosisEncounterBridge.effectiveTier(target), retaliation);
    }
    private static void onTarget(LivingChangeTargetEvent event) {
        if (event.getEntity() instanceof Mob mob &&
            event.getNewAboutToBeSetTarget() instanceof ServerPlayer p && !mayTarget(mob, p))
            event.setNewAboutToBeSetTarget(null);
    }
    private static void onEntityTick(EntityTickEvent.Post event) {
        // Recheck existing aggro after tier downgrade, without scanning player lists per mob.
        if (event.getEntity() instanceof Mob mob && !mob.level().isClientSide && mob.tickCount % 20 == 0 &&
            mob.getTarget() instanceof ServerPlayer p && !mayTarget(mob, p)) mob.setTarget(null);
    }
    private static void onPlayerTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer p && !(p instanceof FakePlayer) && p.tickCount % 20 == 0)
            ApotheosisEncounterBridge.reconcile(p);
    }
}
