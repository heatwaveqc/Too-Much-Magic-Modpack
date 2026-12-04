# Repository settings

Canonical local nonsecret administrative readback for `heatwaveqc/Too-Much-Magic-Modpack`. GitHub remains authoritative. Authorization and coordination: [Standards #103](https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103), [local readback](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882). Observed at **2026-12-04T22:46:07Z** using existing owner-local GitHub CLI access as `heatwaveqc`; no credential values were exported. This is an initial mirror, not authority to merge, release or activate automation.

## Verified scalar settings

`TYR_NATIVE_INTEGRATION_ENABLED` is verified **unset** (null below), not an unknown value: authenticated direct GET returned 404 and the successful complete repository-variable inventory omitted it. Unset is a disabled state under the reviewed installation contract. No settings were changed during this readback. No environment variable scope was changed or inferred. Release enablement and secret values are outside this snapshot.

<!-- tyr-settings:begin -->
```json
{
  "repository": "heatwaveqc/Too-Much-Magic-Modpack",
  "schema": 1,
  "settings": {
    "actions.setting.allowed_actions": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": "all",
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "actions.setting.can_approve_pull_request_reviews": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": false,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "actions.setting.default_workflow_permissions": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": "read",
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "actions.setting.enabled": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": true,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "actions.variable.TYR_NATIVE_INTEGRATION_ENABLED": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": null,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "repository.allow_auto_merge": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": false,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "repository.allow_merge_commit": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": true,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    },
    "repository.delete_branch_on_merge": {
      "authorization": "https://github.com/heatwaveqc/Tyr-Development-Standards/issues/103",
      "evidence": "https://github.com/heatwaveqc/Too-Much-Magic-Modpack/issues/1019#issuecomment-7426316882",
      "kind": "nonsecret",
      "value": true,
      "verified_at": "2026-12-04T22:46:07Z",
      "verified_by": "heatwaveqc",
      "workstream": "Codex Standards #103 administrative rollout"
    }
  }
}
```
<!-- tyr-settings:end -->

## Native protection baseline

- Repository numeric ID: `1457296889`; trusted default: `main`; intended integration target: `test/full-integration`.
- Default source at capture: `c0a03136733145ca92b4373048a0e129e3a4976b`. This is historical provenance, not an expected future branch tip.
- Governance: `613440fc962af4b7649c81b0d2ac270ef9634b84`. Executable adoption pin: `cdcb79e1dbd68929de0bd49c0c6af2f55e9be8f4`; no floating executable ref.
- Verified native required contexts/apps: `[{"context": "metadata", "integration_id": 15368}]`.
- Native ruleset/effective-rule GETs were performed with owner authority; ordinary runner omission is not empty/no-bypass proof. Runtime must follow the accepted baseline-and-native-enforcement contract.

### Test Integration Rule (27407282)

Active enforcement `active`, target conditions `{"ref_name": {"exclude": [], "include": ["refs/heads/test/full-integration"]}}`, owner-visible bypass actors `[]`, owner bypass capability `never`. Exact reviewed rule definitions:

```json
[
  {
    "type": "deletion"
  },
  {
    "type": "non_fast_forward"
  },
  {
    "type": "pull_request",
    "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "required_reviewers": [],
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false,
      "require_extra_approval_for_unattributed_changes": true,
      "allowed_merge_methods": [
        "merge",
        "squash",
        "rebase"
      ]
    }
  },
  {
    "type": "required_status_checks",
    "parameters": {
      "strict_required_status_checks_policy": true,
      "do_not_enforce_on_create": false,
      "required_status_checks": [
        {
          "context": "metadata",
          "integration_id": 15368
        }
      ]
    }
  }
]
```

Effective rules for the intended target: corroborated with the exact ruleset definitions above. Zero platform approvals does not waive recorded semantic review and a bounded authenticated grant.

## Actions visibility and CI evidence

Provider `heatwaveqc/Tyr-Development-Standards` is public and shares the repository owner. Existing Actions policy is preserved. GitHub documents same-owner actions/reusable workflows as allowed in selected-owner policy; no broad wildcard was added. Actual reusable resolution and repository-local token operation must still be verified after reviewed installation.

Observed successful [run 47031717856](https://github.com/heatwaveqc/Too-Much-Magic-Modpack/actions/runs/47031717856) at `3b624a852564d814e68fdba3bd0a052eebba7885`, workflow ID `417945036`, path `.github/workflows/verify.yml`, workflow blob `2e44a4353877b949311ecab6dc06c88267bb444b`. This is historical gate inventory, not a fresh receipt for a future PR.

- `metadata`: success, native job `143997919959`. Ordered observed steps: `Set up job`; `Run actions/checkout@v4`; `Run actions/setup-python@v5`; `Verify manifest, packwiz hash chain and exclusions`; `Optional client inventory audit fixtures (read-only)`; `First-party native dependency metadata closure fixtures (A / offline)`; `Guard legacy Bxx game boots and Prism packaging (source-only)`; `Fetch frozen integration source refs for read-only preflight`; `Integration Preflight — immutable refs and source ownership`; `Validate five-group FTB Quests navigation and Theurgy preview + 5 original PNGs (offline)`; `Reactive chest-loot guard fixtures (offline, no Minecraft)`; `Verify quick QA starter rewards and recipe fixes (source-only)`; `Verify single Unified Progression XP authority and exact QA target`; `Validate CC Eldritch gate and Iesnium Spirit Fire source`; `Run actions/setup-go@v5`; `Build packwiz CLI and read pack`; `Resolve first Modrinth infrastructure pins (no repository writes)`; `Post Run actions/setup-go@v5`; `Post Run actions/setup-python@v5`; `Post Run actions/checkout@v4`; `Complete job`.
- `loader-server`: skipped, native job `143997921712`. Ordered observed steps: .
- `modded-server`: skipped, native job `143997956565`. Ordered observed steps: .

## Adoption disposition

Trusted default is main while protected integration target is test/full-integration. Preserve canonical main policy and existing queue. Metadata workflow includes manual-only skipped smoke jobs; local integrator must verify exact ordinary receipt/profile compatibility without enabling smoke.

No caller, native config, grant, build, gameplay or release acceptance is asserted. No automated stale-head advancement. Local integration writer owns adoption and any separately reviewed activation; recheck settings/policy and reconcile this mirror on actual changes. [Shared installation contract](https://github.com/heatwaveqc/Tyr-Development-Standards/blob/613440fc962af4b7649c81b0d2ac270ef9634b84/docs/integration-consumer-installation.md). Existing local settings checklists and stricter authority remain in force.
