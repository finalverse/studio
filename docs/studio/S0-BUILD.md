# Build Studio on Apple Silicon

Use Xcode with the Apple Silicon SDK, CMake, Ninja, Python 3, Git and Git LFS. Choose new absolute output paths outside the source directory. This development build is unsigned. Keep existing applications and profiles separate.

## Prepare the checkout

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/finalverse/studio.git
cd studio
git remote add wishx https://github.com/qwy16/wishx.git
git fetch --no-tags --no-recurse-submodules wishx
# Blender maintains the LFS objects referenced by the mirrors.
git -c lfs.url=https://projects.blender.org/blender/blender.git/info/lfs lfs pull \
  --include='assets/**,release/**,scripts/startup/bl_app_templates_system/**'
GIT_LFS_SKIP_SMUDGE=1 git submodule update --init --checkout --depth 1 lib/macos_arm64
git -C lib/macos_arm64 lfs pull --include='*' \
  --exclude='llvm/**,usd/**,openimagedenoise/**,openpgl/**,embree/**,osl/**,openvdb/**,materialx/**,alembic/**,ceres/**,python/**/pxr/**,python/**/MaterialX/**'
python3 finalverse/verify_macos.py studio_v1
```

The verifier checks the submodule revision and hashes the relevant LFS files. A tiny text pointer in place of a library can look like a linker or loader failure. Repeat the relevant pull and rerun verification. Use the checkout's gitlink rather than updating the library to its remote tip. For a full profile fetch all required optional library objects too.

## Build and run

```sh
out="$(cd .. && pwd)/studio-development"
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
finalverse/build_macos.sh "$out/build" "$out/install" studio_v1
app="$out/install/Finalverse Studio.app/Contents/MacOS/Finalverse Studio"
"$app" --version
python3 -m unittest discover -s finalverse/tests -v
python3 -m unittest discover -s finalverse/stock_inspector -v
"$app" --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python finalverse/tests/smoke.py -- "$out/smoke" "$PWD"
python3 finalverse/validate_candidate.py "$out/smoke/sample.fvasset"
"$app" --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python finalverse/tests/upstream_native.py -- "$out/smoke"
```

Use a fresh smoke directory each time. Append a trusted previous smoke project as a second argument to upstream_native.py to test migration. For visual verification check first draw and F3 search in the offline Asset Browser, the Finalverse tab, assistant controls, About, window titles, icon and save/export actions.

S0 extends Blender Lite with Python, Eevee and Metal. V1 additionally enables Remesh, OpenSubdiv and the bundled Bullet library for Skin modifier convex hulls. Both disable production features including Cycles and USD. Set STUDIO_BUILD_JOBS to control parallelism. Keep heavier release builds separate. For the native regression configuration use the following in place of the wrapper after verification.

```sh
git -c lfs.url=https://projects.blender.org/blender/blender.git/info/lfs lfs pull --include='tests/files/**'
git -C lib/macos_arm64 lfs pull --include='ktx/**,embree/**,meshoptimizer/**,draco/**,openimageio/bin/**'
python3 finalverse/verify_macos.py studio_verify
cmake -S . -B "$out/test-build" -G Ninja -C finalverse/studio_verify.cmake \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$out/test-install"
cmake --build "$out/test-build" --target install --parallel 4
ctest --test-dir "$out/test-build" --output-on-failure -R '^(guardedalloc|shader_tool|BLI|interface|blenloader|script_pyapi_idprop|blendfile_io|io_obj_import)$'
```

The verification profile adds native tests, CPU Cycles with Embree, FBX and OBJ support and the glTF Draco, meshoptimizer and KTX bridges. Leave PYTHON_EXECUTABLE unset so CMake installs the pinned helper. A host Python symlink can break subprocesses inside the bundle.

Use the [verification record](../../reports/upstream/PHASE-06-VERIFICATION.md) for exact test scope and additional compiler settings. To register a tested executable with an external host, use Python 3.13 and `finalverse/genesis_backend.py APP_PATH NEW_CONFIG_PATH`. Select the new trusted descriptor with FINALVERSE_STUDIO_CONFIG. The hash changes after a rebuild. A descriptor grants no publication permission. See [branding](S0-BRANDING.md) and the historical [S0 acceptance](S0-ACCEPTANCE.md) for earlier evidence.
