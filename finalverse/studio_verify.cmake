# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
# Exercise Studio's native tests, interchange and CPU Cycles on Apple Silicon.
include("${CMAKE_CURRENT_LIST_DIR}/studio_v1.cmake")
foreach(feature GTESTS IO_WAVEFRONT_OBJ IO_FBX DRACO MESHOPTIMIZER KTX CYCLES EMBREE)
  set(WITH_${feature} ON CACHE BOOL "" FORCE)
endforeach()
set(WITH_CYCLES_OSL OFF CACHE BOOL "" FORCE)
set(WITH_CYCLES_DEVICE_METAL OFF CACHE BOOL "" FORCE)
set(CPACK_OVERRIDE_PACKAGENAME "finalverse-studio-verify" CACHE STRING "" FORCE)
