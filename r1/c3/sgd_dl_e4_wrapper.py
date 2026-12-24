"""Launch wrapper of E4: admission, one lease, continuation by rule, relay of receipts, session records.

Of the output folder it opens only run.jsonl (phase names), digests/ and receipts/; of terminal.json it asks
only whether it exists. It never opens an outcome.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import select
import shutil
import signal
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

from r1.c3.sgd_dl_pilot_wrapper import (_current_plan_binding, _git_head, _kill_group, _parse_utc_timestamp,
                                        _science_queue_binding, _signal_name, _utc, _write_json)

SCHEMA = "paperc_sgd_dl_e4_wrapper/v1"
WATCHDOG_S = 18030.0  # after acquired_at of the lease, whatever number of starts there were
CLOSING_S = 180.0  # the one start after the watchdog: the runner writes only its terminal record
SETTLE_S = 60.0
PAUSE_S = 15.0  # before the next start after one without progress; doubled each time, at most PAUSE_MAX_S
PAUSE_MAX_S = 300.0
MIN_FREE = 12 * 2 ** 30
MIN_CARD_MIB = 4096  # free on the card; the runner may use 2 GiB
POLL_S = 0.2
RELAY_S = 5.0
HEARTBEAT_S = 300.0
HELD_MAX_S = 900.0
PROGRESS = ("claimed", "prefix_done", "receipt", "engineering_epoch")
SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
SCHEMA_ADMISSION = "paperc_sgd_dl_e4_admission/v1"
ADMISSION_AGE_S = 600.0
# Ruling quality-e4-admission-r1: this design ruling accepts no D.3c stage. Only with exactly these bytes.
EXCEPTED = ("20261219-d3c-ada-residency-r1", "7e931cde5be6843dbcdf6ed8cbe811e07c8b33fc30277972f694053054d73a7e")
EXCEPTION = "design ruling on one definition, no accepted D.3c stage (ruling quality-e4-admission-r1)"
E5 = "quality-e5"  # the stage D.3c-Core; its cases do not carry d3c in their ids
SESSION_KEYS = ("id", "user", "start", "end", "commands")
EXIT = {"COMPLETE": 0, "TERMINAL": 2, "REFUSED": 3, "DECISION_NEEDED": 5, "STOPPED": 6}
_CARD = re.compile(r"GPU-[0-9A-Fa-f-]{8,}")
_FREE = re.compile(r"(GPU-[0-9A-Fa-f-]{8,})\s*,\s*(\d+) MiB")
_APP = re.compile(r"(GPU-[0-9A-Fa-f-]{8,})\s*,\s*(\d+)\s*,\s*(?:(\d+) MiB|\[[^\]]*\])")
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")


class Refused(Exception):
    pass


# --- the card ---------------------------------------------------------------------------------------------
def _smi(query):
    try:
        found = subprocess.run(["nvidia-smi", query, "--format=csv,noheader"], capture_output=True, text=True,
                               timeout=30)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise Refused(f"nvidia_smi_failed:{type(error).__name__}") from None
    if found.returncode != 0:
        raise Refused(f"nvidia_smi_failed:{found.returncode}")
    return [line.strip() for line in found.stdout.splitlines() if line.strip()]


def card_state(card):
    """Free memory of the leased card in MiB and its processes with their memory. Every line has to be
    understood, else this is a refusal."""
    cards = [_FREE.fullmatch(line) for line in _smi("--query-gpu=uuid,memory.free")]
    if not cards or not all(cards):
        raise Refused("gpu_list_unclear")
    room = [int(match[2]) for match in cards if match[1] == card]
    if len(room) != 1:
        raise Refused("gpu_uuid_not_named_exactly_once")
    apps = [_APP.fullmatch(line) for line in _smi("--query-compute-apps=gpu_uuid,pid,used_memory")]
    if not all(apps):
        raise Refused("gpu_process_list_unclear")
    return room[0], {int(match[2]): int(match[3] or 0) for match in apps if match[1] == card}


def _others(card):
    """What a record may say about the card (R1-CARD-SHARE): free memory, number and memory of its processes."""
    if card is None:
        return "no card in use"
    try:
        room, apps = card_state(card)
    except Refused as refusal:
        return f"unclear:{refusal}"
    return {"free_mib": room, "processes": len(apps), "used_mib": sum(apps.values())}


def _vanished(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        pass
    return False


def _group_alive(pgid):
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def _wait_free(proc, card, limit, stopped):
    """Wait until the group is gone, the driver has let go of it and the card has room, at most to the end of the
    lease (at least SETTLE_S) or to a stop request. Processes of others may stay (R1-CARD-SHARE).
    An unclear answer of the driver is asked again for SETTLE_S and then counts as not free.
    Returns (free, state of the card)."""
    clear = time.monotonic()
    end, settle, state = clear + max(SETTLE_S, limit - time.time()), clear + SETTLE_S, "the group lives"
    while True:
        proc.poll()
        if not _group_alive(proc.pid):
            if card is None:
                return True, "no card in use"
            state = _others(card)
            try:
                room, apps = card_state(card)
            except Refused:
                if time.monotonic() >= clear + SETTLE_S:
                    return False, state
            else:
                clear = time.monotonic()
                # After the end of the lease only the closing start follows. It trains nothing and needs no room.
                if (room >= MIN_CARD_MIB or time.time() >= limit) \
                        and (time.monotonic() >= settle or not any(map(_vanished, apps))):
                    return True, state
        else:
            clear = time.monotonic()
        if time.monotonic() >= (settle if stopped() else end):
            return False, state
        time.sleep(POLL_S if time.monotonic() < settle else RELAY_S)


# --- admission --------------------------------------------------------------------------------------------
def _d3c_cases(queue):
    """All D.3c cases of the staged Science inbox with decision and digest, and the manifest of the inbox.
    A case without a readable verdict is an error, as in the pilot."""
    found, manifest = _science_queue_binding(queue)
    cases = {name: (case["science_decision"], case["science_verdict_sha256"]) for name, case in found.items()}
    for folder in sorted(Path(queue).iterdir()):
        if folder.is_dir() and folder.name.lower().startswith(E5):
            raw = (folder / "verdict.json").read_bytes()
            decision = json.loads(raw)["response"]["decision"]
            if not isinstance(decision, str) or not decision.strip():
                raise ValueError(f"no decision:{folder.name}")
            cases[folder.name] = (decision, hashlib.sha256(raw).hexdigest())
    return cases, manifest


def _accepted(cases):
    """The cases that refuse the admission: every ACCEPT but the excepted one, and that one if it was changed."""
    return sorted(name for name, (decision, digest) in cases.items()
                  if (name, digest) != EXCEPTED and (name == EXCEPTED[0] or decision.strip().upper() == "ACCEPT"))


def check_d3c(path, *, repo, science_queue_dir):
    """Returns (ok, reason, state). The pilot's rule with the two changes of the ruling."""
    state = json.loads(Path(path).read_bytes())
    if state["schema"] != SCHEMA_ADMISSION:
        return False, "schema", None
    if state["d3c_stage_accept"] is not False or state["d3c_plan_row"] is not False:
        return False, "accept_or_plan_row", state
    now = datetime.datetime.now(datetime.timezone.utc)
    age = (now - _parse_utc_timestamp(state["checked_utc"])).total_seconds()
    if not 0 <= age <= ADMISSION_AGE_S:
        return False, f"stale_or_future:{age:.0f}", state
    if (state["plan_commit"], state["plan_sha256"]) != _current_plan_binding(repo):
        return False, "plan_differs", state
    cases, manifest = _d3c_cases(science_queue_dir)
    if state["science_queue_manifest_sha256"] != manifest:
        return False, "queue_differs", state
    rows = state["d3c_cases"]
    listed = {row["science_case"]: (row["science_decision"], row["science_verdict_sha256"]) for row in rows}
    if len(listed) != len(rows) or listed != cases or EXCEPTED[0] not in cases:
        return False, "cases_differ", state
    refusing = _accepted(cases)
    return (False, f"accept:{refusing[0]}", state) if refusing else (True, "ok", state)


