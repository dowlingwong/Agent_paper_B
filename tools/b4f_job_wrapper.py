#!/usr/bin/env python3
"""§4F HTCondor job wrapper with launch-binding guard wiring (tier 2 draft).

Runs one §4F admission unit inside the pinned HTCondor job.  It binds the §4F
guard equivalents (``r1.c3.b4f_guards``) through ``r1.c3.b4f_runner``:

* admission: storage base/pre-attempt checks and budget admission before the
  unit root exists or any arm work starts;
* heartbeats/watchdog: the wrapper's heartbeat thread calls
  ``B4FUnitRunner.heartbeat`` (``B4FBudgetGuard.watchdog``), which refreshes
  the independent dead-man timer, and writes an atomic heartbeat record for
  the submit-host dead-man monitor on the exact HTCondor job ID;
* settlement/dead-man start-stop: ``B4FUnitRunner.admit`` starts the dead-man
  timer through ``B4FBudgetGuard.admit`` and ``settle`` stops it;
* storage check before each attempt: ``B4FUnitRunner.admit`` calls
  ``B4FStorageGuard.base_admission_check`` and ``pre_attempt_check``.

Release callbacks are launch bindings, not hard-coded: they are supplied by
the launch configuration (``release.primary`` / ``release.fallback`` command
specs) or injected in integration tests.  The submit-host dead-man monitor
(``tools/b4f_submit_deadman.py``) watches the heartbeat file and issues the
bound release command on the exact job ID.  Addendum 33 uses hold-based
termination (``condor_hold``) with ``ON_EXIT_OR_EVICT`` and submit-side
``-spool`` so partial evidence is retrieved and hash-verified before any
``condor_rm``.  No launch, lease, GPU, model or data read is performed here.
"""
from __future__ import annotations

import argparse
import importlib
import json
import math
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Mapping

# Allow running as a script from a checkout or inside the HTCondor sandbox.
_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import socket

from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_lane_launch as LL
from r1.c3 import b4f_lane_services as LS
from r1.c3 import b4f_reservation as RES
from r1.c3 import b4f_runner as R

ADA_HOSTNAMES = frozenset({"ucrtasl"})  # Ada's own hostname (STATE 20 Dec 01:20); alias ada_server


class B4FLaunchBindingError(RuntimeError):
    """The launch binding is incomplete or inconsistent."""


def _ada_reason(launch_config: Mapping[str, Any]) -> str | None:
    """add. 82 R9: why this launch is on Ada, keyed on where the wrapper actually runs.

    Any one suffices: the executing host is Ada (``socket.gethostname()``), the Ada run root
    exists here (``LL.ADA_ROOT``), or the config names Ada (an "ada" alias or Ada's hostname).
    """
    if socket.gethostname().split(".")[0].lower() in ADA_HOSTNAMES:
        return f"executing host {socket.gethostname()!r} is Ada"
    if LL.ADA_ROOT.exists():
        return f"the Ada run root {LL.ADA_ROOT} exists on this host"
    host = str(launch_config.get("host", ""))
    if "ada" in host.lower() or host.split(".")[0].lower() in ADA_HOSTNAMES:
        return f"config host {host!r} names Ada"
    return None


def _atomic_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


def _utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def command_release(spec: Mapping[str, Any] | None, *, name: str,
                    job_id: str | None = None) -> Callable[[str, str], dict[str, Any]]:
    """Build a release callback from a launch-bound command spec.

    ``{unit_id}``, ``{reason}`` and (when bound) ``{job_id}`` are substituted so
    a channel can issue the bound command (``condor_hold`` for evidence-
    preserving termination; ``condor_rm`` only after verified transfer) on the
    exact HTCondor job ID.
    """
    if not isinstance(spec, Mapping) or spec.get("kind") != "command":
        raise B4FLaunchBindingError(f"release.{name} must be a bound command spec")
    raw_argv = spec.get("argv")
    if not isinstance(raw_argv, list) or not raw_argv or not all(isinstance(x, str) and x for x in raw_argv):
        raise B4FLaunchBindingError(f"release.{name}.argv must be a non-empty list of strings")
    if job_id is not None and not re.fullmatch(r"[0-9]+\.[0-9]+", str(job_id)):
        raise B4FLaunchBindingError("launch_config.job_id must be an exact ClusterId.ProcId when bound")
    timeout_s = float(spec.get("timeout_s", 30.0))

    def release(unit_id: str, reason: str) -> dict[str, Any]:
        argv = [token.replace("{unit_id}", unit_id).replace("{reason}", reason)
                .replace("{job_id}", str(job_id or "")) for token in raw_argv]
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout_s)
            return {"released": proc.returncode == 0, "argv": argv,
                    "returncode": proc.returncode, "stdout": proc.stdout[-4096:],
                    "stderr": proc.stderr[-4096:], "channel": name}
        except Exception as exc:
            return {"released": False, "argv": argv, "error": f"{type(exc).__name__}: {exc}",
                    "channel": name}

    return release


def load_callable(spec: str | None, *, what: str,
                  pinned_spec: str | None = None,
                  key: str | None = None) -> Callable[..., Any] | None:
    """Resolve one launch-path hook through the shared runner helper."""
    try:
        return R.resolve_launch_hook(
            spec, what=what, pinned_spec=pinned_spec, key=key)
    except R.B4FRunnerError as exc:
        raise B4FLaunchBindingError(str(exc)) from exc


