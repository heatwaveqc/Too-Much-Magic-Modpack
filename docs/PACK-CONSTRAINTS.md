# TMM pack constraints — canonical policy

Read current active [decision roster](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/manifest/mods.json), [installed pack lock](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/pack.toml), [design](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/docs/DESIGN.md) and [Progression implementation/design](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/docs/PROGRESSION.md) as applicable. Later explicit owner decisions supersede historical snapshots; never repin from old AGENTS.md or infer current status from them. All new mod selections and balance changes require existing owner approval.

## Hard baseline
- Minecraft 1.21.1 / NeoForge, Java 21. Historical loader 21.1.265 was provisional; read the current installed lock and approved version decisions.
- Git tracks source, config, packwiz metadata and verification evidence. NEVER commit downloaded copyrighted mod JARs, caches, generated worlds, saves, logs, credentials, or EULA files.
- `manifest/mods.json` is the canonical decision roster; `pack.toml` / `index.toml` are the canonical **installed** packwiz lock. A listed mod is NOT active until a checked-in `mods/*.pw.toml` exists and the index references it.
- Keep excluded mods out; never silently replace a mod. For every unavailable mod, record a blocker and separately propose a substitute awaiting approval.
- Do not upgrade Java, Minecraft, loader or mods by guesswork or because the word "latest" appears on a page. Match all versions to MC 1.21.1 specifically.
- Preserve known gameplay decisions in the current Progression and design records. Bootstrap-only restrictions applied to the historical bootstrap stage, not current approved engine development.

## Unbreakable exclusions
No Create, original Blood Magic, Sophisticated Storage, **dedicated generic-backpack mods or generic item-logistics mods** (but **not** the native storage/limited item-transfer features of approved multi-system magic mods), Applied Energistics 2 (AE2), Refined Storage, FTB Ultimine. **Owner clarification 2026-11-23:** Malum Soulwoven/Ravenous and Gaze Spirit-Channel pouches **stay as survival content**, even with broad eligible-item storage and Gaze's same-dimension bound-position item drop. The **separate #16 rule absolutely forbids nesting any portable bag inside another bag**, cross-mod or within-mod; tag/handler compatibility is still required. Do not silently suppress these pouches' recipes or rewards as if standalone backpack mods were installed. **No Re:Avaritia or Extended Crafting** (owner rejected competing Infinity-tier endgame after the earlier on-hold status was accidentally ignored). No generic FE transfer mod: Draconic Evolution supplies the high-end energy movement.
Never add the Ring of the Seven Deadly Sins to any normal acquisition route.


## Build protocol
1. Read applicable canonical routes and the current machine manifest. Prefer upstream official release metadata over aggregators.
2. For every proposed dependency, record project URL, exact file/version ID, MC version, loader, side, and dependencies/conflicts; check licensing/distribution.
3. Add appropriate **broad, logically grouped batches** with packwiz, check resulting lock and index hashes, then run static checks and compile/unit tests. A combined dedicated-server boot is reserved for an explicitly owner-authorized full smoke run. Investigate validation failures first, narrowing to smaller groups only if needed. Client smoke tests remain a separate, explicitly requested requirement. A successful manifest validation alone is NOT a boot.
4. When explicitly authorized to run a full smoke, test dedicated-server startup from a clean directory and separately test client launch in a graphics-capable environment if requested. Record commands, logs, platform and exact outcome. Never report an unperformed server or client boot as passed.
5. Commit each verified step. Do not treat untested features, KubeJS scripts, or loot removal as functional merely because JSON/JS parses.
6. Never mutate a server world to test economy or recipes. Test with disposable worlds and backup before migrations.
7. Record blockers in the active compatibility record and run details in the active QA/testing ledger; keep a changelog in commits/PR.
8. Prefer source-backed recipe and loot changes with item IDs confirmed from a live registry (via JEI/commands/data dump). No fabricated item IDs.

## Promotion gates
`candidate` = published version / unresolved deps; `installed` = hash-pinned in packwiz; `server-smoked` = fresh dedicated server reaches ready; `client-smoked` = GUI loads world; `integrated` = feature test with gates.
An empty NeoForge pack is a baseline candidate, not an integrated magic modpack.


## Continuing design and acquisition constraints

Historical B3–B8 approvals and version-specific exceptions are preserved in [the exact historical integration instruction snapshot](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/354c612e11a706def43da05fb01bc5908407a551/AGENTS.md). They do not override later owner decisions, the active manifest, approved gates or current QA. In particular, historical beta exceptions are narrow, not general authority; no RPG Series/Spell Engine dependency expansion, arbitrary ATM10 imports, or Sophisticated installed dependencies via optional Botania integrations. Aspect Alchemy remains excluded; Waystones were rejected. No fabricated registry IDs. Require actual disposable-world restore evidence before relying on backups, and audit Market trades to exclude/gate rare magical items before survival release. ProjectE/Expansion and Replication must obey the latest approved boss and acquisition gates, not the superseded all-post-Chaos rule. Quest Shop cannot bypass approved Chaos Guardian, Cataclysm, Eldritch Ancient Miner or banned acquisition gates. Follow current quest/economy design decisions rather than the historical team-coin formula or quest-category count.

Original quest reward decision (Nov 14): every authored quest grants XP and preferably a meaningful fixed item; coin substitutes rare where sensible items are unavailable, notably intentional sales. Rewards may not auto-complete another quest except approved intro/self-resource exceptions; repeat criteria only by approval, with item consumption for sales. Later approved quest and economy decisions take precedence.
