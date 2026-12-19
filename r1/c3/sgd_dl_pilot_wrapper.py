"""Outer launch wrapper for the C SGD-DL development pilot (compute/20261219-77 addenda 8-10).

Responsibilities (stdlib only, outside the pilot process):

* admission gate immediately before launch: D.3c has no stage ACCEPT and no PLAN
  row (both false in the supplied, freshly checked state document); the state
  document is at most 10 minutes old (0 <= age <= 600 s; any future timestamp is
  refused, with no skew tolerance), is bound to the current
  ``docs/r1/PLAN.md`` commit of ``origin/main`` and its SHA-256, and carries
  every current D.3c Science case with its decision and verdict digest; the
  wrapper verifies each entry against the staged Science inbox
  (``--science-queue-dir``, see ``_science_queue_binding``) and refuses any
  ACCEPT, uncovered D.3c case, missing verdict or digest/decision mismatch;
  deployed ``git rev-parse HEAD`` equals ``--commit``; fresh output directory;
  valid roots and the repaired ``estimated_cost`` guard bound (1,830 s outer,
  1,800 s task);
* launch the deployed pilot CLI (or the explicit synthetic CPU test command)
  in its own process group;
* enforce the hard task timeout (SIGTERM, then SIGKILL after grace), the outer
  watchdog kill (SIGKILL) and an optional independent watchdog stop-request file;
* on any signal-induced child death (including a watchdog-only SIGKILL with no
  in-process ``STOP.json``) write ``STOP_WRAPPER.json`` into the output directory
  with the signal, the UTC time and the last root directory; never write it when
  the pilot itself exited normally or wrote its own ``STOP.json``;
* keep wrapper logs/metadata in a separate receipt directory when supplied.

The pilot code at 395783f8d is not modified by this wrapper.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

SCHEMA_ADMISSION = "sgd_dl_pilot_d3c_admission/v3"
SCHEMA_WRAPPER = "sgd_dl_pilot_wrapper/v1"
SCHEMA_STOP_WRAPPER = "sgd_dl_pilot_stop_wrapper/v1"
MAX_ROOTS = 64
DEFAULT_TASK_TIMEOUT_S = 1800.0
DEFAULT_KILL_GRACE_S = 10.0
DEFAULT_WATCHDOG_TIMEOUT_S = 1830.0
MAX_ADMISSION_AGE_S = 600.0
_D3C_CASE = re.compile(r"d3c", re.IGNORECASE)
_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_UTC_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$")
_CASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,199}$")


def _utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _write_json(path: Path, doc: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(doc, sort_keys=True, indent=1, allow_nan=False) + "\n")
    os.replace(tmp, path)


def _parse_utc_timestamp(value: Any) -> datetime.datetime:
    if not isinstance(value, str) or not _UTC_TS.match(value):
        raise ValueError("timestamp_not_strict_utc_iso8601")
    iso = value[:-1] + "+00:00" if value.endswith("Z") else value
    dt = datetime.datetime.fromisoformat(iso)
    if dt.tzinfo is None or dt.utcoffset() != datetime.timedelta(0):
        raise ValueError("timestamp_not_utc")
    return dt.astimezone(datetime.timezone.utc)


def _current_plan_binding(repo: str | Path) -> tuple[str, str]:
    """Return (PLAN.md commit, PLAN.md sha256) from the repo's origin/main ref."""
    repo_s = str(repo)
    origin = subprocess.check_output(
        ["git", "-C", repo_s, "rev-parse", "--verify", "origin/main^{commit}"],
        text=True, stderr=subprocess.STDOUT).strip()
    plan_commit = subprocess.check_output(
        ["git", "-C", repo_s, "log", "-1", "--format=%H", origin, "--", "docs/r1/PLAN.md"],
        text=True, stderr=subprocess.STDOUT).strip()
    if not _HEX40.match(plan_commit):
        raise ValueError(f"plan_commit_unresolved:{plan_commit}")
    raw = subprocess.check_output(
        ["git", "-C", repo_s, "show", f"{plan_commit}:docs/r1/PLAN.md"],
        stderr=subprocess.STDOUT)
    return plan_commit, hashlib.sha256(raw).hexdigest()