def _bind_visible_card(uuid: str) -> None:
    """The acquisition on an Ada lane: every child sees only the bound card (by UUID)."""
    os.environ["CUDA_VISIBLE_DEVICES"] = uuid


def _reservation_config(launch_config: Mapping[str, Any]) -> dict[str, str] | None:
    """Add. 122 B: the optional ``reservation`` binding = exactly {path (absolute), sha256}. Absent = inactive."""
    if "reservation" not in launch_config:
        return None
    raw = launch_config["reservation"]
    if (not isinstance(raw, Mapping) or set(raw) != {"path", "sha256"}
            or not isinstance(raw["path"], str) or not os.path.isabs(raw["path"])
            or not isinstance(raw["sha256"], str) or re.fullmatch(r"[0-9a-f]{64}", raw["sha256"]) is None):
        raise B4FLaunchBindingError("reservation must be exactly {path (absolute), sha256 (hex)}")
    return {"path": raw["path"], "sha256": raw["sha256"]}


def _reservation_guard(binding: dict[str, str] | None, lane, containment: Mapping[str, Any]):
    """The admission guard for this lane, protected through the span's hard end (F + tail = t0 + R)."""
    if binding is None:
        return None
    return RES.AdmissionGuard(binding["path"], binding["sha256"], run_root=lane.binder.dir,
                              need_until=float(containment["F"]) + CT.TAIL_S)


def services_record_path(run_root: Path, unit_id: str) -> Path:
    """Add. 84 C10: the durable lane-service record of one unit, inside the lane run root."""
    return Path(run_root) / "services" / f"{unit_id}.json"


def _release_unstarted_lane(lane: Any, unit_id: str) -> None:
    """Admission refused before any start: journal the release and drop the lease entry."""
    if lane is not None and lane.uuid is not None:
        lane.release(unit_id, {"released": True, "reason": "admission refused before any start"})


def _bind_containment_plan(cont: Mapping[str, Any], span_T: float) -> dict[str, Any]:
    """Add. 88 item 2: an ada_lane job is bound to its sealed containment plan (digest-verified).

    The plan must name the same span and the same useful time T as the config, and a proof-mode plan
    (one path disabled) is never admissible here.
    """
    run_dir, digest = cont.get("run_dir"), cont.get("plan_sha256")
    if (not isinstance(run_dir, str) or not os.path.isabs(run_dir)
            or not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None):
        raise B4FLaunchBindingError(
            "placement ada_lane: containment.run_dir (absolute) and containment.plan_sha256 "
            "(the sealed plan) are required")
    try:
        plan = CT.load_plan(Path(run_dir), digest)
    except (OSError, ValueError, KeyError, TypeError, CT.ContainmentError) as exc:
        raise B4FLaunchBindingError(f"containment: sealed plan refused: {exc}") from exc
    if plan.span != cont["span"] or abs(float(plan.T) - float(span_T)) > 1e-9:
        raise B4FLaunchBindingError(
            f"containment: the sealed plan binds span {plan.span} T={plan.T:g}, "
            f"not the config's span {cont['span']} T={span_T:g}")
    if plan.disabled_path is not None:
        raise B4FLaunchBindingError("containment: a proof-mode plan (a path disabled) is not admissible "
                                    "for a production launch")
    return {"run_dir": run_dir, "plan_sha256": digest, "span": plan.span, "R": plan.R, "T": plan.T,
            "F": plan.F}


