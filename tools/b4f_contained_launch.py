"""§4F containment, the deployed start of path 2 and admission (compute/20261219-75 add. 95 residual 4).

Usage: python3 -I -B tools/b4f_contained_launch.py RUN_DIR PLAN_SHA256 [--proof]

Order (add. 92): the plan is sealed beforehand (``seal_plan``); this tool starts path 2, inside the
delegated user scope ``b4f-lane-<digest16>`` (``systemd-run --user --scope -p Delegate=yes``) whenever the
plan binds the lane cgroup, waits until it has armed on this digest inside that scope, then admits. Path 2
spawns the job into the job sub-cgroup after admission; the job arms path 1 before any work.

Exit 0 with the admission record on stdout; exit 4 with ``refused.launch.json`` on any refusal. Production
is the default; ``--proof`` admits a proof-mode plan (one path disabled) and never production.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from r1.c3 import b4f_containment as C  # noqa: E402


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--proof"]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    run_dir, digest = Path(args[0]), args[1]
    production = "--proof" not in argv[1:]
    try:
        _, launch = C.launch_contained(run_dir, digest, production=production)
        rec = C.admit(run_dir, digest, production=production)
    except (OSError, ValueError, C.ContainmentError) as exc:
        C._write_excl(run_dir / "refused.launch.json",
                      C._canon({"plan_sha256": digest, "production": production,
                                "error": f"{type(exc).__name__}: {exc}"}), 0o444)
        print(f"refused: {exc}", file=sys.stderr)
        return 4
    print(json.dumps({"launch": launch, "admitted": rec}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
