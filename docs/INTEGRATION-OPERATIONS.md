# TMM integration manager — operating instructions

Mandatory for the designated live integration writer, replacement chats, and Nightly Integration within its existing maintenance/recovery scope. Follow main AGENTS.md, its current Tyr routes at the resolved shared main SHA, the active branch contract and [TMM CI implementation](CONTINUOUS-INTEGRATION.md). One active serialized target transaction; ordinary owner-approved eligible feature writers are delegated their own protected integration under #103 (2026-12-05). Coordinate reservations; do not claim a feature writer's work or compete with the nightly owner. No additional merge, build, publication or ref-retirement authority.

## Startup (before queue inspection)

Declare briefly: role / owned target; primary evidence source **#975**; one current transaction and exit condition. Recover its checkpoint from **#431**. Use these durable sources rather than rereading long chat histories. Resolve current standards main at startup, recheck before mutations/build decisions, scope changes and handoff; reload at safe boundaries. Read only applicable routes. Before selecting or dispatching any build, check open downstream standards-review issues, flag applicable tooling upgrades and policy/compatibility gaps, record owner/next action and block only affected mandatory gates.

- [#975 Integration queue status](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/975): first observation, actual branch tips, snapshot freshness, ready handoffs and candidate evidence.
- [#431 canonical ledger](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/431): ownership, exact dispositions, next actions and QA evidence. Read the relevant checkpoint, not the whole historical thread.
- [#274 QA tracker](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/274) and existing feature-checklist IDs: regression and runtime obligations; preserve previous results.
- Targets: dev/progression (designated subsystem writer), test/full-integration (designated pack writer), main (policy only), dev/art (art owner).

## Mandatory transaction loop

1. Select **one** eligible transaction from the dashboard/ledger: a PR, already independently reviewed compatible batch (2–5, reserved, under the existing CI procedure), or specific infrastructure/ledger repair. Do not enumerate all PRs in parallel. State the exact completion condition.
2. Review the current head/base, approved scope, dependencies, relevant collisions, source provenance and required candidate evidence. Reuse current dashboard receipts and validated ordinary checkout evidence; use only the explicit coverage exception in CONTINUOUS-INTEGRATION.md. Inspect actual changed paths and missing proof for the selected transaction only.
3. If stale, pending or missing, use the supported /integration-refresh comment, queue/candidate workflow or existing reporter/API-health route as appropriate. Send semantic reconciliation to the accountable feature writer. Use native candidate/relock tooling under its existing authorization; do not hand-edit generated locks or publish a candidate merely to test a command. A candidate publication command still requires its established owner authorization. Missing evidence is not PASS.
4. If the automated route is insufficient, name the precise missing evidence and reason; manually inspect **only the current transaction**. No bulk per-PR or nested per-workflow/job log sweeps, duplicate retrievals, blind retries, or rebuilding the inventory through connector calls. Check the necessity and bounded scope of every proposed call batch. If the budget is insufficient or evidence unavailable, record the exact gate, owner and next action; do not start another sweep. Targeted repair of an actual infrastructure defect is a valid transaction, not a waiver.
5. Before an authorized merge, recheck exact current base/head, dependency leases, required rules/checks and candidate tree. Use expected-head guarded PR merge; verify resulting tree/parents, original PR disposition, frozen source locks, and current target readback. Uncertain writes require readback, never blind replay.
6. Record result in #431 and relevant acceptance issue: exact SHAs and receipt URL, integrated/blocked/returned/waiting disposition, QA impacts and outstanding cases, remaining owner/action. Reconcile existing checklist using its normal generator; historical PASS is preserved but invalidated cases become revalidation required. No gameplay or release inference from source checks. Only after disposition select the next transaction.

## Stop rule and local recovery

If #975 is incomplete, the next action is one bounded evidence-recovery transaction or a documented narrow fallback, not a manual queue-wide inventory. Distinguish stale inventory, missing/invalid candidate artifact, failed CI, stale base and semantic conflicts. Use the existing status bridge and refresh routes in CONTINUOUS-INTEGRATION.md. If the dashboard itself is broken, record concrete symptoms and reuse the infrastructure workstream for repair. Do not manufacture work or indiscriminately relabel legacy PRs (Gravekeeper owns migration). For an interrupted session, a successor must be able to resume from the exact checkpoint.

Integration is not authorization for assembly, full server boot, Prism packaging, publication, or ref deletion. Existing #291 and #359 owner gates remain unchanged. Report any blocked inclusion for the next comprehensive authorized QA rather than silently deferring it.

## Adoption and evaluation

General integration execution follows the [current shared role](https://github.com/heatwaveqc/Tyr-Development-Standards/blob/main/roles/integration-manager.md) at the session's resolved SHA, with this local procedure retaining TMM references and stricter constraints. Follow [shared adoption](https://github.com/heatwaveqc/Tyr-Development-Standards/blob/main/workflows/adoption.md) for standards-review tracking and compatible pinned tooling upgrades.

Evaluate on subsequent actual sessions: fresh ready candidate -> guarded merge and durable receipt; stale/missing evidence -> one targeted recovery or recorded blocker; successor -> resumes named transaction without a queue-wide scan. Track completed dispositions and avoidable connector fan-out, not information retrieval volume. Do not relax required evidence to improve throughput.

## Deployed native target routes

Shared production runtime pin `a3d02b950e4a28458d606fdf96c8640b732ff215`. Default-branch caller operations are observe, execute and revoke; on-demand observe is read-only, while execution requires an exact bounded authenticated grant from the locally delegated integration writer, including the accountable coding agent for its own ordinary approved scope. The coding agent performs a documented critical second pass, current exact CI and ready handoff, checks the target reservation, obtains the trusted controller binding, issues its own expiring grant, invokes protected execution and verifies actual PR disposition, tree, ordered ancestry and required follow-up CI. Record receipts and QA; stop only at a concrete blocker. The pack integrator coordinates shared targets, dependencies, cross-feature conflicts, sensitive control and ambiguous results, not routine sign-off. Use the current shared installation command contract; no owner relay of routine engineering CI.

- `main`: `native-clean-main.yml`, control/execution issue #1040, target group `tyr-native-integration-main`.
- `test/full-integration`: `native-clean-integration.yml`, control/execution issue #1041, target group `tyr-native-integration-integration`.
- `dev/progression`: `native-clean-progression.yml`, control/execution issue #1042, target group `tyr-native-integration-progression`.
- `dev/art`: `native-clean-art.yml`, control/execution issue #1043, target group `tyr-native-integration-art`.

QA dispatch remains issue #291: `/tmm check <40-hex-integration-SHA>` is read-only; `/tmm smoke <SHA> <32-hex-nonce>` or `/tmm prism <SHA> <nonce>` require a fresh explicit owner request for that exact full run. Canonical launcher remains on main; tested source is test/full-integration. CurseForge secret metadata is present; current credential authentication has not been independently retested. The fixed unstable URL is `https://github.com/heatwaveqc/Too-Much-Magic-Modpack/releases/download/unstable/Too-Much-Magic-Unstable.zip`; only already-authorized successful artifacts may be reconciled to it, independently verifying digest/provenance. No module-release caller belongs in this pack.

## TMM control-plane scope and pointer-audit review

The shared classifier already holds AGENTS, workflows, native configuration and common trusted integration/release tools. TMM additionally routes its local normative role/work/QA/pack/policy documents, canonical pointer template/guard, unstable publication/build-authorization runbooks and scripts/check_agent_policy.py to heightened integrator/admin review through narrow production exclusions. These are actual governance/verification controls, not product filename opt-ins; new ordinary Java/content/config/tools remain eligible without infrastructure edits. Authorized control changes still use normal reviewed protected PRs; no repeated owner approval is introduced.

The existing successful canonical instruction-pointer audit remains mandatory for permanent-target source handoffs. The delegated integrator must corroborate its exact current candidate result and include that evidence in the bound technical review before issuing a routine grant, alongside semantic/dependency review. It is a local review obligation, distinct from the engine-verified native protection contexts/checkout receipts; a green metadata job alone does not satisfy it. Never infer or waive a skipped/missing pointer audit. No change to native required contexts, pointer-audit workflow or ordinary pack quick checks.
