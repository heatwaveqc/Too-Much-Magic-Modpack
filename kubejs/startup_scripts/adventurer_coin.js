// Physical denominations of the same personal Q Shop wallet; deliberately transmutable.
StartupEvents.registry('item', event => {
  event.create('tmm:coin').displayName('Penny').texture('minecraft:item/gold_nugget').maxStackSize(64)
  event.create('tmm:trade_coin').displayName('Coin').texture('minecraft:item/gold_ingot').maxStackSize(64)
})
