package io.github.heatwaveqc.traders.vengeance.runtime;

/** All iron golems qualify except those flagged as player-created by Minecraft. */
public final class ArmedGolemPolicy {
    private ArmedGolemPolicy() {}
    public static boolean shouldArm(boolean playerCreated) {
        return !playerCreated;
    }
}
