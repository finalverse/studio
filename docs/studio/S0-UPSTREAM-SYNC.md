# Upstream synchronization

Use the [current policy](UPSTREAM-SYNCHRONIZATION.md) and [merge procedure](UPSTREAM-INTEGRATION.md) for WishX. S0 originally tracked Blender directly. Its historical checks remain important for each new Studio revision.

- Exercise candidate refusals, source save and reopen, GLB export, visible rendering and the trusted Genesis adapter separately.
- Inspect the offline Asset Browser's first draw and F3 search, including nested layouts without a region. WishX now guards the immediate regionless callback path. Studio retains the separate first-draw layout guard.
- Review Python ABI, bundle and library pins, provider isolation and the exact executable hash.
- Compare results with the target Genesis and Infinity profiles before shipping. A successful Studio render cannot certify downstream materials or animation.
