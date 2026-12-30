# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise the monitor on disposable histories, including actual merge conflicts."""
import contextlib
from pathlib import Path
import tempfile
import unittest

from monitor import compare, git, resolve, summary


class MonitorTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(contextlib.chdir(directory.name))
        git("init", "-q", "-b", "studio")
        git("config", "user.name", "Studio test")
        git("config", "user.email", "test@example.invalid")
        git("config", "commit.gpgsign", "false")
        git("config", "core.hooksPath", "/dev/null")
        self.base = self.commit("base")
        self.track = {"last_integrated": self.base, "decisions": {}}
        git("branch", "wishx")

    def commit(self, text, path="shared"):
        Path(path).parent.mkdir(exist_ok=True, parents=True)
        Path(path).write_text(text + "\n")
        git("add", "--", path)
        git("commit", "-qm", text)
        return resolve("HEAD")

    def report(self):
        return compare("studio", "wishx", self.track)

    def test_synced_can_still_have_studio_delta(self):
        self.commit("branding", "finalverse/logo")
        result = self.report()
        self.assertFalse(result["review_needed"])
        self.assertEqual(result["studio_only"], 1)
        self.assertIn("finalverse/logo", result["net_delta"])

    def test_conflicts_override_decisions_and_leave_checkout_alone(self):
        self.commit("local")
        git("switch", "-q", "wishx")
        sha = self.commit("remote")
        self.track["decisions"][sha] = {"status": "excluded", "reason": "review"}
        result = self.report()
        self.assertEqual(result["conflicts"], ["shared"])
        self.assertFalse(result["merge_clean"])
        self.assertEqual(result["status_counts"], {"blocked": 1})
        self.assertEqual(git("status", "--porcelain"), "")

    def test_security_renames_gitlinks_and_dispositions(self):
        git("switch", "-q", "wishx")
        self.commit("Fix: malformed file", "source/blender/makesdna/parser")
        git("mv", "shared", "moved")
        git("commit", "-qm", "rename")
        git("update-index", "--add", "--cacheinfo", f"160000,{self.base},lib/test")
        git("commit", "-qm", "new pin")
        for status in ("superseded", "excluded"):
            sha = self.commit(status, "note\nfile")
            self.track["decisions"][sha] = {"status": status, "reason": "fixture"}
        git("commit", "--allow-empty", "-qm", "empty")
        result = self.report()
        self.assertEqual(result["upstream_only"], 6)
        self.assertEqual(result["status_counts"], dict(adaptation=1, pending=3, superseded=1, excluded=1))
        self.assertEqual(result["risks"]["deleted"], ["shared"])
        self.assertEqual(result["risks"]["submodule"], ["lib/test"])
        self.assertEqual(result["incoming"]["lib/test"]["gitlink_after"], self.base)
        self.assertIn("note\nfile", result["incoming"])
        self.assertIn("security subjects | 1", summary(result))

    def test_stale_and_unrelated_pins(self):
        git("switch", "-q", "wishx")
        new = self.commit("new")
        self.track["last_integrated"] = new
        with self.assertRaisesRegex(ValueError, "diverged"):
            self.report()
        git("switch", "-q", "studio")
        git("merge", "--ff-only", "wishx")
        self.track["last_integrated"] = self.base
        self.assertTrue(self.report()["pin_stale"])

    def test_reject_unexplained_decision(self):
        self.track["decisions"][self.base] = {"status": "excluded", "reason": ""}
        with self.assertRaises(ValueError):
            self.report()
