# Upstream synchronization policy

[Daily monitoring](../../.github/workflows/upstream-monitor.yml) runs at 03:19 UTC. [Weekly review](../../.github/workflows/upstream-sync.yml) runs Monday at 04:37 UTC. Both also accept a manual run on main. Only finalverse/studio runs the scheduled jobs. The weekly job compares fresh tips, verifies them again before writing, then opens or refreshes a marked draft from qwy16:main in the fork network. It leaves human descriptions alone. The upstream checkout never runs in the PR-writing job. No step approves or merges a change.

The daily job has read-only contents access. The weekly proposal job adds pull-request write permission. GitHub must allow the workflow token to create PRs. A scoped STUDIO_SYNC_TOKEN may be configured instead. Keep credentials out of source, reports and PR builds. If a permission or fork relationship changes, inspect the run summary, verify the heads and use the [manual procedure](UPSTREAM-INTEGRATION.md).

## Reviewing a run

The summary records both tips, their base and counts. Download the **wishx-comparison** artifact within 30 days. The JSON includes incoming paths, net source differences even when ancestry is current, Studio paths, a dry merge, gitlink changes and review flags. Renames appear as deletion plus addition to expose both names. Review untrusted subjects as data. Path and title matches are prompts for human inspection and can miss changes. A clean simulated merge cannot certify behavior.

Investigate potential security fixes immediately. Daily monitoring fails visibly on unreviewed security signals or a stale pin. A history rewrite or an unrelated pin stops comparison. Triage compatibility and build breaks as soon as they appear. Each week reconcile the integration queue, licenses, pinned libraries, version migrations and the [preservation matrix](../../reports/upstream/PHASE-02-FINALVERSE-PRESERVATION-MATRIX.md). Use the Studio integration branch to publish the exact tested revision. The moving upstream draft is a review aid. Close it when superseded.

## Decisions

[tracking.json](../../tools/upstream/tracking.json) pins the last integrated WishX commit. Under `decisions`, key entries by full upstream SHA with a `status` and a nonempty `reason` that references the decision or replacement. Unclassified incoming work is pending. Shared paths and flagged subjects suggest adaptation. Explicit statuses are `adaptation`, `excluded`, `superseded` or `blocked`. Conflicting paths override other labels. Retain rationale for exclusions and superseding commits. None of these labels remove commits or authorize accepting an upstream tree wholesale.

Run `python3 tools/upstream/monitor.py --studio HEAD --out ../review` locally. Run `python3 -m unittest discover -s tools/upstream -v` for disposable repository tests. [Studio checks](../../.github/workflows/studio-checks.yml) also exercise authoring, candidate integrity, stock and asset inspection on PRs and main. Native Apple, GPU and interactive verification remain separate gates.
