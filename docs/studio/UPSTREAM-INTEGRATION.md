# Integrating WishX into Studio

The source chain is Blender → qwy16/wishx → finalverse/studio. Keep the independent Studio history on main. The [first consolidation](../../reports/upstream/PHASE-00-REPOSITORY-AUDIT.md) used a merge commit. Branch names and counts will change.

## Preflight

Start in a clean clone. Inspect `git remote -v` before adding anything. Origin must identify finalverse/studio. Only add wishx if absent. Use a recent Git with `merge-tree --write-tree`, Python 3.11+ and Git LFS.

```sh
git remote add wishx https://github.com/qwy16/wishx.git  # once
git fetch --no-tags --no-recurse-submodules origin
git fetch --no-tags --no-recurse-submodules wishx
git branch -a --no-merged origin/main
git rev-list --left-right --count origin/main...wishx/main
git merge-base origin/main wishx/main
python3 tools/upstream/monitor.py --out ../wishx-review
```

Inspect the JSON, each shared path, both sides of renames, dependency pins and relevant upstream tests. Review security-sensitive changes, product code, ABI, architecture, workflow permissions, licensing and asset origins explicitly. If a tip changed, repeat the comparison.

## Recoverable merge

```sh
start=$(git rev-parse origin/main)
tip=$(git rev-parse wishx/main)
git branch "backup/studio-$start" "$start"
git switch -c "integrate/wishx-$tip" "$start"
GIT_LFS_SKIP_SMUDGE=1 git merge --no-ff --no-commit "$tip"
git ls-files -u
git diff --cached "$tip" --stat
```

Inspect both parents, including automatically combined hunks. Keep native fixes where unmodified, preserve isolated Studio modules, adapt shared entry points and retire duplicate fixes only after following all call sites. Migrate deleted APIs. Follow upstream generator and library policy. Resolve per path and stage explicitly. Use `git merge --abort` before committing if needed.

Refresh the product and patch inventory pins, [tracking file](../../tools/upstream/tracking.json), evidence and version notes in the integration branch. Keep the tracking change out of main until verification succeeds. Hydrate assets and run the [build and tests](S0-BUILD.md). Compare the tree against each parent, review license files, scan staged content for credentials, run `git diff --cached --check` on Studio changes and retain unmodified upstream reference fixtures. Commit with both parents. Check both with `git merge-base --is-ancestor` and run the monitor with `--studio HEAD`.

## Review and release

Push the dedicated branch normally and open a PR to main. Require an explicit review of high-risk changes. Address regressions before merging with a merge commit. Avoid squash, rebase and force pushes. Fetch again and verify both original tips against origin/main. Re-run the monitor and verify the working tree. If recovery is needed after publication, review a revert with the correct first parent in a separate PR. Record any reverted behavior in the tracking decisions even when ancestry is current.

Shipping requires a separately tested feature profile, release notes, supported-platform checks, corresponding source and notices for shipped dependencies, original product branding and applicable signing and notarization. A local development build and an upstream sync do not constitute a release.
