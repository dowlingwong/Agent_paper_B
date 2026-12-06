"""Metadata-only authority check for the amended C15 lane."""
from pathlib import Path
import hashlib
import re
import sys

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "sweep2/t1_tasl")]
import g5_assemble as A
from r1.c3 import release

ROW = "R1-G5-P11-C15-NEG-INF"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decision(fix_base, accepted_tip):
    return (
        "Under R1-G5-P11 and R1-T1-DIVERGENT-READING-B, authorize synthetic-only C15 re-coverage per "
        f"`{(PACKAGE / 'SPEC.md').relative_to(ROOT)}` sha256 `{sha(PACKAGE / 'SPEC.md')}`, "
        f"reviewed companions at `{accepted_tip}`, executable-diff base `{fix_base}`, "
        f"candidate-code manifest sha256 `{sha(PACKAGE / 'candidate-code.sha256')}`, "
        f"and release-package delta sha256 `{sha(PACKAGE / 'RELEASE_DELTA.md')}`. "
        "Carry forward the accepted label-free metadata lane and require independent acceptance of the "
        "new synthetic execution before the exact production package review and any train/dev rerun."
    )


def main(fix_base, accepted_tip):
    if any(not re.fullmatch(r"[0-9a-f]{40}", value) for value in (fix_base, accepted_tip)):
        raise SystemExit("STOP: C15 requires full Git commit pins")
    raw = A.G._read_main("docs/r1/PLAN.md")
    author_rows = release.author_rows(raw.decode()) if raw else []
    rows = [text for key, text in author_rows if key == ROW]
    if rows != [decision(fix_base, accepted_tip)]:
        raise SystemExit("STOP: exact published C15 readings re-coverage author cell required")
    if any(key == release.ROWS[("T1", "test")] for key, _ in author_rows):
        raise SystemExit("STOP: C15 rehearsal requires the T1 test-release row to be absent")
    release.release_row("T1", "traindev", writing=True)
    spec = ROOT / A.SPEC_REL
    s = A.S.load_spec(spec)
    note = ROOT / A.S.NOTE_DIR / f"{s['run_id']}.md"
    bound = A.bind_readings(s, spec, note)
    if bound["campaign_divergent_delta_hat"] != "neg_inf" or "amendment" not in bound:
        raise SystemExit("STOP: the signed readings amendment is required")
    digest = hashlib.sha256(rows[0].encode()).hexdigest()
    print(f"{digest}  {ROW}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: authority.py FIX_BASE ACCEPTED_TIP")
    main(*sys.argv[1:])
