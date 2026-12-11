package io.github.heatwaveqc.tmm.cavepicker;

import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.RegistryDataLoader;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.RegistryLayer;
import net.minecraft.server.WorldLoader;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.world.level.DataPackConfig;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.NoiseRouter;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.validation.DirectoryValidator;
import net.neoforged.neoforge.registries.DataPackRegistriesHooks;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfSystemProperty;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

/**
 * Matched density profiles, not generated heightmaps. Uses the existing exact-pin
 * native fixture; provider data packs are selected separately, but the fixture's
 * Tectonic/Infinity mixin classes are still present. No server or chunk creation.
 */
@EnabledIfSystemProperty(named="tmm.lithosphereJar", matches=".+")
public final class NativeTerrainProfileControl {
    @TempDir Path packs;
    private static final String LITHO = "file/lithosphere.zip";
    private static final long[] SEEDS = {424242L, 42L};
    private static final int EXTENT = 4096, STRIDE = 512, VERTICAL_STEP = 8;
    private static final ResourceLocation NOISE = ResourceLocation.fromNamespaceAndPath(
        "minecraft", "worldgen/noise_settings/overworld.json");
    private static final ResourceKey<net.minecraft.world.level.dimension.DimensionType> DIMENSION =
        ResourceKey.create(Registries.DIMENSION_TYPE, ResourceLocation.fromNamespaceAndPath("minecraft", "overworld"));

    private record Profile(String name, String pack, int minY, int height, RegistryAccess registries) {}

    private Profile load(String name, String pack, List<String> disabled, int minY, int height) throws Exception {
        var repo = ServerPacksSource.createPackRepository(packs, new DirectoryValidator(p -> false));
        var config = new WorldDataConfiguration(
            new DataPackConfig(List.of("vanilla", "mod_data", pack), disabled),
            WorldDataConfiguration.DEFAULT.enabledFeatures());
        var loaded = new WorldLoader.PackConfig(repo, config, false, true).createResourceManager();
        try (var resources = loaded.getSecond()) {
            var enabled = loaded.getFirst().dataPacks().getEnabled();
            assertTrue(enabled.contains(pack), name + " provider not enabled: " + enabled);
            for (String excluded : disabled) {
                assertFalse(enabled.contains(excluded), name + " unexpected pack: " + excluded);
            }
            assertEquals(pack, resources.getResource(NOISE).orElseThrow().sourcePackId(),
                name + " effective noise settings must come from the selected provider");
            var layers = RegistryLayer.createRegistryAccess();
            var worldgen = RegistryDataLoader.load(resources,
                layers.getAccessForLoading(RegistryLayer.WORLDGEN),
                DataPackRegistriesHooks.getDataPackRegistries());
            var access = layers.replaceFrom(RegistryLayer.WORLDGEN, worldgen).compositeAccess();
            var settings = access.lookupOrThrow(Registries.NOISE_SETTINGS)
                .getOrThrow(NoiseGeneratorSettings.OVERWORLD).value();
            assertEquals(minY, settings.noiseSettings().minY(), name);
            assertEquals(height, settings.noiseSettings().height(), name);
            var dimension = access.lookupOrThrow(Registries.DIMENSION_TYPE).getOrThrow(DIMENSION).value();
            assertEquals(minY, dimension.minY(), name + " dimension minY");
            assertEquals(height, dimension.height(), name + " dimension height");
            return new Profile(name, pack, minY, height, access);
        }
    }

    private static double sample(DensityFunction density, int x, int y, int z) {
        double value = density.compute(new DensityFunction.SinglePointContext(x, y, z));
        if (!Double.isFinite(value)) fail("Nonfinite density at " + x + "," + y + "," + z);
        return value;
    }