def evidence(args):
    """Write the admission state from the fetched refs and the staged inbox, just before the submission."""
    commit, digest = _current_plan_binding(args.repo)
    cases, manifest = _d3c_cases(args.science_queue_dir)
    rows = [{"science_case": name, "science_decision": decision, "science_verdict_sha256": found,
             **({"exception": EXCEPTION} if (name, found) == EXCEPTED else {})}
            for name, (decision, found) in sorted(cases.items())]
    value = {"schema": SCHEMA_ADMISSION, "d3c_stage_accept": bool(_accepted(cases)),
             "d3c_plan_row": args.plan_row == "yes", "plan_commit": commit, "plan_sha256": digest,
             "science_queue_manifest_sha256": manifest, "d3c_cases": rows,
             "checked_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")}
    _write_json(args.d3c_state, value)
    print(json.dumps({"accept": value["d3c_stage_accept"], "plan_row": value["d3c_plan_row"],
                      "cases": len(rows)}, sort_keys=True))
    return 0


def _check_training(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise Refused("train_dir_missing_or_link")
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise Refused("train_dir_holds_a_link")
        if "test_batch" in path.name:
            raise Refused("train_dir_holds_test_batch")


def _check_checkout(repo, commit):
    if re.fullmatch(r"[0-9a-f]{40}", commit) is None:
        raise Refused("commit_must_be_40_hex")
    try:
        head = _git_head(repo)
        dirty = subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain",
                                         "--untracked-files=all"], text=True, stderr=subprocess.STDOUT)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise Refused(f"git_unreadable:{type(error).__name__}") from None
    if head != commit:
        raise Refused(f"deployed_head_differs_from_commit:{head}")
    if dirty.strip():
        raise Refused("checkout_not_clean")