def _science_queue_binding(queue_dir: str | Path
                           ) -> tuple[dict[str, dict[str, Any]], str]:
    """Read the staged Science inbox and return (D.3c cases, manifest sha256).

    ``queue_dir`` is a staged read-only copy of the authoritative Science inbox
    (``.work-edits/paperbc-flow/science`` on the Mac).  Every immediate
    subdirectory must hold a readable ``card.json`` whose ``request.id`` equals
    the directory name.  A case belongs to the D.3c family when its id contains
    ``d3c`` (case-insensitive); every such case must have a readable
    ``verdict.json``.  For each D.3c case the authoritative decision is
    ``verdict.response.decision`` and the authoritative digest is the SHA-256 of
    the raw ``verdict.json`` bytes.  The queue manifest hashes every case's
    (id, card.json bytes, verdict.json bytes or ``missing``) in sorted id order,
    binding the staged inbox into the admission state.
    """
    root = Path(queue_dir)
    if not root.is_dir():
        raise ValueError(f"science_queue_missing:{root}")
    entries: list[str] = []
    d3c: dict[str, dict[str, Any]] = {}
    for child in sorted(root.iterdir(), key=lambda x: x.name):
        if child.is_symlink():
            raise ValueError(f"science_queue_symlink:{child.name}")
        if not child.is_dir():
            continue
        card_path = child / "card.json"
        if card_path.is_symlink() or not card_path.is_file():
            raise ValueError(f"science_queue_card_missing:{child.name}")
        card_raw = card_path.read_bytes()
        try:
            card_obj = json.loads(card_raw)
            request = card_obj["request"]
            case_id = request["id"]
            kind = request["kind"]
        except Exception as exc:  # noqa: BLE001 - fail closed
            raise ValueError(f"science_queue_card_invalid:{child.name}:{exc}") from exc
        if not isinstance(case_id, str) or case_id != child.name or not _CASE_ID.match(case_id):
            raise ValueError(f"science_queue_card_id_mismatch:{child.name}")
        if not isinstance(kind, str) or not kind:
            raise ValueError(f"science_queue_card_kind_invalid:{case_id}")
        verdict_path = child / "verdict.json"
        verdict_raw: bytes | None = None
        if verdict_path.is_symlink():
            raise ValueError(f"science_queue_verdict_symlink:{case_id}")
        if verdict_path.is_file():
            verdict_raw = verdict_path.read_bytes()
        elif verdict_path.exists():
            raise ValueError(f"science_queue_verdict_not_regular_file:{case_id}")
        verdict_sha = (hashlib.sha256(verdict_raw).hexdigest()
                       if verdict_raw is not None else "missing")
        entries.append(f"{case_id}\0{hashlib.sha256(card_raw).hexdigest()}\0{verdict_sha}\n")
        if _D3C_CASE.search(case_id):
            if verdict_raw is None:
                raise ValueError(f"science_queue_verdict_missing:{case_id}")
            try:
                verdict_obj = json.loads(verdict_raw)
                decision = verdict_obj["response"]["decision"]
            except Exception as exc:  # noqa: BLE001 - fail closed
                raise ValueError(f"science_queue_verdict_invalid:{case_id}:{exc}") from exc
            if not isinstance(decision, str) or not decision.strip():
                raise ValueError(f"science_queue_verdict_decision_invalid:{case_id}")
            d3c[case_id] = {
                "science_case": case_id,
                "science_decision": decision,
                "science_verdict_sha256": verdict_sha,
                "kind": kind,
            }
    if not d3c:
        raise ValueError("science_queue_has_no_d3c_cases")
    manifest = hashlib.sha256("".join(entries).encode("utf-8")).hexdigest()
    return d3c, manifest


