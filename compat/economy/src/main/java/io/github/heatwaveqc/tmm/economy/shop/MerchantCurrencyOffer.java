package io.github.heatwaveqc.tmm.economy.shop;

import net.minecraft.world.item.Item;

/** Rewrite only the emerald denomination, without rebuilding or resetting the offer. */
public interface MerchantCurrencyOffer {
    void tmm$replaceEmeralds(Item coin);
}
