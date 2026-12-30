# Repository audit · 2026-12-30

The clean, non-shallow partial clone at ~/FinalProjects/studio began on main with origin pointing to finalverse/studio. The working directory supplied to the task was empty. The newly configured wishx remote points to qwy16/wishx, itself a Blender fork. Both default to main. Neither advertised tags or releases. No other checkout was switched.

| Reference | Object |
| --- | --- |
| Studio main | `eda92a7f78202fbcd7522d25f5c50124852598ad` |
| WishX main | `b7eecff4f6e3cec86c355b08c2606477440f3d35` |
| Common base | `0f5a1ae067d9785d2c106a887c94a0c96c3239a4` |
| Recovery branch | backup/pre-wishx-eda92a7 |
| Integration | integrate/wishx-b7eecff |

Git counted 54 Studio-only commits (9 merges) and 1,808 WishX-only commits (22 merges). Local main's reflog showed fast-forwards and a recovery merge. Git history alone cannot rule out earlier rebases. All seven existing local Studio heads and nine GitHub heads including main were ancestors of the starting main. WishX had one head. The [inventory](repository-state.json) records the refs, Studio commit IDs, changed paths, renames, deletions and both sets of dependency pins.

Studio changed 442 paths, including 255 documentation and evidence files, 138 under finalverse, 28 under scripts and nine under source. Upstream changed 4,371 paths with rename detection (513 additions, 214 deletions, 3,582 modifications, 62 renames). The unpaired path count is 4,433. Much of the 664,480 added and 217,599 removed lines is translation data. Shader source moves include GLSL to BSL headers. Nine paths overlap.

## Build and maintenance

The macOS S0 preset extends Blender Lite. V1 adds Remesh and OpenSubdiv. CMake, Ninja, Apple Silicon, the matching SDK, Git LFS and the exact macOS library commit are required. All five external library submodules were initially uninitialized. Only the two Linux pins change. The 3cc5e2a51c1f8d839b8fcdcd3ef3552950b37da5 Apple pin stays fixed.

The original checkout had 7,067 LFS entries, 7,066 listed as pointers. The merged tree has 7,299. Resolve Blender assets from its official LFS store. Retain the local attributes for Studio artwork and evidence. No generated binary is part of the new Studio patches. The upstream GUI changes and local product edits are assessed separately in [conflict resolution](PHASE-04-CONFLICT-RESOLUTION.md).

No existing GitHub Actions workflows or required main checks were listed. Historical GitHub template files reflected the Blender mirror. Studio has S0–S2, V1 and Foundry acceptance records, unit tests and in-app harnesses. Blender includes CTest, GTest and Python tests. Existing COPYING, doc/license, AUTHORS, per-source SPDX notices, extern notices and release/license govern review. The change to ThorVG removes the bundled NanoSVG sources and matching notice. The upstream Brotli notice changes too. Public packaging needs a separate corresponding-source and bundled-license review.