def check_d3c_state(path: str | Path, *, repo: str | Path,
                    science_queue_dir: str | Path,
                    now: datetime.datetime | None = None
                    ) -> tuple[bool, str, dict[str, Any] | None]:
    """Refuse unless the admission state is fresh, bound and covers all D.3c cases.

    The state document must be freshly generated by Compute from the fetched
    coordinator/main refs and the authoritative Science inbox immediately before
    submission.  Refuse on missing, malformed or ambiguous state; both D.3c
    flags must be explicitly false; ``checked_utc`` must be strict UTC ISO-8601
    with 0 <= age <= 600 s (any future timestamp is refused); the
    ``plan_commit``/``plan_sha256`` pair must equal the current
    ``docs/r1/PLAN.md`` commit on the repo's ``origin/main`` ref and its bytes;
    ``science_queue_manifest_sha256`` must equal the staged Science inbox
    manifest; and ``d3c_cases`` must list every current D.3c Science case with
    its authoritative decision (never ACCEPT) and verdict SHA-256, verified
    against the staged inbox.
    """
    p = Path(path)
    try:
        raw = p.read_text()
        obj = json.loads(raw)
    except Exception as exc:  # noqa: BLE001 - fail closed
        return False, f"d3c_state_unreadable_or_invalid_json:{exc}", None
    if not isinstance(obj, Mapping):
        return False, "d3c_state_not_object", None
    if obj.get("schema") != SCHEMA_ADMISSION:
        return False, f"d3c_state_schema_mismatch:{obj.get('schema')}", None
    accept = obj.get("d3c_stage_accept")
    plan = obj.get("d3c_plan_row")
    if not isinstance(accept, bool) or not isinstance(plan, bool):
        return False, "d3c_state_flags_must_be_booleans", None
    if accept or plan:
        return False, f"d3c_has_accept_or_plan_row:accept={accept},plan_row={plan}", dict(obj)
    try:
        checked = _parse_utc_timestamp(obj.get("checked_utc"))
    except Exception as exc:  # noqa: BLE001 - fail closed
        return False, f"d3c_state_checked_utc_invalid:{exc}", None
    now_dt = now if now is not None else datetime.datetime.now(datetime.timezone.utc)
    if now_dt.tzinfo is None or now_dt.utcoffset() != datetime.timedelta(0):
        return False, "d3c_state_clock_not_utc", None
    age_s = (now_dt - checked).total_seconds()
    if age_s < 0.0:
        return False, f"d3c_state_checked_utc_in_future:age_s={age_s:.3f}", None
    if age_s > MAX_ADMISSION_AGE_S:
        return False, f"d3c_state_stale:age_s={age_s:.3f}", None
    plan_commit = obj.get("plan_commit")
    plan_sha = obj.get("plan_sha256")
    if not isinstance(plan_commit, str) or not _HEX40.match(plan_commit):
        return False, "d3c_state_plan_commit_invalid", None
    if not isinstance(plan_sha, str) or not _HEX64.match(plan_sha):
        return False, "d3c_state_plan_sha256_invalid", None
    try:
        cur_commit, cur_sha = _current_plan_binding(repo)
    except Exception as exc:  # noqa: BLE001 - fail closed
        return False, f"d3c_state_plan_binding_unavailable:{exc}", None
    if plan_commit != cur_commit:
        return False, f"d3c_state_plan_commit_mismatch:{plan_commit}!={cur_commit}", None
    if plan_sha != cur_sha:
        return False, f"d3c_state_plan_sha256_mismatch:{plan_sha}!={cur_sha}", None
    try:
        authoritative, queue_manifest = _science_queue_binding(science_queue_dir)
    except Exception as exc:  # noqa: BLE001 - fail closed
        return False, f"d3c_science_queue_invalid:{exc}", None
    state_manifest = obj.get("science_queue_manifest_sha256")
    if not isinstance(state_manifest, str) or not _HEX64.match(state_manifest):
        return False, "d3c_state_science_queue_manifest_sha256_invalid", None
    if state_manifest != queue_manifest:
        return False, (f"d3c_state_science_queue_manifest_mismatch:"
                       f"{state_manifest}!={queue_manifest}"), None
    cases = obj.get("d3c_cases")
    if not isinstance(cases, list) or not cases:
        return False, "d3c_state_d3c_cases_missing", None
    seen: set[str] = set()
    listed: dict[str, dict[str, str]] = {}
    for item in cases:
        if not isinstance(item, Mapping):
            return False, "d3c_state_d3c_case_not_object", None
        cid = item.get("science_case")
        if not isinstance(cid, str) or not _CASE_ID.match(cid):
            return False, f"d3c_state_science_case_invalid:{cid!r}", None
        if cid in seen:
            return False, f"d3c_state_science_case_duplicate:{cid}", None
        seen.add(cid)
        decision = item.get("science_decision")
        if not isinstance(decision, str) or not decision.strip():
            return False, f"d3c_state_science_decision_missing:{cid}", None
        verdict_sha = item.get("science_verdict_sha256")
        if not isinstance(verdict_sha, str) or not _HEX64.match(verdict_sha):
            return False, f"d3c_state_science_verdict_sha256_invalid:{cid}", None
        listed[cid] = {"science_decision": decision,
                       "science_verdict_sha256": verdict_sha}
    for cid in sorted(authoritative):
        if cid not in listed:
            return False, (f"d3c_science_case_uncovered:{cid}:"
                           f"decision={authoritative[cid]['science_decision']}"), None
    for cid in sorted(listed):
        if cid not in authoritative:
            return False, f"d3c_science_case_not_in_queue:{cid}", None
    for cid in sorted(authoritative):
        auth = authoritative[cid]
        ent = listed[cid]
        if ent["science_decision"].strip().upper() == "ACCEPT":
            return False, f"d3c_science_decision_accept:{cid}", None
        if auth["science_decision"].strip().upper() == "ACCEPT":
            return False, f"d3c_science_decision_accept:{cid}", None
        if ent["science_decision"] != auth["science_decision"]:
            return False, (f"d3c_science_decision_mismatch:{cid}:"
                           f"{ent['science_decision']}!={auth['science_decision']}"), None
        if ent["science_verdict_sha256"] != auth["science_verdict_sha256"]:
            return False, (f"d3c_science_verdict_sha256_mismatch:{cid}:"
                           f"{ent['science_verdict_sha256']}!="
                           f"{auth['science_verdict_sha256']}"), None
    return True, "ok", dict(obj)


