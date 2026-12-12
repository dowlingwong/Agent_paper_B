#!/usr/bin/env python3
"""Real-shape, values-free dry run of the P0 release path.

The script clones the current clean implementation commit into a preserved
local directory, adds a *simulated* review-only binding and signed copy, then
adds the supersession and both test-release rows to local refs only.  It calls
the real release-row, prerequisite and sealed-proof checkers for T0 and T1.
It never calls release(), opens a partition, pushes, or reads a label value.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DRAFT = "docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md"
SIGNED = "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md"
A4_RECORD = "docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md"
A4_RECORD_SHA = "2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63"
A4_AMENDMENT = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md"
A4_AMENDMENT_SHA = "139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9"


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def commit(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "-c", "user.name=release-path-dry-run", "-c", "user.email=dry-run@invalid",
        "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD")


def install_no_partition_guard() -> list[str]:
    attempted: list[str] = []

    def guard(event, args):
        if event != "open" or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(args[0]))
        protected = path.name in {
            "proposals.jsonl", "label_block.jsonl", "evaluation_block.jsonl",
            "label_block.traindev.jsonl", "label_block.test.jsonl", "evaluation_block.all.jsonl",
        } or any(part.casefold() == "r1_sealed" for part in path.parts)
        if protected:
            attempted.append(str(path))
            raise RuntimeError(f"dry-run partition access refused: {path}")

    sys.addaudithook(guard)
    return attempted


def inside(clone: Path, implementation: str, draft_commit: str) -> dict:
    from r1.c3 import a4_freeze as AF
    from r1.c3 import p3_split
    from r1.c3 import release as R
    from r1.c3 import release_prerequisites as RP

    attempted = install_no_partition_guard()
    draft = git(clone, "show", f"{draft_commit}:{DRAFT}")
    subprocess.check_call(["git", "-C", str(clone), "checkout", "--quiet", "--detach", implementation])
    if git(clone, "rev-parse", "HEAD") != implementation:
        raise RuntimeError("dry-run clone is not at the requested implementation commit")

    review_path = "docs/r1/reviews/RELEASE_PATH_REAL_SHAPE_DRY_RUN_BINDING.md"
    binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", "code_commit": implementation}
    (clone / review_path).write_text(
        "# Simulated review-only binding for the real-shape dry run\n\n"
        "This file is not an independent review and has no publication authority.\n\n"
        "```json\n" + json.dumps(binding, indent=1, sort_keys=True) + "\n```\n\n"
        f"FINAL VERDICT: ACCEPTED @ simulated dry-run binding for {implementation}\n"
    )
    review_commit = commit(clone, "dry-run simulated review-only binding")

    draft = re.sub(r"^implementation_commit: .*$", f"implementation_commit: {implementation}", draft, flags=re.M)
    draft = re.sub(r"^code_review_commit: .*$", f"code_review_commit: {review_commit}", draft, flags=re.M)
    draft = re.sub(r"^signed_by: .*$", "signed_by: DRY-RUN ONLY - NOT AN AUTHORIZATION", draft, flags=re.M)
    draft = re.sub(r"^frozen_utc: .*$", "frozen_utc: 2026-12-12T00:00:00Z", draft, flags=re.M)
    draft = "\n".join(line for line in draft.splitlines()
                      if "**Unsigned.**" not in line and "approved: false" not in line) + "\n"
    (clone / SIGNED).parent.mkdir(parents=True, exist_ok=True)
    (clone / SIGNED).write_text(draft)
    signed_sha = sha((clone / SIGNED).read_bytes())
    signed_commit = commit(clone, "dry-run simulated signed supersession copy")

    plan_path = clone / "docs/r1/PLAN.md"
    plan = plan_path.read_text()
    section = ("### 12 December 2026 (author) - local real-shape dry run, not published\n\n"
               "| ID | Decision |\n|---|---|\n"
               f"| {AF.SUPERSESSION_ROW} | {AF.supersession_row_text(SIGNED, signed_sha, implementation)} |\n\n")
    if "## 11. Relation to Paper A" not in plan:
        raise RuntimeError("cannot locate the end of PLAN section 10")
    plan_path.write_text(plan.replace("## 11. Relation to Paper A", section + "## 11. Relation to Paper A", 1))
    supersession_row_commit = commit(clone, "dry-run simulated supersession PLAN row")

    tail_sha = sha(R._committed(R.G5_TAILS_AMENDMENT_PATH, clone))
    row_kwargs = {
        "prereg": sha(R._committed(R.PREREG_PATH, clone)),
        "split": p3_split.P3_SPLIT_V2_SHA256,
        "commit": implementation,
        "arms_path": AF.PRIMARY_RECORD_PATH,
        "arms": AF.PRIMARY_RECORD_SHA256,
        "tail_amendment": tail_sha,
        "a4_path": A4_RECORD,
        "a4": A4_RECORD_SHA,
        "a4_amendment_path": A4_AMENDMENT,
        "a4_amendment": A4_AMENDMENT_SHA,
        "supersession_path": SIGNED,
        "supersession": signed_sha,
    }
    rows = "".join(f"| {R.ROWS[(tier, 'test')]} | {R.row_text(tier, 'test', **row_kwargs)} |\n"
                   for tier in ("T0", "T1"))
    plan_path = clone / "docs/r1/PLAN.md"
    plan = plan_path.read_text()
    marker = f"| {AF.SUPERSESSION_ROW} | {AF.supersession_row_text(SIGNED, signed_sha, implementation)} |\n"
    if plan.count(marker) != 1:
        raise RuntimeError("cannot uniquely locate the simulated supersession row")
    plan_path.write_text(plan.replace(marker, marker + rows, 1))
    test_row_commit = commit(clone, "dry-run simulated T0 and T1 test-release rows")
    git(clone, "update-ref", "refs/remotes/origin/main", test_row_commit)

    results = {}
    for tier in ("T0", "T1"):
        row = R.release_row(tier, "test", writing=True, root=clone)
        proof = RP.check_prerequisites(tier, row, root=clone)
        RP.check_prerequisite_proof(tier, row, proof, root=clone, release_commit=test_row_commit)
        if not R.test_released(tier, root=clone):
            raise RuntimeError(f"{tier} test_released remained false after all checks passed")
        results[tier] = {
            "row_id": row["row_id"],
            "decision_sha256": row["decision_sha256"],
            "prerequisites": "PASS",
            "sealed_proof": "PASS",
            "test_released": True,
            "a4_status": proof["a4"]["status"],
            "unit5_chain_status": proof["unit5_chain_check"]["status"],
        }
    if attempted:
        raise RuntimeError(f"protected partition access was attempted: {attempted}")
    return {
        "implementation_commit": implementation,
        "draft_commit": draft_commit,
        "review_only_commit": review_commit,
        "signed_copy_commit": signed_commit,
        "signed_copy_sha256": signed_sha,
        "supersession_row_commit": supersession_row_commit,
        "test_row_commit": test_row_commit,
        "tiers": results,
        "protected_partition_accesses": attempted,
        "note": "Simulated local refs only; no push, release, label or evaluation read.",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inside", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--implementation", help=argparse.SUPPRESS)
    parser.add_argument("--draft-commit", help=argparse.SUPPRESS)
    parser.add_argument("--output-root", type=Path, default=Path.cwd() / ".scratch" / "release-path-real-shape")
    args = parser.parse_args(argv)
    if args.inside is not None:
        print(json.dumps(inside(args.inside.resolve(), args.implementation, args.draft_commit), indent=1, sort_keys=True))
        return 0

    repo = Path(__file__).resolve().parents[1]
    head = git(repo, "rev-parse", "HEAD")
    implementation = args.implementation or head
    draft_commit = args.draft_commit or head
    if git(repo, "status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("the implementation checkout has tracked changes; commit them before the dry run")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = args.output_root.resolve() / stamp
    output.mkdir(parents=True, exist_ok=False)
    clone = output / "repo"
    subprocess.check_call(["git", "clone", "--quiet", "--shared", "--no-checkout", str(repo), str(clone)])
    subprocess.check_call(["git", "-C", str(clone), "checkout", "--quiet", "--detach", draft_commit])
    subprocess.check_call(["git", "-C", str(clone), "remote", "set-url", "origin",
                           str(output / "NONEXISTENT_REMOTE")])
    env = dict(os.environ)
    env["PYTHONPATH"] = str(clone)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run([sys.executable, str(clone / "tools" / Path(__file__).name),
                                "--inside", str(clone), "--implementation", implementation,
                                "--draft-commit", draft_commit],
                               cwd=clone, env=env, text=True, capture_output=True)
    (output / "stdout.log").write_text(completed.stdout)
    (output / "stderr.log").write_text(completed.stderr)
    if completed.returncode != 0:
        print(completed.stdout)
        print(completed.stderr, file=sys.stderr)
        raise RuntimeError(f"real-shape dry run failed; scene preserved at {output}")
    result = json.loads(completed.stdout)
    (output / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"scene": str(output), **result}, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
