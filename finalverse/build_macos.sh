#!/bin/sh
# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu
studio_source=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
studio_build=${1:?Usage: build_macos.sh ABSOLUTE_BUILD_DIRECTORY ABSOLUTE_INSTALL_DIRECTORY}
studio_install=${2:?Absolute install directory required}
studio_profile=${3:-studio_s0}
case "$studio_build:$studio_install" in /*:/*) ;; *) echo 'Absolute output paths required' >&2; exit 2;; esac
case "$studio_profile" in
  studio_s0|studio_v1|studio_verify) python3 "$studio_source/finalverse/verify_macos.py" "$studio_profile" ;;
esac
cmake -S "$studio_source" -B "$studio_build" -G Ninja -C "$studio_source/finalverse/${studio_profile}.cmake" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$studio_install"
cmake --build "$studio_build" --target install --parallel "${STUDIO_BUILD_JOBS:-4}"
