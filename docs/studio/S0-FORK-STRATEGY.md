# Maintained fork strategy

Studio's main branch retains the product history and follows qwy16/wishx main for Blender-derived changes. The current pin lives in [tracking.json](../../tools/upstream/tracking.json). The [integration procedure](UPSTREAM-INTEGRATION.md) and [monitoring policy](UPSTREAM-SYNCHRONIZATION.md) supersede the original manual S0 process.

Preserve Blender target names, technical type identifiers, operators, Python APIs and file-version semantics. Keep product-facing branding in finalverse/branding, the application metadata and the small [patch inventory](patch-inventory.json). Preserve isolated authoring, inspection and interoperability packages. Keep development configurations separate from upstream release presets. Review original artwork provenance and Git attributes with every packaging change.

S0 started at 0f5a1ae067d9785d2c106a887c94a0c96c3239a4 with macOS library 3cc5e2a51c1f8d839b8fcdcd3ef3552950b37da5. Its historical checkout needed index and pointer restoration. New clones should follow the [current build guide](S0-BUILD.md). Fetch missing Blender objects from the official store without committing build output. The [upstream introduction](UPSTREAM-README.md) retains Blender's README below the Studio provenance note.

Retain all upstream notices, applicable GPL source and third-party attribution. Review every distributed profile separately, including licenses for bundled libraries. The independent Finalverse brand carries no Blender Foundation endorsement.