def _admit(args, cmd):
    """All checks before anything is created. A takeover is no new admission: the PLAN freeze holds for the
    whole lease, so D.3c and the free space are asked only for a new lease."""
    admission = None
    if args.stop_request_file is not None and args.stop_request_file.exists():
        raise Refused("stop_request_file_exists")
    if (args.receipt_dir / "lease.json").exists():
        if (args.out / "terminal.json").exists():
            raise Refused("the_stage_has_ended")
    else:
        if args.out.exists():
            raise Refused("out_exists_without_its_lease")
        try:
            ok, reason, state = check_d3c(args.d3c_state, repo=args.repo,
                                          science_queue_dir=args.science_queue_dir)
        except Exception as error:  # noqa: BLE001 - unreadable evidence is a refusal
            raise Refused(f"d3c_unreadable:{type(error).__name__}") from None
        if ok is not True:
            raise Refused(f"d3c:{reason}")
        admission = {"ok": ok, "reason": reason, "state": state}
        place = args.out
        while not place.exists():
            place = place.parent
        if shutil.disk_usage(place).free < MIN_FREE:
            raise Refused("less_than_12_GiB_free")
    _check_checkout(args.repo, args.commit)
    _check_training(args.train_dir)
    if not args.design_receipt.is_file():
        raise Refused("design_receipt_missing")
    if any("test_batch" in part for part in cmd):
        raise Refused("command_names_test_batch")
    if args.device == "cuda":
        if not args.gpu_uuid:
            raise Refused("gpu_uuid_missing")
        if card_state(args.gpu_uuid)[0] < MIN_CARD_MIB:
            raise Refused("less_than_4_GiB_free_on_the_card")
    return admission


