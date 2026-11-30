package io.github.heatwaveqc.tmm.economy.mixin;

import io.github.heatwaveqc.tmm.economy.shop.MerchantCurrencyOffer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.WanderingTrader;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Native server offers, including generated, persisted and mod-added vanilla merchant offers. */
@Mixin(AbstractVillager.class)
public abstract class AbstractVillagerCurrencyMixin {
    @Inject(method = "getOffers", at = @At("RETURN"))
    private void tmm$normalizeMerchantCurrency(CallbackInfoReturnable<MerchantOffers> cir) {
        AbstractVillager self = (AbstractVillager)(Object)this;
        if (self.level().isClientSide || !(self instanceof Villager || self instanceof WanderingTrader)) return;
        Item coin = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("tmm", "trade_coin"));
        if (coin == Items.AIR) return; // optional KubeJS registration absent: do not destroy original trade
        for (MerchantOffer offer : cir.getReturnValue()) {
            ((MerchantCurrencyOffer)(Object)offer).tmm$replaceEmeralds(coin);
        }
    }
}
