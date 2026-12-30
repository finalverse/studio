#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the Apple development profiles before CMake can link an LFS pointer."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LIB = Path("lib/macos_arm64")
RUNTIME = ("release/", "assets/", "scripts/startup/bl_app_templates_system/")
LIBRARIES = ("abseil/", "brotli/", "epoxy/", "fmt/", "freetype/", "fribidi/", "harfbuzz/",
             "imath/", "jpeg/", "opencolorio/", "openexr/", "openimageio/lib/", "openjph/",
             "png/", "python/", "tbb/", "thorvg/", "zstd/")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def verify(root, entries):
    bad = []
    count = 0
    for entry in entries:
        path = root / entry["name"]
        count += 1
        if not path.is_file() or path.stat().st_size != entry["size"]:
            bad.append(entry["name"])
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["oid"]:
            bad.append(entry["name"])
    if not count:
        raise ValueError("No LFS metadata available for " + str(root))
    if bad:
        raise ValueError(f"{len(bad)} missing, unexpanded or mismatched LFS objects in {root}: " +
                         ", ".join(bad[:6]) + ". See docs/studio/S0-BUILD.md")
    return count


def check(profile):
    expected = git(ROOT, "rev-parse", "HEAD:" + LIB.as_posix())
    if not (ROOT / LIB / ".git").exists() or git(ROOT / LIB, "rev-parse", "HEAD") != expected:
        raise ValueError("Initialize the pinned lib/macos_arm64 submodule at " + expected)
    for root, prefixes in ((ROOT, RUNTIME), (ROOT / LIB, LIBRARIES)):
        if root != ROOT and profile in {"studio_v1", "studio_verify"}:
            prefixes += ("opensubdiv/",)
        if root != ROOT and profile == "studio_verify":
            prefixes += ("ktx/", "embree/", "draco/", "meshoptimizer/", "openimageio/bin/")
        entries = json.loads(git(root, "lfs", "ls-files", "--json", "HEAD"))["files"]
        count = verify(root, (item for item in entries if item["name"].startswith(prefixes)
                              and "/site-packages/pxr/" not in item["name"]
                              and "/site-packages/MaterialX/" not in item["name"]))
        print(f"Verified {count} development LFS inputs in {root}")


if __name__ == "__main__":
    try:
        check(sys.argv[1] if len(sys.argv) > 1 else "studio_s0")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
