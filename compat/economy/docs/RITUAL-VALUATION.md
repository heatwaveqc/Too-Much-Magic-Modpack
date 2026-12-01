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
