# Finalverse Studio

**AI-Native 3D Creation, Animation, and World Authoring Environment**

Finalverse Studio is an independently branded fork of Blender for authoring Finalverse assets. This development line tracks [WishX](https://github.com/qwy16/wishx) on Blender 5.4 alpha. It retains the native editor, Python API and editable `.blend` projects. The [integration record](reports/upstream/FINAL-REPORT.md) identifies the tested revision and profile.

In the **Finalverse AI Studio** workspace, open **Finalverse** in the 3D View sidebar. Inspect a scene to assign object IDs, edit the project, then export an editable source and GLB candidate into a new directory. Existing candidates are protected against overwrite.

The S0 workflow needs no model. Later milestones add optional provider connections, bounded v1/v2 creation plans, preview evaluation and a separate MCP adapter. A proposal identifies the scene revision, declared outputs and operations. Only the Studio host can approve it. The [architecture guide](docs/studio/FINALVERSE-ARCHITECTURE.md) distinguishes these capabilities from future integrations.

Studio creates assets. Genesis validates candidates and governs publication. Civilization OS operates persistent residents and worlds. Infinity renders published results. Export grants no identity, world access or publication permission.

## Start here

- [Build on Apple Silicon](docs/studio/S0-BUILD.md) and [check compatibility](docs/studio/UPSTREAM-COMPATIBILITY.md)
- [Authoring and acceptance records](docs/studio/README.md), [provider setup](docs/studio/S1-PROVIDER-ARCHITECTURE.md) and [MCP setup](docs/studio/S1-MCP.md)
- [Asset inspection](finalverse/asset_intelligence/README.md), [avatar studies](finalverse/docs/MY-AVATAR.md) and [stock summaries](finalverse/stock_inspector/README.md)
- [Integrate upstream changes](docs/studio/UPSTREAM-INTEGRATION.md) and [review the daily monitor](docs/studio/UPSTREAM-SYNCHRONIZATION.md)

Use `GIT_LFS_SKIP_SMUDGE=1` when cloning from GitHub. The [build instructions](docs/studio/S0-BUILD.md) explain how to retrieve the pinned Blender assets.

## Attribution

Based on [Blender](docs/studio/UPSTREAM-README.md) by the Blender Authors. Retain [COPYING](COPYING), [AUTHORS](AUTHORS), the [GPL](doc/license/GPL-license.txt), [third-party notices](release/license/license.md) and individual source notices. Finalverse Studio does not imply Blender Foundation endorsement. See the official [license](https://www.blender.org/about/license/) and [trademark policy](https://www.blender.org/about/trademark-policy/).
