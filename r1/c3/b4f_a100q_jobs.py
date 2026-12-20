"""A100-Q job ads, billable bound and record parser (compute/20261219-75 add. 139 rev 2; add. 150/151 rev 3).
INACTIVE.

Nothing here submits, queries or contacts anything. ``render_submit`` returns the exact submit description text for
review and pinning; ``check_ad`` refuses an ad that breaks the ETP submission rules (add. 150); ``layer_map`` puts
the in-job dead-man, ``allowed_job_duration``, ``periodic_hold`` and ``+RequestWalltime`` on one claim-relative
clock and checks that no outer layer pre-empts the dead-man; ``billable_bound`` shows that the per-job reserve
(720 GPU-s, ledger earmark B4F-TOPAS-1350-20) covers every billable phase under stated assumptions; ``evaluate``
turns the probe's ``records.jsonl`` plus the job's history ad into per-check verdicts for Local's independent
check, keeping scheduler allocation, enforceable isolation and continuity separate (add. 150 item 6).

Rev 3 correction: rev 2 timed the dead-man (420 s) from the in-job start. With the 19 Dec r4 input transfer of
274 s the dead-man would fire at claim + 694 s, after the schedd hold at claim + 540 s: the hold pre-empted the
dead-man. Rev 3 anchors the dead-man at ``JobCurrentStartDate`` (``DEADMAN_CLAIM_S``), and the probe refuses to
load any GPU library when the claim start is unknown.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

RECORD_REV = 3
IMAGE = "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"
PYTHON = "/opt/r1/envs/trackp/bin/python"          # torch 2.6.0+cu124 env of image 49dd9900 (r4)
RESERVE_PER_JOB_GPU_S = 720
JOBS = {
    "a100q-01-entry": {"mode": "entry"},
    "a100q-02-vacate": {"mode": "vacate"},
}

# Clocks, all relative to JobCurrentStartDate (the claim start; input transfer and image start are inside it).
TRANSFER_IN_BOUND_S = 300         # r4 19 Dec: 274 s input transfer (image start included)
MIN_RUN_S = 120                   # probe work after the transfer (E3 cuobjdump <= 120 s is the longest step)
DEADMAN_CLAIM_S = 420             # layer 1, in-job, anchored at JobCurrentStartDate (probe --deadman-claim-s)
IN_JOB_STOP_S = 30                # dead-man fire -> records fsynced -> process exit (context released by exit)
ALLOWED_JOB_DURATION_S = 450      # layer 2, startd, execution-relative (>= claim-relative): never before 1 + stop
HOLD_AFTER_S = 460                # layer 3, schedd periodic_hold on time() - JobCurrentStartDate (F1: >= 1 + stop)
# add. 152: Science's worst case for the schedd evaluation delay. The HTCondor default is 60; the TOpAS value is
# UNREAD (G1/G4) and must be read live (<= this) before submission. The bound is computed at this worst case.
ASSUMED_PERIODIC_INTERVAL_S = 120
HEARTBEAT_ATTR = "PbcHeartbeat"   # add. 152 S4: live heartbeat in the schedd's job ad (condor_chirp), not in-job
JOB_MAX_VACATE_TIME_S = 30        # grace between SIGTERM and SIGKILL
TRANSFER_OUT_BOUND_S = 30         # records.jsonl + logs, a few kB
REQUEST_WALLTIME_S = 720          # layer 4, ETP: remote jobs need +RequestWalltime (s); outermost, = the reserve
QUEUE_AGE_REMOVE_S = 2700         # idle before any start: removed, never billed
# Site and model pin (add. 150 item 5): the A100-PCIE-40GB model and the TOpAS node naming (the r3 19 Dec pin
# form, TARGET.Machine on gridka c03 nodes). NEMO2 and every other flocked pool are excluded. The exact TOpAS
# pool attribute is unread; the Coordinator's live slot read confirms the pattern before submission.
GPU_MODEL = "NVIDIA A100-PCIE-40GB"
SITE_MACHINE_REGEX = r"^c03-[0-9]+-[0-9]+\\.gridka\\.de$"
SITE_REQUIREMENTS = (f'(TARGET.GPUs_DeviceName =?= "{GPU_MODEL}")'
                     f' && regexp("{SITE_MACHINE_REGEX}", TARGET.Machine)'
                     ' && (TARGET.Arch == "X86_64") && (TARGET.OpSys == "LINUX")')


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
        f"# A100-Q {key} (record rev {RECORD_REV}). INACTIVE: not submitted; needs Science ACCEPT of A100-Q and the "
        "technical, PLAN, identity, isolation, budget and live-capacity checks.",
        "universe = container",
        f"container_image = docker://{IMAGE}",
        f"executable = {PYTHON}",
        "transfer_executable = false",
        f"arguments = {probe_name} {mode} --out a100q_out --deadman-claim-s {DEADMAN_CLAIM_S}",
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
        "+WantIOProxy = True",
        f"+RequestWalltime = {REQUEST_WALLTIME_S}",
        f'+PbcKey = "{key}"',
        "max_retries = 0",
        f"requirements = (MY.NumJobStarts == 0) && {SITE_REQUIREMENTS}",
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
    lm = layer_map(periodic_interval_s=periodic_interval_s, vacate_s=vacate_s, transfer_out_s=transfer_out_s,
                   reserve_s=reserve_s)
    order_ok = not lm["violations"]
    return {"phases": phases, "worst_gpu_s": worst, "reserve_gpu_s": reserve_s, "margin_s": reserve_s - worst,
            "within": worst <= reserve_s and order_ok, "layer_order_ok": order_ok,
            "interval_break_even_s": reserve_s - HOLD_AFTER_S - vacate_s - transfer_out_s, "layers": lm}


def layer_map(*, transfer_in_bound_s: float = TRANSFER_IN_BOUND_S,
              periodic_interval_s: float = ASSUMED_PERIODIC_INTERVAL_S, vacate_s: float = JOB_MAX_VACATE_TIME_S,
              transfer_out_s: float = TRANSFER_OUT_BOUND_S, reserve_s: float = RESERVE_PER_JOB_GPU_S,
              deadman_claim_s: float = DEADMAN_CLAIM_S, allowed_s: float = ALLOWED_JOB_DURATION_S,
              hold_after_s: float = HOLD_AFTER_S, walltime_s: float = REQUEST_WALLTIME_S) -> dict[str, Any]:
    """add. 150 item 1: every layer on the claim clock (s after JobCurrentStartDate). ``violations`` must be empty.

    Layer 1 (in-job dead-man) fires first and ends by ``deadman_claim_s + IN_JOB_STOP_S``. Layer 2
    (``allowed_job_duration``) counts from execution start, which is at or after the claim, so its earliest
    claim-relative firing is ``allowed_s``. Layer 3 (``periodic_hold``) is raised in [hold_after, hold_after +
    interval] (add. 140 F1: never inside layer 1's stop). Layer 4 (``+RequestWalltime``) is the site's outer
    bound; it is checked against the claim clock (the earliest reading) and must cover the input transfer, the
    run, the hold, the vacate and the output transfer, and stay within the reserve."""
    l1_end = deadman_claim_s + IN_JOB_STOP_S
    worst_hold_end = hold_after_s + periodic_interval_s + vacate_s + transfer_out_s
    v: list[str] = []
    if deadman_claim_s < transfer_in_bound_s + MIN_RUN_S:
        v.append(f"dead-man {deadman_claim_s:g} leaves less than {MIN_RUN_S} s after an input transfer of "
                 f"{transfer_in_bound_s:g} s")
    if allowed_s < l1_end:
        v.append(f"allowed_job_duration {allowed_s:g} can fire before the dead-man ends ({l1_end:g})")
    if hold_after_s < l1_end:
        v.append(f"periodic_hold threshold {hold_after_s:g} lands inside the dead-man stop (ends {l1_end:g})")
    if walltime_s < worst_hold_end:
        v.append(f"+RequestWalltime {walltime_s:g} is below hold + interval + vacate + output transfer "
                 f"{worst_hold_end:g}")
    if walltime_s < transfer_in_bound_s + MIN_RUN_S + IN_JOB_STOP_S + transfer_out_s:
        v.append("+RequestWalltime does not cover input transfer + run + stop + output transfer")
    if walltime_s > reserve_s:
        v.append(f"+RequestWalltime {walltime_s:g} exceeds the reserve {reserve_s:g}")
    if worst_hold_end > reserve_s:
        v.append(f"worst hold end {worst_hold_end:g} exceeds the reserve {reserve_s:g}")
    return {"clock": "seconds after JobCurrentStartDate",
            "layer1_deadman": {"fires_at": deadman_claim_s, "ends_by": l1_end},
            "layer2_allowed_job_duration": {"earliest": allowed_s,
                                            "latest": allowed_s + transfer_in_bound_s},
            "layer3_periodic_hold": {"raised_in": [hold_after_s, hold_after_s + periodic_interval_s],
                                     "removed_by": worst_hold_end},
            "layer4_request_walltime": {"value": walltime_s, "clock_assumed": "claim (earliest reading)"},
            "inputs": {"transfer_in_bound_s": transfer_in_bound_s, "periodic_interval_s": periodic_interval_s,
                       "vacate_s": vacate_s, "transfer_out_s": transfer_out_s, "reserve_s": reserve_s},
            "violations": v}


_FORBIDDEN_AD = (
    (re.compile(r"(?im)^\s*\+?RequestGPUMemoryMB\b"), "+RequestGPUMemoryMB present: opts into GPU sharing"),
    (re.compile(r"(?im)^\s*(environment|getenv)\s*=.*\b(NVIDIA|CUDA)_VISIBLE_DEVICES\b"),
     "the ad sets or imports NVIDIA/CUDA_VISIBLE_DEVICES (must stay the site's short UUID)"),
    (re.compile(r"(?im)^\s*getenv\s*=\s*(true|\*)"), "getenv imports the submitter environment"),
)


def check_ad(text: str) -> list[str]:
    """add. 150 items 1-5 on a rendered submit description: the refusal reasons (empty = conforms)."""
    v = [msg for rx, msg in _FORBIDDEN_AD if rx.search(text)]
    kv: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, val = line.split("=", 1)
            kv[k.strip().lower()] = val.strip()
    if kv.get("request_gpus") != "1":
        v.append(f"request_gpus must be exactly 1 (whole card, no fraction), got {kv.get('request_gpus')!r}")
    if kv.get("+remotejob") != "True":
        v.append("+RemoteJob = True missing")
    w = kv.get("+requestwalltime")
    if w is None or not w.isdigit() or int(w) <= 0:
        v.append(f"+RequestWalltime must be a positive integer number of seconds, got {w!r}")
    req = kv.get("requirements", "")
    if f'TARGET.GPUs_DeviceName =?= "{GPU_MODEL}"' not in req or "TARGET.Machine" not in req \
            or SITE_MACHINE_REGEX not in req:
        v.append("requirements do not pin the A100 model and the TOpAS nodes")
    if "MY.NumJobStarts == 0" not in req:
        v.append("requirements do not refuse a restart (NumJobStarts == 0)")
    return v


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
        and b.get("device_minor") is not None and b.get("pci_bus_id") \
        and b.get("nvidia_visible_devices_matches") is True   # rev 3: the site's short UUID, read unchanged
    v["E1"] = "PASS" if ok_bind else "FAIL"
    if b and b.get("nvidia_visible_devices_matches") is not True:
        notes.append(f"E1: NVIDIA_VISIBLE_DEVICES {b.get('nvidia_visible_devices')!r} does not name the assigned card")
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
    # add. 150 item 6: three separate properties; a PASS of the job never establishes the second or the third.
    separation = {
        "scheduler_allocation": "observed" if v.get("E1") == "PASS" and v.get("E5") == "PASS" else "not observed",
        "enforceable_isolation": "NOT ESTABLISHED (no in-job observation can establish it; site evidence required)",
        "continuity": ("not established: one start and no eviction observed in this job only"
                       if history_ad is not None and history_ad.get("NumJobStarts") == 1 else "not established"),
    }
    return {"key": key, "verdicts": v, "overall": overall, "notes": notes, "separation": separation}
