# Compatibility and migrations

The [tracked source](../../tools/upstream/tracking.json) identifies the exact WishX revision. It is Blender 5.4.0 alpha, with file subversion 20, up from 6 at the previous base. Blender retains ownership of file constants, serialized DNA/RNA, format migrations, Python names and technical identifiers. Work on copies of older projects and keep the originals. Reopening a project and writing a new copy does not guarantee older applications can read that copy.

| Surface | Development profile and checks |
| --- | --- |
| Python | The macOS host and worker expect the bundled 5.4 resources and Python 3.13. Check both paths, provider subprocesses and the MCP host on each version bump. |
| Blender files | Use native loading, inspection and resave. Verify parent references, authoring IDs, receipts and missing-dependency handling. |
| glTF and GLB | Export the source and binary together. Verify hashes and reimport geometry. Review visibility, skinning, animation and node mappings when the glTF add-on changes. |
| OBJ and FBX | Enable the CMake import options explicitly in lite-derived profiles. Native FBX import does not establish FBX export compatibility. |
| USD, Alembic, video and Cycles | S0 and V1 disable these options by default. The verification profile adds CPU Cycles. USD, Alembic and video need separate profiles, dependencies and test data. |
| Graphics | Eevee and Metal are the local rendering path. Vulkan, HIP, CUDA, OptiX and other devices require their own tests. |
| Platforms | macOS arm64 retains its pin. Both Linux gitlinks changed with the allocator transition. Windows pins are unchanged. Test each release target separately. |

The Studio candidate schema remains v1. The authoring bridge accepts bounded creation v1 and v2 plans. New review metadata is additive. Do not change contract versions to match a Blender subversion. A new executable needs a new trusted backend hash before external use. See [actual verification](../../reports/upstream/PHASE-06-VERIFICATION.md) before inferring support from a build option.
