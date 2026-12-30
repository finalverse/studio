# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts/modules"))
from finalverse_creation.protocol import CreationError, digest
from finalverse_creation.review import proposal_review


class ProposalReviewTests(unittest.TestCase):
    def setUp(self):
        self.target = "00000000-0000-4000-8000-000000000001"
        self.plan = {"schema_version": "finalverse.creation/v1", "summary": "Test", "operations": [
            {"op": "object.create", "ref": "@base", "name": "Base", "primitive": "cube"},
            {"op": "object.transform", "target": self.target, "location": [1, 2, 3]},
            {"op": "object.transform", "target": "@base", "location": [0, 0, 1]},
            {"op": "scene.render", "path": "preview.png", "width": 100, "height": 100, "samples": 2},
            {"op": "asset.export", "path": "local.fvasset"}]}
        self.envelope = {"plan": self.plan, "scene_id": self.target, "base_revision": "b" * 64}

    def job(self):
        return dict(self.envelope, digest=digest(self.envelope), approval={"session": "private"})

    def test_review_is_read_only_and_bound_to_the_envelope(self):
        for version in ("v1", "v2"):
            self.plan["schema_version"] = "finalverse.creation/" + version
            job = self.job()
            snapshot = copy.deepcopy(job)
            review = proposal_review(job)
            self.assertEqual(job, snapshot)
            self.assertEqual(review, proposal_review(job))
            self.assertEqual(review["digest"], job["digest"])
            self.assertEqual(review["new_references"], ["@base"])
            self.assertEqual(review["existing_references"], [self.target])
            self.assertEqual(review["render_steps"], [4])
            self.assertEqual([o["path"] for o in review["declared_outputs"]], ["preview.png", "local.fvasset"])
            self.assertFalse(review["publication_authorized"])
            self.assertNotIn("approval", review)

    def test_changed_revision_or_plan_is_refused(self):
        job = self.job()
        with self.assertRaises(CreationError):
            proposal_review(dict(job, base_revision="c" * 64))
        self.plan["operations"].pop()
        with self.assertRaises(CreationError):
            proposal_review(job)

    def test_unsupported_command_is_never_described_as_valid(self):
        self.plan["operations"].append({"op": "publish"})
        with self.assertRaises(CreationError):
            proposal_review(self.job())