class B4FJobWrapper:
    """Bind launch config, release callbacks, runner, heartbeats and final receipt."""

    lane_session = None  # tests inject a LaneSession built on a temporary lanes parent
    environ_reader = None  # tests on hosts without /proc inject a process-environment reader
    containment_environ = None  # tests inject the watchdog's spawn environment; production reads os.environ

    REQUIRED_CONFIG = (
        "unit_id", "attempt_id", "host", "card", "attempt_root", "heartbeat_path",
        "host_free_bytes", "host_free_entries",
        "refit_state_path", "audit_state_path", "weight_gate_state_path",
    )
    REQUIRED_STORAGE_CONFIG = (
        "copy_host", "copy_free_bytes", "copy_free_entries",
        "retained_bytes", "retained_entries",
    )

    def __init__(self, launch_config: Mapping[str, Any], *,
                 release_primary: Callable[[str, str], Any] | None = None,
                 release_fallback: Callable[[str, str], Any] | None = None,
                 arm_executor: Callable[..., Any] | None = None,
                 audit_executor: Callable[..., Any] | None = None,
                 telemetry_probe: Callable[[], Mapping[str, Any]] | None = None,
                 clock: Callable[[], float] | None = None,
                 heartbeat_interval_s: float = 2.0,
                 deadman_poll_interval_s: float = 1.0):
        if not isinstance(launch_config, Mapping):
            raise B4FLaunchBindingError("launch_config must be a mapping")
        # add. 80 C1: on Ada the card is chosen only by the lane binder; a configured card is refused.
        self.ada_lane = launch_config.get("placement") == "ada_lane"
        required = [k for k in self.REQUIRED_CONFIG if not (self.ada_lane and k == "card")]
        self.lane_services = None
        if self.ada_lane:
            required.append("lane_id")
            if "card" in launch_config:
                raise B4FLaunchBindingError("placement ada_lane: the card comes from the lane binder")
            if LS.PLACEHOLDER in json.dumps(launch_config, sort_keys=True, default=repr):
                raise B4FLaunchBindingError(  # add. 86 S1: mechanical, over the whole config
                    f"launch_config carries unrendered {LS.PLACEHOLDER} text")
            if launch_config.get("lane_services") is not None:  # add. 82 C9; add. 84 C11
                try:
                    LS.validate_specs(launch_config["lane_services"], production=True)
                except LS.LaneServiceError as exc:
                    raise B4FLaunchBindingError(str(exc)) from exc
        else:
            why = _ada_reason(launch_config)
            if why is not None:
                raise B4FLaunchBindingError(f"an Ada launch must use placement ada_lane ({why})")
            if "lane_services" in launch_config:
                raise B4FLaunchBindingError("lane_services needs placement ada_lane")
            if "reservation" in launch_config:
                raise B4FLaunchBindingError("reservation needs placement ada_lane")
        self.reservation = _reservation_config(launch_config) if self.ada_lane else None
        missing = [key for key in required if key not in launch_config]
        if missing:
            raise B4FLaunchBindingError(f"launch_config missing: {', '.join(missing)}")
        if (launch_config.get("executor_config") is None
                and not launch_config.get("executor_config_path")):
            raise B4FLaunchBindingError(
                "launch_config.executor_config or executor_config_path is required "
                "for a launch unit")
        if not (0.0 < float(heartbeat_interval_s) < G.DETECTION_LATENCY_S):
            raise B4FLaunchBindingError("heartbeat_interval_s must be positive and below the 5 s detection latency")
        try:
            param_poll = float(deadman_poll_interval_s)
        except (TypeError, ValueError, OverflowError) as exc:
            raise B4FLaunchBindingError("deadman_poll_interval_s is invalid") from exc
        if (not math.isfinite(param_poll) or param_poll < 0.0
                or param_poll > G.MAX_POLL_INTERVAL_S + 1e-9):
            raise B4FLaunchBindingError(
                "deadman_poll_interval_s must be finite and <= 1.0 s to keep the 60 s per-host bound")
        raw_poll = launch_config.get("deadman_poll_interval_s", deadman_poll_interval_s)
        try:
            poll = float(raw_poll)
        except (TypeError, ValueError, OverflowError) as exc:
            raise B4FLaunchBindingError("deadman_poll_interval_s is invalid") from exc
        if (not math.isfinite(poll) or poll < 0.0
                or poll > G.MAX_POLL_INTERVAL_S + 1e-9):
            raise B4FLaunchBindingError(
                "deadman_poll_interval_s must be finite and <= 1.0 s to keep the 60 s per-host bound")
        self.deadman_poll_interval_s = poll
        # Addendum 33 item 2: scheduler action is set to 3,599 s (with the
        # 60 s periodic-expression interval + 0.804 s removal latency kept
        # inside the 3,660 s charge bound); the in-job U_max watchdog at
        # 3,600 s still fires first when live.
        # Addendum 88 item 2: the limit is per placement.  HTCondor keeps 3,599 s; an ada_lane job is bound
        # to its priced span's useful time T = R - 25 (b4f_containment), never to a value above it.
        self.containment_span = None
        self.containment: dict[str, Any] | None = None
        self.containment_armed: dict[str, Any] | None = None
        if self.ada_lane:
            cont = launch_config.get("containment")
            if not isinstance(cont, Mapping) or cont.get("span") not in CT.PRICED_SPANS_R:
                raise B4FLaunchBindingError(
                    "placement ada_lane: containment.span must name a priced span "
                    f"({', '.join(CT.PRICED_SPANS_R)})")
            try:
                span_T = CT.useful_seconds(CT.PRICED_SPANS_R[cont["span"]], cont.get("useful_s"))
            except CT.ContainmentError as exc:
                raise B4FLaunchBindingError(f"containment: {exc}") from exc
            self.containment_span = str(cont["span"])
            self.containment = _bind_containment_plan(cont, span_T)
            limit, why = span_T, f"<= T = {span_T:g} s of span {self.containment_span} (R - 25)"
            raw_sched_limit = launch_config.get("allowed_job_duration_s", span_T)
        else:
            limit = G.SCHEDULER_JOB_LIMIT_S
            why = "<= 3,599 s (U_max + 60 s reserve minus PERIODIC_EXPR_INTERVAL 60 s)"
            raw_sched_limit = launch_config.get("allowed_job_duration_s", G.SCHEDULER_JOB_LIMIT_S)
        try:
            sched_limit = float(raw_sched_limit)
        except (TypeError, ValueError, OverflowError) as exc:
            raise B4FLaunchBindingError("allowed_job_duration_s is invalid") from exc
        if (not math.isfinite(sched_limit) or sched_limit <= 0.0
                or sched_limit > limit + 1e-9):
            raise B4FLaunchBindingError(
                f"allowed_job_duration_s must be finite, positive and {why}")
        self.allowed_job_duration_s = sched_limit
        self.config = dict(launch_config)
        # Bind launch + executor configuration once.  The path is read here only;
        # no run-path step re-reads it or re-imports a hook string.
        try:
            self.bound_launch = R.bind_launch_config(
                self.config, strict=True, require_manifest=True,
                require_probe=True)
        except R.B4FRunnerError as exc:
            raise B4FLaunchBindingError(str(exc)) from exc
        self.executor_config = self.bound_launch
        self.config = self.bound_launch.launch_config
        job_id = self.config.get("job_id")
        release_cfg = self.config.get("release") or {}
        for channel in ("primary", "fallback"):
            spec = release_cfg.get(channel) if isinstance(release_cfg, Mapping) else None
            if spec is not None and isinstance(spec, Mapping) and spec.get("timeout_s") is not None:
                try:
                    spec_timeout = float(spec.get("timeout_s"))
                except (TypeError, ValueError, OverflowError) as exc:
                    raise B4FLaunchBindingError(f"release.{channel}.timeout_s is invalid") from exc
                if not (0.0 < spec_timeout <= G.RELEASE_CALL_BOUND_SECONDS):
                    raise B4FLaunchBindingError(
                        f"release.{channel}.timeout_s must fit inside the shared release bound")
        if self.ada_lane and isinstance(release_cfg, Mapping):
            # add. 86 N8: admit each command against the share bc_lease_guard._two_channel_until
            # really gives it. The primary channel gets bound/2 when a fallback exists and runs the
            # lane-service stop (<= RELEASE_STOP_BOUND_S) before its command; the fallback gets at
            # least the other half and never repeats the stop, so a slow or failed stop cannot
            # shorten the fallback command.
            bound = G.RELEASE_CALL_BOUND_SECONDS
            has_fallback = release_fallback is not None or release_cfg.get("fallback") is not None
            share = bound / 2.0 if has_fallback else bound
            limits = {"primary": share - LS.RELEASE_STOP_BOUND_S, "fallback": bound - share}
            for channel, limit in limits.items():
                spec = release_cfg.get(channel)
                if isinstance(spec, Mapping) and float(spec.get("timeout_s", 30.0)) > limit:
                    raise B4FLaunchBindingError(
                        f"release.{channel}.timeout_s must be <= {limit} s (its channel share"
                        + (f" minus the {LS.RELEASE_STOP_BOUND_S} s lane-service stop)"
                           if channel == "primary" else ")"))
        self.release_primary = self._services_first(release_primary or command_release(
            release_cfg.get("primary") if isinstance(release_cfg, Mapping) else None,
            name="primary", job_id=job_id))
        self.release_fallback = self._services_checked(release_fallback or command_release(
            release_cfg.get("fallback") if isinstance(release_cfg, Mapping) else None,
            name="fallback", job_id=job_id))
        self.clock = clock or time.monotonic
        self._started_at = self.clock()
        self.heartbeat_interval_s = float(heartbeat_interval_s)
        self.heartbeat_path = Path(self.config["heartbeat_path"])
        self.telemetry_probe = telemetry_probe
        resolved_arm = load_callable(
            arm_executor, what="arm_executor", key="arm_executor",
            pinned_spec=R.PRODUCTION_ARM_EXECUTOR)
        resolved_audit = load_callable(
            audit_executor, what="audit_executor", key="audit_executor",
            pinned_spec=R.PRODUCTION_AUDIT_EXECUTOR)
        if resolved_arm is None:
            resolved_arm = self.bound_launch.launch_hook("arm_executor")
        if resolved_audit is None:
            resolved_audit = self.bound_launch.launch_hook("audit_executor")
        self.arm_executor = resolved_arm
        self.audit_executor = resolved_audit
        if self.arm_executor is None or self.audit_executor is None:
            raise B4FLaunchBindingError(
                "launch_config must bind arm_executor and audit_executor (module:callable)")
        self._heartbeat_stop = threading.Event()
        self._heartbeat_thread: threading.Thread | None = None
        self.heartbeats_written = 0
        self.last_heartbeat: dict[str, Any] | None = None
        self.runner: R.B4FUnitRunner | None = None
        self.terminal: dict[str, Any] | None = None

    def _services_checked(self, release: Callable[[str, str], Any]) -> Callable[[str, str], Any]:
        """Add. 86 N8: the fallback channel. No second stop (its command keeps its whole share);
        while any lane service is still running, its release is never a confirmation."""
        def release_if_services_stopped(unit_id: str, reason: str) -> Any:
            result = release(unit_id, reason)
            services = self.lane_services
            if services is None:
                return result
            out = dict(result) if isinstance(result, Mapping) else {"released": bool(result)}
            running = services.record()["running"]
            out["lane_services_running"] = running
            if running:
                out["released"] = False
            return out

        return release_if_services_stopped

    def _services_first(self, release: Callable[[str, str], Any]) -> Callable[[str, str], Any]:
        """Add. 84 C10 / add. 86 N8: the primary channel stops the lane services before its command.

        The runner's stop hook, its bounded release and the in-process dead-man all receive this
        primary (and the checked fallback). The stop runs once per release sequence, here, inside
        the primary's share. The bound command still runs when the stop fails (it ends the job's own
        GPU use), but the release then counts as unconfirmed: the lease stays, the card stays busy
        and the dead-man keeps trying, which retries the stop first.
        """
        def release_after_services(unit_id: str, reason: str) -> Any:
            services = self.lane_services
            stop: dict[str, Any] | None = None
            if services is not None:
                try:
                    stop = {"stopped": services.stop_for_release(), "ok": True}
                except Exception as exc:  # noqa: BLE001 - recorded; the release stays unconfirmed
                    stop = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
            result = release(unit_id, reason)
            if stop is None:
                return result
            out = dict(result) if isinstance(result, Mapping) else {"released": bool(result)}
            out["lane_services_stop"] = stop
            if not stop["ok"]:
                out["released"] = False
            return out

        return release_after_services

    def _write_heartbeat(self, result: Mapping[str, Any], sample: Mapping[str, Any]) -> None:
        self.heartbeats_written += 1
        payload = {
            "schema": "b4f_job_heartbeat/v1",
            "seq": self.heartbeats_written,
            "utc": _utc_now(),
            "unit_id": self.config["unit_id"],
            "attempt_id": self.config["attempt_id"],
            "job_key": self.config.get("job_key"),
            "job_id": self.config.get("job_id"),
            "monotonic": sample.get("now"),
            "observed_card_seconds": sample.get("observed_card_seconds"),
            "action": result.get("action"),
            "card_seconds": result.get("card_seconds"),
            "stop_reason": result.get("reason"),
        }
        _atomic_json(self.heartbeat_path, payload)
        # Also emit one line to the HTCondor output log on the submit host, so the
        # submit-host dead-man monitor can watch the log when no shared path exists.
        print(json.dumps({"b4f_heartbeat": payload}, sort_keys=True), flush=True)
        self.last_heartbeat = payload

    def _heartbeat_loop(self, runner: R.B4FUnitRunner) -> None:
        while not self._heartbeat_stop.is_set():
            sample = runner._telemetry()
            result = runner.heartbeat(
                now=sample["now"],
                observed_card_seconds=sample["observed_card_seconds"],
                last_telemetry_at=sample["last_telemetry_at"],
                stop_hook=runner.stop_hook)
            self._write_heartbeat(result, sample)
            if result.get("action") == "budget_stop":
                break
            self._heartbeat_stop.wait(self.heartbeat_interval_s)

    def start_heartbeat(self, runner: R.B4FUnitRunner) -> None:
        if self._heartbeat_thread is not None and self._heartbeat_thread.is_alive():
            return
        self._heartbeat_stop.clear()
        self._heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop, args=(runner,), daemon=True)
        self._heartbeat_thread.start()

    def stop_heartbeat(self) -> None:
        self._heartbeat_stop.set()
        if self._heartbeat_thread is not None:
            self._heartbeat_thread.join(timeout=5.0)
            self._heartbeat_thread = None

    def _arm_in_job_deadman(self) -> CT.InJobDeadman:
        """Add. 88 item 2, path 1: arm before any work; refuse to start unarmed.

        The job must have been spawned by the external watchdog for this plan (its spawn environment),
        the plan must be admitted on the same digest, F must still be ahead, and the dead-man must arm.
        """
        c = self.containment
        env = self.containment_environ if self.containment_environ is not None else os.environ
        if (env.get("B4F_CONTAINMENT_RUN_DIR") != c["run_dir"]
                or env.get("B4F_CONTAINMENT_PLAN_SHA256") != c["plan_sha256"]):
            raise B4FLaunchBindingError("placement ada_lane: the job was not spawned by the external "
                                        "containment watchdog for this plan")
        run_dir = Path(c["run_dir"])
        try:
            admitted = json.loads((run_dir / "admitted.json").read_bytes())
        except (OSError, ValueError) as exc:
            raise B4FLaunchBindingError("containment: the plan is not admitted (admitted.json)") from exc
        if (not isinstance(admitted, Mapping) or admitted.get("admitted") is not True
                or admitted.get("plan_sha256") != c["plan_sha256"] or admitted.get("disabled_path") is not None):
            raise B4FLaunchBindingError("containment: the admission record does not match this plan")
        try:
            deadman = CT.InJobDeadman(run_dir, c["plan_sha256"])
        except (OSError, ValueError, KeyError, CT.ContainmentError) as exc:
            raise B4FLaunchBindingError(f"containment: in-job dead-man refused: {exc}") from exc
        if deadman.F != c["F"]:
            raise B4FLaunchBindingError("containment: the plan deadline changed after binding")
        if time.time() >= deadman.F:
            raise B4FLaunchBindingError("containment: the deadline F has passed before any work")
        try:
            deadman.arm()
        except (OSError, ValueError, CT.ContainmentError) as exc:
            raise B4FLaunchBindingError(f"containment: the in-job dead-man did not arm: {exc}") from exc
        self.containment_armed = json.loads((run_dir / "armed.in_job.json").read_bytes())
        return deadman

    def run(self) -> dict[str, Any]:
        deadman = self._arm_in_job_deadman() if self.ada_lane else None
        try:
            return self._run_unit()
        finally:
            if deadman is not None:
                deadman.disarm()

    def _run_unit(self) -> dict[str, Any]:
        cfg = self.config
        missing_storage = [k for k in self.REQUIRED_STORAGE_CONFIG if k not in cfg]
        if missing_storage:
            raise B4FLaunchBindingError(
                "launch_config missing required storage bindings: " +
                ", ".join(missing_storage))
        lane = None
        card = cfg.get("card")
        if self.ada_lane:
            if self.lane_session is None and cfg.get("lane_services") is None:
                # add. 82 C9: on the production path the proposer and the K/P sidecars are started
                # by this wrapper, inside the lease, on the bound card (tests inject a session).
                raise B4FLaunchBindingError("placement ada_lane: lane_services is required")
            lane = self.lane_session or LL.LaneSession(LL.production_binder(cfg["lane_id"], create_root=True),
                                                       LL.production_probe())  # add. 109: root in first_k
            if Path(cfg["attempt_root"]).resolve().parent != lane.attempts_root.resolve():
                raise B4FLaunchBindingError("attempt_root must be <lane run root>/attempts/<attempt>")
            if cfg.get("lane_services") is not None:
                kw = {} if self.environ_reader is None else {"read_environ": self.environ_reader}
                self.lane_services = LS.LaneServices(
                    cfg["lane_services"], log_dir=lane.binder.dir / "service-logs" / str(cfg["unit_id"]),
                    record_path=services_record_path(lane.binder.dir, str(cfg["unit_id"])),
                    production=True, unit_id=str(cfg["unit_id"]), **kw)
            lane.services = self.lane_services
            card = lane.acquire(cfg["unit_id"], acquire_card=self._acquire_card,  # add. 122 B: STOP propagates
                                admission=_reservation_guard(self.reservation, lane, self.containment))
            if card is None:  # bound card busy now: hold this entry, never substitute
                self.terminal = {"status": "held", "reason": "bound card busy at entry",
                                 "unit_id": cfg["unit_id"], "lane_id": cfg["lane_id"]}
                return self.terminal
        try:
            runner = self._build_runner(cfg, card, lane)
        except BaseException:
            _release_unstarted_lane(lane, cfg["unit_id"])
            raise
        return self._run_admitted(runner, cfg, lane)

    def _acquire_card(self, uuid: str) -> None:
        """Inside the lease: bind the visible card, then start and verify the lane's GPU services."""
        _bind_visible_card(uuid)
        if self.lane_services is not None:
            self.lane_services.start(uuid)

    def _build_runner(self, cfg, card, lane):
        return R.B4FUnitRunner(
            unit_id=cfg["unit_id"], attempt_id=cfg["attempt_id"], host=cfg["host"],
            card=card, lane=lane, attempt_root=cfg["attempt_root"],
            launch_root=cfg.get("launch_root"), roster_row=cfg.get("roster_row"),
            budget_state_path=cfg.get("budget_state_path"),
            storage_state_path=cfg.get("storage_state_path"),
            release_primary=self.release_primary,
            release_fallback=self.release_fallback,
            clock=self.clock,
            deadman_poll_interval_s=self.deadman_poll_interval_s,
            telemetry_probe=self.telemetry_probe,
            arm_executor=self.arm_executor, audit_executor=self.audit_executor,
            path_policy=cfg.get("path_policy"),
            prior_unit_roots=tuple(cfg.get("prior_unit_roots", [])),
            prior_audit_roots=tuple(cfg.get("prior_audit_roots", [])),
            baseline_expected_sha256=cfg.get("baseline_expected_sha256"),
            refit_state_path=cfg.get("refit_state_path"),
            audit_state_path=cfg.get("audit_state_path"),
            weight_gate_state_path=cfg.get("weight_gate_state_path"),
            weight_gate_inputs=cfg.get("weight_gate_inputs"),
            executor_config=self.bound_launch)

    def _run_admitted(self, runner, cfg, lane):
        self.runner = runner
        # Call sites: storage admission, budget admission (dead-man start) and root creation.
        acquired_at = cfg.get("job_started_at", self._started_at)
        try:
            runner.admit(
                host_free_bytes=cfg["host_free_bytes"],
                host_free_entries=cfg["host_free_entries"],
                retained_bytes=int(cfg["retained_bytes"]),
                retained_entries=int(cfg["retained_entries"]),
                further_attempt=bool(cfg.get("further_attempt", False)),
                acquired_at=float(acquired_at),
                copy_host=cfg["copy_host"],
                copy_free_bytes=int(cfg["copy_free_bytes"]),
                copy_free_entries=int(cfg["copy_free_entries"]))
            self.start_heartbeat(runner)
            try:
                terminal = runner.execute()
            finally:
                self.stop_heartbeat()
        except BaseException:
            self.stop_heartbeat()
            if runner.budget.state.get("active") is not None:
                try:
                    runner.abort_active_unit("wrapper_failure_before_settlement")
                except Exception:
                    pass
            elif not runner.admitted:
                _release_unstarted_lane(lane, cfg["unit_id"])
            raise
        if self.lane_services is not None:  # add. 82 C9: the start/environ/stop checks
            terminal = dict(terminal, lane_services=self.lane_services.record())
        self.terminal = terminal
        _atomic_json(runner.attempt_root / "wrapper.json", {
            "schema": "b4f_job_wrapper_receipt/v1",
            "unit_id": cfg["unit_id"], "attempt_id": cfg["attempt_id"],
            "allowed_job_duration_s": self.allowed_job_duration_s,
            "containment_span": self.containment_span,
            "containment": None if self.containment is None else dict(
                self.containment, in_job_armed=self.containment_armed),
            "scheduler_job_limit_s": G.SCHEDULER_JOB_LIMIT_S,
            "scheduler_hard_limit_s": G.SCHEDULER_HARD_LIMIT_S,
            "charge_bound_card_seconds": G.CHARGE_BOUND_CARD_SECONDS,
            "worst_case_scheduler_occupancy_s": G.WORST_CASE_SCHEDULER_OCCUPANCY_S,
            "job_key": cfg.get("job_key"), "job_id": cfg.get("job_id"),
            "heartbeats_written": self.heartbeats_written,
            "last_heartbeat": self.last_heartbeat,
            "bound_launch": self.bound_launch.snapshot(),
            "executor_config_sha256": self.bound_launch.executor_config_sha256,
            "launch_config_sha256": self.bound_launch.launch_config_sha256,
            "terminal": terminal,
            "runner": runner.snapshot(),
            "lane": None if lane is None else {
                "lane_id": lane.binder.lane_id, "run_root": str(lane.binder.dir),
                "bound_uuid": lane.binder.bound(), "probe_sha256": lane.binder.probe_sha256,
                "services": None if self.lane_services is None else self.lane_services.record()},
        })
        return terminal