def _git_head(repo: Path) -> str:
    out = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True, stderr=subprocess.STDOUT)
    return out.strip()


def _last_root_dir(out_dir: Path) -> tuple[str | None, int | None, str | None]:
    best: tuple[int, Path] | None = None
    try:
        entries = list(out_dir.iterdir())
    except OSError:
        entries = []
    for p in entries:
        if p.is_dir() and p.name.startswith("root-"):
            tail = p.name[len("root-"):]
            if tail.isdigit():
                idx = int(tail)
                if best is None or idx > best[0]:
                    best = (idx, p)
    if best is None:
        return None, None, None
    return str(best[1]), best[0], best[1].name


def _signal_name(signum: int) -> str:
    for name, value in signal.__dict__.items():
        if name.startswith("SIG") and isinstance(value, int) and value == signum and name not in (
                "SIG_DFL", "SIG_IGN", "SIG_BLOCK", "SIG_UNBLOCK", "SIG_SETMASK"):
            return name
    return f"SIG{signum}"


def _kill_group(pid: int, sig: int) -> None:
    try:
        os.killpg(pid, sig)
    except ProcessLookupError:
        pass
    except PermissionError:
        os.kill(pid, sig)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--roots", type=int, required=True)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    parser.add_argument("--commit", required=True)
    parser.add_argument("--d3c-state", type=Path, required=True)
    parser.add_argument("--science-queue-dir", type=Path, required=True,
                        help="staged read-only copy of the authoritative Science inbox "
                             "(.work-edits/paperbc-flow/science); every current D.3c case is "
                             "verified against its card.json and verdict.json")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--receipt-dir", type=Path, default=None)
    parser.add_argument("--task-timeout-s", type=float, default=DEFAULT_TASK_TIMEOUT_S)
    parser.add_argument("--kill-grace-s", type=float, default=DEFAULT_KILL_GRACE_S)
    parser.add_argument("--watchdog-timeout-s", type=float, default=DEFAULT_WATCHDOG_TIMEOUT_S)
    parser.add_argument("--stop-request-file", type=Path, default=None,
                        help="independent outer watchdog kill request: when this file appears, "
                             "SIGKILL the pilot child immediately and write STOP_WRAPPER.json")
    parser.add_argument("--command-json", default=None,
                        help="test-only explicit command JSON list; default is the deployed pilot CLI")
    args = parser.parse_args(argv)

    receipt_dir = args.receipt_dir
    if receipt_dir is not None:
        receipt_dir.mkdir(parents=True, exist_ok=True)
    wrapper_doc: dict[str, Any] = {
        "schema": SCHEMA_WRAPPER,
        "started_utc": _utc(),
        "wrapper_pid": os.getpid(),
        "repo": str(args.repo),
        "out": str(args.out),
        "roots": args.roots,
        "commit": args.commit,
        "device": args.device,
        "science_queue_dir": str(args.science_queue_dir),
        "task_timeout_s": args.task_timeout_s,
        "watchdog_timeout_s": args.watchdog_timeout_s,
        "kill_grace_s": args.kill_grace_s,
    }

    def refuse(reason: str, code: int = 3) -> int:
        wrapper_doc.update({"status": "REFUSED", "reason": reason,
                            "ended_utc": _utc(), "exit_code": code})
        if receipt_dir is not None:
            _write_json(receipt_dir / "wrapper.json", wrapper_doc)
        print(json.dumps({"status": "REFUSED", "reason": reason}, sort_keys=True))
        return code

    # --- admission checks before anything is created or spawned -------------
    ok, reason, state = check_d3c_state(
        args.d3c_state, repo=args.repo, science_queue_dir=args.science_queue_dir)
    wrapper_doc["d3c_admission"] = {"ok": ok, "reason": reason, "state": state}
    if not ok:
        return refuse(reason)
    if type(args.roots) is not int or args.roots < 2 or args.roots > MAX_ROOTS or args.roots % 2:
        return refuse(f"roots_must_be_even_2_to_{MAX_ROOTS}:{args.roots}")
    if len(args.commit) != 40 or any(c not in "0123456789abcdef" for c in args.commit):
        return refuse("commit_must_be_40_hex")
    if args.out.exists():
        return refuse(f"out_dir_exists:{args.out}")
    if not args.repo.is_dir():
        return refuse(f"repo_missing:{args.repo}")
    try:
        head = _git_head(args.repo)
    except Exception as exc:  # noqa: BLE001
        return refuse(f"git_head_unreadable:{exc}")
    wrapper_doc["deployed_head"] = head
    if head != args.commit:
        return refuse(f"deployed_head_differs_from_commit:{head}!={args.commit}")
    if not args.train_dir.is_dir():
        return refuse(f"train_dir_missing:{args.train_dir}")
    if args.task_timeout_s <= 0 or args.watchdog_timeout_s <= args.task_timeout_s or \
            args.kill_grace_s < 0:
        return refuse("invalid timeout bounds")

    # --- build command and spawn in its own process group -------------------
    if args.command_json:
        try:
            cmd = json.loads(args.command_json)
        except json.JSONDecodeError as exc:
            return refuse(f"command_json_invalid:{exc}")
        if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) for x in cmd):
            return refuse("command_json_must_be_nonempty_string_list")
    else:
        cmd = [args.python, "-B", "-m", "r1.c3.sgd_dl_pilot", "run",
               "--roots", str(args.roots), "--device", args.device,
               "--train-dir", str(args.train_dir), "--out", str(args.out),
               "--commit", args.commit]
    wrapper_doc["command"] = cmd
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    repo_str = str(args.repo)
    env["PYTHONPATH"] = repo_str + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")

    stdout_path = (receipt_dir / "pilot.stdout.log") if receipt_dir else None
    stderr_path = (receipt_dir / "pilot.stderr.log") if receipt_dir else None
    stdout_fh = open(stdout_path, "wb") if stdout_path else subprocess.DEVNULL
    stderr_fh = open(stderr_path, "wb") if stderr_path else subprocess.DEVNULL
    try:
        proc = subprocess.Popen(cmd, cwd=repo_str, env=env, stdout=stdout_fh, stderr=stderr_fh,
                                start_new_session=True)
    except Exception as exc:  # noqa: BLE001
        if receipt_dir:
            if stdout_path:
                stdout_fh.close()
            if stderr_path:
                stderr_fh.close()
        return refuse(f"spawn_failed:{exc}", code=4)
    wrapper_doc.update({"child_pid": proc.pid, "child_started_utc": _utc(), "status": "RUNNING"})
    if receipt_dir is not None:
        _write_json(receipt_dir / "wrapper.json", wrapper_doc)
        (receipt_dir / "child.pid").write_text(f"{proc.pid}\n")

    stop_requested: dict[str, Any] | None = None
    wrapper_signal: dict[str, Any] | None = None

    def on_signal(signum, _frame):
        nonlocal wrapper_signal
        wrapper_signal = {"signal": _signal_name(signum), "signal_number": int(signum)}

    old_handlers = {}
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            old_handlers[sig] = signal.signal(sig, on_signal)
        except (ValueError, OSError):
            pass

    start = time.monotonic()
    term_sent_at: float | None = None
    kill_reason: str | None = None
    try:
        while True:
            rc = proc.poll()
            if rc is not None:
                break
            now = time.monotonic()
            elapsed = now - start
            if args.stop_request_file is not None and args.stop_request_file.exists():
                stop_requested = {"trigger": "stop_request_file", "signal": "SIGKILL",
                                  "signal_number": int(signal.SIGKILL)}
                _kill_group(proc.pid, signal.SIGKILL)
                kill_reason = "stop_request_file"
                break
            if wrapper_signal is not None:
                stop_requested = {"trigger": "wrapper_signal", **wrapper_signal}
                _kill_group(proc.pid, signal.SIGKILL)
                kill_reason = "wrapper_signal"
                break
            if elapsed >= args.watchdog_timeout_s:
                stop_requested = {"trigger": "outer_watchdog_timeout", "signal": "SIGKILL",
                                  "signal_number": int(signal.SIGKILL)}
                _kill_group(proc.pid, signal.SIGKILL)
                kill_reason = "outer_watchdog_timeout"
                break
            if elapsed >= args.task_timeout_s and term_sent_at is None:
                term_sent_at = now
                _kill_group(proc.pid, signal.SIGTERM)
            if term_sent_at is not None and now - term_sent_at >= args.kill_grace_s:
                stop_requested = {"trigger": "task_timeout_hard_kill", "signal": "SIGKILL",
                                  "signal_number": int(signal.SIGKILL)}
                _kill_group(proc.pid, signal.SIGKILL)
                kill_reason = "task_timeout_hard_kill"
                break
            time.sleep(0.02)
        try:
            rc = proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            _kill_group(proc.pid, signal.SIGKILL)
            rc = proc.wait(timeout=10)
    finally:
        for sig, handler in old_handlers.items():
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError):
                pass
        if stdout_fh is not subprocess.DEVNULL:
            stdout_fh.close()
        if stderr_fh is not subprocess.DEVNULL:
            stderr_fh.close()

    ended = _utc()
    wrapper_doc.update({
        "ended_utc": ended,
        "returncode": rc,
        "elapsed_s": round(time.monotonic() - start, 6),
        "kill_reason": kill_reason,
        "stop_request": stop_requested,
        "pilot_stop_json_present": (args.out / "STOP.json").is_file(),
    })

    # A negative returncode means the pilot was killed by a signal (including a
    # watchdog-only SIGKILL with no in-process STOP.json).
    signal_kill = rc < 0 or stop_requested is not None
    stop_wrapper_doc = None
    if signal_kill:
        signum = -rc if rc < 0 else int((stop_requested or {}).get("signal_number", signal.SIGKILL))
        sig_name = _signal_name(signum)
        last_abs, last_id, last_name = _last_root_dir(args.out)
        reason = kill_reason or ("child_killed_by_signal" if rc < 0 else "watchdog_kill")
        stop_wrapper_doc = {
            "schema": SCHEMA_STOP_WRAPPER,
            "status": "STOP_WRAPPER",
            "signal": sig_name,
            "signal_number": int(signum),
            "time": ended,
            "trigger": reason,
            "last_root_dir": last_abs,
            "last_root": last_name,
            "last_root_id": last_id,
            "returncode": rc,
            "out_dir": str(args.out),
            "child_pid": proc.pid,
            "wrapper_pid": os.getpid(),
            "pilot_stop_json_present": (args.out / "STOP.json").is_file(),
        }
        if args.out.is_dir():
            _write_json(args.out / "STOP_WRAPPER.json", stop_wrapper_doc)
        if receipt_dir is not None:
            _write_json(receipt_dir / "STOP_WRAPPER.json", stop_wrapper_doc)
        wrapper_doc["stop_wrapper"] = stop_wrapper_doc
        wrapper_doc["status"] = "STOP_WRAPPER"
    elif rc == 0:
        wrapper_doc["status"] = "COMPLETE"
    else:
        wrapper_doc["status"] = "PILOT_FAILED"
    wrapper_doc["exit_code"] = rc if rc >= 0 else 128 - rc
    if receipt_dir is not None:
        _write_json(receipt_dir / "wrapper.json", wrapper_doc)
    print(json.dumps({
        "status": wrapper_doc["status"],
        "returncode": rc,
        "elapsed_s": wrapper_doc["elapsed_s"],
        "stop_wrapper": stop_wrapper_doc,
        "pilot_stop_json_present": wrapper_doc["pilot_stop_json_present"],
    }, sort_keys=True))
    if rc == 0:
        return 0
    if rc < 0:
        return 128 + (-rc)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
