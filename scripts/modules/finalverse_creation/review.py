# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Local, deterministic review of declared plan effects. Never imports bpy or calls a model."""
from .protocol import CreationError, REF_FIELDS, RENDER_OPS, digest, validate


def proposal_review(job):
    """Summarize the same envelope the host verifies before applying any step."""
    plan = validate(job["plan"])
    envelope = {key: job[key] for key in ("plan", "scene_id", "base_revision")}
    if digest(envelope) != job["digest"]:
        raise CreationError("Proposal digest changed")
    existing = set()
    created = []
    outputs = []
    renders = []
    for index, operation in enumerate(plan["operations"], start=1):
        if "ref" in operation:
            created.append(operation["ref"])
        references = [operation.get(field) for field in REF_FIELDS] + operation.get("clips", [])
        existing.update(ref for ref in references if isinstance(ref, str) and not ref.startswith("@"))
        if "path" in operation:
            outputs.append({"step": index, "op": operation["op"], "path": operation["path"]})
        if operation["op"] in RENDER_OPS:
            renders.append(index)
    return {
        "schema_version": "finalverse.proposal-review/v1",
        "digest": job["digest"],
        "scene_id": job["scene_id"],
        "base_revision": job["base_revision"],
        "operation_count": len(plan["operations"]),
        "new_references": created,
        "existing_references": sorted(existing),
        "declared_outputs": outputs,
        "render_steps": renders,
        "publication_authorized": False,
    }