class B4FContainmentProofJob:
    """Add. 92 item 3: the job of one containment proof, on the deployed chain (development, no GPU use yet).

    Same placement (``ada_lane``), lane binder, lease, lane services on the bound card, sealed plan,
    external watchdog and admission as production. Differences, all mechanical:
      * the sealed plan must be a proof-mode plan (exactly one path disabled); ``B4FJobWrapper`` still
        refuses every proof-mode plan, so a proof job can never become a production unit;
      * the config must carry no executor, runner, roster or campaign binding: there is no useful work;
      * after acquisition the job only holds the card (its lane services, e.g. a minimal cleared GPU
        context) until the enabled path terminates the tree at F. Drain, release and billing are the
        plan's bound ``drain_argv`` / ``release_argv`` run by that path's settlement.
    If the hold outlives F + ``PATH_FAILED_AFTER_S`` the enabled path failed: the job records
    ``path_failed``, releases the lane itself (services first) and exits non-zero.
    """

    PATH_FAILED_AFTER_S = 30.0
    FORBIDDEN_KEYS = ("executor_config", "executor_config_path", "roster_row", "arm_executor",
                      "audit_executor", "campaign_id", "budget_state_path", "weight_gate_inputs")
    lane_session = None  # tests inject a LaneSession
    environ_reader = None
    containment_environ = None  # tests inject the watchdog's spawn environment

    def __init__(self, launch_config: Mapping[str, Any], *, hold: Callable[[float], None] | None = None,
                 clock: Callable[[], float] = time.time):
        if not isinstance(launch_config, Mapping) or launch_config.get("placement") != "ada_lane":
            raise B4FLaunchBindingError("proof job: placement ada_lane is required")
        if LS.PLACEHOLDER in json.dumps(launch_config, sort_keys=True, default=repr):
            raise B4FLaunchBindingError(f"proof job: launch_config carries unrendered {LS.PLACEHOLDER} text")
        bad = [k for k in self.FORBIDDEN_KEYS if k in launch_config]
        if bad:
            raise B4FLaunchBindingError(f"proof job: no useful-work binding is admissible ({', '.join(bad)})")
        if "card" in launch_config:
            raise B4FLaunchBindingError("placement ada_lane: the card comes from the lane binder")
        missing = [k for k in ("unit_id", "lane_id", "proof_root") if not launch_config.get(k)]
        if missing:
            raise B4FLaunchBindingError(f"proof job: launch_config missing: {', '.join(missing)}")
        if launch_config.get("lane_services") is not None:
            try:
                LS.validate_specs(launch_config["lane_services"], production=True)
            except LS.LaneServiceError as exc:
                raise B4FLaunchBindingError(str(exc)) from exc
        cont = launch_config.get("containment")
        if not isinstance(cont, Mapping) or cont.get("span") not in CT.PRICED_SPANS_R:
            raise B4FLaunchBindingError("proof job: containment.span must name a priced span "
                                        f"({', '.join(CT.PRICED_SPANS_R)})")
        try:
            span_T = CT.useful_seconds(CT.PRICED_SPANS_R[cont["span"]], cont.get("useful_s"))
        except CT.ContainmentError as exc:
            raise B4FLaunchBindingError(f"containment: {exc}") from exc
        run_dir, digest = cont.get("run_dir"), cont.get("plan_sha256")
        if (not isinstance(run_dir, str) or not os.path.isabs(run_dir)
                or not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None):
            raise B4FLaunchBindingError("proof job: containment.run_dir (absolute) and "
                                        "containment.plan_sha256 are required")
        try:
            plan = CT.load_plan(Path(run_dir), digest)
        except (OSError, ValueError, KeyError, TypeError, CT.ContainmentError) as exc:
            raise B4FLaunchBindingError(f"containment: sealed plan refused: {exc}") from exc
        if plan.span != cont["span"] or abs(float(plan.T) - float(span_T)) > 1e-9:
            raise B4FLaunchBindingError(f"containment: the sealed plan binds span {plan.span} T={plan.T:g}, "
                                        f"not the config's span {cont['span']} T={span_T:g}")
        if plan.disabled_path not in CT.PATHS:
            raise B4FLaunchBindingError("proof job: the sealed plan must disable exactly one path")
        if CT._LINUX and not plan.lane_cgroup:  # add. 99 R13: no Linux proof plan without the lane cgroup
            raise B4FLaunchBindingError("proof job: every plan on Linux (Ada) needs the lane cgroup "
                                        "(add. 95/99 R13): plan lane_cgroup")
        self.config, self.plan, self.clock = dict(launch_config), plan, clock
        self.reservation = _reservation_config(launch_config)  # add. 122 B; None = inactive
        self.alone = "in_job" if plan.disabled_path == "external" else "external"
        self.containment = {"run_dir": run_dir, "plan_sha256": digest, "span": plan.span, "R": plan.R,
                            "T": plan.T, "F": plan.F, "alone": self.alone,
                            "disabled_path": plan.disabled_path}
        self.hold = hold or (lambda seconds: time.sleep(seconds))
        self.lane_services = None
        self.record: dict[str, Any] = {}

    def _write_record(self, **fields: Any) -> None:
        self.record.update(fields)
        root = Path(self.config["proof_root"])
        root.mkdir(parents=True, exist_ok=True)
        _atomic_json(root / "proof_job.json", dict(self.record, schema="b4f_containment_proof_job/v1",
                                                    unit_id=self.config["unit_id"],
                                                    lane_id=self.config["lane_id"],
                                                    containment=self.containment))

    def _check_admission(self) -> CT.InJobDeadman | None:
        c = self.containment
        run_dir = Path(c["run_dir"])
        if self.alone == "external":
            env = self.containment_environ if self.containment_environ is not None else os.environ
            if (env.get("B4F_CONTAINMENT_RUN_DIR") != c["run_dir"]
                    or env.get("B4F_CONTAINMENT_PLAN_SHA256") != c["plan_sha256"]):
                raise B4FLaunchBindingError("proof job: path external alone, but the job was not spawned "
                                            "by the external watchdog for this plan")
        try:
            admitted = json.loads((run_dir / "admitted.json").read_bytes())
        except (OSError, ValueError) as exc:
            raise B4FLaunchBindingError("containment: the plan is not admitted (admitted.json)") from exc
        if (not isinstance(admitted, Mapping) or admitted.get("admitted") is not True
                or admitted.get("plan_sha256") != c["plan_sha256"]
                or admitted.get("disabled_path") != c["disabled_path"]):
            raise B4FLaunchBindingError("containment: the admission record does not match this proof plan")
        if CT._LINUX and not admitted.get("lane_cgroup"):  # add. 99 R13: admitted without the job sub-cgroup
            raise B4FLaunchBindingError("containment: on Linux (Ada) the admission must record the lane "
                                        "job sub-cgroup (add. 99 R13)")
        if self.clock() >= c["F"]:
            raise B4FLaunchBindingError("containment: the deadline F has passed before the hold")
        if self.alone == "external":
            return None
        try:
            deadman = CT.InJobDeadman(run_dir, c["plan_sha256"])  # real time, never a test clock
            deadman.arm()
        except (OSError, ValueError, KeyError, CT.ContainmentError) as exc:
            raise B4FLaunchBindingError(f"containment: the in-job dead-man did not arm: {exc}") from exc
        return deadman

    def _acquire_card(self, uuid: str) -> None:
        _bind_visible_card(uuid)
        if self.lane_services is not None:
            self.lane_services.start(uuid)

    def run(self) -> dict[str, Any]:
        cfg = self.config
        deadman = self._check_admission()
        self._write_record(status="armed", alone=self.alone, armed_at=self.clock())
        lane = self.lane_session or LL.LaneSession(
            LL.production_binder(cfg["lane_id"], create_root=True, proof=True),  # add. 109; proof- space only
            LL.production_probe())
        if cfg.get("lane_services") is not None:
            kw = {} if self.environ_reader is None else {"read_environ": self.environ_reader}
            self.lane_services = LS.LaneServices(
                cfg["lane_services"], log_dir=lane.binder.dir / "service-logs" / str(cfg["unit_id"]),
                record_path=services_record_path(lane.binder.dir, str(cfg["unit_id"])),
                production=True, unit_id=str(cfg["unit_id"]), **kw)
        lane.services = self.lane_services
        try:
            uuid = lane.acquire(cfg["unit_id"], acquire_card=self._acquire_card,
                                admission=_reservation_guard(self.reservation, lane, self.containment))
        except RES.ReservationStop as exc:  # add. 122 B: STOP, no substitution; nothing holds the card
            self._write_record(status="reservation_stop", reason=str(exc), at=self.clock())
            if deadman is not None:
                deadman.disarm()
            raise
        if uuid is None:
            self._write_record(status="held", reason="bound card busy at entry", at=self.clock())
            if deadman is not None:
                deadman.disarm()
            return self.record
        self._write_record(status="holding", uuid=uuid, acquired_at=self.clock(),
                           services=None if self.lane_services is None else self.lane_services.record())
        limit = self.containment["F"] + self.PATH_FAILED_AFTER_S
        while self.clock() < limit:  # the enabled path terminates this process tree at F
            self.hold(min(1.0, max(0.0, limit - self.clock())))
        if deadman is not None:
            deadman.disarm()
        self._write_record(status="path_failed", reason=f"tree still alive at F + {self.PATH_FAILED_AFTER_S:g} s",
                           at=self.clock())
        lane.release(cfg["unit_id"], {"released": True, "reason": "proof path failed; job self-release"})
        self._write_record(status="path_failed", self_released_at=self.clock())
        return self.record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="§4F HTCondor job wrapper (tier 2 draft)")
    parser.add_argument("--launch-config", required=True)
    parser.add_argument("--heartbeat-interval-s", type=float, default=2.0)
    parser.add_argument("--containment-proof", action="store_true",
                        help="run a containment proof job (proof-mode plan only; no unit)")
    args = parser.parse_args(argv)
    # add. 80 C6: no bytecode anywhere in the harness root, for this process and every child.
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ.pop("PYTHONPYCACHEPREFIX", None)
    sys.dont_write_bytecode = True
    config = json.loads(Path(args.launch_config).read_text())
    if args.containment_proof:  # add. 92 item 3: a proof job never runs a unit
        try:
            record = B4FContainmentProofJob(config).run()
        except BaseException as exc:
            print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, sort_keys=True))
            return 1
        print(json.dumps({"ok": record.get("status") == "held", "proof_job": record}, sort_keys=True, default=str))
        return 0 if record.get("status") == "held" else 1
    wrapper = B4FJobWrapper(config, heartbeat_interval_s=args.heartbeat_interval_s)
    try:
        terminal = wrapper.run()
    except BaseException as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, sort_keys=True))
        return 1
    ok = terminal.get("status") == "complete" and terminal.get("error") is None
    print(json.dumps({"ok": ok, "terminal": terminal}, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
