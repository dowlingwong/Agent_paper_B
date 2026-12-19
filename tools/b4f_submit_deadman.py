#!/usr/bin/env python3
"""§4F submit-host independent dead-man monitor (tier 2 draft).

Runs outside the HTCondor job on the submit host.  It watches the job's
heartbeat record (written atomically by ``tools/b4f_job_wrapper.py`` and also
emitted to stdout so the HTCondor output log on the submit host carries it),
and if the heartbeat is stale by the launch-bound detection latency it issues
the bound release command (``condor_rm`` on the exact ``ClusterId.ProcId`` job
ID, then the schedd periodic-hold path) within the 55 s release-after-detection
bound.  The job's own ``B4FBudgetGuard`` watchdog and dead-man timer and the
schedd ``periodic_hold`` job-start wall bound remain independent paths.

No scheduler submission, lease or GPU use is performed here.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

HEARTBEAT_SCHEMA = "b4f_job_heartbeat/v1"
JOB_ID_RE = re.compile(r"^[0-9]+\.[0-9]+$")


class B4FDeadmanMonitorError(RuntimeError):
    """The submit-host dead-man monitor cannot act safely."""


def parse_utc(text: str) -> float:
    if not isinstance(text, str) or not text.endswith("Z"):
        raise B4FDeadmanMonitorError("heartbeat utc must be an ISO-8601 UTC string ending in Z")
    dt = datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return dt.timestamp()


def command_release(spec: Mapping[str, Any]) -> Callable[[str, str, str], dict[str, Any]]:
    if not isinstance(spec, Mapping) or spec.get("kind") != "command":
        raise B4FDeadmanMonitorError("release must be a bound command spec")
    raw_argv = spec.get("argv")
    if not isinstance(raw_argv, list) or not raw_argv or not all(isinstance(x, str) and x for x in raw_argv):
        raise B4FDeadmanMonitorError("release.argv must be a non-empty list of strings")
    timeout_s = float(spec.get("timeout_s", 55.0))

    def release(job_id: str, unit_id: str, reason: str) -> dict[str, Any]:
        argv = [token.replace("{job_id}", job_id).replace("{unit_id}", unit_id)
                .replace("{reason}", reason) for token in raw_argv]
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout_s)
            return {"released": proc.returncode == 0, "argv": argv,
                    "returncode": proc.returncode, "stdout": proc.stdout[-4096:],
                    "stderr": proc.stderr[-4096:]}
        except Exception as exc:
            return {"released": False, "argv": argv,
                    "error": f"{type(exc).__name__}: {exc}"}

    return release


class B4FSubmitDeadmanMonitor:
    """Watch one heartbeat file/log; release the exact job when it is stale."""

    def __init__(self, *, heartbeat_path: str | Path, job_id: str, unit_id: str,
                 release: Callable[[str, str, str], Mapping[str, Any]] | None = None,
                 release_spec: Mapping[str, Any] | None = None,
                 detection_latency_s: float = 5.0,
                 release_bound_s: float = 55.0,
                 heartbeat_log_path: str | Path | None = None,
                 job_start_utc: str | None = None,
                 poll_interval_s: float = 1.0,
                 clock: Callable[[], float] = time.time):
        if not JOB_ID_RE.fullmatch(str(job_id)):
            raise B4FDeadmanMonitorError("job_id must be an exact ClusterId.ProcId")
        if not unit_id:
            raise B4FDeadmanMonitorError("unit_id is required")
        self.heartbeat_path = Path(heartbeat_path)
        self.heartbeat_log_path = Path(heartbeat_log_path) if heartbeat_log_path is not None else None
        self.job_id = str(job_id)
        self.unit_id = str(unit_id)
        self.detection_latency_s = float(detection_latency_s)
        self.release_bound_s = float(release_bound_s)
        self.poll_interval_s = float(poll_interval_s)
        if self.detection_latency_s < 0 or self.release_bound_s < 0 or self.poll_interval_s < 0:
            raise B4FDeadmanMonitorError("monitor timings must be non-negative")
        if self.detection_latency_s + self.release_bound_s > 60.0 + 1e-9:
            raise B4FDeadmanMonitorError(
                "detection latency + release bound must fit the 60 s reserve")
        if release is None:
            spec = release_spec or {}
            if not isinstance(spec, Mapping) or spec.get("kind") != "command":
                raise B4FDeadmanMonitorError("release must be a bound command spec")
            try:
                spec_timeout = float(spec.get("timeout_s", 55.0))
            except (TypeError, ValueError, OverflowError) as exc:
                raise B4FDeadmanMonitorError("release.timeout_s is invalid") from exc
            if (not math.isfinite(spec_timeout) or spec_timeout <= 0.0
                    or spec_timeout > self.release_bound_s + 1e-9
                    or self.detection_latency_s + spec_timeout > 60.0 + 1e-9):
                raise B4FDeadmanMonitorError(
                    "release.timeout_s must fit inside the shared release bound")
            self.release = command_release(spec)
        else:
            self.release = release
        self.job_start_epoch: float | None = None
        if job_start_utc is not None:
            self.job_start_epoch = parse_utc(job_start_utc)
        self.clock = clock
        self.released = False
        self.last_result: dict[str, Any] | None = None
        self.events: list[dict[str, Any]] = []

    def _valid_heartbeat(self, data: Any) -> dict[str, Any] | None:
        if not isinstance(data, Mapping) or data.get("schema") != HEARTBEAT_SCHEMA:
            return None
        if data.get("unit_id") != self.unit_id or data.get("job_id") not in (None, self.job_id):
            return None
        return dict(data)

    def _read_log_heartbeat(self) -> dict[str, Any] | None:
        if self.heartbeat_log_path is None:
            return None
        try:
            lines = self.heartbeat_log_path.read_text(errors="replace").splitlines()
        except Exception:
            return None
        for line in reversed(lines[-512:]):
            try:
                payload = json.loads(line)
            except Exception:
                continue
            candidate = payload.get("b4f_heartbeat") if isinstance(payload, Mapping) else None
            if candidate is None:
                candidate = payload
            valid = self._valid_heartbeat(candidate)
            if valid is not None:
                return valid
        return None

    def read_heartbeat(self) -> dict[str, Any] | None:
        try:
            data = json.loads(self.heartbeat_path.read_text())
        except Exception:
            data = None
        valid = self._valid_heartbeat(data)
        if valid is not None:
            return valid
        return self._read_log_heartbeat()

    def _bounded_release(self, reason: str) -> dict[str, Any]:
        effective = min(
            self.release_bound_s,
            max(0.0, 60.0 - self.detection_latency_s - self.poll_interval_s))
        result: dict[str, Any] = {}

        def worker() -> None:
            try:
                result["value"] = self.release(self.job_id, self.unit_id, reason)
            except Exception as exc:  # pragma: no cover - fault path
                result["error"] = f"{type(exc).__name__}: {exc}"

        thread = threading.Thread(target=worker, daemon=True)
        started = time.monotonic()
        thread.start()
        thread.join(max(0.0, effective))
        if thread.is_alive():
            return {"released": False, "stalled": True, "bounded": True,
                    "timeout_s": effective}
        if "error" in result:
            return {"released": False, "error": result["error"], "bounded": True}
        value = result.get("value")
        released = bool(isinstance(value, Mapping) and value.get("released"))
        return {"released": released, "bounded": True, "value": value}

    def _request_release(self, now: float, reason: str, age: float) -> dict[str, Any]:
        if not self.released:
            call = self._bounded_release(reason)
            release = call.get("value") if isinstance(call.get("value"), Mapping) else call
            self.released = bool(call.get("released"))
            release_result = dict(release) if isinstance(release, Mapping) else {"released": self.released}
            release_result["bounded_call"] = call
        else:
            release_result = {"released": True, "already_released": True}
        result = {"action": "release_requested" if self.released else "release_failed",
                  "age_s": age, "job_id": self.job_id,
                  "unit_id": self.unit_id, "reason": reason,
                  "release_bound_s": self.release_bound_s,
                  "release": release_result, "at_epoch": now}
        self.events.append(result)
        self.last_result = result
        return result

    def evaluate_once(self) -> dict[str, Any]:
        now = float(self.clock())
        heartbeat = self.read_heartbeat()
        if heartbeat is None:
            if self.job_start_epoch is not None:
                age = max(0.0, now - self.job_start_epoch)
                if age >= self.detection_latency_s:
                    return self._request_release(now, "no_heartbeat_after_start_deadline", age)
            result = {"action": "no_heartbeat", "job_id": self.job_id, "unit_id": self.unit_id,
                      "job_start_tracked": self.job_start_epoch is not None}
            self.last_result = result
            return result
        try:
            stamp = parse_utc(heartbeat.get("utc"))
        except B4FDeadmanMonitorError:
            result = {"action": "invalid_heartbeat", "job_id": self.job_id,
                      "unit_id": self.unit_id}
            self.last_result = result
            return result
        age = max(0.0, now - stamp)
        if age < self.detection_latency_s:
            result = {"action": "ok", "age_s": age, "seq": heartbeat.get("seq")}
            self.last_result = result
            return result
        return self._request_release(now, "stale_heartbeat_deadman", age)

    def run(self, *, interval_s: float = 1.0, max_iterations: int | None = None) -> dict[str, Any]:
        self.poll_interval_s = max(0.0, float(interval_s))
        iterations = 0
        while max_iterations is None or iterations < max_iterations:
            result = self.evaluate_once()
            if self.released:
                return result
            iterations += 1
            if max_iterations is not None and iterations >= max_iterations:
                break
            time.sleep(self.poll_interval_s)
        return self.last_result or {"action": "no_iteration"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="§4F submit-host independent dead-man monitor")
    parser.add_argument("--heartbeat-file", required=True)
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--unit-id", required=True)
    parser.add_argument("--release-command", required=True,
                        help="JSON argv list; {job_id}, {unit_id}, {reason} are substituted")
    parser.add_argument("--interval-s", type=float, default=1.0)
    parser.add_argument("--heartbeat-log-file", default=None,
                        help="submit-host HTCondor stdout log carrying b4f_heartbeat lines")
    parser.add_argument("--job-start-utc", default=None,
                        help="job start UTC (ISO-8601 ending in Z) for pre-heartbeat deadline")
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args(argv)
    argv_spec = json.loads(args.release_command)
    if not isinstance(argv_spec, list):
        raise SystemExit("--release-command must be a JSON list of strings")
    monitor = B4FSubmitDeadmanMonitor(
        heartbeat_path=args.heartbeat_file, job_id=args.job_id, unit_id=args.unit_id,
        release_spec={"kind": "command", "argv": argv_spec},
        heartbeat_log_path=args.heartbeat_log_file, job_start_utc=args.job_start_utc,
        poll_interval_s=args.interval_s)
    if args.once:
        print(json.dumps(monitor.evaluate_once(), sort_keys=True))
        return 0 if monitor.last_result and monitor.last_result.get("action") in ("ok", "release_requested") else 1
    print(json.dumps(monitor.run(interval_s=args.interval_s), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