def _command(args):
    if args.command_json is not None:
        cmd = json.loads(args.command_json)
        if not isinstance(cmd, list) or not cmd or not all(isinstance(part, str) for part in cmd):
            raise Refused("command_json_must_be_nonempty_string_list")
        return cmd
    return [args.python, "-B", "-m", "r1.c3.sgd_dl_e4", "run", "--train-dir", str(args.train_dir),
            "--out", str(args.out), "--commit", args.commit, "--design-receipt", str(args.design_receipt),
            "--public-key", str(args.public_key), "--lease", str(args.receipt_dir / "lease.json"),
            "--device", args.device]


def _environment(args, lease):
    env = {k: v for k, v in os.environ.items() if "test_batch" not in k + v}
    env.update(CUDA_VISIBLE_DEVICES=lease["device"], OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    env["PYTHONPATH"] = str(args.repo) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return env


# --- lease and record -------------------------------------------------------------------------------------
def _limit(lease):
    """The end of the lease. It depends on nothing but the lease."""
    return lease["acquired_at"] + WATCHDOG_S


def _read_lease(path, device):
    try:
        lease = json.loads(path.read_bytes())
        fits = bool(lease["id"]) and type(lease["acquired_at"]) in (int, float)
        same = (lease["device"], lease["host"]) == (device, socket.gethostname())
    except (OSError, ValueError, KeyError, TypeError):
        raise Refused("lease_unreadable") from None
    if not fits:
        raise Refused("lease_unreadable")
    if not same:
        raise Refused("lease_of_another_device_or_host")
    return lease


def _new_lease(path, device, held_since=None):
    """Complete or absent, and never a second one: a link to an existing name fails. The clock begins when the
    card was locked for this stage, so that it covers the staging before this process."""
    now = time.time()
    if held_since is not None and not 0 <= now - held_since <= HELD_MAX_S:
        raise Refused("held_since_is_not_plausible")
    lease = {"id": uuid.uuid4().hex, "acquired_at": now if held_since is None else held_since, "device": device,
             "host": socket.gethostname()}
    part = path.with_name(f".lease.{lease['id']}.part")
    with open(part, "x") as handle:
        handle.write(json.dumps(lease, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.link(part, path)
    except FileExistsError:
        raise Refused("lease_exists") from None
    finally:
        part.unlink()
    return lease


def _ledger_marks(out):
    """(number of entries that count as progress, number of lines) of run.jsonl; only phase names are used."""
    try:
        lines = (out / "run.jsonl").read_bytes().split(b"\n")
    except FileNotFoundError:
        return 0, 0
    count = 0
    for line in lines:
        try:
            count += json.loads(line)["phase"] in PROGRESS
        except (ValueError, KeyError, TypeError):
            continue
    return count, len(lines) - 1


def _record(args, cmd, admission):
    path = args.receipt_dir / "wrapper.json"
    if not path.exists():
        return {"schema": SCHEMA, "command": cmd, "commit": args.commit, "out": str(args.out),
                "device": args.device, "d3c_admission": admission, "wrappers": [], "starts": []}
    try:
        doc = json.loads(path.read_bytes())
        same = doc["command"] == cmd
        for start in doc["starts"]:
            if start["exit_code"] is None and start["reason"] is None:  # the wrapper was lost, not only the runner
                start.update(reason="wrapper_lost",
                             progress=_ledger_marks(args.out)[0] - start["progress_before"])
    except (ValueError, KeyError, TypeError):
        raise Refused("wrapper_record_unreadable") from None
    if not same:
        raise Refused("command_differs_from_the_one_of_the_lease")
    return doc


# --- starts -----------------------------------------------------------------------------------------------
def _stop_reason(args, seen):
    if args.stop_request_file is not None and args.stop_request_file.exists():
        return "stop_request_file"
    return f"wrapper_signal:{_signal_name(seen[0])}" if seen else None


def _watch(args, proc, end, seen):
    """Wait for the runner; kill its group on a stop or at the end of its time. Returns the reason or None."""
    while proc.poll() is None:
        reason = _stop_reason(args, seen) or ("watchdog" if time.time() >= end else None)
        if reason:
            _kill_group(proc.pid, signal.SIGKILL)
            return reason
        time.sleep(POLL_S)
    return None


def _pause(starts):
    """Seconds before the next start. A number of starts is no reason to end: continuation is a rule."""
    idle = 0
    for start in reversed(starts):
        if start["progress"] > 0:
            break
        idle += 1
    return min(PAUSE_S * 2 ** (idle - 1), PAUSE_MAX_S) if idle else 0.0


def _drive(args, cmd, doc, lease, lock, seen):
    """Start the runner until it has ended. Returns (status, reason)."""
    folder, starts, env = args.receipt_dir, doc["starts"], _environment(args, lease)
    card = lease["device"] if args.device == "cuda" else None

    def save():
        _write_json(folder / "wrapper.json", doc)

    while True:
        stop = _stop_reason(args, seen)
        if stop:
            return "STOPPED", stop
        limit = _limit(lease)
        closing = time.time() >= limit
        if closing and any(start["closing"] and start["pid"] is not None for start in starts):
            return "DECISION_NEEDED", "the closing start left no terminal record"
        if not (args.out / "run.jsonl").exists():  # a kill this early goes on; an own end would only repeat
            left = {path.name for path in args.out.iterdir()} if args.out.is_dir() else set()
            if left - {"runner.lock", "runner.end"} or any(s["progress"] or s["progress_before"] for s in starts):
                return "DECISION_NEEDED", "run.jsonl is missing, but the stage had begun"
            if any(start["exit_code"] is not None and start["exit_code"] >= 0 for start in starts):
                return "DECISION_NEEDED", "the runner ended by itself before run.jsonl"
        try:
            same = _read_lease(folder / "lease.json", lease["device"]) == lease
        except Refused:
            same = False
        if not same:
            return "DECISION_NEEDED", "the lease has changed or is lost"
        wait = 0.0 if closing else min(_pause(starts), limit - time.time())
        if wait > 0:
            until = time.time() + wait
            while time.time() < until and not _stop_reason(args, seen):
                time.sleep(POLL_S)
            if _stop_reason(args, seen) or time.time() >= limit:
                continue
        number, before = len(starts) + 1, _ledger_marks(args.out)[0]
        entry = {"n": number, "closing": closing, "started_at": time.time(), "started_utc": _utc(),
                 "progress_before": before, "progress": 0, "pid": None, "exit_code": None, "signal": None,
                 "reason": None, "card_at_start": _others(card)}
        starts.append(entry)
        save()
        with open(folder / f"runner-{number}.out.log", "xb") as stdout, \
                open(folder / f"runner-{number}.err.log", "xb") as stderr:
            try:
                # The runner inherits the lock of the wrapper: while it lives no other wrapper gets it.
                proc = subprocess.Popen(cmd, cwd=args.repo, env=env, stdin=subprocess.DEVNULL, stdout=stdout,
                                        stderr=stderr, start_new_session=True, pass_fds=(lock.fileno(),))
            except OSError as error:
                entry["reason"] = f"spawn_failed:{type(error).__name__}"
                return "DECISION_NEEDED", entry["reason"]
        try:
            entry["pid"] = proc.pid
            save()
            killed = _watch(args, proc, time.time() + CLOSING_S if closing else limit, seen)
        finally:
            if proc.poll() is None:
                _kill_group(proc.pid, signal.SIGKILL)
        ended = killed is None and proc.returncode in (0, 2)
        free, state, stop = True, None, _stop_reason(args, seen)
        if not ended:
            if _group_alive(proc.pid):
                _kill_group(proc.pid, signal.SIGKILL)
            if args.out.is_dir():
                (args.out / "runner.end").touch()
            free, state = _wait_free(proc, card, limit, lambda: _stop_reason(args, seen))
        code = proc.poll()
        progress, lines = _ledger_marks(args.out)
        entry.update(ended_at=time.time(), ended_utc=_utc(), exit_code=code, progress=progress - before,
                     signal=_signal_name(-code) if code is not None and code < 0 else None,
                     reason=killed or ("ended" if ended else "interrupted"), card_at_end=_others(card))
        if ended:
            save()
            if not (args.out / "terminal.json").exists():
                return "DECISION_NEEDED", f"exit code {code} without a terminal record"
            return ("COMPLETE", "all roots ended") if code == 0 else ("TERMINAL", "another reason")
        _write_json(folder / f"interruption-{number}.json", {
            "start": number, "exit_code": code, "signal": entry["signal"], "reason": entry["reason"],
            "last_line": lines, "card": state, "group_gone_and_card_clear": free, "time": _utc()})
        save()
        if not free:
            return "DECISION_NEEDED", "the group did not end or the card had no room before the end of the lease or a stop"
        if stop:
            return "STOPPED", stop


def _refuse(args, reason):
    value = {"schema": SCHEMA, "status": "REFUSED", "reason": reason, "time": _utc()}
    if args.receipt_dir.is_dir():  # wrapper.json may belong to a wrapper that lives
        number = len(list(args.receipt_dir.glob("refused-*.json"))) + 1
        _write_json(args.receipt_dir / f"refused-{number}.json", value)
    print(json.dumps({"status": "REFUSED", "reason": reason}, sort_keys=True))
    return EXIT["REFUSED"]


def run(args):
    seen, lease_file = [], args.receipt_dir / "lease.json"
    device = args.gpu_uuid if args.device == "cuda" else "cpu"
    old = {number: signal.signal(number, lambda got, _frame: seen.append(got)) for number in SIGNALS}
    try:
        cmd = _command(args)
        admission = _admit(args, cmd)
        args.receipt_dir.mkdir(parents=True, exist_ok=True)
        with open(args.receipt_dir / "wrapper.lock", "a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise Refused("a_wrapper_or_a_runner_of_this_lease_lives") from None
            again = lease_file.exists()
            lease = _read_lease(lease_file, device) if again else None
            doc = _record(args, cmd, admission)
            doc["wrappers"].append({"pid": os.getpid(), "time": _utc(), "takeover": again})
            doc.update(status="RUNNING", reason=None)
            _write_json(args.receipt_dir / "wrapper.json", doc)
            if lease is None:
                lease = _new_lease(lease_file, device, args.held_since)
            status, reason = _drive(args, cmd, doc, lease, lock, seen)
            doc.update(status=status, reason=reason, ended_utc=_utc())
            _write_json(args.receipt_dir / "wrapper.json", doc)
    except Refused as refusal:
        return _refuse(args, str(refusal))
    finally:
        for number, handler in old.items():
            signal.signal(number, handler)
    print(json.dumps({"status": status, "reason": reason, "starts": len(doc["starts"])}, sort_keys=True))
    return EXIT[status]


# --- relay ------------------------------------------------------------------------------------------------
def _accept(out, line, known):
    """Write one receipt if its kind and digest fit. Returns the refusal, or None."""
    try:
        value = json.loads(line)
        name, digest = value["kind"], value["sha256"]
    except (ValueError, KeyError, TypeError):
        return "not a receipt"
    if not isinstance(name, str) or name not in known:
        return "no digest file of this kind"
    if digest != known[name]:
        return "the digest does not match"
    target = out / "receipts" / f"{name}.json"
    if target.exists():
        return "the receipt exists already"
    if not target.parent.is_dir():
        return "the receipt folder is missing"
    part = target.with_name(f".{name}.json.part")
    with open(part, "wb") as handle:
        handle.write(line)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(part, target)
    return None


def relay(out, fd):
    known, buffer, beat = {}, b"", time.monotonic() + HEARTBEAT_S
    while True:
        if time.monotonic() >= beat:  # counts of phases only, no outcome
            print(json.dumps(dict(zip(("progress", "lines"), _ledger_marks(out)))), flush=True)
            beat = time.monotonic() + HEARTBEAT_S
        for path in sorted((out / "digests").glob("*.json")):
            if path.stem in known:
                continue
            try:
                digest = json.loads(path.read_bytes())["sha256"]
            except (OSError, ValueError, KeyError, TypeError):
                continue  # not complete yet; the next look decides
            known[path.stem] = digest
            if not (out / "receipts" / path.name).exists():
                print(json.dumps({"name": path.stem, "sha256": digest}, sort_keys=True), flush=True)
        if (out / "terminal.json").exists():
            return 0
        if not select.select([fd], [], [], RELAY_S)[0]:
            continue
        chunk = os.read(fd, 1 << 16)
        if not chunk:
            return 0  # an unfinished line is dropped
        *lines, buffer = (buffer + chunk).split(b"\n")
        for line in lines:
            if line.strip():
                refusal = _accept(out, line, known)
                print(json.dumps({"written": refusal is None, "reason": refusal}), file=sys.stderr, flush=True)


# --- session records --------------------------------------------------------------------------------------
def _session_digest(value):
    raw = json.dumps({k: value[k] for k in SESSION_KEYS}, sort_keys=True, separators=(",", ":"),
                     allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def session(args):
    if _ID.fullmatch(args.id) is None:
        print("REFUSED: the id is not a plain name", file=sys.stderr)
        return EXIT["REFUSED"]
    args.session_dir.mkdir(parents=True, exist_ok=True)
    path = args.session_dir / f"{args.id}.json"
    with open(args.session_dir / ".lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        value = json.loads(path.read_bytes()) if path.exists() else None
        if args.action == "open":
            refusal = "the session exists" if value else None
            value = value or {"id": args.id, "user": args.user, "start": _utc(), "end": None, "commands": []}
        else:
            refusal = "no such session" if value is None else "the session is closed" if value["end"] else None
        if refusal:
            print(f"REFUSED: {refusal}", file=sys.stderr)
            return EXIT["REFUSED"]
        if args.action == "command":
            value["commands"].append(args.text)
        elif args.action == "close":
            value["end"] = _utc()
            value["published_sha256"] = _session_digest(value)
        _write_json(path, value)
    if args.action == "close":
        print(value["published_sha256"])
    return 0


def main(argv=None):
    def place(text):
        return Path(text).absolute()

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modes = parser.add_subparsers(dest="mode", required=True)
    start = modes.add_parser("run")
    for name in ("--repo", "--out", "--train-dir", "--d3c-state", "--science-queue-dir", "--design-receipt",
                 "--public-key", "--receipt-dir"):
        start.add_argument(name, type=place, required=True)
    start.add_argument("--commit", required=True)
    start.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    start.add_argument("--gpu-uuid")
    start.add_argument("--python", default=sys.executable)
    start.add_argument("--stop-request-file", type=place)
    start.add_argument("--held-since", type=float, help="when the card was locked, in seconds of the epoch")
    start.add_argument("--command-json", help="test only: another command as a JSON list")
    state = modes.add_parser("evidence")
    for name in ("--repo", "--science-queue-dir", "--d3c-state"):
        state.add_argument(name, type=place, required=True)
    state.add_argument("--plan-row", choices=("no", "yes"), required=True,
                       help="does PLAN hold a row that binds a stage of D.3c or E5?")
    modes.add_parser("relay").add_argument("--out", type=place, required=True)
    actions = modes.add_parser("session").add_subparsers(dest="action", required=True)
    for action, extra in (("open", "--user"), ("command", "--text"), ("close", None)):
        one = actions.add_parser(action)
        one.add_argument("--id", required=True)
        one.add_argument("--session-dir", type=place, required=True)
        if extra:
            one.add_argument(extra, required=True)
    args = parser.parse_args(argv)
    if args.mode == "run":
        return run(args)
    if args.mode == "evidence":
        return evidence(args)
    if args.mode == "relay":
        return relay(args.out, sys.stdin.fileno())
    return session(args)


if __name__ == "__main__":
    sys.exit(main())
