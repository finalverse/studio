# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Blender enumerates modules during startup checks. Importing a worker must be inert."""
from pathlib import Path
import subprocess
import sys
import unittest


class WorkerImports(unittest.TestCase):
    def test_import_has_no_cli_or_resource_side_effects(self):
        modules = Path(__file__).resolve().parents[2] / "scripts/modules"
        code = """
import resource, signal, sys
sys.path.insert(0, sys.argv.pop())
paths = list(sys.path)
limits = [resource.RLIMIT_CPU, resource.RLIMIT_FSIZE, resource.RLIMIT_NOFILE]
before = [resource.getrlimit(k) for k in limits]
from finalverse_creation import provider_entry, mcp_entry, render_worker, supervisor
from finalverse_fwd import render_worker as fwd_worker
assert sys.path == paths
assert [resource.getrlimit(k) for k in limits] == before
assert signal.alarm(0) == 0
"""
        subprocess.run([sys.executable, "-I", "-c", code, str(modules)], check=True, timeout=20)
