#!/home/dwong/anaconda3/bin/python3
"""§4A staged operation entry point under the pinned launch wrapper.

Called only through launch_wrapper.py job <mode> ..., which verifies the controller
and worker environments and applies/checks CPU set 80-87.  The shell scripts invoke
lease_runner.py around this entry point and pass the launcher job id.

Modes:
  first-pair <job_id>
  continuation <job_id>
  resume <job_id> <first-pair|full> [--reconcile-attempt DIR --reason CODE]
  forecast-digests <job_id> [--out FILE]
  audit <job_id> --forecast-digests-commit COMMIT:PATH [--prior-audit-dir DIR --repeat-cpu-seconds-bound S] [--campaign DIR ...]
  summary <job_id> <audit_records.json> <out_summary.json>
  publication-list <job_id> [--out FILE] [--summary FILE]

No service is started here.  No campaign or audit runs unless the matching script is
explicitly invoked with a launcher job id after the approved stage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PINS_FULL = ROOT / "pins-full.json"
PINS_FIRST = ROOT / "pins-first-pair.json"
ROSTER = ROOT / "roster.json"
OBSERVED = ROOT / "observed.json"
BATCH_OUT = ROOT / "batch-output"
AUDIT_ROOT = ROOT / "audit"
START_CHECKS = ROOT / "start-checks"
HARNESS_COMMIT = "9bb416805175149eb87b71f28d77530572aa4bce"
CODE_COMMIT = "974f215c081b0fa46dbe215d45f17586ca9c52ef"
CONSTANTS_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
CONSTANTS_SHA256 = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
AUDIT_FITS_PER_CAMPAIGN = 10
AUDIT_FITS_PER_START = 10
TOTAL_CAMPAIGNS = 112
TOTAL_AUDIT_FITS = 1680
AUDIT_CPU_HOURS = 4.3
FORECAST_DIGESTS_REL = "forecast-digests.json"
FORECAST_DIGESTS_SCHEMA = "paperb_a4_forecast_digests/v1"


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _print(obj) -> None:
    print(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False))


def _check_job_id(job_id: str) -> str:
    if not isinstance(job_id, str) or not job_id.strip():
        raise SystemExit("STOP: launcher job id is required")
    return job_id.strip()


def _inside_root(path: Path) -> Path:
    resolved = path.resolve()
    if resolved != ROOT and ROOT not in resolved.parents:
        raise SystemExit(f"STOP: path outside /work root refused: {resolved}")
    return resolved


def _start_check(tag: str, campaigns: int, audit_fits: int) -> None:
    receipt = START_CHECKS / f"{tag}-{_utc().replace(':', '')}.json"
    cmd = [sys.executable, "-B", str(ROOT / "a4_start_check.py"),
           "--root", str(ROOT), "--remaining-campaigns", str(campaigns),
           "--remaining-audit-fits", str(audit_fits), "--receipt", str(receipt)]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)
    if proc.returncode != 0:
        raise SystemExit(f"STOP: storage start check failed (rc {proc.returncode})")


def _latest_attempt_dirs() -> list[Path]:
    attempts = BATCH_OUT / "attempts"
    if not attempts.is_dir():
        return []
    latest: dict[tuple[str, str], tuple[int, Path]] = {}
    for campaign_dir in sorted(p for p in attempts.iterdir() if p.is_dir()):
        for arm_dir in sorted(p for p in campaign_dir.iterdir() if p.is_dir()):
            for att in sorted(p for p in arm_dir.iterdir() if p.is_dir()):
                if not att.name.startswith("attempt-"):
                    continue
                try:
                    number = int(att.name.split("-", 1)[1])
                except ValueError:
                    continue
                key = (campaign_dir.name, arm_dir.name)
                if key not in latest or number > latest[key][0]:
                    latest[key] = (number, att)
    return [latest[k][1] for k in sorted(latest)]


def _completed_campaigns() -> int:
    completed = 0
    for att in _latest_attempt_dirs():
        try:
            terminal = json.loads((att / "terminal.json").read_text())
        except (OSError, ValueError):
            continue
        if terminal.get("status") == "COMPLETE":
            completed += 1
    return completed


def _pin_limits(pins_path: Path) -> dict:
    from r1.c3 import a4_pilot_batch as PB
    pins, _, _ = PB.load_pins(pins_path)
    return pins["limits"]


def _audit_fits_used() -> int:
    used = 0
    if not AUDIT_ROOT.is_dir():
        return 0
    for record in sorted(AUDIT_ROOT.glob("*/out/audit_records.json")):
        try:
            doc = json.loads(record.read_text())
        except (OSError, ValueError):
            continue
        fits = doc.get("audit_fits")
        if isinstance(fits, dict) and type(fits.get("used")) is int and fits["used"] >= 0:
            used += fits["used"]
        else:
            rows = doc.get("campaigns")
            if isinstance(rows, list):
                used += AUDIT_FITS_PER_CAMPAIGN * sum(
                    1 for row in rows if isinstance(row, dict) and row.get("status") == "COMPLETE")
    return used


def _remaining_batch_need() -> tuple[int, int]:
    completed = _completed_campaigns()
    total_audit_fits = int(_pin_limits(PINS_FULL)["audit_fits"])
    remaining_campaigns = max(0, TOTAL_CAMPAIGNS - completed)
    remaining_audits = max(0, total_audit_fits - _audit_fits_used())
    return remaining_campaigns, remaining_audits


def cmd_first_pair(job_id: str) -> int:
    job_id = _check_job_id(job_id)
    if BATCH_OUT.exists():
        raise SystemExit(f"STOP: first-pair output exists; use continuation/resume: {BATCH_OUT}")
    from r1.c3 import a4_pilot_batch as PB
    first_limits = _pin_limits(PINS_FIRST)
    _start_check("first-pair-" + job_id, 2, int(first_limits["audit_fits"]))
    result = PB.run_batch(ROSTER, PINS_FIRST, BATCH_OUT, observed=None,
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id)
    _print(result)
    return 0 if result.get("status") == "COMPLETE" else 2


def _require_first_pair_complete() -> None:
    result_path = BATCH_OUT / "batch_result.json"
    if not result_path.is_file():
        raise SystemExit("STOP: first-pair batch_result.json is missing")
    result = json.loads(result_path.read_text())
    if result.get("status") != "COMPLETE" or int(result.get("campaigns_total", -1)) != 2 \
            or int(result.get("campaigns_completed", -1)) != 2:
        raise SystemExit("STOP: first pair is not COMPLETE (2/2); continuation waits for it")
    attempts = _latest_attempt_dirs()
    complete = 0
    for att in attempts:
        try:
            terminal = json.loads((att / "terminal.json").read_text())
        except (OSError, ValueError):
            continue
        if terminal.get("status") == "COMPLETE":
            complete += 1
    if len(attempts) != 2 or complete != 2:
        raise SystemExit("STOP: first-pair attempts are not exactly two COMPLETE campaigns")


def cmd_continuation(job_id: str) -> int:
    job_id = _check_job_id(job_id)
    _require_first_pair_complete()
    remaining_campaigns, remaining_audits = _remaining_batch_need()
    _start_check("continuation-" + job_id, remaining_campaigns, remaining_audits)
    from r1.c3 import a4_pilot_batch as PB
    result = PB.run_batch(ROSTER, PINS_FULL, BATCH_OUT, observed=None,
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id)
    _print(result)
    return 0 if result.get("status") == "COMPLETE" else 2


def _latest_terminal_statuses() -> dict[str, str]:
    out: dict[str, str] = {}
    attempts_root = BATCH_OUT / "attempts"
    for att in _latest_attempt_dirs():
        try:
            rel = att.relative_to(attempts_root)
            term = json.loads((att / "terminal.json").read_text())
        except (OSError, ValueError):
            continue
        if len(rel.parts) < 3 or not isinstance(term, dict):
            continue
        status = term.get("status")
        if isinstance(status, str):
            out[f"{rel.parts[0]}:{rel.parts[1]}"] = status
    return out


def _first_pair_campaigns_complete() -> bool:
    from r1.c3 import a4_pilot_batch as PB
    try:
        pins, _, _ = PB.load_pins(PINS_FIRST)
    except Exception:
        return False
    ids = pins.get("first_pair_campaign_ids") or pins.get("admissible_campaign_ids")
    if not isinstance(ids, list) or len(ids) != 2:
        return False
    statuses = _latest_terminal_statuses()
    return all(isinstance(entry, str) and statuses.get(entry) == "COMPLETE" for entry in ids)


def _continuation_start_check_exists() -> bool:
    if not START_CHECKS.is_dir():
        return False
    for path in sorted(START_CHECKS.glob("continuation-*.json")):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(doc, dict) and doc.get("pass") is True \
                and doc.get("schema") == "paperb_a4_storage_start_check/v1":
            return True
    return False


def cmd_resume(job_id: str, phase: str, reconcile_attempt: Path | None, reason: str | None) -> int:
    job_id = _check_job_id(job_id)
    if phase not in ("first-pair", "full"):
        raise SystemExit("STOP: resume phase must be first-pair or full")
    if not BATCH_OUT.is_dir():
        raise SystemExit("STOP: batch output directory is missing; nothing to resume")
    pins_path = PINS_FIRST if phase == "first-pair" else PINS_FULL
    if phase == "full":
        if not _first_pair_campaigns_complete():
            raise SystemExit("STOP: full resume refused: both first-pair campaigns are not COMPLETE")
        if not _continuation_start_check_exists():
            raise SystemExit("STOP: full resume refused: continuation has not been started "
                             "(no passing continuation start-check receipt)")
    elif _continuation_start_check_exists():
        raise SystemExit("STOP: first-pair resume refused: continuation has already started")
    from r1.c3 import a4_pilot_batch as PB
    if reconcile_attempt is not None:
        if not reason:
            raise SystemExit("STOP: --reconcile-attempt requires --reason")
        att = _inside_root(reconcile_attempt)
        if BATCH_OUT not in att.parents:
            raise SystemExit("STOP: reconciliation path is outside batch-output")
        record = PB.reconcile_attempt(att, reason)
        _print(record)
    remaining_campaigns, remaining_audits = _remaining_batch_need()
    _start_check("resume-" + job_id, remaining_campaigns, remaining_audits)
    result = PB.run_batch(ROSTER, pins_path, BATCH_OUT, observed=None,
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id)
    _print(result)
    return 0 if result.get("status") == "COMPLETE" else 2


def _ledger_digest_entries() -> list[dict]:
    attempts_root = BATCH_OUT / "attempts"
    if not attempts_root.is_dir():
        raise SystemExit("STOP: no campaign attempts found for forecast digests")
    entries: list[dict] = []
    seen: set[tuple[str, str, int]] = set()
    for adir in sorted(p for p in attempts_root.glob("*/*/attempt-*") if p.is_dir()):
        try:
            number = int(adir.name.split("-", 1)[1])
        except (IndexError, ValueError):
            raise SystemExit(f"STOP: unexpected attempt directory name {adir.name}")
        campaign_id = adir.parent.parent.name
        arm = adir.parent.name
        key = (campaign_id, arm, number)
        if key in seen:
            raise SystemExit(f"STOP: duplicate attempt key {key}")
        seen.add(key)
        campaigns_dir = adir / "chunk" / "campaigns"
        ledger_files = sorted(campaigns_dir.glob("*/a4_ledger.jsonl")) if campaigns_dir.is_dir() else []
        if len(ledger_files) > 1:
            raise SystemExit(f"STOP: {adir}: more than one forecast ledger")
        terminal_path = adir / "terminal.json"
        terminal = None
        if terminal_path.is_file():
            try:
                terminal = json.loads(terminal_path.read_text())
            except (OSError, ValueError) as exc:
                raise SystemExit(f"STOP: {terminal_path}: invalid terminal record: {exc}")
        expected_terminal = terminal.get("prediction_ledger_sha256") if isinstance(terminal, dict) else None
        if not ledger_files:
            if expected_terminal:
                raise SystemExit(f"STOP: {adir}: terminal names a forecast ledger that is missing")
            continue
        ledger = ledger_files[0]
        if ledger.parent.name != campaign_id:
            raise SystemExit(f"STOP: {ledger}: campaign directory differs from {campaign_id}")
        raw = ledger.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if expected_terminal is not None and expected_terminal != digest:
            raise SystemExit(f"STOP: {ledger}: forecast ledger digest {digest} differs from terminal {expected_terminal}")
        if not raw:
            raise SystemExit(f"STOP: {ledger}: empty forecast ledger")
        entries.append({
            "campaign_id": campaign_id, "arm": arm, "attempt": number,
            "ledger_path": str(ledger.resolve().relative_to(ROOT)),
            "ledger_bytes": len(raw), "ledger_sha256": digest,
        })
    entries.sort(key=lambda e: (e["campaign_id"], e["arm"], e["attempt"]))
    if not entries:
        raise SystemExit("STOP: no sealed forecast ledgers found")
    return entries


def _split_forecast_digests_spec(spec: str) -> tuple[str, str]:
    if not isinstance(spec, str) or ":" not in spec:
        raise SystemExit("STOP: --forecast-digests-commit must be COMMIT:PATH")
    commit, _, rel = spec.partition(":")
    if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
        raise SystemExit("STOP: --forecast-digests-commit COMMIT must be a full 40-hex commit")
    if not rel or rel.startswith("/") or "\\" in rel or any(
            part in ("", ".", "..") for part in rel.split("/")):
        raise SystemExit("STOP: --forecast-digests-commit PATH must be a clean relative file path")
    return commit, rel


def _read_published_forecast_digests(spec: str) -> tuple[dict, str, str, str]:
    commit, rel = _split_forecast_digests_spec(spec)
    src = ROOT / "src"
    try:
        subprocess.check_output(
            ["git", "-C", str(src), "fetch", "--no-tags", "origin",
             "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"],
            text=True, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            f"STOP: cannot fetch origin/coord/coordinator to verify forecast-digests publication: "
            f"{exc.stderr.strip()}") from None
    ancestor = subprocess.run(
        ["git", "-C", str(src), "merge-base", "--is-ancestor", commit,
         "refs/remotes/origin/coord/coordinator"],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if ancestor.returncode != 0:
        detail = ancestor.stderr.strip() or "commit is not contained in origin/coord/coordinator"
        raise SystemExit(
            f"STOP: forecast-digests commit {commit} is not contained in origin/coord/coordinator: "
            f"{detail}")
    try:
        resolved = subprocess.check_output(
            ["git", "-C", str(src), "rev-parse", "--verify", f"{commit}^{{commit}}"],
            text=True, stderr=subprocess.PIPE).strip()
        kind = subprocess.check_output(
            ["git", "-C", str(src), "cat-file", "-t", f"{commit}:{rel}"],
            text=True, stderr=subprocess.PIPE).strip()
        raw = subprocess.check_output(
            ["git", "-C", str(src), "show", f"{commit}:{rel}"],
            stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        err = exc.stderr
        detail = err.decode("utf-8", "replace").strip() if isinstance(err, bytes) else str(err).strip()
        raise SystemExit(
            f"STOP: forecast-digests commit {commit} or path {rel} not found in {src}: "
            f"{detail}") from None
    if resolved != commit:
        raise SystemExit(f"STOP: forecast-digests commit resolved to {resolved}, not {commit}") from None
    if kind != "blob":
        raise SystemExit(f"STOP: published forecast-digests path {rel} in {commit} is not a file")
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SystemExit(f"STOP: published forecast-digests file is not valid JSON: {exc}") from None
    if not isinstance(doc, dict) or doc.get("schema") != FORECAST_DIGESTS_SCHEMA:
        raise SystemExit("STOP: published forecast-digests file has the wrong schema")
    entries = doc.get("entries")
    if not isinstance(entries, list) or not entries or int(doc.get("entry_count", -1)) != len(entries):
        raise SystemExit("STOP: published forecast-digests file has an invalid entry list")
    published: dict[tuple[str, str, int], str] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise SystemExit("STOP: published forecast-digests entry is not an object")
        cid, arm, attempt, digest = (entry.get("campaign_id"), entry.get("arm"),
                                     entry.get("attempt"), entry.get("ledger_sha256"))
        if not isinstance(cid, str) or not cid or not isinstance(arm, str) or not arm \
                or not isinstance(attempt, int) or attempt < 1 \
                or not isinstance(digest, str) or len(digest) != 64 \
                or any(c not in "0123456789abcdef" for c in digest):
            raise SystemExit("STOP: published forecast-digests entry is malformed")
        key = (cid, arm, attempt)
        if key in published:
            raise SystemExit(f"STOP: published forecast-digests repeats {key}")
        published[key] = digest
    return published, hashlib.sha256(raw).hexdigest(), commit, rel


def cmd_forecast_digests(job_id: str, out_path: Path | None) -> int:
    job_id = _check_job_id(job_id)
    out = _inside_root(out_path) if out_path is not None else ROOT / FORECAST_DIGESTS_REL
    if out.exists():
        raise SystemExit(f"STOP: refusing existing forecast-digests file {out}")
    _start_check("forecast-digests-" + job_id, 0, 0)
    entries = _ledger_digest_entries()
    doc = {
        "schema": FORECAST_DIGESTS_SCHEMA,
        "job_id": job_id,
        "generated_utc": _utc(),
        "root": str(ROOT),
        "entries": entries,
        "entry_count": len(entries),
        "note": "digests and metadata only; no sealed ledger content is copied. Publish this exact file by a git commit before audit; audit requires that commit.",
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n")
    _print({"job_id": job_id, "out": str(out), "entries": len(entries),
            "out_sha256": _sha256(out), "publish_path": FORECAST_DIGESTS_REL})
    return 0


def cmd_audit(job_id: str, prior_audit_dir: Path | None, campaigns: list[Path],
              forecast_digests_commit: str, repeat_cpu_seconds_bound: float | None) -> int:
    job_id = _check_job_id(job_id)
    published, published_sha, pub_commit, pub_path = _read_published_forecast_digests(forecast_digests_commit)
    from r1.c3 import a4_audit_plan as AP
    from r1.c3 import a4_audit_runner as AR
    from r1.c3 import a4_campaign_runner as R
    from r1.c3.d3 import audit as G6
    limits = _pin_limits(PINS_FULL)
    audit_fits_limit = limits.get("audit_fits")
    if type(audit_fits_limit) is not int or audit_fits_limit <= 0:
        raise SystemExit("STOP: pins-full limits.audit_fits must be a positive integer")
    try:
        audit_cpu_hours_limit = float(limits["audit_cpu_hours"])
    except (KeyError, TypeError, ValueError):
        raise SystemExit("STOP: pins-full limits.audit_cpu_hours is missing or invalid") from None
    if not math.isfinite(audit_cpu_hours_limit) or audit_cpu_hours_limit <= 0:
        raise SystemExit("STOP: pins-full limits.audit_cpu_hours must be positive and finite")
    dirs = [Path(p).resolve() for p in campaigns] if campaigns else _latest_attempt_dirs()
    if not dirs:
        raise SystemExit("STOP: no campaign attempts found for audit")
    for d in dirs:
        _inside_root(d)
    plan = AP.build_pilot_audit_plan(dirs)
    for row in plan["campaigns"]:
        key = (str(row["campaign_id"]), str(row["arm"]), int(row["attempt"]))
        expected = published.get(key)
        if expected is None:
            raise SystemExit(
                f"STOP: audit refused: {key} is not in the published forecast-digests commit "
                f"{pub_commit}:{pub_path}")
        if expected != row["prediction_ledger_sha256"]:
            raise SystemExit(
                f"STOP: audit refused: {key} forecast ledger digest "
                f"{row['prediction_ledger_sha256']} differs from published {expected}")
    plan_fits = int(AR.planned_audit_fits(plan))
    used_seconds = 0.0
    audit_fits_started = 0
    cpu_source = "initial audit: audit_cpu_seconds_used=0.0"
    fits_source = "initial audit: audit_fits_started=0"
    prior_record = None
    if prior_audit_dir is not None:
        if not isinstance(repeat_cpu_seconds_bound, (int, float)) or isinstance(repeat_cpu_seconds_bound, bool) \
                or not math.isfinite(float(repeat_cpu_seconds_bound)) \
                or float(repeat_cpu_seconds_bound) <= 0:
            raise SystemExit("STOP: prior audit repeat requires --repeat-cpu-seconds-bound > 0")
        prior_dir = _inside_root(prior_audit_dir)
        prior_record = prior_dir / "audit_records.json"
        if not prior_record.is_file() and (prior_dir / "out" / "audit_records.json").is_file():
            prior_record = prior_dir / "out" / "audit_records.json"
        if not prior_record.is_file():
            state = prior_dir / "audit_fits_state.json"
            if not state.is_file() and (prior_dir / "out" / "audit_fits_state.json").is_file():
                state = prior_dir / "out" / "audit_fits_state.json"
            if state.is_file():
                raise SystemExit(
                    "STOP: prior audit_records.json missing under prior dir; interrupted fits in "
                    f"{state} cannot be admitted without the recorded CPU seconds")
            raise SystemExit(f"STOP: prior audit_records.json missing under {prior_dir}")
        prior_doc = json.loads(prior_record.read_text())
        try:
            used_seconds = float(prior_doc["audit_cpu"]["used_child_cpu_seconds"])
        except (KeyError, TypeError, ValueError):
            raise SystemExit("STOP: prior audit records lack audit_cpu.used_child_cpu_seconds")
        if not (used_seconds >= 0.0):
            raise SystemExit("STOP: prior audit CPU seconds invalid")
        prior_fits = prior_doc.get("audit_fits")
        if not isinstance(prior_fits, dict) or type(prior_fits.get("used")) is not int \
                or prior_fits["used"] < 0:
            raise SystemExit("STOP: prior audit records lack audit_fits.used")
        audit_fits_started = int(prior_fits["used"])
        cpu_source = (
            "prior audit_records.json audit_cpu.used_child_cpu_seconds "
            "(resource.getrusage(RUSAGE_CHILDREN) child user+system seconds): "
            f"{prior_record} sha256 {_sha256(prior_record)}"
        )
        fits_source = (
            "prior audit_records.json audit_fits.used: "
            f"{prior_record} sha256 {_sha256(prior_record)}"
        )
    elif repeat_cpu_seconds_bound is not None:
        raise SystemExit("STOP: --repeat-cpu-seconds-bound requires --prior-audit-dir")
    try:
        admission = AR.check_audit_admission(
            plan, audit_fits_limit=audit_fits_limit,
            audit_fits_started=audit_fits_started,
            audit_cpu_hours_limit=audit_cpu_hours_limit,
            audit_cpu_seconds_used=used_seconds,
            repeat_cpu_seconds_bound=repeat_cpu_seconds_bound)
    except (AR.AuditRunError, ValueError) as exc:
        raise SystemExit(f"STOP: audit admission refused: {exc}") from None
    plan_dir = AUDIT_ROOT / job_id
    if plan_dir.exists():
        raise SystemExit(f"STOP: audit output directory already exists: {plan_dir}")
    run_fits_budget = min(plan_fits, max(0, audit_fits_limit - audit_fits_started))
    _start_check("audit-" + job_id, 0, run_fits_budget)
    plan_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    plan_path = plan_dir / "audit-plan.json"
    raw_plan = (json.dumps(plan, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    plan_path.write_bytes(raw_plan)
    plan_sha = hashlib.sha256(raw_plan).hexdigest()
    digest_binding = plan_dir / "forecast-digests-binding.json"
    digest_binding.write_text(json.dumps({
        "schema": "paperb_a4_forecast_digests_binding/v1",
        "job_id": job_id,
        "forecast_digests_commit": pub_commit,
        "forecast_digests_path": pub_path,
        "forecast_digests_file_sha256": published_sha,
        "plan_sha256": plan_sha,
        "campaigns_checked": len(plan["campaigns"]),
        "checked_utc": _utc(),
    }, indent=1, sort_keys=True) + "\n")
    cpu_receipt = {
        "schema": "paperb_a4_audit_cpu_resume_receipt/v1",
        "job_id": job_id,
        "prior_audit_dir": None if prior_audit_dir is None else str(prior_audit_dir),
        "prior_audit_records_sha256": None if prior_record is None else _sha256(prior_record),
        "audit_cpu_seconds_used": used_seconds,
        "source": cpu_source,
        "audit_cpu_hours_limit": audit_cpu_hours_limit,
        "audit_fits_used_prior": audit_fits_started,
        "audit_fits_limit": audit_fits_limit,
        "audit_fits_planned": plan_fits,
        "audit_fits_source": fits_source,
        "repeat_cpu_seconds_bound": repeat_cpu_seconds_bound,
        "admission": admission,
        "created_utc": _utc(),
    }
    receipt_path = plan_dir / "audit-cpu-resume-receipt.json"
    receipt_path.write_text(json.dumps(cpu_receipt, indent=1, sort_keys=True) + "\n")
    try:
        records = AR.run_audit_plan(
            plan_path, plan_dir / "out",
            constants_path=SRC / CONSTANTS_REL, constants_sha256=CONSTANTS_SHA256,
            plan_sha256=plan_sha, scratch_dir=plan_dir / "scratch",
            harness_root=HARNESS, harness_commit=HARNESS_COMMIT,
            audit_cpu_hours_limit=audit_cpu_hours_limit,
            audit_cpu_seconds_used=used_seconds,
            audit_fits_limit=audit_fits_limit,
            audit_fits_started=audit_fits_started,
            repeat_cpu_seconds_bound=repeat_cpu_seconds_bound,
        )
    except (AR.AuditRunError, R.RunnerError, G6.AuditStop, OSError, ValueError) as exc:
        raise SystemExit(f"STOP: audit failed: {exc}") from None
    summary = {
        "job_id": job_id, "plan": str(plan_path), "plan_sha256": plan_sha,
        "out": str(plan_dir / "out"),
        "audit_records_sha256": _sha256(plan_dir / "out" / "audit_records.json"),
        "status": records.get("status"),
        "starts": len(records.get("starts", [])),
        "campaigns": len(records.get("campaigns", [])),
        "failures": len(records.get("failures", [])),
        "audit_cpu": records.get("audit_cpu"),
        "audit_cpu_seconds_used_prior": used_seconds,
        "audit_fits": records.get("audit_fits"),
        "audit_fits_started_prior": audit_fits_started,
        "audit_fits_limit": audit_fits_limit,
        "repeat_cpu_seconds_bound": repeat_cpu_seconds_bound,
        "admission": admission,
        "cpu_receipt": str(receipt_path),
        "forecast_digests_commit": pub_commit,
        "forecast_digests_path": pub_path,
        "forecast_digests_sha256": published_sha,
        "forecast_digests_binding": str(digest_binding),
    }
    _print(summary)
    return 0 if records.get("status") == "COMPLETE" else 2


def cmd_summary(job_id: str, audit_records: Path, out_path: Path) -> int:
    job_id = _check_job_id(job_id)
    audit_records = _inside_root(audit_records)
    out_path = _inside_root(out_path)
    _start_check("summary-" + job_id, 0, 0)
    from r1.c3 import a4_variance_summary as VS
    rc = VS.main(["--audits", str(audit_records), "--roster", str(ROSTER),
                  "--out", str(out_path)])
    return int(rc)


def _public_entry(path: Path, category: str) -> dict:
    return {
        "path": str(path.resolve()),
        "relative": str(path.resolve().relative_to(ROOT)),
        "category": category,
        "bytes": path.stat().st_size,
        "sha256": _sha256(path),
    }


def cmd_publication_list(job_id: str, out_path: Path | None, summary: Path | None) -> int:
    job_id = _check_job_id(job_id)
    out_path = _inside_root(out_path) if out_path is not None else ROOT / "publication-list.json"
    if out_path.exists():
        raise SystemExit(f"STOP: refusing existing publication list {out_path}")
    _start_check("publication-" + job_id, 0, 0)
    entries: list[dict] = []
    root_public = [
        "pins-full.json", "pins-first-pair.json", "roster.json", "x_model.json",
        "donor_counts_by_cell_and_fold.json", "folds.json", "launch_wrapper.py",
        "lease_runner.py", "a4_job.py", "a4_start_check.py", "observed.json",
    ]
    for name in root_public:
        p = ROOT / name
        if p.is_file():
            entries.append(_public_entry(p, "stage-pin-or-wrapper"))
    for p in sorted((ROOT / "scripts").glob("*.sh")):
        entries.append(_public_entry(p, "launch-script"))
    for pattern, category in (
        ("batch-output/manifests/*.json", "admitted-manifest"),
        ("batch-output/batch_result.json", "batch-receipt"),
        ("batch-output/attempts/*/*/attempt-*/intent.json", "attempt-receipt"),
        ("batch-output/attempts/*/*/attempt-*/terminal.json", "attempt-receipt"),
        ("start-checks/*.json", "start-check-receipt"),
        ("lease-records/*.json", "lease-receipt"),
    ):
        for p in sorted(ROOT.glob(pattern)):
            if p.is_file():
                entries.append(_public_entry(p, category))
    if summary is not None:
        summary = _inside_root(summary)
        if not summary.is_file():
            raise SystemExit(f"STOP: summary file missing: {summary}")
        entries.append(_public_entry(summary, "released-blinded-summary"))
    sealed_excluded = [
        "batch-output/attempts/*/*/attempt-*/chunk/** (campaign outcomes and snapshots)",
        "batch-output/attempts/*/*/attempt-*/logs/** and private errors",
        "audit/**/out/** (audit values, cache, per-campaign audits)",
        "campaign ledger/shadow/outcome files before release",
    ]
    doc = {
        "schema": "paperb_a4_publication_list/v1",
        "job_id": job_id,
        "generated_utc": _utc(),
        "root": str(ROOT),
        "entries": entries,
        "entry_count": len(entries),
        "sealed_excluded_patterns": sealed_excluded,
        "note": "lists public artifact paths and hashes only; no outcome value is opened or copied",
    }
    out_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    _print({"job_id": job_id, "out": str(out_path), "entries": len(entries),
            "out_sha256": _sha256(out_path)})
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="§4A staged job entry point")
    sub = ap.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("first-pair"); p.add_argument("job_id")
    p = sub.add_parser("continuation"); p.add_argument("job_id")
    p = sub.add_parser("resume"); p.add_argument("job_id")
    p.add_argument("phase", choices=("first-pair", "full"))
    p.add_argument("--reconcile-attempt", type=Path); p.add_argument("--reason")
    p = sub.add_parser("forecast-digests"); p.add_argument("job_id")
    p.add_argument("--out", type=Path)
    p = sub.add_parser("audit"); p.add_argument("job_id")
    p.add_argument("--forecast-digests-commit", required=True, metavar="COMMIT:PATH",
                   help="full commit contained in origin/coord/coordinator and relative path of its published forecast-digests.json")
    p.add_argument("--prior-audit-dir", type=Path)
    p.add_argument("--repeat-cpu-seconds-bound", type=float)
    p.add_argument("--campaign", action="append", type=Path, default=[])
    p = sub.add_parser("summary"); p.add_argument("job_id")
    p.add_argument("audit_records", type=Path); p.add_argument("out_path", type=Path)
    p = sub.add_parser("publication-list"); p.add_argument("job_id")
    p.add_argument("--out", type=Path); p.add_argument("--summary", type=Path)
    args = ap.parse_args(argv)
    if args.mode == "first-pair":
        return cmd_first_pair(args.job_id)
    if args.mode == "continuation":
        return cmd_continuation(args.job_id)
    if args.mode == "resume":
        return cmd_resume(args.job_id, args.phase, args.reconcile_attempt, args.reason)
    if args.mode == "forecast-digests":
        return cmd_forecast_digests(args.job_id, args.out)
    if args.mode == "audit":
        return cmd_audit(args.job_id, args.prior_audit_dir, args.campaign,
                         args.forecast_digests_commit, args.repeat_cpu_seconds_bound)
    if args.mode == "summary":
        return cmd_summary(args.job_id, args.audit_records, args.out_path)
    if args.mode == "publication-list":
        return cmd_publication_list(args.job_id, args.out, args.summary)
    return 64


if __name__ == "__main__":
    raise SystemExit(main())
