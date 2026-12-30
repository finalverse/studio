# Merge and conflict resolution

The two-parent integration commit is `e39d53d41e3993c9d55172394468c769fbb2f3b9`. The index matched the dry-run tree before manual review. No text conflict or unmerged entry occurred. The nine shared paths nevertheless required semantic review.

| Class | Surface | Treatment |
| --- | --- | --- |
| A | Upstream native, Python, data, tools and tests | Carry the upstream tree outside the product delta. Keep upstream reference output byte-for-byte, including its trailing spaces. |
| B | Studio-specific packages, assets, build profiles and historical reports | The dry merge retained all 442 paths. After deduplicating one guard, 441 paths differ from WishX at the merge. |
| C | GHOST_SystemCocoa.mm, space_topbar.py | Retain brand labels while taking Cocoa key input, recovery icons and workspace-menu changes. |
| C | BKE_blender_version.h | Preserve application name and attribution macros. Use file subversion 20 and the unchanged 5.4 alpha identifier. |
| C | wm_event_system.cc, wm_window.cc | Keep the Studio file window and title. Accept cursor overlay, notification and IME session changes. |
| C | render_view.cc, wm_splash_screen.cc, creator_args.cc | Keep display names, About attribution and CLI identity. Use upstream scene-specific Render Viewer, splash and argument handling. |
| D | interface.cc | WishX 5ac9a169dd1 checks the region before immediate post-layout dispatch. The deferred panel path iterates a known region's UI blocks. Both paths retain the search-only exclusion. The old local inner guard would run after a new non-null assertion. Use the upstream implementation. |
| D | Apple test installation | CMake initially generated CTest entries for Blender.app. Bind test executable, data directory, library environment, Xcode ID and installer to Studio product metadata. Keep the upstream template source directory and document type. |
| E | file_banner.cc and removals | Keep the independent first-draw null-layout guard. No Finalverse callers use the removed thread-pool, untyped realloc or NanoSVG APIs. Retain upstream ThorVG conversion. |
| F | Libraries and assets | Adopt Linux arm64 bfd65dc88cf and x64 e17fb2bd5f8. Keep macOS and Windows pins, upstream LFS pointers and vendor notices. No compiled outputs were added. |

The 54-commit Studio history includes later provider, typed execution, Foundry, FWD and avatar work beyond the original S0 README. The documentation now distinguishes that code from future integrations. Neither provider access nor candidate generation constitutes approval to publish.
