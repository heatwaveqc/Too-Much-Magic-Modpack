# TMM work-management supplement

Canonical local supplement to the current shared work-management and lifecycle routes; applies to live and scheduled work.

## TMM work-management and lifecycle supplements

- Apply the current shared work-management status vocabulary and slice-level transitions to all live and scheduled work. Gravekeeper owns the initial evidence-based reconciliation of existing issues and PRs; do not duplicate that migration. New work and handoffs follow the shared standard immediately. Preserve the canonical sprint/QA ledgers and report any label administration or verification blocker.
- The hourly execution task observes its 12-hour inactivity/eligibility rule. Live and scheduled tasks use the shared work-management route. Explicit owner coding requests are not deferred to automation.
- Maintain the canonical issue/PR ledger with three distinct inventories: implementation-ready slices (including concrete output, settled requirement/approval, acceptance criteria, subsystem/path ownership, dependencies, writer/PR, status and quick-check evidence); explicit owner design blockers (question, affected slices, options/constraints, decision owner); and pending in-game acceptance. Link a single canonical ledger rather than duplicate it; record “None — reason” where appropriate. Update at triage, decision, implementation, handoff and closure.
- Pending gameplay acceptance uses [TMM QA execution types](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/blob/test/full-integration/docs/qa/QA-EXECUTION-TYPES.md): A offline evidence; B verified commands; C manual gameplay. Record feature/build prerequisites, setup, observable result, evidence and status (awaiting inclusion/build, ready for authorized QA, passed, failed/follow-up). Source-ready is not gameplay acceptance. Never invent commands, results or build availability.
- Before reporting no coding work, distinguish completion, incomplete scoping, owner design, engineering dependency, ownership and QA gating. Promote newly decided slices immediately; surface missing decomposition for live triage.
- Before creating a branch/PR, explicitly identify the reusable workstream or document the independent review boundary and ancestry. Gravekeeper maintains a real closure-action queue with successor, writer and next review; approved superseded donor closure requires verified preservation, remaining dependent bases and no unique residual work. Closure is not ref deletion. Keep B/C obligations in the canonical QA ledger.
- All local authority, branch allowlists/budgets, integration-source locks, required checks, retirement and per-run QA/build authorization in [main AGENTS.md](../AGENTS.md) and [branch lifecycle](BRANCH-LIFECYCLE.md) remain unchanged.

