# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Read Git objects only. Do not check out, import or execute the incoming tree."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess

TRACKING = Path(__file__).with_name("tracking.json")
SECURITY = re.compile(
    r"security|vulnerab|CVE-\d|out.of.bounds|use.after.free|buffer overflow|"
    r"malformed|double free|heap overflow|path traversal", re.I)
BREAKING = re.compile(r"breaking|deprecat|remov.*api|versioning|bump minimum", re.I)
RISKS = {
    "dependency": r"^([.]gitmodules$|lib/|extern/|build_files/|CMakeLists[.]txt$)",
    "license": r"(?i)(license|copyright|copying|authors|notice)",
    "architecture": r"^(source/(creator/|blender/(blenkernel|blenloader|makesdna|makesrna|python|windowmanager)/)|intern/ghost/)",
    "automation": r"^([.]github/|[.]gitattributes$|tools/upstream/)",
    "product": r"^(finalverse/|docs/studio/|scripts/.*finalverse|release/darwin/)",
}


def run(*args, codes=(0,)):
    result = subprocess.run(["git", *args], stdout=subprocess.PIPE, check=False)
    if result.returncode not in codes:
        raise RuntimeError(f"git {args[0]} failed ({result.returncode})")
    return result.returncode, result.stdout.decode("utf-8", "replace")


def git(*args):
    return run(*args)[1].rstrip("\n")


def resolve(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")


def changes(old, new):
    raw = git("diff", "--no-ext-diff", "--no-renames", "--raw", "--no-abbrev", "-z", old, new)
    fields = iter(raw.rstrip("\0").split("\0") if raw else [])
    result = {}
    for header in fields:
        old_mode, mode, before, after, status = header[1:].split()
        item = {"change": status}
        if "160000" in (old_mode, mode):
            item.update(gitlink_before=before, gitlink_after=after)
        result[next(fields)] = item
    return result


def history(base, tip):
    raw = git("log", "--diff-merges=first-parent", "--format=%x00%H%x00%s", "-z",
              "--name-only", "--no-renames", base + ".." + tip)
    # The explicit leading NUL distinguishes record boundaries from filenames,
    # including names containing newlines and commits with no changed paths.
    records = re.split(r"(?:^|\x00)\x00([0-9a-f]{40})\x00", raw)
    for sha, record in zip(records[1::2], records[2::2], strict=True):
        subject, _, paths = record.partition("\0")
        names = paths.removeprefix("\n").removesuffix("\0")
        yield sha, subject, names.split("\0") if names else []


def compare(studio, upstream, tracking):
    left, right = resolve(studio), resolve(upstream)
    base = git("merge-base", left, right)
    pin = tracking["last_integrated"]
    if not re.fullmatch("[0-9a-f]{40}", pin) or resolve(pin) != pin:
        raise ValueError("Invalid tracking pin")
    for tip in (left, right):
        if run("merge-base", "--is-ancestor", pin, tip, codes=(0, 1))[0]:
            raise ValueError("Tracked upstream history diverged. Review both refs before proceeding.")
    local, incoming = changes(base, left), changes(base, right)
    shared = local.keys() & incoming.keys()
    rc, preview = run("merge-tree", "--write-tree", "--name-only", "-z", left, right, codes=(0, 1))
    conflicts = set(preview.split("\0\0", 1)[0].split("\0")[1:]) - {""} if rc else set()
    risks = {name: sorted(path for path in incoming if re.search(pattern, path))
             for name, pattern in RISKS.items()}
    risks["shared"] = sorted(shared)
    risks["deleted"] = sorted(p for p, info in incoming.items() if info["change"] == "D")
    risks["submodule"] = sorted(p for p, info in incoming.items() if "gitlink_after" in info)
    decisions = tracking["decisions"]
    for key, item in decisions.items():
        if (not re.fullmatch("[0-9a-f]{40}", key)
                or item["status"] not in {"excluded", "superseded", "adaptation", "blocked"}
                or not item["reason"].strip()):
            raise ValueError("A decision needs a full SHA, supported status and rationale")
    commits = []
    for sha, subject, paths in history(left, right):
        touched = set(paths)
        risk = [label for label, regex in (("security", SECURITY), ("breaking", BREAKING))
                if regex.search(subject)]
        if touched & shared:
            risk.append("shared")
        state = "adaptation" if risk else "pending"
        decision = decisions.get(sha, {})
        state = decision.get("status", state)
        if touched & conflicts:
            state = "blocked"
        commits.append({"sha": sha, "subject": subject, "status": state, "flags": risk,
                        "reason": decision.get("reason")})
    ahead, behind = map(int, git("rev-list", "--left-right", "--count", left + "..." + right).split())
    if len(commits) != behind:
        raise ValueError("Commit ledger does not reconcile")
    counts = Counter(c["status"] for c in commits)
    # An exclusion is review metadata, never a mechanism for dropping history.
    return dict(studio=left, wishx=right, base=base, last_integrated=pin, pin_stale=base != pin,
                studio_only=ahead, upstream_only=behind, status_counts=dict(counts), commits=commits,
                incoming=incoming, studio_paths=sorted(local), net_delta=changes(left, right),
                risks=risks, conflicts=sorted(conflicts), merge_clean=not rc,
                review_needed=bool(behind or base != pin))


def summary(report):
    lines = ["## WishX review", "", f"Studio `{report['studio']}`", f"WishX `{report['wishx']}`",
             f"Base `{report['base']}`", f"Last recorded integration `{report['last_integrated']}`",
             "", f"Studio-only commits {report['studio_only']} · WishX-only commits {report['upstream_only']}",
             f"Incoming paths {len(report['incoming'])} · Net differing paths {len(report['net_delta'])}",
             f"Merge conflicts {len(report['conflicts'])} · Stale pin {report['pin_stale']}", "",
             "| Review area | Count |", "| --- | ---: |"]
    for name, paths in report["risks"].items():
        lines.append(f"| {name} | {len(paths)} |")
    for flag in ("security", "breaking"):
        lines.append(f"| {flag} subjects | {sum(flag in c['flags'] for c in report['commits'])} |")
    for name, count in sorted(report["status_counts"].items()):
        lines.append(f"| {name} commits | {count} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--studio", default="origin/main")
    parser.add_argument("--upstream", default="wishx/main")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.studio, args.upstream, json.loads(TRACKING.read_text()))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    (args.out / "summary.md").write_text(summary(result))
    print(summary(result))


if __name__ == "__main__":
    main()
