package io.github.heatwaveqc.tmm.cavepicker;

import io.github.heatwaveqc.tmm.cavepicker.mixin.FluidPickerAccessor;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.RegistryDataLoader;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.RegistryLayer;
import net.minecraft.server.WorldLoader;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.world.level.DataPackConfig;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.validation.DirectoryValidator;
import net.neoforged.neoforge.registries.DataPackRegistriesHooks;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfSystemProperty;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

/** Native resource selection, seeded router sampling and picker test; no server or chunks. */
@EnabledIfSystemProperty(named="tmm.routerPack", matches=".+")
public final class NativeRouterControl {
    @TempDir Path packs;
    static final ResourceKey<NoiseGeneratorSettings> INFINITY=ResourceKey.create(Registries.NOISE_SETTINGS,ResourceLocation.fromNamespaceAndPath("infinity_cave","overworld"));
    static final ResourceKey<NoiseGeneratorSettings> TECTONIC=NoiseGeneratorSettings.OVERWORLD;

    static net.minecraft.core.RegistryAccess load(Path packs, boolean candidate) throws Exception {
        var repo=ServerPacksSource.createPackRepository(packs,new DirectoryValidator(p->false));
        var config=candidate ? new WorldDataConfiguration(new DataPackConfig(List.of("vanilla","mod_data","infinity_cave","tectonic","file/tmm-cave-router"),List.of()),WorldDataConfiguration.DEFAULT.enabledFeatures()) : WorldDataConfiguration.DEFAULT;
        var loaded=new WorldLoader.PackConfig(repo,config,false,true).createResourceManager();
        try(var resources=loaded.getSecond()) {
            if(candidate) {
                assertTrue(loaded.getFirst().dataPacks().getEnabled().contains("file/tmm-cave-router"));
                var resource=resources.getResource(ResourceLocation.fromNamespaceAndPath("infinity_cave","worldgen/noise_settings/overworld.json")).orElseThrow();
                assertEquals("file/tmm-cave-router",resource.sourcePackId());
            }
            var layers=RegistryLayer.createRegistryAccess();
            var worldgen=RegistryDataLoader.load(resources,layers.getAccessForLoading(RegistryLayer.WORLDGEN),DataPackRegistriesHooks.getDataPackRegistries());
            var worldgenLayers=layers.replaceFrom(RegistryLayer.WORLDGEN,worldgen);
            // Dedicated-server world loading reads datapack level stems separately
            // from world presets. Infinity ships data/minecraft/dimension/overworld.json,
            // and its custom preset is infinity_cave:normal, NOT minecraft:normal.
            var dimensions=RegistryDataLoader.load(resources,worldgenLayers.getAccessForLoading(RegistryLayer.DIMENSIONS),RegistryDataLoader.DIMENSION_REGISTRIES);
            return worldgenLayers.replaceFrom(RegistryLayer.DIMENSIONS,dimensions).compositeAccess();
        }
    }

    @Test
    public void exactRouterOwnership() throws Exception {
        var baseline=load(packs,false);
        var source=Path.of(System.getProperty("tmm.routerPack"));
        var dest=packs.resolve("tmm-cave-router");
        try(var walk=Files.walk(source)) {
            for(var p:walk.toList()) {
                var target=dest.resolve(source.relativize(p).toString());
                if(Files.isDirectory(p)) Files.createDirectories(target); else Files.copy(p,target);
            }
        }
        var candidate=load(packs,true);
        var old=baseline.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(INFINITY).value();
        var tc=baseline.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(TECTONIC).value();
        var holder=candidate.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(INFINITY);
        var combined=holder.value();
        assertEquals(-128,combined.noiseSettings().minY());
        assertEquals(448,combined.noiseSettings().height());
        assertEquals(-64,candidate.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(TECTONIC).value().noiseSettings().minY());
        var baselineStem=baseline.lookupOrThrow(Registries.LEVEL_STEM).getOrThrow(LevelStem.OVERWORLD).value();
        var candidateStem=candidate.lookupOrThrow(Registries.LEVEL_STEM).getOrThrow(LevelStem.OVERWORLD).value();
        var nativeBaseline=(NoiseBasedChunkGenerator)baselineStem.generator();
        assertEquals(INFINITY,nativeBaseline.generatorSettings().unwrapKey().orElseThrow(),"baseline level stem must match C1/C3 evidence");
        assertEquals(-128,candidateStem.type().value().minY());
        assertEquals(448,candidateStem.type().value().height());
        var generator=candidateStem.generator();
        // Preserve both preset identities; do not override the vanilla preset or
        // replace the dimension's explicit biome list with the custom preset.
        var presets=candidate.lookupOrThrow(Registries.WORLD_PRESET);
        var vanillaPreset=(NoiseBasedChunkGenerator)presets.getOrThrow(WorldPresets.NORMAL).value().createWorldDimensions().overworld();
        assertEquals(TECTONIC,vanillaPreset.generatorSettings().unwrapKey().orElseThrow());
        var infinityPreset=ResourceKey.create(Registries.WORLD_PRESET,ResourceLocation.fromNamespaceAndPath("infinity_cave","normal"));
        var customPreset=(NoiseBasedChunkGenerator)presets.getOrThrow(infinityPreset).value().createWorldDimensions().overworld();
        assertEquals(INFINITY,customPreset.generatorSettings().unwrapKey().orElseThrow());
        System.out.println("NATIVE_DIMENSION_CONTROL baseline and candidate level stem use Infinity; vanilla preset remains Tectonic; custom preset retains Infinity");
        assertInstanceOf(NoiseBasedChunkGenerator.class,generator);
        assertEquals(INFINITY,((NoiseBasedChunkGenerator)generator).generatorSettings().unwrapKey().orElseThrow());
        var picker=((FluidPickerAccessor)(Object)generator).tmm$getGlobalFluidPicker().get();
        assertTrue(picker.computeFluid(0,-124,0).at(-124).is(Blocks.LAVA));
        assertFalse(picker.computeFluid(0,-123,0).at(-123).is(Blocks.LAVA));
        int count=0;
        for(long seed:new long[]{424242,42}) {
            var upper=RandomState.create(tc,baseline.lookupOrThrow(Registries.NOISE),seed).router();
            var deep=RandomState.create(old,baseline.lookupOrThrow(Registries.NOISE),seed).router();
            var actual=RandomState.create(combined,candidate.lookupOrThrow(Registries.NOISE),seed).router();
            for(var component:NoiseRouter.class.getRecordComponents()) {
                var a=(DensityFunction)component.getAccessor().invoke(actual);
                var u=(DensityFunction)component.getAccessor().invoke(upper);
                var d=(DensityFunction)component.getAccessor().invoke(deep);
                for(int x=-128;x<=128;x+=64) for(int z=-128;z<=128;z+=64)
                    for(int y:new int[]{-128,-100,-65,-64,-60,-56,-52,-49,-48,-32,0,63,128,255,319}) {
                        var pos=new DensityFunction.SinglePointContext(x,y,z);
                        double observed=a.compute(pos);
                        double expected=y<=-64?d.compute(pos):y>=-48?u.compute(pos):d.compute(pos)*(-48-y)/16.0+u.compute(pos)*(y+64)/16.0;
                        assertTrue(Double.isFinite(observed),component.getName()+" nonfinite");
                        assertEquals(expected,observed,1e-8,component.getName()+" @ "+x+","+y+","+z+" seed "+seed);
                        count++;
                    }
            }
        }
        System.out.println("NATIVE_ROUTER_CONTROL PASS samples="+count+" exact upper/deep roots and linear transition; floor picker retained; no server boot");
    }
}
