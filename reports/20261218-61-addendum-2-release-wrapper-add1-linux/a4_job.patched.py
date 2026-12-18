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
  audit <job_id> --forecast-digests-commit COMMIT:PATH [--campaign DIR ...]   (one start per root)
  summary <job_id> --audit-seal-commit COMMIT:PATH ...
  publication-list <job_id> [--out FILE] [--summary FILE]

No service is started here.  No campaign or audit runs unless the matching script is
explicitly invoked with a launcher job id after the approved stage.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import math
import os
import re
import socket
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
AUDIT_FITS_PER_CAMPAIGN = 20
AUDIT_FITS_PER_START = 10
AUDIT_CPU_HOURS = 4.3
FORECAST_DIGESTS_REL = "forecast-digests.json"
FORECAST_DIGESTS_SCHEMA = "paperb_a4_forecast_digests/v1"
AUDIT_SEAL_SCHEMA = "paperb_a4_audit_seal/v1"
SUMMARY_RECEIPT = ROOT / "summary-receipt.json"
CONFIRMATION_RECEIPT = ROOT / "confirmation-analysis-receipt.json"
CONFIRMATION_RELEASE_RECEIPT = ROOT / "confirmation-release-receipt.json"
SUMMARY_RECEIPT_SCHEMA = "paperb_a4_summary_receipt/v1"
DURABLE_COPY_DIR = ROOT / "durable-copy"
DURABLE_COPY_RECEIPT_SCHEMA = "paperb_a4_durable_copy_receipt/v1"


def _copy_rel_ok(rel: str) -> bool:
    if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel:
        return False
    return all(part not in ("", ".", "..") for part in rel.split("/"))


