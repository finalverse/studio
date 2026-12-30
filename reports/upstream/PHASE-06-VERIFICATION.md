# Build and regression evidence

The macOS arm64 development build uses source `2dde479c5f8a97b4bb91bd9f5ebc7cf731b47aa8` on the integration branch. Subsequent evidence edits do not change the executable sources. This is an unsigned local build of Finalverse Studio, Blender 5.4.0 Alpha, file subversion 20.

## Baseline

At `eda92a7`, 66 Studio and four stock unit tests passed. Asset intelligence ran 88 standard-library tests with eight optional skips. A separate installed Blender 5.3.1 loaded the original Studio module and produced a trusted round-trip project and an Eevee preview with 42,798 subject pixels. This tests the old extension on a different native host. No previous native Studio binary was rebuilt for the comparison. There were no failing baseline assertions in that scope.

## Configuration

Follow [the build guide](../../docs/studio/S0-BUILD.md) with the studio_verify preset. The host used Apple Clang 21, CMake 4.5.1, Ninja 1.13.2, deployment target 13.0 and the bundled Python 3.13.13. For the measured Release build the two additional arguments were `-DCMAKE_C_FLAGS_RELEASE="-O1 -DNDEBUG"` and `-DCMAKE_CXX_FLAGS_RELEASE="-O1 -DNDEBUG"`. This is a functional build, unsuitable for a release performance comparison. Configure, compile, link and install the application and its resources outside the checkout.

The Apple submodule matched `3cc5e2a51c1f8d839b8fcdcd3ef3552950b37da5`. The profile verifier checked 361 runtime inputs and 269 library files by size and SHA-256. All 7,299 source LFS paths matched their object hashes and the WishX pointers. Studio stores its own splash directly in Git in place of the upstream splash pointer. Git LFS pointer validation passed. Use Blender's LFS service for the upstream content.

## Issues found and retested

| Observation | Resolution |
| --- | --- |
| An uninitialized dependency tree and unexpanded LFS files prevented compilation, linking and some fixture loads. | Restore the exact gitlink and verified objects. Re-run io_common and mesh_validate with actual test files. Negative preflight tests reject absent files, pointers and same-size corruption. |
| The pre-existing Apple test paths referred to Blender.app. A local host Python override also left an unusable worker helper in the first installation. | Read Studio product metadata for native paths and install with the pinned interpreter into a clean destination. Recheck checkpoint recovery and subprocesses. |
| Workspace initialization in background sessions created a transient keymap and orphan handlers. Module discovery could execute worker CLI code. | Keep workspace identity in background mode and create UI areas only with an event loop. Guard CLI entry points. Re-run module loading, keymaps, geometry subdivision and actual worker tests. |
| The lightweight profile omitted the glTF test dependencies. | The verification profile enables Draco, meshoptimizer, KTX and CPU Cycles with Embree. Import, export and round-trip use the unmodified upstream suites. |
| Three branching Skin fixtures reported hull errors in the inherited Lite configuration. | V1 and the verification profile now include upstream Bullet. Exercise the original modifier suite and both Geometry Nodes convex hull cases. |

The build and harness issues above were observed while consolidating. The baseline does not date each failure to a particular upstream commit. No reference file or pass criterion was relaxed.

## Results

- The Studio Python suite passed 71 tests, stock inspection four and the upstream monitor five. The sparse CI rehearsal reproduced the 88-test asset run with eight optional skips. A separate local run with the real E0 and M8 corpus and test dependencies passed all 89 pytest cases and 72 subtests. The asset acceptance evidence reproduced byte-for-byte. Elara runtime and proxy GLB checks passed.
- All 219 selected CTest suites passed. These include 27 native targets, 128 project versioning shards and 64 other application tests covering API and extension loading, keymaps, file I/O, library overrides, undo, geometry, Skin, convex hulls, animation, physics, OBJ and FBX import and glTF import, export and round-trip.
- The installed app started with the built-in Finalverse workspace and org.finalverse.studio identifier. It edited a mesh, rendered 42,798 subject pixels in Eevee, saved and reopened its project, opened the baseline project with IDs intact, repaired a duplicate ID and bounded history at 64 entries. Undo and redo, GLB reimport, editable source, overwrite refusal, FWD re-registration and three avatar forms passed. CPU Cycles rendered a nonuniform 128 × 128 PNG.
- The candidate passed local integrity with publication and Genesis validation both false. Three S2 packages passed evaluation and hash checks with no publication or world effects. Seed repeatability, variation and invalid-plan refusal passed. Cancellation, checkpoint reopening, stale approvals, concurrent edits and provider process termination were exercised.
- The MCP SDK 1.23.3 exercised five stdio tools with a separate test-only host approval proxy. An interactive isolated launch checked the Finalverse sidebar and offline Asset Browser, dispatched F3 and dismissed the proposal dialog without approving it or altering the scene revision.

For reproduction, [acceptance.json](acceptance.json) lists each selected CTest name. Use a fresh output directory for each Studio probe and the same executable throughout.

```sh
jq -r '.ctest.names[]' reports/upstream/acceptance.json > "$out/suites.txt"
ctest --test-dir "$out/test-build" --tests-from-file "$out/suites.txt" -j 4 --timeout 300 --output-on-failure
app="$out/test-install/Finalverse Studio.app/Contents/MacOS/Finalverse Studio"
export BLENDER_USER_CONFIG="$out/disposable-profile"
for probe in avatar_native creation_safety creation_s2_native; do
  "$app" --background --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 \
    --python "finalverse/tests/$probe.py" -- "$out/$probe"
done
"$app" --factory-startup --offline-mode --disable-autoexec --enable-event-simulate \
  --python-exit-code 1 --python finalverse/tests/upstream_ui.py -- "$out/ui"
```

The [S0 guide](../../docs/studio/S0-BUILD.md) covers smoke, integrity and migration. The MCP test uses creation_mcp_host.py and mcp_smoke.py with the SDK installed separately. The approval proxy belongs to the test harness.

## Limits

This is a selection of the 736 registered CTest suites. No manual visual sign-off, release packaging, notarization, Windows or Linux native build, USD, Alembic, FBX export, video, OpenVDB, production GPU backend matrix or full external FWD validation was performed. The baseline project and upstream samples do not guarantee arbitrary file compatibility. The 5.4 smoke run still warns about Material.use_nodes and World.use_nodes ahead of 6.0.

A local Genesis backend descriptor was generated against the executable hash. The historical downstream host revision was unavailable for live verification. No service was repinned. Live inference, admission and publication were outside the run. No candidate gained world authority.
