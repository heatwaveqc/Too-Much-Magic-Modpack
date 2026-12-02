# Issue #881 decision chronology

> **Historical, NOT implementation authority.** This archive preserves the exact original issue body and the decisions that superseded earlier proposals. Follow live issue [#881](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/881), the current ledger [#431](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/431), and current owner decisions for implementation. This PR archives history only; it does not rewrite issue #881.

Original body snapshot:
- Captured from issue #881; last-updated timestamp: 2026-12-01T17:53:06Z.
- Exact raw body: [body-2026-12-01T17-53-06Z-09b3d267eda4656d0f517c05e826468fb97eb98376a7622822936a4c965bc5e3.md](body-2026-12-01T17-53-06Z-09b3d267eda4656d0f517c05e826468fb97eb98376a7622822936a4c965bc5e3.md)
- SHA-256 of exact UTF-8 body bytes: `09b3d267eda4656d0f517c05e826468fb97eb98376a7622822936a4c965bc5e3`
- Source: [issue #881](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/881)

## Decision chronology

### 2026-11-28 — spellbook policy

The owner decision explicitly superseded all earlier spellbook price and cap proposals. The current design is a free first spellbook on first acquisition, plus two one-point Core Magic ranks for a maximum of three total; spellbooks are excluded from the Curious Scroll shop and have no spellbook scroll. The exact current requirements remain in the archived source and live issue. Source: [issue #881](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/881); implementation boundaries: [PR #882](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/pull/882) and active Core work [PR #836](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/pull/836).

### 2026-12-01 — Curious Scroll prices and purchase caps

The 2026-12-01 owner decision replaced the earlier **proposed, not yet approved** price list with approved flat per-scroll prices at the 16 EMC/coin denomination, with no price escalation. Current approved values: generic curio 1,024 (cap 4); ring 768; body/necklace/charm 640; head/hands 512; belt 384; back 320; feet 240; bracelet/an_focus 160; brooch/klein_star/transmutation_tablet 96; pin 80; mount 64; poppet 32; face/pigment_palette 24; bundle 16. All other eligible identities have a cap of 6. The owner record gives 21 variants, 124 total purchasable slots, 6,528 coins for one of each, and 37,120 coins at the full purchased caps. Design approval is complete; gameplay calibration/acceptance remains outstanding. See [issue #881](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/881) and economy ownership [issues #523](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/523) and [#890](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/890).

### 2026-12-01 — shop-only acquisition and zero-value exception

The owner explicitly approved all 21 registered Curious Scroll variants as shop-only: no crafting or loot acquisition, zero/no EMC, and no Replication production or mapping. Player gifting/resale remains allowed; only the redeemer receives capacity. This is a narrow exception to universal positive EMC coverage; physical coins intentionally remain transmutable/replicable at 16 EMC. This decision does not change ordinary goods or money. Pack enforcement is assigned to the existing economy/shop and integration writers; preserve the exact item IDs, source pointers, and verification obligations from [issue #881](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/881).

## Still active after these decisions

- Source PRs [#882](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/pull/882) and [#978](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/pull/978) are now merged into `dev/progression` (successor commits `75712def93f7463c2ead76aeca3b5de99aa94e289` and `cb83c09c6b12b6ef4c9dd247d0e50425b471b69e` respectively). This is subsystem source integration only; it is not test/full-integration incorporation or gameplay QA.
- The 13 A/C cases in [QA checklist #274](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/274) remain NOT BUILT / NOT RUN. Pack activation dependencies recorded in #881/#431 remain with their named owners. Do not infer approval to build, boot, package, or publish.
- This chronology does not close the issue or remove active requirements, blockers, source pointers, assignments, or B/C obligations.
