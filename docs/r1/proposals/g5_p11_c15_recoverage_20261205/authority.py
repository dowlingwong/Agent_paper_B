"""Check the exact author decision for the synthetic C15 re-coverage."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from r1.c3.release import ROWS, author_rows

ROW = "R1-G5-P11-C15-RECOVERAGE"
SPEC = Path(__file__).resolve().with_name("SPEC.md")


def require_authority(plan, accepted_tip, fix_base, manifest_sha):
    if not all(re.fullmatch(r"[0-9a-f]{40}", pin) for pin in (accepted_tip, fix_base)):
        raise ValueError("full accepted companion and published fix commits are required")
    if not re.fullmatch(r"[0-9a-f]{64}", manifest_sha):
        raise ValueError("full candidate-code manifest SHA-256 is required")
    rows = author_rows(plan)
    if any(key == ROWS["T1", "test"] for key, _ in rows):
        raise ValueError("T1 test release row is present")
    if sum(key == ROWS["T1", "traindev"] for key, _ in rows) != 1:
        raise ValueError("a unique signed T1 train/dev row is required")
    spec_sha = sha256(SPEC.read_bytes()).hexdigest()
    spec_rel = SPEC.relative_to(ROOT).as_posix()
    bindings = (f"synthetic-only C15 re-coverage spec `{spec_rel}` sha256 `{spec_sha}`",
                f"reviewed companion files at Git commit `{accepted_tip}`",
                f"executable-diff base `{fix_base}`",
                f"C15 candidate-code manifest sha256 `{manifest_sha}`")
    cells = [cell for key, cell in rows if key == ROW]
    if len(cells) != 1 or not all(binding in cells[0] for binding in bindings):
        raise ValueError("the exact C15 re-coverage author row and both corrected pins are required")
    return sha256(cells[0].encode("utf-8")).hexdigest()


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: authority.py PUBLISHED_PLAN ACCEPTED_TIP FIX_BASE CANDIDATE_MANIFEST_SHA256")
    try:
        print(require_authority(Path(sys.argv[1]).read_text(), *sys.argv[2:]))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"STOP: {exc}") from exc
