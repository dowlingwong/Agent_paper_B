#!/usr/bin/env python3
"""Count Paper B local heads. Only the current coordinator can collect accepted temporary names."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

LIMIT = 20
QUEUE = "coord/coordinator"
DESTINATIONS = {"main", QUEUE, "coord/local", "coord/compute", "coord/writer"}
LEDGER = "reports/local-branch-acceptance.tsv"
ARCHIVE = "refs/archive/paperb-accepted"
TEMP = re.compile(r"(?:(?:compute|coord|local|review|writer|design|coord-compute|coord-local|coord-writer)"
                  r"(?:-report|-round(?:-close)?)?-20[0-9]{6}-[A-Za-z0-9_.-]+"
                  r"|tmp/(?:compute|coordinator|local|review|writer|design)/[A-Za-z0-9_.-]+)")


def git(*args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        text=True, errors="surrogateescape"
    ).rstrip("\n")


def refs(prefix):
    lines = git("for-each-ref", "--format=%(refname)%09%(objectname)%09%(symref)", prefix)
    return {name[len(prefix):]: (sha, symbolic)
            for name, sha, symbolic in (row.split("\t") for row in lines.splitlines())}


def receipts(q):
    if not git("ls-tree", "--name-only", q, "--", LEDGER):
        return {}
    rows = {}
    for n, line in enumerate(git("show", f"{q}:{LEDGER}").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 5:
            raise ValueError(f"{LEDGER} line {n} needs five tab-separated fields")
        state, card, branch, oid, dest = parts
        if (state not in ("ACCEPTED", "HOLD") or not card.strip()
                or not re.fullmatch("[0-9a-f]{40}", oid) or dest not in DESTINATIONS):
            raise ValueError(f"Bad receipt at {LEDGER} line {n}")
        rows[branch] = (state, card, oid, dest)
    return rows


def busy():
    # A rebase or bisect can leave a branch in use even when HEAD is detached.
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    for d in [common, *(common / "worktrees").glob("*")]:
        for flag in ("rebase-apply", "rebase-merge", "BISECT_LOG", "sequencer"):
            if (d / flag).exists():
                return True
    return False


def occupied():
    return {s.removeprefix("branch refs/heads/") for s in
            git("worktree", "list", "--porcelain", "-z").split("\0")
            if s.startswith("branch refs/heads/")}


def published(holder):
    # Compare against live advertised tips. A stale fetch or loss of the queue stops this pass.
    out = git("ls-remote", "--refs", "origin", *["refs/heads/" + d for d in sorted(DESTINATIONS)])
    live = {ref.removeprefix("refs/heads/"): sha for sha, ref in
            (line.split("\t") for line in out.splitlines())}
    q = git("rev-parse", "--verify", "refs/remotes/origin/" + QUEUE)
    if live.get(QUEUE) != q:
        raise ValueError("Stale queue. Fetch origin and check ownership again.")
    text = git("show", f"{q}:COORDINATOR")
    match = re.match(r"holder: Claude Code session ([0-9a-f-]{36})\b", text)
    if not match or match[1] != holder:
        raise ValueError("Coordinator session does not match the published holder.")
    return q, live


def collect(holder, heads):
    q, live = published(holder)
    ledger = receipts(q)
    blocked, ready = {}, {}
    checked = occupied()
    archived = refs(ARCHIVE + "/")
    for name, (state, card, sha, dest) in ledger.items():
        if name not in heads:
            continue
        if state != "ACCEPTED":
            blocked[name] = "hold"
        elif not TEMP.fullmatch(name) or name in DESTINATIONS or heads[name][1]:
            blocked[name] = "protected"
        elif heads[name][0] != sha:
            blocked[name] = "tip changed"
        elif name in checked:
            blocked[name] = "checked out"
        elif f"{sha}/{name}" in archived:
            blocked[name] = "already archived, name restored"
        elif not live.get(dest) or git("rev-parse", "--verify", "refs/remotes/origin/" + dest) != live[dest]:
            blocked[name] = "destination unavailable or stale"
        elif subprocess.run(["git", "--no-replace-objects", "merge-base", "--is-ancestor",
                             sha, live[dest]]).returncode:
            blocked[name] = "not in published destination"
        else:
            ready[name] = sha
    if not ready:
        return [], blocked
    if busy() or published(holder) != (q, live):
        raise ValueError("Git operation or remote change in progress. Reconcile next tick.")
    commands = ["start"]
    for name, sha in ready.items():
        commands.extend([f"create {ARCHIVE}/{sha}/{name} {sha}", f"delete refs/heads/{name} {sha}"])
    # Prepare locks all selected refs and checks their old values. Recheck worktrees under lock.
    with subprocess.Popen(["git", "update-ref", "--no-deref", "-m", "Accepted Paper B local branches",
                           "--stdin"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        proc.stdin.write("\n".join(commands + ["prepare", ""]))
        proc.stdin.flush()
        if proc.stdout.readline() != "start: ok\n" or proc.stdout.readline() != "prepare: ok\n":
            raise ValueError("Could not lock the exact branch tips.")
        if occupied().intersection(ready) or busy():
            proc.stdin.write("abort\n")
            proc.stdin.flush()
            raise ValueError("Worktree changed during collection.")
        proc.stdin.write("commit\n")
        proc.stdin.close()
        if proc.stdout.readline() != "commit: ok\n" or proc.wait():
            raise ValueError("Archive transaction failed. Recheck local refs.")
    saved, remaining = refs(ARCHIVE + "/"), refs("refs/heads/")
    for name, sha in ready.items():
        if name in remaining or saved.get(f"{sha}/{name}") != (sha, ""):
            raise ValueError("Archive verification failed for " + name)
    return sorted(ready), blocked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true", help="Apply published acceptance receipts")
    parser.add_argument("--holder", help="Actual coordinator session UUID")
    args = parser.parse_args()
    if args.collect != bool(args.holder):
        parser.error("--collect and --holder must be used together")
    heads = refs("refs/heads/")
    retired, skipped = collect(args.holder, heads) if args.collect else ([], {})
    count = len(refs("refs/heads/")) if args.collect else len(heads)
    print(json.dumps(dict(before=len(heads), after=count, limit=LIMIT, archived=retired,
                          skipped=skipped, over_limit=count > LIMIT), sort_keys=True))
    return 2 if count > LIMIT else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit("Branch check stopped. " + str(exc))
