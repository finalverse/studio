# Synthetic performance bridge

This narrow authoring adapter handles locally generated Connect master files in a trusted worker. It does not accept arbitrary uploads or change the Studio automation limits. No master authorizes physical use. Use the host’s separate, reviewed physical proxy.

1. Keep an independently pinned original GLB and verify its digest with `inspect_master(path, expected)` before import. The first version expects synthetic Connect data, a translation-only rest hierarchy, 88 named bones, both weight sets, a single mesh with five controls and embedded material data. The adapter checks the inverse bind transforms against the hierarchy.
2. Import in an isolated worker and call `check_import(record, rig, mesh)` before authoring. Retain the original. Avoid topology edits and operations that remap seams. Use `elbow` only for a two-link visual reach estimate with a bend-plane guide.
3. Export the selected armature and its bound mesh to GLB with scene animation, all influences, eight weights per vertex and morph animation enabled. Call `restore_tracks(original, expected, studio_bytes)` on the result. It verifies the vertex order using the unique UV coordinates and positional tolerance, remaps the two original sets by exact joint name and joins disjoint body and facial tracks. It rejects changed seams, conflicting tracks and missing joints. It assumes a common timeline for the two tracks.
4. Keep the candidate private. Reload in a new scene, compare animated vertex positions, face controls and joint origins over time, and inspect skin and contact visually. Failures require attention before a performance can be used. The output is not a collision asset or optimized population model.

Run `python3 -IB finalverse/tests/test_performance_bridge.py` for the asset-free tests.