    // Coarse scan and local refinement. A narrow positive interval between coarse
    // samples can be missed, so this is explicitly a sampled solid-top proxy.
    private static int solidTop(NoiseRouter router, int x, int z, int minY, int maxY) {
        var density = router.finalDensity();
        for (int y = maxY; y >= minY; y -= VERTICAL_STEP) {
            if (sample(density, x, y, z) > 0) {
                for (int fine = Math.min(maxY, y + VERTICAL_STEP - 1); fine > y; fine--) {
                    if (sample(density, x, fine, z) > 0) return fine;
                }
                return y;
            }
        }
        if (sample(density, x, minY, z) > 0) return minY;
        return minY - 1;
    }

    private static void append(Profile profile, StringBuilder csv) {
        var access = profile.registries();
        var settings = access.lookupOrThrow(Registries.NOISE_SETTINGS)
            .getOrThrow(NoiseGeneratorSettings.OVERWORLD).value();
        int maxY = profile.minY() + profile.height() - 1;
        for (long seed : SEEDS) {
            var router = RandomState.create(settings, access.lookupOrThrow(Registries.NOISE), seed).router();
            int columns = 0, found = 0, min = maxY, max = profile.minY() - 1;
            long sum = 0;
            for (int x = -EXTENT; x <= EXTENT; x += STRIDE) {
                for (int z = -EXTENT; z <= EXTENT; z += STRIDE) {
                    int top = solidTop(router, x, z, profile.minY(), maxY);
                    if (top >= profile.minY()) {
                        found++; min = Math.min(min, top); max = Math.max(max, top); sum += top;
                    }
                    int negative = 0, samples = 0;
                    // Identical shared-depth sample domain for both providers.
                    for (int y = -56; y <= -8; y += VERTICAL_STEP) {
                        if (sample(router.finalDensity(), x, y, z) <= 0) negative++;
                        samples++;
                    }
                    csv.append(profile.name()).append(',').append(seed).append(',')
                        .append(x).append(',').append(z).append(',').append(top).append(',')
                        .append(negative).append(',').append(samples).append(',')
                        .append(sample(router.continents(), x, 63, z)).append(',')
                        .append(sample(router.erosion(), x, 63, z)).append(',')
                        .append(sample(router.depth(), x, 63, z)).append(',')
                        .append(sample(router.ridges(), x, 63, z)).append(',')
                        .append(sample(router.temperature(), x, 63, z)).append(',')
                        .append(sample(router.vegetation(), x, 63, z)).append('\n');
                    columns++;
                }
            }
            assertEquals(((2 * EXTENT / STRIDE) + 1) * ((2 * EXTENT / STRIDE) + 1), columns);
            assertTrue(found > 0, profile.name() + " no sampled solid columns");
            System.out.printf(Locale.ROOT,
                "TERRAIN_PROFILE provider=%s seed=%d columns=%d solid=%d min=%d max=%d mean=%.2f noise_y=%d..%d%n",
                profile.name(), seed, columns, found, min, max, (double)sum / found, profile.minY(), maxY);
        }
    }

    @Test
    public void matchedProviderProfiles() throws Exception {
        // The exact publisher archive is a datapack in a mod wrapper. Use an
        // ephemeral file pack to isolate data selection without altering the
        // fixture's required mod dependencies or shipping the archive.
        Files.copy(Path.of(System.getProperty("tmm.lithosphereJar")), packs.resolve("lithosphere.zip"));
        var tectonic = load("tectonic-default", "tectonic", List.of("infinity_cave", LITHO), -64, 384);
        var lithosphere = load("lithosphere-default", LITHO, List.of("infinity_cave", "tectonic"), -64, 576);
        var csv = new StringBuilder("provider,seed,x,z,solid_top_proxy,nonpositive_density_samples,depth_samples,continents,erosion,depth,ridges,temperature,vegetation\n");
        append(tectonic, csv);
        append(lithosphere, csv);
        Path output = Path.of(System.getProperty("tmm.terrainProfileDir"));
        Files.createDirectories(output);
        Files.writeString(output.resolve("terrain-profiles.csv"), csv);
    }
}
