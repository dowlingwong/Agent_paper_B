#!/usr/bin/env python3
"""Shared Paper B worktree budget. Inventory is read-only. Only --add creates a checkout."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import subprocess as sp
import sys

WARNING = 24
LIMIT = 32
RESERVED = {"review", "evidence", "recovery", "worker-home"}


def git(*args, cwd=None):
    return sp.check_output(
        ["git", "--no-optional-locks", "--no-replace-objects", "-c", "core.fsmonitor=false", *args],
        cwd=cwd, text=True, errors="surrogateescape"
    ).rstrip("\n")


def entries():
    blocks = git("worktree", "list", "--porcelain", "-z").strip("\0").split("\0\0")
    return [dict((s.partition(" ")[0], s.partition(" ")[2]) for s in block.split("\0"))
            for block in blocks if block]


def snapshot():
    rows = entries()
    n = len(rows)
    return dict(total=n, detached=sum("detached" in r for r in rows),
                attached=sum("branch" in r for r in rows), locked=sum("locked" in r for r in rows),
                prunable=sum("prunable" in r for r in rows), warning=WARNING, limit=LIMIT,
                over_by=max(0, n - LIMIT), state="full" if n >= LIMIT else
                "reserve-only" if n >= WARNING else "normal")


def check_reuse(path):
    """Check Git state only. The owner must independently release the slot and confirm no live users."""
    path = Path(path).resolve(strict=True)
    rows = entries()
    by_path = {Path(r["worktree"]).resolve(): r for r in rows}
    row = by_path.get(path)
    if (not row or row is rows[0] or "detached" not in row or "locked" in row or "prunable" in row
            or any(path in p.parents for p in by_path) or not (path / ".git").is_file()):
        raise ValueError("Not a detached, unlocked, registered leaf worktree.")
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")).resolve()
    meta = Path(git("rev-parse", "--absolute-git-dir", cwd=path)).resolve()
    if (meta.parent != common / "worktrees" or path != Path(git("rev-parse", "--show-toplevel", cwd=path)).resolve()
            or any((meta / f).exists() for f in ("index.lock", "HEAD.lock", "MERGE_HEAD", "CHERRY_PICK_HEAD",
                                                  "REVERT_HEAD", "BISECT_LOG", "rebase-apply", "rebase-merge",
                                                  "sequencer", "locked"))):
        raise ValueError("Checkout identity or Git operation needs review.")
    if git("status", "--porcelain=v1", "--untracked-files=all", "--ignored=matching",
           "--ignore-submodules=none", "-z", cwd=path):
        raise ValueError("Tracked, untracked or ignored files need preservation.")
    if any(s and (s[0].islower() or s.startswith("S ")) for s in
           git("ls-files", "-v", "-z", cwd=path).split("\0")):
        raise ValueError("Sparse or assume-unchanged entries need review.")
    for entry in git("ls-files", "--stage", "-z", cwd=path).split("\0"):
        if entry.startswith("160000 "):
            sub = path / entry.partition("\t")[2]
            if sub.is_symlink() or (sub.exists() and (not sub.is_dir() or any(sub.iterdir()))):
                raise ValueError("Populated submodule needs review.")
    sha = row["HEAD"]
    if not git("for-each-ref", "--count=1", "--contains", sha, "--format=%(refname)", "refs/remotes/origin/"):
        raise ValueError("No fetched origin history contains this tip.")
    if git("rev-parse", "HEAD", cwd=path) != sha or git("branch", "--show-current", cwd=path):
        raise ValueError("Checkout changed during inspection.")
    return dict(path=str(path), head=sha, git_checks="passed", owner_release_required=True)


def admit(purpose):
    count = len(entries())
    if count >= LIMIT or (count >= WARNING and purpose not in RESERVED):
        raise ValueError(f"{count} worktrees registered. Reuse an owner-released slot or report the blocker.")


def add(path, base, purpose):
    if not re.fullmatch("[0-9a-f]{40}", base) or git("cat-file", "-t", base) != "commit":
        raise ValueError("Use the full approved commit SHA.")
    admit(purpose)
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    with (common / "paperb-worktree-budget.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        admit(purpose)
        if path.exists() or path.is_symlink():
            raise ValueError("Destination must be new.")
        target = path.absolute()
        git("worktree", "add", "--detach", str(target), base)
        if git("rev-parse", "HEAD", cwd=target) != base or git("branch", "--show-current", cwd=target):
            raise ValueError("New checkout failed validation. Preserve and inspect it.")
        return dict(**snapshot(), created=str(target), purpose=purpose, head=base)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--add", type=Path)
    mode.add_argument("--check-reuse", type=Path)
    parser.add_argument("--base")
    parser.add_argument("--purpose", choices=["routine", *sorted(RESERVED)])
    args = parser.parse_args()
    if args.add:
        if not args.base:
            parser.error("--add requires --base")
        result = add(args.add, args.base, args.purpose or "routine")
    elif args.base or args.purpose:
        parser.error("--base and --purpose require --add")
    else:
        result = check_reuse(args.check_reuse) if args.check_reuse else snapshot()
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sp.CalledProcessError) as exc:
        sys.exit(f"Worktree check refused. {exc}")