def _durable_copy_helper():
    import importlib.util
    candidates = [ROOT / "scripts" / "durable_copy.py",
                  Path(__file__).resolve().parent / "scripts" / "durable_copy.py"]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("_a4_durable_copy", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    raise SystemExit("STOP: durable_copy helper is missing")


def _verify_digest_list_file(root: Path, rel_list: str) -> dict:
    if not _copy_rel_ok(rel_list):
        raise SystemExit("STOP: durable copy digest list path is unsafe")
    path = root / rel_list
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"STOP: durable copy digest list missing: {rel_list}")
    raw = path.read_bytes()
    entries = []
    count = 0
    for line in raw.decode("utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or len(parts[0]) != 64 or any(c not in "0123456789abcdef" for c in parts[0]):
            raise SystemExit("STOP: durable copy digest list is malformed")
        digest, rel = parts
        if not _copy_rel_ok(rel):
            raise SystemExit("STOP: durable copy digest list names an unsafe record path")
        target = root / rel
        try:
            target.resolve().relative_to(root.resolve())
        except ValueError:
            raise SystemExit("STOP: durable copy record escapes the root")
        if target.is_symlink() or not target.is_file():
            raise SystemExit(f"STOP: durable copy record missing or unsafe: {rel}")
        if _sha256(target) != digest:
            raise SystemExit(f"STOP: durable copy record digest differs: {rel}")
        entries.append((digest, rel))
        count += 1
    if count == 0:
        raise SystemExit("STOP: durable copy digest list is empty")
    shared_only = False
    if rel_list == "durable-copy/records.sha256":
        campaign_id = None
    elif rel_list == "durable-copy/shared.sha256":
        campaign_id = None
        shared_only = True
    elif rel_list.startswith("durable-copy/pairs/") and rel_list.endswith(".sha256"):
        campaign_id = rel_list[len("durable-copy/pairs/"):-len(".sha256")]
        if not campaign_id or "/" in campaign_id or ".." in campaign_id or "\\" in campaign_id:
            raise SystemExit("STOP: durable copy digest list path is unsafe")
    else:
        raise SystemExit("STOP: durable copy digest list path is unrecognized")
    inventory = _durable_copy_helper().source_inventory(
        root, campaign_id=campaign_id, snapshot_mtime=path.stat().st_mtime,
        shared_only=shared_only)
    if sorted(entries, key=lambda x: x[1]) != inventory["entries"]:
        raise SystemExit("STOP: durable copy digest list differs from source inventory")
    return {"count": count, "list_sha256": hashlib.sha256(raw).hexdigest(),
            "inventory_sha256": inventory["inventory_sha256"],
            "inventory_count": inventory["count"]}


def _verify_copy_records() -> dict:
    return _verify_digest_list_file(ROOT, "durable-copy/records.sha256")


def _pair_copy_receipt_ok(campaign_id: str, *, verify_files: bool) -> tuple[bool, str]:
    if not isinstance(campaign_id, str) or not campaign_id or "/" in campaign_id or ".." in campaign_id:
        return False, "invalid campaign id"
    receipt_path = DURABLE_COPY_DIR / "pairs" / f"{campaign_id}.json"
    list_rel = f"durable-copy/pairs/{campaign_id}.sha256"
    if receipt_path.is_symlink() or not receipt_path.is_file():
        return False, "pair receipt missing"
    try:
        doc = json.loads(receipt_path.read_text())
    except (OSError, ValueError):
        return False, "pair receipt unreadable"
    if not isinstance(doc, dict) or doc.get("schema") != DURABLE_COPY_RECEIPT_SCHEMA \
            or doc.get("status") != "verified" or doc.get("campaign_id") != campaign_id:
        return False, "pair receipt not verified"
    if not _hex64(doc.get("digest_list_sha256")) or not _hex64(doc.get("inventory_sha256")) \
            or type(doc.get("inventory_count")) is not int or doc["inventory_count"] <= 0 \
            or type(doc.get("file_count")) is not int or doc["file_count"] <= 0:
        return False, "pair receipt lacks inventory digest/count"
    list_path = ROOT / list_rel
    if list_path.is_symlink() or not list_path.is_file():
        return False, "pair digest list missing"
    if doc.get("digest_list_sha256") != _sha256(list_path):
        return False, "pair digest list differs from receipt"
    if verify_files:
        try:
            info = _verify_digest_list_file(ROOT, list_rel)
        except SystemExit:
            return False, "pair records differ from digest list or source inventory"
        if doc.get("inventory_sha256") != info.get("inventory_sha256") \
                or doc.get("inventory_count") != info.get("inventory_count") \
                or doc.get("file_count") != info.get("count"):
            return False, "pair inventory differs from receipt"
    else:
        try:
            lines = [ln for ln in list_path.read_text().splitlines() if ln.strip()]
        except OSError:
            return False, "pair digest list unreadable"
        if len(lines) != doc.get("inventory_count"):
            return False, "pair digest list count differs from receipt"
    return True, "verified"


def _latest_attempt_terminal(campaign_id: str, arm: str) -> tuple[int, dict] | None:
    d = BATCH_OUT / "attempts" / campaign_id / arm
    if not d.is_dir():
        return None
    best = None
    for p in sorted(d.iterdir()):
        if not p.is_dir() or not p.name.startswith("attempt-"):
            continue
        try:
            n = int(p.name.split("-", 1)[1])
        except ValueError:
            continue
        if best is None or n > best[0]:
            best = (n, p)
    if best is None:
        return None
    term_path = best[1] / "terminal.json"
    if not term_path.is_file():
        return None
    try:
        term = json.loads(term_path.read_text())
    except (OSError, ValueError):
        return None
    if not isinstance(term, dict):
        return None
    return best[0], term


def _finished_pairs_from_roster() -> list[str]:
    if not ROSTER.is_file():
        raise SystemExit("STOP: roster missing for durable-copy gate")
    doc = json.loads(ROSTER.read_text())
    starts = doc.get("starts") if isinstance(doc, dict) else None
    if not isinstance(starts, list):
        raise SystemExit("STOP: roster invalid for durable-copy gate")
    finished = []
    for start in starts:
        cid = str(start["campaign_id"])
        arms = [str(a) for a in start.get("arm_order") or []]
        ok = bool(arms)
        for arm in arms:
            found = _latest_attempt_terminal(cid, arm)
            if found is None:
                ok = False
                break
            _n, term = found
            if term.get("status") == "INFRASTRUCTURE_STOP" and term.get("retry_allowed") is True:
                ok = False
                break
        if ok:
            finished.append(cid)
    return finished


def _require_first_pair_copy_verified() -> None:
    from r1.c3 import a4_pilot_batch as PB
    pins, _, _ = PB.load_pins(PINS_FIRST)
    ids = pins.get("first_pair_campaign_ids") or pins.get("admissible_campaign_ids")
    if not isinstance(ids, list) or not ids:
        raise SystemExit("STOP: continuation refused: first-pair pin ids missing")
    cids = sorted({str(entry).split(":", 1)[0] for entry in ids})
    if len(cids) != 1:
        raise SystemExit("STOP: continuation refused: first-pair ids name multiple starts")
    cid = cids[0]
    arms = sorted({str(entry).split(":", 1)[1] for entry in ids if ":" in str(entry)})
    ok, reason = _pair_copy_receipt_ok(cid, verify_files=True)
    if not ok:
        raise SystemExit(f"STOP: continuation refused: first-pair durable copy is not verified ({reason})")
    receipt = json.loads((DURABLE_COPY_DIR / "pairs" / f"{cid}.json").read_text())
    copied_arms = sorted((receipt.get("arms") or {}).keys()) if isinstance(receipt.get("arms"), dict) else []
    if arms and not set(arms) <= set(copied_arms):
        raise SystemExit("STOP: continuation refused: first-pair durable copy lacks an arm")


def _require_resume_copy_gate() -> None:
    finished = _finished_pairs_from_roster()
    verified = 0
    for cid in finished:
        ok, _reason = _pair_copy_receipt_ok(cid, verify_files=False)
        if ok:
            verified += 1
    unverified = len(finished) - verified
    if unverified > 10:
        raise SystemExit(
            f"STOP: resume refused: {unverified} finished pairs have no verified durable copy (>10)")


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
        raise SystemExit(f"STOP: path outside root refused: {resolved}")
    return resolved


def _parse_utc(value, field: str) -> float:
    if not isinstance(value, str) or not value.strip():
        raise SystemExit(f"STOP: {field} is missing or not an ISO-8601 UTC string")
    try:
        dt = datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise SystemExit(f"STOP: {field} is not valid ISO-8601 UTC: {exc}") from None
    if dt.tzinfo is None:
        raise SystemExit(f"STOP: {field} lacks a UTC offset")
    return dt.astimezone(datetime.timezone.utc).timestamp()


def _proc_state_start(pid) -> tuple[str | None, int | None]:
    if type(pid) is not int or pid <= 0:
        return None, None
    try:
        stat = Path(f"/proc/{pid}/stat").read_bytes()
        rest = stat[stat.rindex(b")") + 2:].split()
        return rest[0].decode("ascii", "replace"), int(rest[19])
    except Exception:
        return None, None


REQUIRED_SERVICES = ("proposer", "sidecar", "watchdog", "backstop")


def _service_records(now: float) -> tuple[list[tuple[float, float]], dict, dict]:
    starts: dict[str, list[tuple[float, str, dict]]] = {}
    stops: dict[str, list[tuple[float, str, dict]]] = {}
    intervals: list[tuple[float, float]] = []
    scanned: list[str] = []
    candidates: list[Path] = []
    service_dir = ROOT / "service-records"
    if service_dir.is_dir():
        candidates.extend(sorted(service_dir.glob("*.json")))
    lease_dir = ROOT / "lease-records"
    if lease_dir.is_dir():
        candidates.extend(p for p in sorted(lease_dir.glob("*.json"))
                          if p.name.startswith("service-"))
    candidates.extend(p for p in sorted(ROOT.glob("service-*.json")) if p.is_file())
    seen_paths: set[Path] = set()
    for path in candidates:
        resolved = path.resolve()
        if resolved in seen_paths:
            continue
        seen_paths.add(resolved)
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as exc:
            raise SystemExit(f"STOP: service record {path} unreadable: {exc}") from None
        if not isinstance(doc, dict):
            raise SystemExit(f"STOP: service record {path} is not a JSON object")
        scanned.append(str(path))
        start_key = doc.get("started_utc", doc.get("start_utc"))
        stop_key = doc.get("stopped_utc", doc.get("ended_utc", doc.get("stop_utc")))
        if start_key is not None and stop_key is not None:
            start = _parse_utc(start_key, f"{path}: start time")
            end = _parse_utc(stop_key, f"{path}: stop time")
            if end < start:
                raise SystemExit(f"STOP: service record {path} ends before it starts")
            intervals.append((start, min(end, now)))
            continue
        event = str(doc.get("event") or doc.get("kind") or doc.get("record_type")
                    or doc.get("action") or "").strip().lower()
        if not event:
            if path.name.startswith("service-start"):
                event = "start"
            elif path.name.startswith("service-stop"):
                event = "stop"
        key = str(doc.get("service_id") or doc.get("service") or doc.get("service_name")
                  or doc.get("name") or doc.get("id") or "").strip()
        if not key:
            raise SystemExit(f"STOP: service record {path} lacks a service key")
        if event in ("start", "up", "started", "service_start"):
            ts = _parse_utc(doc.get("started_utc", doc.get("start_utc", doc.get("utc"))),
                            f"{path}: start time")
            starts.setdefault(key, []).append((ts, str(path), doc))
        elif event in ("stop", "down", "stopped", "service_stop"):
            ts = _parse_utc(doc.get("stopped_utc", doc.get("ended_utc", doc.get("stop_utc", doc.get("utc")))),
                            f"{path}: stop time")
            stops.setdefault(key, []).append((ts, str(path), doc))
        else:
            raise SystemExit(f"STOP: service record {path} has unknown event {event!r}")
    open_starts: dict[str, dict] = {}
    for key in sorted(set(starts) | set(stops)):
        st = sorted(starts.get(key, []), key=lambda item: (item[0], item[1]))
        sp = sorted(stops.get(key, []), key=lambda item: (item[0], item[1]))
        if len(sp) > len(st):
            raise SystemExit(f"STOP: service {key!r} has a stop record without a start record")
        if len(st) > len(sp) + 1:
            raise SystemExit(f"STOP: service {key!r} has more than one open start interval")
        for idx, (start_ts, start_path, start_doc) in enumerate(st):
            if idx < len(sp):
                stop_ts, stop_path, _ = sp[idx]
                if stop_ts < start_ts:
                    raise SystemExit(
                        f"STOP: service {key!r} stop {stop_path} precedes start {start_path}")
                intervals.append((start_ts, min(stop_ts, now)))
            else:
                intervals.append((start_ts, now))
                open_starts[key] = {"path": start_path, "doc": start_doc, "started_ts": start_ts}
    return intervals, {"scanned_files": scanned,
                       "service_keys": sorted(set(starts) | set(stops))}, open_starts


def _validate_open_service_starts(open_starts: dict, services=None) -> dict:
    service_dir = (ROOT / "service-records").resolve()
    host = socket.gethostname()
    summary: dict = {}
    for svc in (REQUIRED_SERVICES if services is None else services):
        rec = open_starts.get(svc)
        if rec is None:
            raise SystemExit(
                f"STOP: service-records has no open start record for {svc} "
                f"(both proposer and sidecar must be running)")
        path = Path(rec["path"])
        try:
            path.resolve().relative_to(service_dir)
        except ValueError:
            raise SystemExit(
                f"STOP: open service start record for {svc} is not under service-records/: {path}")
        doc = rec["doc"]
        started = doc.get("started_utc", doc.get("start_utc", doc.get("utc")))
        _parse_utc(started, f"{path}: start time")
        pid = doc.get("pid")
        if type(pid) is not int or pid <= 0:
            raise SystemExit(
                f"STOP: open service start record {path} lacks a positive integer process id")
        ticks = doc.get("start_ticks")
        if type(ticks) is not int or ticks <= 0:
            raise SystemExit(
                f"STOP: open service start record {path} lacks positive integer start ticks")
        rec_host = doc.get("host")
        if not isinstance(rec_host, str) or not rec_host.strip():
            raise SystemExit(f"STOP: open service start record {path} lacks host")
        if rec_host.strip() != host:
            raise SystemExit(
                f"STOP: open service start record {path} host {rec_host!r} differs from {host!r}")
        state, actual_ticks = _proc_state_start(pid)
        if state is None or state in ("Z", "X"):
            raise SystemExit(
                f"STOP: service {svc} process {pid} named by {path} is not alive")
        if actual_ticks != ticks:
            raise SystemExit(
                f"STOP: service {svc} process {pid} start ticks {actual_ticks} "
                f"differ from recorded {ticks}")
        summary[svc] = {"path": str(path), "started_utc": started, "pid": pid,
                        "start_ticks": ticks, "host": rec_host.strip()}
    return summary


def _require_allocation_token() -> None:
    """Refuse first-pair, continuation and resume unless the env token matches
    the allocation-token digest recorded in the open backstop start record."""
    token = os.environ.get("A4_ALLOCATION_TOKEN")
    if not isinstance(token, str) or not token.strip():
        raise SystemExit("STOP: A4_ALLOCATION_TOKEN is missing")
    token = token.strip()
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    _intervals, _detail, open_starts = _service_records(time.time())
    rec = open_starts.get("backstop")
    if rec is None:
        raise SystemExit("STOP: no open backstop start record for allocation token check")
    doc = rec.get("doc") or {}
    expected = doc.get("allocation_token_sha256")
    if not isinstance(expected, str) or len(expected) != 64:
        raise SystemExit("STOP: backstop start record lacks allocation_token_sha256")
    if digest != expected:
        raise SystemExit("STOP: A4_ALLOCATION_TOKEN differs from the running allocation")


def _require_running_services() -> None:
    limit_path = ROOT / "pair-hours-limit.json"
    if limit_path.exists():
        raise SystemExit(f"STOP: pair-hours limit was reached; {limit_path} exists")
    _intervals, _detail, open_starts = _service_records(time.time())
    _validate_open_service_starts(open_starts)


def _require_running_watchdog() -> None:
    _intervals, _detail, open_starts = _service_records(time.time())
    _validate_open_service_starts(open_starts, services=("watchdog",))


class WatchdogLost(RuntimeError):
    """The pair-hours watchdog is missing or dead at a batch operation boundary."""


def _watchdog_guarded_runner():
    from r1.c3 import a4_campaign_runner as R
    inner = R.run_campaign_from_manifest

    def runner(*args, **kwargs):
        try:
            _require_running_watchdog()
        except SystemExit as exc:
            raise WatchdogLost(str(exc)) from None
        return inner(*args, **kwargs)

    return runner


def _lease_intervals(now: float, job_id: str | None = None, details: dict | None = None) -> list[tuple[float, float]]:
    intervals: list[tuple[float, float]] = []
    lease_dir = ROOT / "lease-records"
    release_paths: set[Path] = set()
    if not lease_dir.is_dir():
        return intervals
    for path in sorted(lease_dir.glob("lease-release-*.json")):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as exc:
            raise SystemExit(f"STOP: lease release record {path} unreadable: {exc}") from None
        if not isinstance(doc, dict):
            raise SystemExit(f"STOP: lease release record {path} is not a JSON object")
        start = _parse_utc(doc.get("started_utc"), f"{path}: started_utc")
        end = _parse_utc(doc.get("ended_utc"), f"{path}: ended_utc")
        if end < start:
            raise SystemExit(f"STOP: lease release record {path} ends before it starts")
        intervals.append((start, min(end, now)))
        if "running_record_path" in doc:
            release_paths.add(Path(str(doc["running_record_path"])).resolve())
        if details is not None:
            details["lease_records"].append({"path": str(path), "kind": "release",
                                             "started_utc": doc.get("started_utc"),
                                             "ended_utc": doc.get("ended_utc")})
    env_current = os.environ.get("PAPERB_A4_LEASE_RUNNING_RECORD")
    current_path = Path(env_current).resolve() if env_current else None
    if details is not None and current_path is not None:
        details["current_lease_running_record"] = str(current_path)
    for path in sorted(lease_dir.glob("lease-running-*.json")):
        resolved = path.resolve()
        if resolved in release_paths:
            continue
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as exc:
            raise SystemExit(f"STOP: lease running record {path} unreadable: {exc}") from None
        if not isinstance(doc, dict):
            raise SystemExit(f"STOP: lease running record {path} is not a JSON object")
        start = _parse_utc(doc.get("lease_started_utc", doc.get("started_utc")),
                           f"{path}: lease_started_utc")
        is_current = current_path is not None and resolved == current_path
        if not is_current and current_path is None and job_id is not None \
                and doc.get("lease_job_id") == job_id:
            is_current = True
        if is_current:
            intervals.append((start, now))
            if details is not None:
                details["lease_records"].append({"path": str(path), "kind": "current",
                                                 "started_utc": doc.get("lease_started_utc"),
                                                 "counted_to_utc": _utc()})
            continue
        suffix = path.name[len("lease-running-"):]
        end_path = lease_dir / ("lease-guardian-end-" + suffix)
        if end_path.is_file():
            try:
                end_doc = json.loads(end_path.read_text())
            except (OSError, ValueError) as exc:
                raise SystemExit(f"STOP: guardian end record {end_path} unreadable: {exc}") from None
            if not isinstance(end_doc, dict):
                raise SystemExit(f"STOP: guardian end record {end_path} is not a JSON object")
            end = _parse_utc(end_doc.get("ended_utc"), f"{end_path}: ended_utc")
            if end < start:
                raise SystemExit(f"STOP: guardian end record {end_path} ends before lease start")
            intervals.append((start, min(end, now)))
            if details is not None:
                details["lease_records"].append({"path": str(path), "kind": "guardian_end",
                                                 "started_utc": doc.get("lease_started_utc"),
                                                 "ended_utc": end_doc.get("ended_utc"),
                                                 "end_record": str(end_path)})
            continue
        state, ticks = _proc_state_start(doc.get("lease_wrapper_pid"))
        if state is not None and state != "Z" and ticks is not None \
                and ticks == doc.get("lease_wrapper_start_ticks"):
            intervals.append((start, now))
            if details is not None:
                details["lease_records"].append({"path": str(path), "kind": "wrapper_alive",
                                                 "started_utc": doc.get("lease_started_utc"),
                                                 "counted_to_utc": _utc()})
            continue
        raise SystemExit(
            f"STOP: earlier lease {path.name} has no release record and its last process "
            "end cannot be shown; refusing to treat a killed job as free")
    return intervals


def _union_interval_hours(intervals: list[tuple[float, float]], now: float) -> float:
    cleaned = []
    for start, end in intervals:
        if end < start:
            raise SystemExit("STOP: pair-hours interval ends before it starts")
        if end == start:
            continue
        cleaned.append((start, min(end, now)))
    cleaned.sort()
    total = 0.0
    cur_start = cur_end = None
    for start, end in cleaned:
        if cur_start is None:
            cur_start, cur_end = start, end
        elif start <= cur_end:
            cur_end = max(cur_end, end)
        else:
            total += cur_end - cur_start
            cur_start, cur_end = start, end
    if cur_start is not None:
        total += cur_end - cur_start
    hours = total / 3600.0
    if not math.isfinite(hours) or hours < 0:
        raise SystemExit("STOP: computed pair_hours_before is invalid")
    return hours


def _used_pair_hours(now: float | None = None) -> float:
    if now is None:
        now = time.time()
    intervals = _lease_intervals(now)
    service_intervals, _service_detail, _open_starts = _service_records(now)
    intervals.extend(service_intervals)
    return _union_interval_hours(intervals, now)


def _pair_hours_before(job_id: str, tag: str) -> float:
    now = time.time()
    details: dict = {"schema": "paperb_a4_pair_hours_before/v1", "job_id": job_id,
                     "tag": tag, "computed_utc": _utc(), "lease_records": [],
                     "service_records": [], "running_services": {},
                     "current_lease_running_record": None}
    intervals = _lease_intervals(now, job_id=job_id, details=details)
    service_intervals, service_detail, open_starts = _service_records(now)
    details["running_services"] = _validate_open_service_starts(open_starts)
    intervals.extend(service_intervals)
    details["service_records"] = service_detail
    hours = _union_interval_hours(intervals, now)
    details["pair_hours_before"] = hours
    START_CHECKS.mkdir(parents=True, exist_ok=True, mode=0o700)
    receipt = START_CHECKS / f"pair-hours-{tag}-{job_id}-{_utc().replace(':', '')}.json"
    receipt.write_text(json.dumps(details, indent=1, sort_keys=True, allow_nan=False) + "\n")
    _print({"pair_hours_before": hours, "job_id": job_id, "tag": tag,
            "receipt": str(receipt), "receipt_sha256": _sha256(receipt)})
    return hours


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


def _count_word(value: int) -> str:
    return {2: "two", 3: "three"}.get(int(value), str(int(value)))


def _admitted_ids(pins_path: Path, *, first_pair: bool = False) -> list[str]:
    """Campaign-arm ids admitted by a pin file, from the roster when available."""
    from r1.c3 import a4_pilot_batch as PB
    roster_doc = None
    if ROSTER.is_file():
        roster_doc = PB._load_roster(ROSTER)
    pins, _, _ = PB.load_pins(pins_path, roster=roster_doc)
    if first_pair:
        ids = pins.get("first_pair_campaign_ids") or pins.get("admissible_campaign_ids") \
            or pins.get("campaign_ids") or []
    else:
        ids = pins.get("admissible_campaign_ids") or pins.get("campaign_ids") or []
    if not isinstance(ids, list) or not ids:
        raise SystemExit("STOP: pins admit no campaign ids")
    if roster_doc is not None:
        matched = []
        for start in roster_doc.get("starts") or []:
            cid = str(start.get("campaign_id"))
            for arm in start.get("arm_order") or []:
                if any(PB._admissible_match(entry, {"campaign_id": cid, "arm": str(arm)})
                       for entry in ids):
                    matched.append(f"{cid}:{arm}")
        if matched:
            return matched
    return [str(entry) for entry in ids]


def _audit_fits_used() -> int:
    used = 0
    if not AUDIT_ROOT.is_dir():
        return 0
    for audit_dir in sorted(p for p in AUDIT_ROOT.iterdir() if p.is_dir()):
        out = audit_dir / "out"
        from_records = None
        record = out / "audit_records.json"
        if record.is_file():
            try:
                doc = json.loads(record.read_text())
            except (OSError, ValueError):
                doc = None
            if isinstance(doc, dict):
                fits = doc.get("audit_fits")
                if isinstance(fits, dict) and type(fits.get("used")) is int and fits["used"] >= 0:
                    from_records = int(fits["used"])
                else:
                    rows = doc.get("campaigns")
                    if isinstance(rows, list):
                        from_records = AUDIT_FITS_PER_CAMPAIGN * sum(
                            1 for row in rows
                            if isinstance(row, dict) and row.get("status") == "COMPLETE")
        from_state = None
        state = out / "audit_fits_state.json"
        if state.is_file():
            try:
                doc = json.loads(state.read_text())
            except (OSError, ValueError):
                doc = None
            if isinstance(doc, dict) and doc.get("schema") == "paperb_a4_audit_fits_state/v1" \
                    and type(doc.get("fits_started")) is int and doc["fits_started"] >= 0:
                from_state = int(doc["fits_started"])
        if from_records is not None or from_state is not None:
            used += max(from_records or 0, from_state or 0)
    return used


def _remaining_batch_need() -> tuple[int, int]:
    completed = _completed_campaigns()
    total_audit_fits = int(_pin_limits(PINS_FULL)["audit_fits"])
    remaining_campaigns = max(0, len(_admitted_ids(PINS_FULL)) - completed)
    remaining_audits = max(0, total_audit_fits - _audit_fits_used())
    return remaining_campaigns, remaining_audits


def cmd_first_pair(job_id: str) -> int:
    job_id = _check_job_id(job_id)
    if BATCH_OUT.exists():
        raise SystemExit(f"STOP: first-pair output exists; use continuation/resume: {BATCH_OUT}")
    from r1.c3 import a4_pilot_batch as PB
    first_limits = _pin_limits(PINS_FIRST)
    _require_running_services()
    _require_allocation_token()
    first_ids = _admitted_ids(PINS_FIRST, first_pair=True)
    _start_check("first-pair-" + job_id, len(first_ids), int(first_limits["audit_fits"]))
    pair_hours_before = _pair_hours_before(job_id, "first-pair")
    result = PB.run_batch(ROSTER, PINS_FIRST, BATCH_OUT, observed=None,
                          campaign_runner=_watchdog_guarded_runner(),
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id,
                          pair_hours_before=pair_hours_before)
    _print(result)
    return 0 if result.get("status") == "COMPLETE" else 2


def _require_first_pair_complete() -> None:
    need = len(_admitted_ids(PINS_FIRST, first_pair=True))
    result_path = BATCH_OUT / "batch_result.json"
    if not result_path.is_file():
        raise SystemExit("STOP: first-pair batch_result.json is missing")
    result = json.loads(result_path.read_text())
    if result.get("status") != "COMPLETE" or int(result.get("campaigns_total", -1)) != need \
            or int(result.get("campaigns_completed", -1)) != need:
        raise SystemExit(f"STOP: first pair is not COMPLETE ({need}/{need}); continuation waits for it")
    attempts = _latest_attempt_dirs()
    complete = 0
    for att in attempts:
        try:
            terminal = json.loads((att / "terminal.json").read_text())
        except (OSError, ValueError):
            continue
        if terminal.get("status") == "COMPLETE":
            complete += 1
    if len(attempts) != need or complete != need:
        raise SystemExit(
            f"STOP: first-pair attempts are not exactly {_count_word(need)} COMPLETE campaigns")


def cmd_continuation(job_id: str) -> int:
    job_id = _check_job_id(job_id)
    _require_first_pair_complete()
    _require_first_pair_copy_verified()
    remaining_campaigns, remaining_audits = _remaining_batch_need()
    _require_running_services()
    _require_allocation_token()
    _start_check("continuation-" + job_id, remaining_campaigns, remaining_audits)
    from r1.c3 import a4_pilot_batch as PB
    pair_hours_before = _pair_hours_before(job_id, "continuation")
    result = PB.run_batch(ROSTER, PINS_FULL, BATCH_OUT, observed=None,
                          campaign_runner=_watchdog_guarded_runner(),
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id,
                          pair_hours_before=pair_hours_before)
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
    try:
        ids = _admitted_ids(PINS_FIRST, first_pair=True)
    except Exception:
        return False
    if not ids:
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
    _require_resume_copy_gate()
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
    _require_running_services()
    _require_allocation_token()
    _start_check("resume-" + job_id, remaining_campaigns, remaining_audits)
    pair_hours_before = _pair_hours_before(job_id, "resume-" + phase)
    result = PB.run_batch(ROSTER, pins_path, BATCH_OUT, observed=None,
                          campaign_runner=_watchdog_guarded_runner(),
                          repo_root=SRC, harness_root=HARNESS, job_id=job_id,
                          pair_hours_before=pair_hours_before)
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


class AuditSealError(RuntimeError):
    """A fixed refusal from the sealed summary entry point."""


def _split_published_spec(spec: str, option: str) -> tuple[str, str]:
    if not isinstance(spec, str) or ":" not in spec:
        raise AuditSealError(f"--{option} must be COMMIT:PATH")
    commit, _, rel = spec.partition(":")
    if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
        raise AuditSealError(f"--{option} COMMIT must be a full 40-hex commit")
    if not rel or rel.startswith("/") or "\\" in rel or any(
            part in ("", ".", "..") for part in rel.split("/")):
        raise AuditSealError(f"--{option} PATH must be a clean relative file path")
    return commit, rel


def _read_published_audit_seal(spec: str) -> tuple[dict, str, str, str]:
    commit, rel = _split_published_spec(spec, "audit-seal-commit")
    src = ROOT / "src"
    try:
        subprocess.check_output(
            ["git", "-C", str(src), "fetch", "--no-tags", "origin",
             "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"],
            text=True, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        raise AuditSealError(
            f"cannot fetch origin/coord/coordinator: {exc.stderr.strip()}") from None
    ancestor = subprocess.run(
        ["git", "-C", str(src), "merge-base", "--is-ancestor", commit,
         "refs/remotes/origin/coord/coordinator"],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if ancestor.returncode != 0:
        raise AuditSealError("audit-seal commit is not contained in origin/coord/coordinator")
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
    except subprocess.CalledProcessError:
        raise AuditSealError("audit-seal commit or path not found") from None
    if resolved != commit:
        raise AuditSealError("audit-seal commit resolved to a different object")
    if kind != "blob":
        raise AuditSealError("published audit-seal path is not a file")
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise AuditSealError("published audit-seal is not valid JSON") from None
    if not isinstance(doc, dict) or doc.get("schema") != AUDIT_SEAL_SCHEMA:
        raise AuditSealError("published audit-seal has the wrong schema")
    return doc, hashlib.sha256(raw).hexdigest(), commit, rel


def _strict_json_obj(raw: bytes, what: str) -> dict:
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise AuditSealError(f"duplicate JSON key in {what}")
            out[key] = value
        return out

    def constant(value):
        raise AuditSealError(f"non-finite JSON constant in {what}")

    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                         parse_constant=constant)
    except AuditSealError:
        raise
    except (UnicodeDecodeError, ValueError):
        raise AuditSealError(f"invalid JSON in {what}") from None
    if not isinstance(doc, dict):
        raise AuditSealError(f"{what} is not a JSON object")
    return doc


def _hex64(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value)


def _seal_digest(doc: dict, key: str) -> str:
    value = doc.get(key)
    if not _hex64(value):
        raise AuditSealError(f"audit-seal field {key} is missing or invalid")
    return value


def _canonical_json_bytes(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _audit_inside_root(path: Path) -> Path:
    try:
        resolved = Path(path).resolve()
    except Exception:
        raise AuditSealError("unsafe path in audit identity record") from None
    root = ROOT.resolve()
    if resolved != root and root not in resolved.parents:
        raise AuditSealError("audit identity path outside root")
    return resolved


def _load_strict_file(path: Path, what: str) -> tuple[dict, bytes]:
    try:
        raw = path.read_bytes()
    except OSError:
        raise AuditSealError(f"{what} is missing or unreadable") from None
    return _strict_json_obj(raw, what), raw


def _admissible_match(entries: list[str], cid: str, arm: str) -> bool:
    return any(e in (cid, f"{cid}:{arm}", f"{cid}/{arm}") for e in entries)


def _attempt_dirs_for(cid: str, arm: str) -> list[tuple[int, Path]]:
    base = BATCH_OUT / "attempts" / cid / arm
    if not base.is_dir():
        return []
    out = []
    for p in sorted(base.iterdir()):
        if not p.is_dir():
            continue
        name = p.name
        if name.startswith("attempt-") and name[8:].isdigit():
            out.append((int(name[8:]), p))
    out.sort(key=lambda x: x[0])
    if out:
        nums = [n for n, _ in out]
        if nums != list(range(1, max(nums) + 1)):
            raise AuditSealError("attempt_directories_not_contiguous")
    return out


def _finite_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _format_issue_counts(issues: dict[str, int]) -> str:
    parts = [f"{k}:{int(issues[k])}" for k in sorted(issues) if issues[k]]
    return " ".join(parts) if parts else "none"


def _roster_assigned(roster_path: Path, pins_doc: dict):
    """Derive assigned identities from the frozen roster and pins-full."""
    from r1.c3 import a4_pilot_batch as PB

    roster_doc, roster_raw = _load_strict_file(roster_path, "roster")
    try:
        PB._load_roster(roster_path)
    except Exception:
        raise AuditSealError("roster invalid") from None
    bindings = pins_doc.get("bindings") if isinstance(pins_doc.get("bindings"), dict) else {}
    seed_reg = bindings.get("seed_registry") if isinstance(bindings.get("seed_registry"), dict) else {}
    if isinstance(seed_reg.get("sha256"), str) and _hex64(seed_reg.get("sha256")):
        if hashlib.sha256(roster_raw).hexdigest() != seed_reg["sha256"]:
            raise AuditSealError("roster digest differs from pins")
    admissible = pins_doc.get("admissible_campaign_ids") or pins_doc.get("campaign_ids")
    if not isinstance(admissible, list) or not admissible or not all(isinstance(x, str) for x in admissible):
        raise AuditSealError("pins admissible_campaign_ids are required")
    starts_by_cid: dict[str, dict] = {}
    starts_order: list[dict] = []
    roster_entries = set()
    starts = roster_doc.get("starts")
    if not isinstance(starts, list) or not starts:
        raise AuditSealError("roster has no starts")
    for start in starts:
        if not isinstance(start, dict) or not isinstance(start.get("campaign_id"), str) \
                or not start.get("campaign_id") or not isinstance(start.get("arm_order"), list) \
                or not start.get("arm_order") or not isinstance(start.get("task"), str) \
                or type(start.get("start_seed")) is not int \
                or not isinstance(start.get("audit_seeds"), list):
            raise AuditSealError("roster start is invalid")
        cid_s = start["campaign_id"]
        if cid_s in starts_by_cid:
            raise AuditSealError("roster repeats a campaign id")
        starts_by_cid[cid_s] = start
        starts_order.append(start)
        for arm_s in start["arm_order"]:
            if not isinstance(arm_s, str) or not arm_s:
                raise AuditSealError("roster arm is invalid")
            roster_entries.update((cid_s, f"{cid_s}:{arm_s}", f"{cid_s}/{arm_s}"))
    issues: dict[str, int] = {}
    seen_entries = set()
    matched_any = set()
    for entry in admissible:
        if entry in seen_entries:
            issues["pins_identity_duplicate"] = issues.get("pins_identity_duplicate", 0) + 1
        seen_entries.add(entry)
        matched_entry = False
        for cid_s, start in starts_by_cid.items():
            for arm_s in [str(a) for a in start["arm_order"]]:
                if _admissible_match([entry], cid_s, arm_s):
                    matched_any.add((cid_s, arm_s))
                    matched_entry = True
        if not matched_entry:
            issues["pins_identity_unknown"] = issues.get("pins_identity_unknown", 0) + 1
    assigned: list[tuple[str, str, dict]] = []
    for start in starts_order:
        cid_s = str(start["campaign_id"])
        arms_s = [str(a) for a in start["arm_order"]]
        selected = [a for a in arms_s if (cid_s, a) in matched_any]
        if not selected:
            continue
        if set(selected) != set(arms_s):
            issues["assigned_start_incomplete"] = issues.get("assigned_start_incomplete", 0) + 1
            continue
        for arm in arms_s:
            assigned.append((cid_s, arm, start))
    return roster_doc, starts_by_cid, assigned, issues


def _reconcile_assigned_sources(roster_path: Path, pins_doc: dict,
                                forecast_digests: dict, *, check_pair_checks: bool):
    """Independently reconcile all frozen assigned identities, attempts and pair checks."""
    from r1.c3 import a4_campaign_runner as R
    from r1.c3 import a4_pair_check as PC
    from r1.c3.d3.snapshots import config_sha256

    roster_doc, starts_by_cid, assigned, issues = _roster_assigned(roster_path, pins_doc)
    if issues:
        raise AuditSealError("audit preflight refused: " + _format_issue_counts(issues))
    limits = pins_doc.get("limits") if isinstance(pins_doc.get("limits"), dict) else {}
    max_attempts = limits.get("max_attempts", 2)
    if type(max_attempts) is not int or max_attempts < 1 or max_attempts > 2:
        raise AuditSealError("pins max_attempts is invalid")
    contexts: dict[tuple[str, str], dict] = {}
    for cid_s, arm, start in assigned:
        key = (cid_s, arm)
        try:
            attempts = _attempt_dirs_for(cid_s, arm)
        except AuditSealError:
            issues["attempt_dirs_not_contiguous"] = issues.get("attempt_dirs_not_contiguous", 0) + 1
            continue
        if not attempts:
            issues["attempt_missing"] = issues.get("attempt_missing", 0) + 1
            continue
        if len(attempts) > max_attempts:
            issues["attempt_limit"] = issues.get("attempt_limit", 0) + 1
            continue
        accepted = None
        invalid_identity = False
        for idx, (num, adir) in enumerate(attempts):
            is_last = idx == len(attempts) - 1
            try:
                adir_resolved = _audit_inside_root(adir)
                intent, _raw = _load_strict_file(adir / "intent.json", "attempt intent")
                terminal, _raw = _load_strict_file(adir / "terminal.json", "attempt terminal")
            except AuditSealError:
                issues["attempt_record_missing"] = issues.get("attempt_record_missing", 0) + 1
                invalid_identity = True
                break
            if intent.get("schema") != R.INTENT_SCHEMA or terminal.get("schema") != R.TERMINAL_SCHEMA:
                issues["attempt_schema_invalid"] = issues.get("attempt_schema_invalid", 0) + 1
                invalid_identity = True
                break
            for field in ("campaign_id", "arm", "task", "start_seed"):
                expected = (cid_s if field == "campaign_id" else arm if field == "arm"
                            else start["task"] if field == "task" else start["start_seed"])
                if intent.get(field) != terminal.get(field) or terminal.get(field) != expected:
                    issues["attempt_identity_mismatch"] = issues.get("attempt_identity_mismatch", 0) + 1
                    invalid_identity = True
                    break
            if invalid_identity:
                break
            if type(intent.get("attempt")) is not int or intent.get("attempt") != num \
                    or type(terminal.get("attempt")) is not int or terminal.get("attempt") != num:
                issues["attempt_number_mismatch"] = issues.get("attempt_number_mismatch", 0) + 1
                invalid_identity = True
                break
            if not is_last:
                if terminal.get("status") != "INFRASTRUCTURE_STOP" \
                        or terminal.get("retry_allowed") is not True:
                    issues["attempt_superseded_invalid"] = issues.get("attempt_superseded_invalid", 0) + 1
                    invalid_identity = True
                    break
                continue
            if terminal.get("status") != "COMPLETE":
                issues["attempt_not_complete"] = issues.get("attempt_not_complete", 0) + 1
                invalid_identity = True
                break
            mpath_raw, msha = terminal.get("manifest_path"), terminal.get("manifest_sha256")
            if intent.get("manifest_path") != mpath_raw or intent.get("manifest_sha256") != msha:
                raise AuditSealError("intent and terminal manifest bindings differ")
            if not isinstance(mpath_raw, str) or not _hex64(msha):
                raise AuditSealError("attempt manifest path or digest is invalid")
            mpath = _audit_inside_root(Path(mpath_raw))
            manifest, mraw = _load_strict_file(mpath, "campaign manifest")
            if hashlib.sha256(mraw).hexdigest() != msha:
                raise AuditSealError("manifest differs from the attempt digest")
            if manifest.get("schema") != R.SCHEMA or not isinstance(manifest.get("a4"), dict):
                raise AuditSealError("campaign manifest schema is invalid")
            a4 = manifest["a4"]
            mstart = a4.get("start") if isinstance(a4.get("start"), dict) else {}
            if a4.get("arm") != arm or mstart.get("campaign_id") != cid_s \
                    or mstart.get("task") != start["task"] \
                    or mstart.get("start_seed") != start["start_seed"] \
                    or mstart.get("repetition") != 0:
                raise AuditSealError("campaign manifest identity differs from roster")
            if a4.get("arm_order") != list(start["arm_order"]) \
                    or a4.get("audit_seeds") != list(start["audit_seeds"]):
                raise AuditSealError("campaign manifest roster fields differ")
            if isinstance(pins_doc.get("code_commit"), str) and a4.get("code_commit") is not None \
                    and a4.get("code_commit") != pins_doc["code_commit"]:
                raise AuditSealError("campaign manifest code commit differs from pins")
            cdir_raw = terminal.get("campaign_dir")
            if not isinstance(cdir_raw, str) or not cdir_raw:
                raise AuditSealError("attempt terminal lacks campaign_dir")
            cdir = _audit_inside_root(Path(cdir_raw))
            if cdir != adir_resolved and adir_resolved not in cdir.parents:
                raise AuditSealError("campaign_dir is outside the accepted attempt")
            if not cdir.is_dir() or cdir.name != cid_s:
                raise AuditSealError("campaign_dir is missing or names another campaign")
            snap, _sraw = _load_strict_file(cdir / "snapshots" / "final.json", "final snapshot")
            if snap.get("schema") != "r1_d3_snapshot/v1" \
                    or snap.get("instance_id") != cid_s or snap.get("arm") != arm \
                    or snap.get("node") != start["task"] or int(snap.get("repetition", -1)) != 0:
                raise AuditSealError("final snapshot identity differs from roster or attempt")
            start_cfg = snap.get("start_config")
            incumbent_cfg = snap.get("incumbent_config")
            if not isinstance(start_cfg, dict) or not start_cfg \
                    or not isinstance(incumbent_cfg, dict) or not incumbent_cfg:
                raise AuditSealError("final snapshot configurations are invalid")
            start_sha = config_sha256(start_cfg)
            incumbent_sha = config_sha256(incumbent_cfg)
            if snap.get("config_sha256") != incumbent_sha:
                raise AuditSealError("final snapshot config digest differs from its contents")
            if not _hex64(terminal.get("start_files_sha256")) \
                    or terminal.get("start_files_sha256") != start_sha:
                raise AuditSealError("attempt start configuration digest differs from the start snapshot")
            ledger_path = cdir / "a4_ledger.jsonl"
            if not ledger_path.is_file() or ledger_path.is_symlink():
                raise AuditSealError("campaign prediction ledger is missing")
            ledger_sha = _sha256(ledger_path)
            if terminal.get("prediction_ledger_sha256") is not None \
                    and terminal.get("prediction_ledger_sha256") != ledger_sha:
                raise AuditSealError("attempt prediction ledger digest differs")
            fkey = (cid_s, arm, num)
            if forecast_digests.get(fkey) != ledger_sha:
                issues["forecast_digest_mismatch"] = issues.get("forecast_digest_mismatch", 0) + 1
                invalid_identity = True
                break
            accepted = {
                "campaign_dir": cdir, "attempt": num, "attempt_dir": adir_resolved,
                "start_config": start_cfg, "start_sha": start_sha,
                "incumbent_config": incumbent_cfg, "incumbent_sha": incumbent_sha,
                "manifest_doc": manifest, "manifest_path": mpath,
                "terminal": terminal, "intent": intent,
            }
        if invalid_identity or accepted is None:
            continue
        contexts[key] = accepted
    if check_pair_checks:
        by_start: dict[str, tuple[dict, list[str]]] = {}
        for cid_s, arm, start in assigned:
            if cid_s not in by_start:
                by_start[cid_s] = (start, [])
            by_start[cid_s][1].append(arm)
        for cid_s, (start, arms) in by_start.items():
            if any((cid_s, a) not in contexts for a in arms):
                continue
            safe = re.sub(r"[^A-Za-z0-9_.-]", "_", cid_s) or "start"
            pair_path = BATCH_OUT / "pair-checks" / f"{safe}.json"
            if pair_path.is_symlink() or not pair_path.is_file():
                issues["pair_check_missing"] = issues.get("pair_check_missing", 0) + 1
                continue
            try:
                pair_doc = _strict_json_obj(pair_path.read_bytes(), "pair check")
            except (OSError, AuditSealError):
                issues["pair_check_invalid"] = issues.get("pair_check_invalid", 0) + 1
                continue
            if not isinstance(pair_doc, dict) or pair_doc.get("schema") != PC.PRIVATE_SCHEMA:
                issues["pair_check_invalid"] = issues.get("pair_check_invalid", 0) + 1
                continue
            if pair_doc.get("status") != "pass":
                issues["pair_check_failed"] = issues.get("pair_check_failed", 0) + 1
                continue
            pair_arms = pair_doc.get("arms")
            if pair_doc.get("campaign_id") != cid_s or pair_doc.get("task") != start["task"] \
                    or pair_doc.get("start_seed") != start["start_seed"] \
                    or not isinstance(pair_arms, list) or len(pair_arms) != len(arms) \
                    or set(str(a) for a in pair_arms) != set(arms):
                issues["pair_check_identity_mismatch"] = issues.get(
                    "pair_check_identity_mismatch", 0) + 1
                continue
            manifests = {a: contexts[(cid_s, a)]["manifest_doc"] for a in arms}
            attempt_dirs = {a: contexts[(cid_s, a)]["attempt_dir"] for a in arms}
            terminals = {a: contexts[(cid_s, a)]["terminal"] for a in arms}
            try:
                checked = PC.check_pair(start, manifests, attempt_dirs, terminals)
            except (PC.PairCheckError, OSError, ValueError):
                issues["pair_check_failed"] = issues.get("pair_check_failed", 0) + 1
                continue
            status = checked.get("public", {}).get("status") if isinstance(checked, dict) else None
            if status != "pass":
                issues["pair_check_failed"] = issues.get("pair_check_failed", 0) + 1
    if issues:
        raise AuditSealError("audit preflight refused: " + _format_issue_counts(issues))
    return roster_doc, starts_by_cid, contexts


def _validate_plan_rows(plan: dict, starts_by_cid: dict, pins_doc: dict,
                        contexts: dict) -> None:
    from r1.c3.d3.snapshots import config_sha256

    admissible = pins_doc.get("admissible_campaign_ids") or pins_doc.get("campaign_ids")
    campaigns = plan.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditSealError("plan has no campaigns")
    plan_keys: set[tuple[str, str]] = set()
    for row in campaigns:
        if not isinstance(row, dict):
            raise AuditSealError("plan row is not an object")
        cid = row.get("campaign_id")
        arm = row.get("arm")
        if not isinstance(cid, str) or not cid or not isinstance(arm, str) or not arm:
            raise AuditSealError("plan row lacks campaign identity")
        key = (cid, arm)
        if key in plan_keys:
            raise AuditSealError("duplicate plan row")
        plan_keys.add(key)
        if cid not in starts_by_cid or arm not in [str(a) for a in starts_by_cid[cid]["arm_order"]]:
            raise AuditSealError("plan row campaign or arm is not in the frozen roster")
        if not isinstance(admissible, list) or not _admissible_match(admissible, cid, arm):
            raise AuditSealError("plan row campaign or arm is not in the frozen pins")
        ctx = contexts.get(key)
        if ctx is None:
            raise AuditSealError("plan row has no accepted attempt for this campaign and arm")
        start = starts_by_cid[cid]
        if row.get("terminal_status") != "COMPLETE":
            raise AuditSealError("plan row terminal status is not COMPLETE")
        if row.get("node") != start["task"] or row.get("start_seed") != start["start_seed"] \
                or row.get("audit_seeds") != list(start["audit_seeds"]):
            raise AuditSealError("plan row roster fields differ")
        if isinstance(row.get("attempt"), int) and row.get("attempt") != ctx["attempt"]:
            raise AuditSealError("plan row attempt differs from the accepted attempt")
        if type(row.get("attempt")) is not int:
            raise AuditSealError("plan row lacks an accepted attempt number")
        raw_dir = row.get("campaign_dir")
        if not isinstance(raw_dir, str) or not raw_dir:
            raise AuditSealError("plan row lacks campaign_dir")
        if _audit_inside_root(Path(raw_dir)) != ctx["campaign_dir"]:
            raise AuditSealError("plan row campaign_dir is not the accepted attempt directory")
        configs = row.get("configs")
        if not isinstance(configs, list) or len(configs) != 2:
            raise AuditSealError("plan row lacks start/final configs")
        by_role = {}
        for entry in configs:
            if not isinstance(entry, dict) or entry.get("role") not in ("start", "final") \
                    or entry.get("role") in by_role:
                raise AuditSealError("plan config roles are invalid")
            if not _hex64(entry.get("config_sha256")) or not isinstance(entry.get("config"), dict):
                raise AuditSealError("plan config entry is incomplete")
            by_role[entry["role"]] = entry
        if set(by_role) != {"start", "final"}:
            raise AuditSealError("plan config roles are incomplete")
        start_entry, final_entry = by_role["start"], by_role["final"]
        if start_entry["config"] != ctx["start_config"] \
                or start_entry["config_sha256"] != ctx["start_sha"] \
                or config_sha256(start_entry["config"]) != start_entry["config_sha256"]:
            raise AuditSealError("plan start configuration differs from the frozen start snapshot")
        if final_entry["config"] != ctx["incumbent_config"] \
                or final_entry["config_sha256"] != ctx["incumbent_sha"]:
            raise AuditSealError("plan final configuration differs from the frozen final snapshot")
    if plan_keys != set(contexts):
        raise AuditSealError(
            f"plan rows differ from accepted attempts: plan={len(plan_keys)} "
            f"accepted={len(contexts)}")
    return None


def _validate_plan_against_sources(plan: dict, roster_path: Path, pins_doc: dict,
                                   forecast_digests: dict) -> dict:
    from r1.c3.d3.snapshots import config_sha256  # noqa: F401

    _roster_doc, starts_by_cid, contexts = _reconcile_assigned_sources(
        roster_path, pins_doc, forecast_digests, check_pair_checks=True)
    _validate_plan_rows(plan, starts_by_cid, pins_doc, contexts)
    return contexts


def _rebuild_final_config(plan: dict, audit_records: dict, contexts: dict) -> None:
    """Rebuild every plan row's final digest and bind it to the audit record."""
    from r1.c3.d3.snapshots import config_sha256
    from r1.c3.d3.summary import charged_runs_of

    campaigns = plan.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditSealError("plan has no campaigns")
    audit_map: dict[tuple[str, str], dict] = {}
    audit_rows = audit_records.get("campaigns") if isinstance(audit_records, dict) else None
    if not isinstance(audit_rows, list):
        raise AuditSealError("audit records campaigns missing")
    for rec in audit_rows:
        if not isinstance(rec, dict):
            raise AuditSealError("audit record row is not an object")
        rec_key = (rec.get("campaign_id"), rec.get("arm"))
        if not isinstance(rec_key[0], str) or rec_key[1] not in ("F", "X", "L"):
            raise AuditSealError("audit record row lacks campaign identity")
        if rec_key in audit_map:
            raise AuditSealError("duplicate audit record row")
        audit_map[rec_key] = rec
    seen: set[tuple[str, str]] = set()
    for row in campaigns:
        if not isinstance(row, dict):
            raise AuditSealError("plan row is not an object")
        cid = row.get("campaign_id")
        arm = row.get("arm")
        key = (str(cid), str(arm))
        if not isinstance(cid, str) or not cid or arm not in ("F", "X", "L"):
            raise AuditSealError("plan row lacks campaign identity")
        if key in seen:
            raise AuditSealError("duplicate plan row")
        seen.add(key)
        ctx = contexts.get((cid, arm))
        if ctx is None:
            raise AuditSealError("plan row lacks an accepted attempt context")
        raw_dir = row.get("campaign_dir")
        if not isinstance(raw_dir, str) or not raw_dir:
            raise AuditSealError("plan row lacks campaign_dir")
        cdir = _audit_inside_root(Path(raw_dir))
        if cdir != ctx["campaign_dir"]:
            raise AuditSealError("plan row campaign_dir is not the accepted attempt directory")
        if not cdir.is_dir():
            raise AuditSealError("campaign_dir is missing")
        configs = row.get("configs")
        if not isinstance(configs, list) or len(configs) != 2:
            raise AuditSealError("plan row lacks start/final configs")
        by_role: dict[str, dict] = {}
        for entry in configs:
            if not isinstance(entry, dict):
                raise AuditSealError("plan config entry is not an object")
            role = entry.get("role")
            if role not in ("start", "final") or role in by_role:
                raise AuditSealError("plan config roles are invalid")
            if not _hex64(entry.get("config_sha256")) or not isinstance(entry.get("config"), dict):
                raise AuditSealError("plan config entry is incomplete")
            by_role[role] = entry
        if set(by_role) != {"start", "final"}:
            raise AuditSealError("plan config roles are incomplete")
        start_entry, final_entry = by_role["start"], by_role["final"]
        start_sha = start_entry["config_sha256"]
        if config_sha256(start_entry["config"]) != start_sha:
            raise AuditSealError("plan start config differs from its digest")
        if start_entry["config"] != ctx["start_config"] or start_sha != ctx["start_sha"]:
            raise AuditSealError("plan start configuration differs from the frozen start snapshot")
        audit_rec = audit_map.get((cid, arm))
        if audit_rec is None:
            raise AuditSealError("plan row lacks an audit record")
        if audit_rec.get("node") != row.get("node") \
                or audit_rec.get("start_seed") != row.get("start_seed") \
                or audit_rec.get("audit_seeds") != row.get("audit_seeds") \
                or audit_rec.get("status") != "COMPLETE":
            raise AuditSealError("audit record identity or status differs from plan")

        ledger_path = cdir / "ledger.jsonl"
        if not ledger_path.is_file():
            raise AuditSealError("sealed campaign ledger is missing")
        rows: list[dict] = []
        seen_trials: set[int] = set()
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                raise AuditSealError("sealed campaign ledger row is invalid JSON") from None
            if not isinstance(rec, dict):
                raise AuditSealError("sealed campaign ledger row is not an object")
            idx = rec.get("budget_index")
            if type(idx) is not int or idx <= 0 or idx in seen_trials:
                raise AuditSealError("sealed campaign ledger trial index is invalid")
            seen_trials.add(idx)
            rows.append(rec)
        rows.sort(key=lambda r: int(r["budget_index"]))
        w = 0
        last_keep_run: int | None = None
        for rec in rows:
            try:
                charged = int(charged_runs_of(rec))
            except Exception:
                raise AuditSealError("sealed campaign ledger row cannot be counted") from None
            if charged < 0:
                raise AuditSealError("sealed campaign ledger charged runs are invalid")
            w += charged
            if str(rec.get("decision")) in ("keep", "kept"):
                last_keep_run = w

        if last_keep_run is not None:
            keep_path = cdir / "keeps" / f"keep-{last_keep_run}.json"
            if not keep_path.is_file():
                raise AuditSealError("sealed campaign keep record for the last kept trial is missing")
            try:
                keep = _strict_json_obj(keep_path.read_bytes(), "campaign keep record")
            except AuditSealError:
                raise
            if keep.get("keep_run") != last_keep_run or not isinstance(keep.get("files"), dict):
                raise AuditSealError("sealed campaign keep record is invalid")
            final_files = keep["files"]
            final_digest = config_sha256(final_files)
            if keep.get("config_sha256") is not None and keep.get("config_sha256") != final_digest:
                raise AuditSealError("sealed campaign keep record digest mismatch")
        else:
            final_files = ctx["start_config"]
            final_digest = ctx["start_sha"]

        if final_digest != ctx["incumbent_sha"] or final_files != ctx["incumbent_config"]:
            raise AuditSealError("rebuilt final configuration differs from the frozen final snapshot")
        if final_entry["config_sha256"] != final_digest:
            raise AuditSealError("plan final configuration digest differs from the frozen incumbent")
        if final_entry["config"] != final_files:
            raise AuditSealError("plan final configuration contents differ from the frozen incumbent")
        if audit_rec.get("start_config_sha256") != start_sha \
                or audit_rec.get("final_config_sha256") != final_digest:
            raise AuditSealError("audit record configuration digests differ from reconstruction")
    if set(audit_map) != seen:
        raise AuditSealError("audit records do not match plan rows")


def _validate_audit_observations(plan_doc: dict, audits_doc: dict,
                                 audits_path: Path, audit_sums_path: Path) -> None:
    """Validate every recorded observation against the audit cache and plan."""
    cache_path = audits_path.parent / "cache.jsonl"
    try:
        sums_raw = audit_sums_path.read_text(encoding="utf-8")
    except OSError:
        raise AuditSealError("audit sums unreadable") from None
    sums: dict[str, str] = {}
    for line in sums_raw.splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or not _hex64(parts[0]) or not parts[1] \
                or parts[1].startswith("/") or ".." in Path(parts[1]).parts:
            raise AuditSealError("audit sums malformed")
        if parts[1] in sums:
            raise AuditSealError("audit sums duplicate entry")
        sums[parts[1]] = parts[0]
    if sums.get("audit_records.json") != _sha256(audits_path):
        raise AuditSealError("audit records digest differs from sums")
    if cache_path.is_symlink() or not cache_path.is_file():
        raise AuditSealError("audit cache missing")
    if sums.get("cache.jsonl") != _sha256(cache_path):
        raise AuditSealError("audit cache digest differs from sums")
    cache: dict[tuple[str, str, int], tuple[float, str]] = {}
    try:
        cache_lines = cache_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        raise AuditSealError("audit cache unreadable") from None
    for line in cache_lines:
        if not line.strip():
            continue
        try:
            row = _strict_json_obj(line.encode("utf-8"), "cache row")
        except (ValueError, AuditSealError):
            raise AuditSealError("audit cache row invalid") from None
        if not isinstance(row, dict):
            raise AuditSealError("audit cache row invalid")
        node = row.get("node")
        sha = row.get("config_sha256")
        seed = row.get("seed")
        metric = row.get("metric")
        run_sha = row.get("run_sha256")
        if not isinstance(node, str) or not node or not _hex64(sha) \
                or type(seed) is not int or seed <= 0 or not _finite_number(metric) \
                or not _hex64(run_sha):
            raise AuditSealError("audit cache row fields invalid")
        key = (node, sha, seed)
        if key in cache:
            raise AuditSealError("audit cache duplicate identity record")
        cache[key] = (float(metric), run_sha)
    rows = plan_doc.get("campaigns")
    if not isinstance(rows, list) or not rows:
        raise AuditSealError("plan has no campaigns")
    planned_keys: set[tuple[str, str, int]] = set()
    plan_final: dict[tuple[str, str], tuple[str, int, list[int], str, str]] = {}
    starts_planned: dict[tuple[str, int], tuple[str, list[int]]] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise AuditSealError("plan row is not an object")
        cid, arm = row.get("campaign_id"), row.get("arm")
        node, start_seed, seeds = row.get("node"), row.get("start_seed"), row.get("audit_seeds")
        if not isinstance(cid, str) or not cid or arm not in ("F", "X", "L") \
                or not isinstance(node, str) or not node or type(start_seed) is not int \
                or not isinstance(seeds, list) or not seeds \
                or any(type(s) is not int or s <= 0 for s in seeds) \
                or len(set(seeds)) != len(seeds):
            raise AuditSealError("plan row identity is invalid")
        configs = row.get("configs")
        if not isinstance(configs, list) or len(configs) != 2:
            raise AuditSealError("plan row lacks start/final configs")
        by_role: dict[str, str] = {}
        for entry in configs:
            if not isinstance(entry, dict) or entry.get("role") not in ("start", "final") \
                    or entry.get("role") in by_role or not _hex64(entry.get("config_sha256")):
                raise AuditSealError("plan config roles are invalid")
            by_role[entry["role"]] = entry["config_sha256"]
        if set(by_role) != {"start", "final"}:
            raise AuditSealError("plan config roles are incomplete")
        start_sha, final_sha = by_role["start"], by_role["final"]
        for sha in (start_sha, final_sha):
            for seed in seeds:
                planned_keys.add((node, sha, int(seed)))
        if (cid, arm) in plan_final:
            raise AuditSealError("duplicate plan row")
        plan_final[(cid, arm)] = (node, int(start_seed), [int(s) for s in seeds],
                                  start_sha, final_sha)
        skey = (node, int(start_seed))
        sval = (start_sha, [int(s) for s in seeds])
        if skey in starts_planned and starts_planned[skey] != sval:
            raise AuditSealError("plan start consistency invalid")
        starts_planned[skey] = sval
    cache_keys = set(cache)
    if cache_keys != planned_keys:
        raise AuditSealError(
            f"audit cache keys differ from plan: missing={len(planned_keys - cache_keys)} "
            f"extra={len(cache_keys - planned_keys)}")
    run_receipts_path = audits_path.parent / "run_receipts.jsonl"
    if run_receipts_path.is_symlink() or not run_receipts_path.is_file():
        raise AuditSealError("audit run receipts missing")
    if sums.get("run_receipts.jsonl") != _sha256(run_receipts_path):
        raise AuditSealError("audit run receipts digest differs from sums")
    from r1.c3 import a4_audit_runner as AR
    try:
        AR.check_run_receipts(run_receipts_path, cache)
    except AR.AuditRunError as exc:
        raise AuditSealError(str(exc)) from None
    starts = audits_doc.get("starts")
    if not isinstance(starts, list):
        raise AuditSealError("audit starts record missing")
    start_map: dict[tuple[str, int], dict] = {}
    for rec in starts:
        if not isinstance(rec, dict):
            raise AuditSealError("audit start record invalid")
        key = (rec.get("node"), rec.get("start_seed"))
        if not isinstance(key[0], str) or type(key[1]) is not int:
            raise AuditSealError("audit start record identity invalid")
        if key in start_map:
            raise AuditSealError("duplicate start audit record")
        start_map[key] = rec
    if set(start_map) != set(starts_planned):
        raise AuditSealError(
            f"start audit records differ from plan: missing={len(set(starts_planned) - set(start_map))} "
            f"extra={len(set(start_map) - set(starts_planned))}")
    for skey, (start_sha, seeds) in starts_planned.items():
        node, _start_seed = skey
        rec = start_map[skey]
        if rec.get("config_sha256") != start_sha \
                or list(rec.get("audit_seeds") or []) != seeds \
                or rec.get("status") != "COMPLETE":
            raise AuditSealError("start audit record identity or status invalid")
        runs = rec.get("runs")
        if not isinstance(runs, list) or len(runs) != len(seeds):
            raise AuditSealError("start audit runs incomplete")
        seen_seeds: set[int] = set()
        for run in runs:
            if not isinstance(run, dict):
                raise AuditSealError("start audit run invalid")
            seed = run.get("seed")
            if type(seed) is not int or seed in seen_seeds:
                raise AuditSealError("start audit run identity invalid")
            seen_seeds.add(seed)
            metric, run_sha = run.get("metric"), run.get("run_sha256")
            if not _finite_number(metric) or not _hex64(run_sha):
                raise AuditSealError("start audit run fields invalid")
            ckey = (node, start_sha, seed)
            if ckey not in cache or cache[ckey] != (float(metric), run_sha):
                raise AuditSealError("start observation differs from audit cache")
        if seen_seeds != set(seeds):
            raise AuditSealError("start audit run seeds differ from plan")
    campaigns = audits_doc.get("campaigns")
    if not isinstance(campaigns, list):
        raise AuditSealError("audit campaign records missing")
    camp_map: dict[tuple[str, str], dict] = {}
    for rec in campaigns:
        if not isinstance(rec, dict):
            raise AuditSealError("audit campaign record invalid")
        key = (rec.get("campaign_id"), rec.get("arm"))
        if not isinstance(key[0], str) or key[1] not in ("F", "X", "L"):
            raise AuditSealError("audit campaign record identity invalid")
        if key in camp_map:
            raise AuditSealError("duplicate campaign audit record")
        camp_map[key] = rec
    if set(camp_map) != set(plan_final):
        raise AuditSealError(
            f"campaign audit records differ from plan: missing={len(set(plan_final) - set(camp_map))} "
            f"extra={len(set(camp_map) - set(plan_final))}")
    for key, (node, start_seed, seeds, start_sha, final_sha) in plan_final.items():
        rec = camp_map[key]
        if rec.get("node") != node or rec.get("start_seed") != start_seed \
                or list(rec.get("audit_seeds") or []) != seeds \
                or rec.get("status") != "COMPLETE" \
                or rec.get("start_config_sha256") != start_sha \
                or rec.get("final_config_sha256") != final_sha:
            raise AuditSealError("campaign audit record identity or status invalid")
        runs = rec.get("runs")
        if not isinstance(runs, list) or len(runs) != len(seeds):
            raise AuditSealError("campaign audit runs incomplete")
        seen_seeds = set()
        for run in runs:
            if not isinstance(run, dict):
                raise AuditSealError("campaign audit run invalid")
            seed = run.get("seed")
            if type(seed) is not int or seed in seen_seeds:
                raise AuditSealError("campaign audit run identity invalid")
            seen_seeds.add(seed)
            fin, st = run.get("final"), run.get("start")
            if not isinstance(fin, dict) or not isinstance(st, dict):
                raise AuditSealError("campaign audit run fields invalid")
            fin_metric, fin_sha = fin.get("metric"), fin.get("run_sha256")
            st_metric, st_sha = st.get("metric"), st.get("run_sha256")
            if not _finite_number(fin_metric) or not _hex64(fin_sha) \
                    or not _finite_number(st_metric) or not _hex64(st_sha) \
                    or not _finite_number(run.get("delta")):
                raise AuditSealError("campaign audit run fields invalid")
            ck_final = (node, final_sha, seed)
            ck_start = (node, start_sha, seed)
            if ck_final not in cache or cache[ck_final] != (float(fin_metric), fin_sha):
                raise AuditSealError("final observation differs from audit cache")
            if ck_start not in cache or cache[ck_start] != (float(st_metric), st_sha):
                raise AuditSealError("start observation differs from audit cache")
            if not math.isclose(float(fin_metric) - float(st_metric), float(run.get("delta")),
                                rel_tol=1e-9, abs_tol=1e-12):
                raise AuditSealError("audit run delta inconsistent")
        if seen_seeds != set(seeds):
            raise AuditSealError("campaign audit run seeds differ from plan")


def _validate_audit_seal_inputs(*, seal: dict, audits: Path, audit_sums: Path,
                                plan: Path, plan_sha256: str,
                                constants: Path, constants_sha256: str,
                                pins: Path, roster: Path,
                                forecast_digests: dict,
                                forecast_digests_sha256: str) -> None:
    expected = {
        "audit_records_sha256": _seal_digest(seal, "audit_records_sha256"),
        "audit_sums_sha256": _seal_digest(seal, "audit_sums_sha256"),
        "audit_plan_sha256": _seal_digest(seal, "audit_plan_sha256"),
        "constants_sha256": _seal_digest(seal, "constants_sha256"),
        "forecast_digests_sha256": _seal_digest(seal, "forecast_digests_sha256"),
    }
    if not _hex64(forecast_digests_sha256) or expected["forecast_digests_sha256"] != forecast_digests_sha256:
        raise AuditSealError("published forecast-digests file differs from the published audit seal")
    if not audits.is_file() or not audit_sums.is_file() or not plan.is_file() \
            or not constants.is_file() or not pins.is_file() or not roster.is_file():
        raise AuditSealError("one of the supplied sealed-summary inputs is missing")
    if _sha256(audits) != expected["audit_records_sha256"]:
        raise AuditSealError("audit_records.json differs from the published audit seal")
    if _sha256(audit_sums) != expected["audit_sums_sha256"]:
        raise AuditSealError("SHA256SUMS differs from the published audit seal")
    plan_raw = plan.read_bytes()
    plan_actual = hashlib.sha256(plan_raw).hexdigest()
    if plan_sha256 != plan_actual or expected["audit_plan_sha256"] != plan_actual:
        raise AuditSealError("audit plan differs from the published audit seal")
    constants_raw = constants.read_bytes()
    constants_actual = hashlib.sha256(constants_raw).hexdigest()
    if constants_sha256 != constants_actual or expected["constants_sha256"] != constants_actual:
        raise AuditSealError("constants differ from the published audit seal")
    pins_doc = _strict_json_obj(pins.read_bytes(), "pins")
    pinned = ((pins_doc.get("d3") or {}).get("constants") or {}) if isinstance(pins_doc.get("d3"), dict) else {}
    if not isinstance(pinned, dict) or pinned.get("sha256") != constants_actual:
        raise AuditSealError("pins constants digest differs from the sealed constants")
    plan_doc = _strict_json_obj(plan_raw, "plan")
    canonical_plan = hashlib.sha256(_canonical_json_bytes(plan_doc)).hexdigest()
    if seal.get("audit_plan_canonical_sha256") is not None:
        if not _hex64(seal.get("audit_plan_canonical_sha256")) \
                or seal["audit_plan_canonical_sha256"] != canonical_plan:
            raise AuditSealError("plan canonical digest differs from the published audit seal")
    audits_doc = _strict_json_obj(audits.read_bytes(), "audit records")
    if audits_doc.get("plan_sha256") != plan_actual:
        raise AuditSealError("audit records name a different audit plan")
    if "plan_canonical_sha256" in audits_doc:
        if audits_doc["plan_canonical_sha256"] != canonical_plan:
            raise AuditSealError("audit records canonical plan digest differs")
    try:
        computed_entries = _ledger_digest_entries()
    except SystemExit as exc:
        raise AuditSealError(str(exc)) from None
    computed_map = {(str(e["campaign_id"]), str(e["arm"]), int(e["attempt"])): str(e["ledger_sha256"])
                    for e in computed_entries}
    if computed_map != forecast_digests:
        raise AuditSealError("published forecast digests differ from the ledgers in the copy")
    contexts = _validate_plan_against_sources(plan_doc, roster, pins_doc, forecast_digests)
    _validate_audit_observations(plan_doc, audits_doc, audits, audit_sums)
    _rebuild_final_config(plan_doc, audits_doc, contexts)


def _repeat_cpu_seconds_bound_from_code(AR, plan_fits: int, given: float | None,
                                        ) -> tuple[float, float, str]:
    """Whole-repeat CPU bound from the audit runner's fixed per-fit constant, never a mean."""
    constant = getattr(AR, "AUDIT_REPEAT_CPU_S_PER_FIT", None)
    if not isinstance(constant, (int, float)) or isinstance(constant, bool) \
            or not math.isfinite(float(constant)) or float(constant) <= 0:
        raise SystemExit(
            "STOP: audit runner lacks a valid AUDIT_REPEAT_CPU_S_PER_FIT code constant")
    constant_bound = float(plan_fits) * float(constant)
    if not math.isfinite(constant_bound) or constant_bound <= 0:
        raise SystemExit("STOP: repeat CPU bound from the code constant is invalid")
    constant_text = (
        f"planned fits {plan_fits} * code constant AUDIT_REPEAT_CPU_S_PER_FIT "
        f"{float(constant)} = {constant_bound}")
    if given is None:
        return constant_bound, constant_bound, "computed from " + constant_text
    if float(given) > constant_bound:
        return float(given), constant_bound, (
            f"given {float(given)} > code constant bound ({constant_text})")
    return constant_bound, constant_bound, (
        f"computed from {constant_text}; >= given {float(given)}")


def _refuse_second_audit() -> None:
    """One audit per root.  ``out`` is created before the first fit and never removed."""
    if not os.path.lexists(AUDIT_ROOT):
        return
    for entry in sorted(AUDIT_ROOT.iterdir()):
        if os.path.lexists(entry / "out"):
            raise SystemExit("STOP: an audit has already started in this root; "
                             "a second one needs a new decision")


def cmd_audit(job_id: str, prior_audit_dir: Path | None, campaigns: list[Path],
              forecast_digests_commit: str, repeat_cpu_seconds_bound: float | None,
              pins: Path | None = None) -> int:
    job_id = _check_job_id(job_id)
    if prior_audit_dir is not None or repeat_cpu_seconds_bound is not None:
        raise SystemExit("STOP: no repeat of an audit is admitted")
    _refuse_second_audit()
    _verify_copy_records()
    pins_path = _inside_root(pins) if pins is not None else PINS_FULL
    published, published_sha, pub_commit, pub_path = _read_published_forecast_digests(forecast_digests_commit)
    from r1.c3 import a4_audit_plan as AP
    from r1.c3 import a4_audit_runner as AR
    from r1.c3 import a4_campaign_runner as R
    from r1.c3.d3 import audit as G6
    limits = _pin_limits(pins_path)
    audit_fits_limit = limits.get("audit_fits")
    if type(audit_fits_limit) is not int or audit_fits_limit <= 0:
        raise SystemExit("STOP: pins-full limits.audit_fits must be a positive integer")
    try:
        audit_cpu_hours_limit = float(limits["audit_cpu_hours"])
    except (KeyError, TypeError, ValueError):
        raise SystemExit("STOP: pins-full limits.audit_cpu_hours is missing or invalid") from None
    if not math.isfinite(audit_cpu_hours_limit) or audit_cpu_hours_limit <= 0:
        raise SystemExit("STOP: pins-full limits.audit_cpu_hours must be positive and finite")
    try:
        pins_doc = _strict_json_obj(pins_path.read_bytes(), "pins")
    except (OSError, AuditSealError):
        raise SystemExit("STOP: audit refused: pins_invalid") from None
    try:
        _roster_doc, starts_by_cid, contexts = _reconcile_assigned_sources(
            ROSTER, pins_doc, published, check_pair_checks=True)
    except AuditSealError as exc:
        raise SystemExit("STOP: audit refused: " + str(exc)) from None
    if campaigns:
        requested: dict[tuple[str, str], Path] = {}
        for p in campaigns:
            rp = Path(p).resolve()
            _inside_root(rp)
            match = None
            for k, ctx in contexts.items():
                if rp == ctx["attempt_dir"] or rp == ctx["campaign_dir"]:
                    match = k
                    break
            if match is None or match in requested:
                raise SystemExit("STOP: audit refused: campaign_set_mismatch")
            requested[match] = rp
        if set(requested) != set(contexts):
            raise SystemExit("STOP: audit refused: campaign_set_mismatch")
    dirs = [contexts[k]["attempt_dir"] for k in sorted(contexts)]
    try:
        plan = AP.build_pilot_audit_plan(dirs)
    except Exception:
        raise SystemExit("STOP: audit refused: plan_build_failed") from None
    try:
        _validate_plan_rows(plan, starts_by_cid, pins_doc, contexts)
    except AuditSealError as exc:
        raise SystemExit("STOP: audit refused: " + str(exc)) from None
    for row in plan["campaigns"]:
        key = (str(row["campaign_id"]), str(row["arm"]), int(row["attempt"]))
        if published.get(key) != row["prediction_ledger_sha256"]:
            raise SystemExit("STOP: audit refused: forecast_digest_mismatch")
    plan_fits = int(AR.planned_audit_fits(plan))
    used_seconds = 0.0
    audit_fits_started = 0
    cpu_source = "initial audit: audit_cpu_seconds_used=0.0"
    fits_source = "initial audit: audit_fits_started=0"
    prior_record = None
    prior_repeat_used = False
    state_started = 0
    state_cpu = 0.0
    state_repeat = False
    state_sha = None
    given_repeat_bound = repeat_cpu_seconds_bound
    effective_repeat_bound = repeat_cpu_seconds_bound
    computed_repeat_bound = None
    repeat_bound_source = "initial audit" if prior_audit_dir is None else "prior audit"
    if prior_audit_dir is not None:
        if repeat_cpu_seconds_bound is not None and (
                not isinstance(repeat_cpu_seconds_bound, (int, float))
                or isinstance(repeat_cpu_seconds_bound, bool)
                or not math.isfinite(float(repeat_cpu_seconds_bound))
                or float(repeat_cpu_seconds_bound) <= 0):
            raise SystemExit("STOP: prior audit repeat requires --repeat-cpu-seconds-bound > 0 when given")
        prior_dir = _inside_root(prior_audit_dir)
        prior_record = prior_dir / "audit_records.json"
        if not prior_record.is_file() and (prior_dir / "out" / "audit_records.json").is_file():
            prior_record = prior_dir / "out" / "audit_records.json"
        state_path = prior_dir / "audit_fits_state.json"
        if not state_path.is_file() and (prior_dir / "out" / "audit_fits_state.json").is_file():
            state_path = prior_dir / "out" / "audit_fits_state.json"
        prior_doc = None
        prior_fits = None
        used_seconds = 0.0
        state_doc = None
        if state_path.is_file():
            try:
                state_doc = json.loads(state_path.read_text())
            except (OSError, ValueError) as exc:
                raise SystemExit(f"STOP: prior audit_fits_state.json unreadable: {exc}") from None
            if not isinstance(state_doc, dict) \
                    or state_doc.get("schema") != "paperb_a4_audit_fits_state/v1" \
                    or type(state_doc.get("fits_started")) is not int \
                    or state_doc["fits_started"] < 0:
                raise SystemExit("STOP: prior audit_fits_state.json is invalid")
            charged = state_doc.get("charged_cpu_seconds")
            if not isinstance(charged, (int, float)) or isinstance(charged, bool) \
                    or not math.isfinite(float(charged)) or float(charged) < 0:
                raise SystemExit("STOP: prior audit_fits_state.json charged_cpu_seconds is invalid")
            if not isinstance(state_doc.get("whole_audit_repeat_used"), bool):
                raise SystemExit("STOP: prior audit_fits_state.json whole_audit_repeat_used is invalid")
            state_started = int(state_doc["fits_started"])
            state_cpu = float(charged)
            state_repeat = bool(state_doc["whole_audit_repeat_used"])
            state_sha = _sha256(state_path)
        if prior_record.is_file():
            try:
                prior_doc = json.loads(prior_record.read_text())
            except (OSError, ValueError) as exc:
                raise SystemExit(f"STOP: prior audit_records.json unreadable: {exc}") from None
            try:
                used_seconds = float(prior_doc["audit_cpu"]["used_child_cpu_seconds"])
            except (KeyError, TypeError, ValueError):
                raise SystemExit("STOP: prior audit records lack audit_cpu.used_child_cpu_seconds")
            if not math.isfinite(used_seconds) or not (used_seconds >= 0.0):
                raise SystemExit("STOP: prior audit CPU seconds invalid")
            prior_fits = prior_doc.get("audit_fits")
            if not isinstance(prior_fits, dict) or type(prior_fits.get("used")) is not int \
                    or prior_fits["used"] < 0:
                raise SystemExit("STOP: prior audit records lack audit_fits.used")
            if "whole_audit_repeat_used" in prior_fits \
                    and not isinstance(prior_fits["whole_audit_repeat_used"], bool):
                raise SystemExit("STOP: prior audit records whole_audit_repeat_used is invalid")
            audit_fits_started = max(int(prior_fits["used"]), state_started)
            if state_doc is not None:
                used_seconds = max(used_seconds, state_cpu)
            prior_repeat_used = bool(prior_fits.get("whole_audit_repeat_used") is True or state_repeat)
            cpu_source = (
                "prior audit_records.json audit_cpu.used_child_cpu_seconds "
                "(resource.getrusage(RUSAGE_CHILDREN) child user+system seconds): "
                f"{prior_record} sha256 {_sha256(prior_record)}"
                + (f"; audit_fits_state.json charged_cpu_seconds {state_cpu} sha256 {state_sha}"
                   if state_doc is not None else "; state file absent"))
            fits_source = (
                "prior audit_records.json audit_fits.used "
                f"({prior_fits['used']}) and audit_fits_state.json fits_started ({state_started}); "
                f"larger={audit_fits_started}; records sha256 {_sha256(prior_record)}"
                + (f"; state sha256 {state_sha}" if state_sha else "; state file absent"))
        elif state_doc is not None:
            used_seconds = state_cpu
            audit_fits_started = state_started
            prior_repeat_used = state_repeat
            prior_record = None
            cpu_source = (
                "prior audit_records.json absent after hard kill; audit_fits_state.json "
                f"charged_cpu_seconds ({state_cpu}) state sha256 {state_sha}")
            fits_source = (
                "prior audit_records.json absent after hard kill; audit_fits_state.json "
                f"fits_started ({state_started}); state sha256 {state_sha}")
        else:
            raise SystemExit(
                "STOP: prior audit_records.json and audit_fits_state.json missing under prior dir")
        effective_repeat_bound, computed_repeat_bound, repeat_bound_source = \
            _repeat_cpu_seconds_bound_from_code(AR, plan_fits, given_repeat_bound)
    elif repeat_cpu_seconds_bound is not None:
        raise SystemExit("STOP: --repeat-cpu-seconds-bound requires --prior-audit-dir")
    try:
        admission = AR.check_audit_admission(
            plan, audit_fits_limit=audit_fits_limit,
            audit_fits_started=audit_fits_started,
            audit_cpu_hours_limit=audit_cpu_hours_limit,
            audit_cpu_seconds_used=used_seconds,
            repeat_cpu_seconds_bound=effective_repeat_bound,
            prior_audit_repeat_used=prior_repeat_used)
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
        "repeat_cpu_seconds_bound": effective_repeat_bound,
        "repeat_cpu_seconds_bound_given": given_repeat_bound,
        "repeat_cpu_seconds_bound_computed": computed_repeat_bound,
        "repeat_cpu_seconds_bound_source": repeat_bound_source,
        "prior_audit_repeat_used": prior_repeat_used,
        "mean_cpu_seconds_per_started_fit": (
            (used_seconds / float(audit_fits_started)) if audit_fits_started > 0 else None),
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
            repeat_cpu_seconds_bound=effective_repeat_bound,
            prior_audit_repeat_used=prior_repeat_used,
            pins=pins_path,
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
        "repeat_cpu_seconds_bound": effective_repeat_bound,
        "repeat_cpu_seconds_bound_given": given_repeat_bound,
        "repeat_cpu_seconds_bound_computed": computed_repeat_bound,
        "repeat_cpu_seconds_bound_source": repeat_bound_source,
        "prior_audit_repeat_used": prior_repeat_used,
        "mean_cpu_seconds_per_started_fit": (
            (used_seconds / float(audit_fits_started)) if audit_fits_started > 0 else None),
        "admission": admission,
        "cpu_receipt": str(receipt_path),
        "forecast_digests_commit": pub_commit,
        "forecast_digests_path": pub_path,
        "forecast_digests_sha256": published_sha,
        "forecast_digests_binding": str(digest_binding),
    }
    records_path = plan_dir / "out" / "audit_records.json"
    sums_path = plan_dir / "out" / "SHA256SUMS"
    if not records_path.is_file() or not sums_path.is_file():
        raise SystemExit("STOP: audit ended without audit_records.json and SHA256SUMS")
    seal_doc = {
        "schema": AUDIT_SEAL_SCHEMA,
        "job_id": job_id,
        "created_utc": _utc(),
        "audit_records_path": "out/audit_records.json",
        "audit_records_bytes": records_path.stat().st_size,
        "audit_records_sha256": _sha256(records_path),
        "audit_sums_path": "out/SHA256SUMS",
        "audit_sums_bytes": sums_path.stat().st_size,
        "audit_sums_sha256": _sha256(sums_path),
        "audit_plan_path": "audit-plan.json",
        "audit_plan_bytes": plan_path.stat().st_size,
        "audit_plan_sha256": plan_sha,
        "audit_plan_canonical_sha256": records.get("plan_canonical_sha256"),
        "forecast_digests_commit": pub_commit,
        "forecast_digests_path": pub_path,
        "forecast_digests_sha256": published_sha,
        "constants_path": CONSTANTS_REL,
        "constants_sha256": CONSTANTS_SHA256,
        "note": "digests and metadata only; no audit value, metric or outcome is recorded",
    }
    seal_path = plan_dir / "audit-seal.json"
    if seal_path.exists():
        raise SystemExit(f"STOP: audit-seal.json already exists: {seal_path}")
    seal_path.write_text(json.dumps(seal_doc, indent=1, sort_keys=True, allow_nan=False) + "\n")
    summary["audit_seal"] = str(seal_path)
    summary["audit_seal_sha256"] = _sha256(seal_path)
    _print(summary)
    return 0 if records.get("status") == "COMPLETE" else 2


def cmd_summary(job_id: str, audits: Path, plan: Path, plan_sha256: str,
                out_path: Path, audit_seal_commit: str,
                *, forecast_digests_commit: str,
                audit_sums: Path | None = None, roster: Path | None = None,
                constants: Path | None = None, constants_sha256: str | None = None,
                pins: Path | None = None, private_errors: Path | None = None) -> int:
    job_id = _check_job_id(job_id)
    _verify_copy_records()
    audits = _inside_root(audits)
    plan = _inside_root(plan)
    out_path = _inside_root(out_path)
    if audit_sums is None:
        audit_sums = _inside_root(audits.parent / "SHA256SUMS")
    else:
        audit_sums = _inside_root(audit_sums)
    roster = _inside_root(roster) if roster is not None else ROSTER
    constants = _inside_root(constants) if constants is not None else (SRC / CONSTANTS_REL)
    pins = _inside_root(pins) if pins is not None else PINS_FULL
    if constants_sha256 is None:
        constants_sha256 = CONSTANTS_SHA256
    if private_errors is not None:
        private_errors = _inside_root(private_errors)
    if not isinstance(plan_sha256, str) or not _hex64(plan_sha256):
        print("STOP: audit_seal_refused")
        return 2
    if not isinstance(constants_sha256, str) or not _hex64(constants_sha256):
        print("STOP: audit_seal_refused")
        return 2

    def _private_refusal(detail: str) -> None:
        if private_errors is None:
            return
        try:
            private_errors.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            row = {"scope": "audit_seal", "error": detail}
            fd = os.open(private_errors, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            try:
                os.write(fd, (json.dumps(row, sort_keys=True) + "\n").encode())
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError:
            pass

    try:
        seal_doc, _seal_sha, _seal_commit, _seal_rel = _read_published_audit_seal(audit_seal_commit)
        try:
            published, published_sha, _pub_commit, _pub_path = \
                _read_published_forecast_digests(forecast_digests_commit)
        except SystemExit as exc:
            raise AuditSealError(str(exc)) from None
        _validate_audit_seal_inputs(
            seal=seal_doc, audits=audits, audit_sums=audit_sums,
            plan=plan, plan_sha256=plan_sha256, constants=constants,
            constants_sha256=constants_sha256, pins=pins, roster=roster,
            forecast_digests=published, forecast_digests_sha256=published_sha,
        )
    except (AuditSealError, OSError, ValueError) as exc:
        _private_refusal(str(exc))
        print("STOP: audit_seal_refused")
        return 2
    if os.path.lexists(SUMMARY_RECEIPT) or os.path.lexists(out_path):
        raise SystemExit("STOP: a summary already exists")
    _start_check("summary-" + job_id, 0, 0)
    from r1.c3 import a4_variance_summary as VS
    argv = ["--audits", str(audits), "--roster", str(roster),
            "--plan", str(plan), "--plan-sha256", plan_sha256,
            "--constants", str(constants), "--constants-sha256", constants_sha256,
            "--pins", str(pins), "--out", str(out_path),
            "--audit-sums", str(audit_sums)]
    if private_errors is not None:
        argv.extend(["--private-errors", str(private_errors)])
    rc = int(VS.main(argv))
    if rc == 0:
        receipt = {"schema": SUMMARY_RECEIPT_SCHEMA, "job_id": job_id,
                   "summary_relative": out_path.relative_to(ROOT).as_posix(),
                   "summary_sha256": _sha256(out_path),
                   "audit_records_sha256": seal_doc["audit_records_sha256"]}
        fd = os.open(SUMMARY_RECEIPT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, (json.dumps(receipt, indent=1, sort_keys=True) + "\n").encode())
            os.fsync(fd)
        finally:
            os.close(fd)
    return rc


def _verified_summary(summary: Path) -> tuple[Path, str]:
    """Only the pilot summary or the file bound by the confirmation release receipt."""
    from r1.c3 import a4_variance_summary as VS
    refusal = "STOP: not the verified blinded summary of this root"
    if Path(summary).is_symlink():
        raise SystemExit(refusal)
    path = _inside_root(summary)
    try:
        receipt = _strict_json_obj(SUMMARY_RECEIPT.read_bytes(), "summary receipt")
        if receipt.get("schema") == SUMMARY_RECEIPT_SCHEMA \
                and path == (ROOT / str(receipt.get("summary_relative"))).resolve():
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() == receipt.get("summary_sha256") \
                    and _strict_json_obj(raw, "summary").get("schema") == VS.SCHEMA:
                return path, VS.SCHEMA
    except (OSError, ValueError, AuditSealError):
        pass
    try:
        from r1.c3 import a4_confirmation_analysis as CA
        from r1.c3 import a4_confirmation_release as CR
        CR.verify_release_for_publication(
            path, CONFIRMATION_RELEASE_RECEIPT, root=ROOT)
        return path, CA.SCHEMA
    except Exception:
        raise SystemExit(refusal) from None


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
    _verify_copy_records()
    out_path = _inside_root(out_path) if out_path is not None else ROOT / "publication-list.json"
    if out_path.exists():
        raise SystemExit(f"STOP: refusing existing publication list {out_path}")
    summary_schema = None
    if summary is not None:
        summary, summary_schema = _verified_summary(summary)
    _start_check("publication-" + job_id, 0, 0)
    entries: list[dict] = []
    root_public = [
        "pins-full.json", "pins-first-pair.json", "roster.json", "x_model.json",
        "donor_counts_by_cell_and_fold.json", "folds.json", "launch_wrapper.py",
        "lease_runner.py", "a4_job.py", "a4_start_check.py", "observed.json",
        "forecast-digests.json", "pair-hours-limit.json",
        "confirmation-release-receipt.json",
    ]
    for name in root_public:
        p = ROOT / name
        if p.is_file():
            entries.append(_public_entry(p, "stage-pin-or-wrapper"))
    for p in sorted(list((ROOT / "scripts").glob("*.sh")) + list((ROOT / "scripts").glob("*.py"))):
        entries.append(_public_entry(p, "launch-script"))
    for pattern, category in (
        ("batch-output/manifests/*.json", "admitted-manifest"),
        ("batch-output/batch_result.json", "batch-receipt"),
        ("batch-output/attempts/*/*/attempt-*/intent.json", "attempt-receipt"),
        ("batch-output/attempts/*/*/attempt-*/terminal.json", "attempt-receipt"),
        ("start-checks/*.json", "start-check-receipt"),
        ("lease-records/*.json", "lease-receipt"),
        ("service-records/*.json", "service-receipt"),
    ):
        for p in sorted(ROOT.glob(pattern)):
            if p.is_file():
                entries.append(_public_entry(p, category))
    if summary is not None:
        category = ("released-confirmation-analysis"
                    if summary_schema == "paperb_a4_confirmation_analysis/v1"
                    else "released-blinded-summary")
        entries.append(_public_entry(summary, category))
        if summary_schema == "paperb_a4_confirmation_analysis/v1":
            from r1.c3 import a4_confirmation_release as CR
            for export_path, export_category in CR.publication_export_entries(
                    summary, CONFIRMATION_RELEASE_RECEIPT, root=ROOT):
                entries.append(_public_entry(export_path, export_category))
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
    # The worker logs every metric at INFO to stderr; outcomes must not reach a terminal or log.
    logging.getLogger("autoresearch").setLevel(logging.ERROR)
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
    p.add_argument("--pins", type=Path)
    p.add_argument("--prior-audit-dir", type=Path)
    p.add_argument("--repeat-cpu-seconds-bound", type=float)
    p.add_argument("--campaign", action="append", type=Path, default=[])
    p = sub.add_parser("summary"); p.add_argument("job_id")
    p.add_argument("--audit-seal-commit", required=True, metavar="COMMIT:PATH",
                   help="full commit contained in origin/coord/coordinator and relative path of its published audit-seal.json")
    p.add_argument("--forecast-digests-commit", required=True, metavar="COMMIT:PATH",
                   help="full commit contained in origin/coord/coordinator and relative path of its published forecast-digests.json")
    p.add_argument("--audits", "--audit-records", dest="audits", type=Path, required=True)
    p.add_argument("--audit-sums", "--sums", dest="audit_sums", type=Path)
    p.add_argument("--roster", type=Path)
    p.add_argument("--plan", "--audit-plan", dest="plan", type=Path, required=True)
    p.add_argument("--plan-sha256", "--audit-plan-sha256", dest="plan_sha256", required=True)
    p.add_argument("--constants", type=Path)
    p.add_argument("--constants-sha256", "--constants-digest", dest="constants_sha256")
    p.add_argument("--pins", type=Path)
    p.add_argument("--out", dest="out_path", type=Path, required=True)
    p.add_argument("--private-errors", type=Path)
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
                         args.forecast_digests_commit, args.repeat_cpu_seconds_bound,
                         pins=args.pins)
    if args.mode == "summary":
        return cmd_summary(args.job_id, args.audits, args.plan, args.plan_sha256,
                           args.out_path, args.audit_seal_commit,
                           forecast_digests_commit=args.forecast_digests_commit,
                           audit_sums=args.audit_sums, roster=args.roster,
                           constants=args.constants, constants_sha256=args.constants_sha256,
                           pins=args.pins, private_errors=args.private_errors)
    if args.mode == "publication-list":
        return cmd_publication_list(args.job_id, args.out, args.summary)
    return 64


if __name__ == "__main__":
    raise SystemExit(main())
