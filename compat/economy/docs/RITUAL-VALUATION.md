# Ritual valuation: first server-side slice

Owner request 2026-11-30; #322 (mapper engine), #47 (coverage), #44 (Stone).
Separate review boundary from #954 (stack valuation) and #956 (fixed dust values).
No progression, recipes, anchors, blacklists, item guards or EMC balance writes are changed.
No EMI/client dependency and no global value for bound books.

Evidence: Oracle Index registry.sqlite in attached TMM Drive registry.zip, capture
2026-11-30 01:42 UTC, build 2fb5d1cf11fb7c6e2ccaec5824c36698888ef956.
28,437 runtime recipe rows; 234 observed types, 274 registered type entries.
Static/runtime ritual counts: Occultism 165, Roots Classic 46, JAWR 62.
These are census counts, not mapped counts. Static data cannot replace native semantics.

Pinned binaries reviewed by javap: ProjectE PE1.1.0, Occultism 1.227.0,
Roots Classic 1.5.10, JAWR 0.5.39, all MC 1.21.1. Hashes matched packwiz.
- Occultism CraftRitual.finish shrinks activation stack; Ritual consumes one item
  per offering from bowl without crafting remainders. BoundBookOfBindingRecipe
  consumes unbound book, returns the Dictionary of Spirits; charge the precursor
  only when the binding recipe and native item mapping remain present.
- Roots RitualCrafting drops its decoded result, clears altar; activation clears
  incense braziers. Include each material and incense, not reusable structure.
- JAWR ConsumeItemsRitualEvent / ConsumeItemsWithParticlesRitualEvent debit sized
  ingredients, SummonItemRitualEvent provides explicit output (getResultItem is not
  authoritative). Hold dynamic IDs, sacrifices, unknown events, parallel events,
  multi-output, component-sensitive stacks and special requirements. Renewable
  altar power is intentionally not charged under existing resource policy.

Independent choices become a per-recipe per-slot fake node using the native
ProjectE graph. Only directed consumed-item -> choice -> output edges; no fake
roots or reverse conversions. Complexity linear in total choices instead of
product. Missing inputs receive no invented price. Existing ProjectE inference
and safeguards remain authoritative. Generic adapter intentionally excludes
custom ingredients, conditional state, remainders and coupled alternatives.
Existing Goety/resource-aware mappers are unchanged.

Offline census: python compat/economy/tools/recipe_coverage.py /path/to/registry.sqlite
reports all observed recipe families and static ID matching; it is a discovery
tool, not a proof of coverage. Future passes: compare loaded mapper acceptance
logs and final EMC export, review Enchanted, Hexerei, Eidolon and other families,
then EMI-only recipes. Never import client-displayed recipes into the economy
without verified consumption semantics.

Acceptance before integration: exact pinned Economy Module CI (compile + JUnit),
Repository CI and Integration Preflight. Runtime pending: next authorized
build, inspect mapper summaries and held recipe IDs, verify all twelve Stone
offering categories plus Marid book cost, actual least-cost complete route,
unresolved roots, no price on named bound books, and unchanged gates/blacklists.
Test ordinary Roots crafting with incense and JAWR sized material rituals,
and that sacrifices, summon effects, free/stateful outputs remain held.
Reconcile #954/#956 at integration; no full build or smoke authorized here.

## 2026-11-30 second slice — Enchanted, Hexerei, Eidolon

Exact binary pins in Drive (all three verified against Packwiz):
Enchanted 4.2.7 SHA1 2380cb5a49c7eb86afa6f790a920d1872d5cb85e;
Hexerei 0.5.0.3 SHA512 6ad9f14ad23e84e693c8a02fa210871f7f9f7abb34acb342d9c72aacaa822dc4d06d203d78803ab40dd5eb334344961586a3f223ae877c362f1788b7be1dad6a;
Eidolon Repraised 0.5.0.8 SHA1 12a816c11a064a7050e74c5c15cf07fb8269b6d4.
Read actual javap -p -c consumption and result methods; no game execution.
Registry.sqlite runtime rows: Enchanted wheel 30, kettle 16, distilling 6,
byproduct 9, separate circle rite registry 47; Hexerei drying 13,
pestle 4, mixing cauldron 37, dipper 15, fluid mixing 1,
cauldron filling/emptying 4 each; Eidolon worktable 29, crucible 33,
item brazier 2, general brazier 10, summoning 11, location 1,
chant 18, chant conversion 4, athame foraging 5. Counts describe the
export snapshot, not final positive EMC coverage.

Candidate source implementation:
- Enchanted SpinningWheelBlockEntity.spin and DistilleryBlockEntity.distill
  debit native stack counts; only single distinct output stack distillation,
  hold duplicate inputs because native first-slot matching is ambiguous.
  KettleBlockEntity requires full bucket-capacity water, discards ingredients
  on reset, and takes one glass bottle per bottled output; KettleInvWrapper
  calls the same extraction guard. Native partial stack matching ignores
  count so hold ingredient declarations other than one. Component-sensitive
  potion inputs held. No invented water anchor; use native NSSFluid in mB.
- Enchanted GoldChalkBlockEntity.tryConsumeItem shrinks required item counts;
  charged attuned stones are instead replaced with uncharged ones, so held.
  Registry EData.RITE_TYPES_REGISTRY, exact RiteType codec factory discriminator,
  only enchanted:create_item, no entities, enabled by server config, single
  plain output; CreateItemRite.onStart emits copies. No reflection or ritual
  execution. Config/registry availability during real ProjectE mapping needs QA.
- Hexerei DryingRackTile.craftTheItem sets output count equal to input
  stack count, hence 1:1 even if declared result count changes.
  PestleAndMortarTile clears input slots and outputs decoded result.
  MixingCauldronTile clears eight inputs and replaces fluid with remaining
  amount (old minus getFluidLevelsConsumed()); native getter reads output
  fluid amount or falls back to input. Only same plain fluid identity and
  deterministic item output; hold fluid changes and random tallow impurity.
  Dipper modifies/combines item components, and fluid debit/dip semantics need
  further classification; no mapping in this slice. Filling/emptying and
  fluid-only conversions need explicit container/co-product accounting.
- Eidolon WorktableResultSlot.onTake debits core and outer slot counts and
  returns native remainders; hold remainder-bearing routes. CrucibleRecipe
  matches one ingredient per consumed stack unit, supports stir-only steps,
  and CrucibleTileEntity success spawns actual result then drains 1000 mB
  water. No invented stirring or heating charge. Both native item-brazier
  recipes in snapshot require 20/40 health and keep reagent components,
  so deliberately held rather than value a stateful sword/amulet as ordinary
  item. Chants and other ritual effects require separate review.
- Hold five multi-product distilling batches: allocating each output the
  entire batch cost would overvalue combined outputs; require an audited
  co-product policy/independently priced credits before registering them.

Validation: previous head a256ec2935dbc50cb272ecd8712aac6f7e0f9ad7 all six
quick workflows success. New exact-head compile and regression CI pending.
Runtime QA: compare mapper summaries to effective loaded registry, verify
water/other fluid mapping and bottle counts, disabled rites, charged stone
remainders, dry rack ratios, held fluid changes/random output, actual worktable
outer costs and crucible output/batch size. Preserve roots, progression gates,
existing guards; no full assembly or build authorized.
