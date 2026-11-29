package io.github.heatwaveqc.tmm.cavepicker.mixin;

import net.minecraft.world.level.levelgen.Aquifer;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import java.util.function.Supplier;

/** Audit-only accessor for the native no-server test. */
@Mixin(NoiseBasedChunkGenerator.class)
public interface FluidPickerAccessor {
    @Accessor("globalFluidPicker")
    Supplier<Aquifer.FluidPicker> tmm$getGlobalFluidPicker();
}
