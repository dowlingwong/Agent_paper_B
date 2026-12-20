"""A100-Q job ads, billable bound and record parser (compute/20261219-75 add. 139, record rev 2). INACTIVE.

Nothing here submits, queries or contacts anything. ``render_submit`` returns the exact submit description text for
review and pinning; ``billable_bound`` shows that the per-job reserve (720 GPU-s) covers every billable phase under
stated assumptions; ``evaluate`` turns the probe's ``records.jsonl`` plus the job's history ad and user log into
per-check verdicts for Local's independent check. Funding is deferred (Science 20261220-4f-a100q-draft-review).
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

IMAGE = "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"
PYTHON = "/opt/r1/envs/trackp/bin/python"          # torch 2.6.0+cu124 env of image 49dd9900 (r4)
RESERVE_PER_JOB_GPU_S = 720
JOBS = {
    "a100q-01-entry": {"mode": "entry"},
    "a100q-02-vacate": {"mode": "vacate"},
}

# Clocks, all relative to JobCurrentStartDate (the claim start; input transfer and image start are inside it).
DEADMAN_S = 420                   # in-job (probe.DEADMAN_S)
ALLOWED_JOB_DURATION_S = 480      # startd, execution-relative: never before the dead-man
HOLD_AFTER_S = 540                # schedd periodic_hold on time() - JobCurrentStartDate
ASSUMED_PERIODIC_INTERVAL_S = 60  # HTCondor default; TOpAS value UNREAD (G1/G4) -> read live before submission
JOB_MAX_VACATE_TIME_S = 30        # grace between SIGTERM and SIGKILL
TRANSFER_OUT_BOUND_S = 30         # records.jsonl + logs, a few kB
QUEUE_AGE_REMOVE_S = 2700         # idle before any start: removed, never billed


def periodic_hold() -> str:
    """Hold on the FIRST eviction (idle again after one start), on any second start, and on the wall bound."""
    return ("(JobStatus == 1 && NumJobStarts >= 1)"
            " || (NumJobStarts > 1)"
            f" || (JobStatus == 2 && time() - JobCurrentStartDate > {HOLD_AFTER_S})")


def render_submit(key: str, probe_name: str = "b4f_a100q_probe.py") -> str:
    if key not in JOBS:
        raise ValueError(f"unknown A100-Q id {key!r}")
    mode = JOBS[key]["mode"]
    lines = [
        f"# A100-Q {key} (record rev 2). INACTIVE: not submitted; needs Science ACCEPT, G1, funding, live slot read.",
        "universe = container",
        f"container_image = docker://{IMAGE}",
        f"executable = {PYTHON}",
        "transfer_executable = false",
        f"arguments = {probe_name} {mode} --out a100q_out",
        f"transfer_input_files = {probe_name}",
        "should_transfer_files = YES",
        "when_to_transfer_output = ON_EXIT_OR_EVICT",
        "transfer_output_files = a100q_out",
        "request_gpus = 1",
        "require_gpus = (Capability == 8.0) && (GlobalMemoryMb >= 40000) && (GlobalMemoryMb < 41000)",
        "request_cpus = 3",
        "request_memory = 16GB",
        "request_disk = 2GB",
        "+RemoteJob = True",
        f'+PbcKey = "{key}"',
        "max_retries = 0",
        "requirements = (MY.NumJobStarts == 0)",
        f"allowed_job_duration = {ALLOWED_JOB_DURATION_S}",
        f"job_max_vacate_time = {JOB_MAX_VACATE_TIME_S}",
        f"periodic_hold = {periodic_hold()}",
        'periodic_hold_reason = "A100-Q: first eviction, second start or wall bound -> unit STOP"',
        f"periodic_remove = (JobStatus == 1 && NumJobStarts == 0 && time() - QDate > {QUEUE_AGE_REMOVE_S})",
        f"log = {key}.userlog",
        f"output = {key}.out",
        f"error = {key}.err",
        "notification = never",
        "queue 1",
    ]
    return "\n".join(lines) + "\n"


def billable_bound(periodic_interval_s: float = ASSUMED_PERIODIC_INTERVAL_S,
                   vacate_s: float = JOB_MAX_VACATE_TIME_S, transfer_out_s: float = TRANSFER_OUT_BOUND_S,
                   reserve_s: float = RESERVE_PER_JOB_GPU_S) -> dict[str, Any]:
    """Worst-case card-seconds billed to one job, i.e. RemoteWallClockTime x RequestGPUs (1).

    Every phase after the claim starts (image start, input transfer, run, eviction, output transfer) lies after
    JobCurrentStartDate. The schedd hold fires at most ``HOLD_AFTER_S + interval`` after it; the job then has at
    most ``job_max_vacate_time`` before SIGKILL and the output transfer bound. Queue time before the claim is not
    billed. Slot drain/hand-back after the shadow exits is NOT in RemoteWallClockTime; if the independent site
    record bills it, reconciliation (``evaluate``/E8) shows the difference and an excess is a STOP to the owner."""
    phases = {"hold_after_s": HOLD_AFTER_S, "periodic_interval_s": periodic_interval_s, "vacate_s": vacate_s,
              "transfer_out_s": transfer_out_s}
    worst = sum(phases.values())
    order_ok = DEADMAN_S < ALLOWED_JOB_DURATION_S <= HOLD_AFTER_S
    return {"phases": phases, "worst_gpu_s": worst, "reserve_gpu_s": reserve_s, "margin_s": reserve_s - worst,
            "within": worst <= reserve_s and order_ok, "layer_order_ok": order_ok,
            "interval_break_even_s": reserve_s - HOLD_AFTER_S - vacate_s - transfer_out_s}


def pins(probe_text: bytes, jobs_text: bytes) -> dict[str, Any]:
    sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
    subs = {k: render_submit(k) for k in JOBS}
    return {"image": IMAGE, "python": PYTHON, "probe_sha256": sha(probe_text), "jobs_module_sha256": sha(jobs_text),
            "submit_sha256": {k: sha(v.encode()) for k, v in subs.items()}}


# ---------------------------------------------------------------- parser (Local's independent check)

def load_records(text: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _by(records: list[dict[str, Any]], check: str) -> list[dict[str, Any]]:
    return [r for r in records if r.get("check") == check]


def _apps(reading: dict[str, Any]) -> list[tuple[int, int]]:
    out = []
    for line in (reading.get("compute_apps", {}).get("stdout") or "").splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            out.append((int(parts[0]), int(parts[1])))
    return out


def _mem_used(reading: dict[str, Any]) -> int | None:
    s = (reading.get("memory", {}).get("stdout") or "").strip().split(",")
    return int(s[0]) if s and s[0].strip().isdigit() else None


def evaluate(key: str, records: list[dict[str, Any]], history_ad: dict[str, Any] | None,
             idle_baseline_mib: int = 4) -> dict[str, Any]:
    """Per-check verdicts. Anything missing or ambiguous is FAIL (STOP), never PASS. G0 HOLD is HOLD."""
    v: dict[str, str] = {}
    notes: list[str] = []
    g0 = _by(records, "G0")
    v["G0"] = g0[-1]["verdict"] if len(g0) == 1 else "FAIL"
    e1 = _by(records, "E1")
    b = e1[0]["binding"] if len(e1) == 1 else {}
    ok_bind = bool(b) and b.get("uuid") and b.get("uuid") == b.get("proc_uuid") and b.get("pbc_key") == key \
        and b.get("device_minor") is not None and b.get("pci_bus_id")
    v["E1"] = "PASS" if ok_bind else "FAIL"
    if v["G0"] == "PASS":
        own = set((b.get("identity") or {}).get("nspid") or [])
        entry, ctx, rel = _by(records, "E6-entry"), _by(records, "E6-context"), _by(records, "E6-release")
        idle = bool(entry) and not _apps(entry[0]["reading"]) and \
            (_mem_used(entry[0]["reading"]) is not None and _mem_used(entry[0]["reading"]) <= idle_baseline_mib)
        ctx_apps = _apps(ctx[0]["reading"]) if ctx else []
        owned = bool(ctx_apps) and all(pid in own for pid, _ in ctx_apps)
        v["E6"] = "PASS" if idle and owned and rel else "FAIL"
        if ctx_apps and not owned:
            notes.append("E6: a compute process on the assigned card is not ours")
        e5 = _by(records, "E5")
        v["E5"] = "PASS" if e5 and e5[0].get("masked_device_count") == 1 else "FAIL"
        if key == "a100q-01-entry":
            e3 = _by(records, "E3")
            v["E3"] = e3[0]["verdict"] if e3 else "FAIL"
            v["E2"] = "PASS" if _by(records, "E2") else "FAIL"
        if key == "a100q-02-vacate":
            v1 = _by(records, "V1")
            v["V1"] = "PASS" if v1 and v1[0].get("signal") == 15 and not v1[0].get("deadman") else "FAIL"
    ex = _by(records, "EXIT")
    expected_rc = 3 if v["G0"] == "HOLD" else 0
    v["EXIT"] = "PASS" if len(ex) == 1 and ex[0].get("rc") == expected_rc else "FAIL"
    if history_ad is None:
        v["E8"] = "FAIL"
        notes.append("E8: no history ad; a failed query never proves absence")
    else:
        starts = history_ad.get("NumJobStarts")
        wall, gpus = history_ad.get("RemoteWallClockTime"), history_ad.get("RequestGPUs")
        charge = float(wall) * float(gpus) if wall is not None and gpus is not None else None
        v["E8"] = "PASS" if charge is not None and charge <= RESERVE_PER_JOB_GPU_S and starts == 1 else "FAIL"
        notes.append(f"E8: charge {charge} GPU-s (RemoteWallClockTime x RequestGPUs), NumJobStarts {starts}")
        if key == "a100q-02-vacate":
            held = history_ad.get("JobStatus") == 5 or history_ad.get("LastHoldReasonCode") is not None
            v["V3"] = "PASS" if held and starts == 1 else "FAIL"
    if v["G0"] == "HOLD":
        overall = "HOLD"
    else:
        overall = "PASS" if all(x == "PASS" for x in v.values()) else "STOP"
    return {"key": key, "verdicts": v, "overall": overall, "notes": notes}
