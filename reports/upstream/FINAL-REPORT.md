# Finalverse Studio upstream consolidation

The two-parent merge preserves all 54 originally unique Studio commits and incorporates all 1,808 missing WishX commits. No commit was excluded or squashed. The upstream-only count is zero at the recorded pin. All seven local branches and nine Studio GitHub heads identified at discovery were already represented by the starting main. WishX had one branch. No master branch was advertised.

| Milestone | Commit |
| --- | --- |
| Original Studio main | `eda92a7f78202fbcd7522d25f5c50124852598ad` |
| WishX main and new shared base | `b7eecff4f6e3cec86c355b08c2606477440f3d35` |
| Integration merge | `e39d53d41e3993c9d55172394468c769fbb2f3b9` |
| Tested application source | `2dde479c5f8a97b4bb91bd9f5ebc7cf731b47aa8` |

## Changes and checks

The [22-domain review](PHASE-01-UPSTREAM-CHANGE-INTELLIGENCE.md) covers geometry evaluation, animation, Eevee, Metal, glTF, file migrations, Python, dependencies and stability. [Nine overlapping paths](PHASE-04-CONFLICT-RESOLUTION.md) merged without text conflicts. Studio kept the workspace, application identity, Cocoa and window labels, extension APIs, assets and first-draw guard. The upstream region check superseded a duplicate local search guard.

Apple installation and tests now use Studio product metadata. Worker modules remain inert during discovery. Background startup avoids UI event handlers. The V1 geometry profile gains Bullet convex hulls. The Studio panel and MCP expose the same digest-checked summary of scene revision, references, outputs and render steps. The host retains approval, revision checks, checkpoints and recovery. Export does not authorize world access or publication.

The Apple Silicon application compiled, installed and started. All 219 selected CTest suites passed, along with 71 Studio tests, four stock tests, five monitor tests and 89 asset intelligence tests. The UI, previous project migration, candidate integrity, checkpoint recovery, MCP, Eevee and CPU Cycles probes passed.

The [verification record](PHASE-06-VERIFICATION.md) documents initial failures and corrections. No unexplained failure remained in the selected scope. Live providers, the historical external Genesis host, full FWD validation, other native platforms and release-only dependencies remain unverified. Source notices, AUTHORS, COPYING and upstream license directories match WishX. Signing, distribution and license review for an actual release remain separate.

## Publication and maintenance

[Pull request #6](https://github.com/finalverse/studio/pull/6) targets [finalverse/studio main](https://github.com/finalverse/studio/tree/main). [GitHub regression checks](https://github.com/finalverse/studio/actions/runs/52705766524) passed on the initial evidence commit `fec1ff0ee0c173f97f9419850a811b8e0b0d8ca6`. The recovery branch backup/pre-wishx-eda92a7 remains local. The PR records subsequent checks and the final merge SHA.

[Daily reporting and weekly draft review](PHASE-07-SYNCHRONIZATION.md) use the [recorded upstream pin](../../tools/upstream/tracking.json). The workflows cannot merge a proposed change automatically. A zero-backlog run should skip the proposal step. Keep the [preservation matrix](PHASE-02-FINALVERSE-PRESERVATION-MATRIX.md) and [acceptance evidence](acceptance.json) with the tested revision.

To verify the published revision, fetch both remotes and run the [verification procedure](../../docs/studio/UPSTREAM-INTEGRATION.md). Compare the published tree with the reviewed head and confirm that both starting tips remain ancestors.
