package io.github.heatwaveqc.tmm.economy.mixin;

import io.github.heatwaveqc.tmm.economy.shop.MerchantCurrencyOffer;
import java.util.Optional;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

@Mixin(MerchantOffer.class)
public abstract class MerchantOfferCurrencyMixin implements MerchantCurrencyOffer {
    @Shadow @Final @Mutable private ItemCost baseCostA;
    @Shadow @Final @Mutable private Optional<ItemCost> costB;
    @Shadow @Final @Mutable private ItemStack result;

    @Override public void tmm$replaceEmeralds(Item coin) {
        baseCostA = tmm$convertCost(baseCostA, coin);
        costB = costB.map(cost -> tmm$convertCost(cost, coin));
        if (result.is(Items.EMERALD)) result = result.transmuteCopy(coin, result.getCount());
        // All other fields, including uses, XP, demand and special discounts, are untouched.
    }

    @Unique private static ItemCost tmm$convertCost(ItemCost cost, Item coin) {
        if (cost.item().value() != Items.EMERALD) return cost;
        return new ItemCost(coin.builtInRegistryHolder(), cost.count(), cost.components());
    }
}
