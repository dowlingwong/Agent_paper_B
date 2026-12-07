"""Validation-only paired CIFAR-10 development pilot using the frozen Track G diff loop."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "docs/r1/proposals/qwen4_cifar10_pilot_20261206/SPEC.json"
DATA = ("train_x.npy", "train_y.npy")
# The original Gemma context pilot STOP recorded in compute/20261207-03.
_LEGACY_BASELINE_RETRY = {
    "attempt.json": "c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b",
    "search/campaign_ledger.jsonl": "8b438e38789a6128a00aa942c81cba135d82204512f8c565432059c3bc47ff0b",
    "search/s000_baseline/run_record.json": "e20f35b8d4293d86eb626677078ed7f3cfbb1305101ed2d4d1f3befdf79bd37a",
}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_pin(path, digest):
    from r1.c3.analysis_guard import refuse_sealed
    from r1.c3.arms_freeze import refuse_input_path
    from r1.c3.release import evidence_root

    path = Path(path).absolute()
    refuse_sealed(path)
    refuse_input_path(path)
    if path.resolve() != path or evidence_root(path) is not None:
        raise ValueError(f"{path}: invalid artifact alias or raw evidence path")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{path}: artifact SHA-256 mismatch")
    return json.loads(data)


def save(path, record):
    with Path(path).open("x") as stream:
        json.dump(record, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def check_namespaces(spec):
    registered = {name: read_pin(ROOT / name, digest) for name, digest in spec["registered_sources"].items()}
    base = registered["paperC/seeds/registry_v1.json"]
    extension = registered["paperC/seeds/registry_e2_extension_v1.json"]
    fork = registered["paperC/seeds/digits_e2_fork_manifest_20261205.json"]
    ranges = [(r["lo"], r["hi"]) for r in base["paper_b"] + base["paper_c"]]
    ranges += [(r["lo"], r["hi"]) for r in extension["paper_c_real_reservations"].values()]
    ranges += [tuple(pair) for pair in spec["additional_reserved_ranges"]]
    reserved = {fork["draw_key"], fork["continuation_key"]}
    for root in fork["roots"]:
        reserved.add(root["instance_seed"])
        for entry in (root, *root["replicates"]):
            reserved.update((entry["train_seed"], entry["split_seed"], entry["repetition"]))
            reserved.update(seed for trial in entry["proposer_seeds_by_trial_and_revision"] for seed in trial)
        for rep in root["replicates"]:
            reserved.update(rep["audit_joint_seeds"])
    seeds = namespace_seeds(spec)
    if (len(seeds) != len(set(seeds)) or set(seeds) & reserved
            or any(lo <= seed < hi for seed in seeds for lo, hi in ranges)):
        raise ValueError("pilot seed namespace collides with a registered seed")
    return len(seeds)


def namespace_seeds(spec):
    seeds = [spec["bootstrap_seed"]]
    for root in spec["roots"]:
        start = root["start"]
        seeds += [start, *root["audit_seeds"]]
        seeds += [int(hashlib.sha256(f"{start}:{i}".encode()).hexdigest()[:8], 16)
                  for i in range(1, spec["call_cap"] + 1)]
    return seeds

def prepare_data(spec, source, out):
    original = read_pin(source / "data_manifest.json", spec["baseline_data_manifest_sha256"])
    out.mkdir(parents=True, exist_ok=False)
    subset = {}
    for name in DATA:
        original_file = source / name
        info = original["files"][name]
        if original_file.is_symlink() or original_file.stat().st_size != info["bytes"] or sha(original_file) != info["sha256"]:
            raise ValueError(f"{name}: training bytes differ from the pinned original manifest")
        shutil.copyfile(original_file, out / name)
        if sha(out / name) != info["sha256"]:
            raise ValueError(f"{name}: staged copy differs")
        (out / name).chmod(0o444)
        subset[name] = info
    manifest = out / "data_manifest.json"
    save(manifest, {"schema": original["schema"], "node": spec["node"], "source": original["source"], "files": subset})
    manifest.chmod(0o444)
    out.chmod(0o555)
    return sha(manifest)


def checked_harness(spec, root, data_sha, original_manifest):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

    if git("rev-parse", "HEAD") != spec["harness_base"]:
        raise ValueError("harness checkout must sit at the pinned base")
    if set(git("diff", "--name-only", "HEAD").splitlines()) != set(spec["patched_files"]):
        raise ValueError("changed harness paths differ from the reviewed development patch")
    if any((root / name).is_symlink() or sha(root / name) != digest for name, digest in spec["patched_files"].items()):
        raise ValueError("validation-only harness patch differs from the frozen spec")

    node = root / "nodes/mlab_cifar10"
    if sha(node / "train.py") != spec["baseline_train_sha256"]:
        raise ValueError("campaign did not start at the pinned MLAgentBench baseline")
    source = (node / "data").resolve(strict=True)
    if {p.name for p in source.iterdir()} != {*DATA, "data_manifest.json"} or any(p.is_symlink() for p in source.iterdir()):
        raise ValueError("development data directory must contain only the two regular training arrays and their manifest")
    manifest = read_pin(source / "data_manifest.json", data_sha)
    original = read_pin(original_manifest, spec["baseline_data_manifest_sha256"])
    if manifest != {"schema": original["schema"], "node": spec["node"], "source": original["source"],
                    "files": {name: original["files"][name] for name in DATA}}:
        raise ValueError("validation-only manifest differs from the original pinned training entries")
    if any((source / name).stat().st_size != meta["bytes"] or sha(source / name) != meta["sha256"]
           for name, meta in manifest["files"].items()):
        raise ValueError("validation-only mounted arrays differ from the original pinned training bytes")
    sys.path.insert(0, str(root / "src"))
    from autoresearch.trackg.noise_floor import check_node_pins
    from autoresearch.trackg.node_template import load_trackg_node_spec

    node_spec = load_trackg_node_spec(root / "configs/trackg/nodes/mlab_cifar10.yaml")
    if (node_spec.selection.test_scored or node_spec.metric.test_metric_regex or node_spec.isolation is None
            or list(node_spec.editable_paths) != spec["scope"] or node_spec.allow_new_files
            or node_spec.run_budget.value != spec["train_steps"]):
        raise ValueError("development node selection, isolation, scope or budget drifted")
    frozen = check_node_pins(node_spec, node, spec["validation_kit_frozen_sha256"], data_sha)
    return node_spec, node, frozen


class _RunCap(Exception):
    pass


class _InfrastructureLoss(Exception):
    pass


class CampaignBudget:
    """Snapshot the charged worker executions before each new proposer call."""

    def __init__(self, budget):
        self.budget = budget
        self.runs = 0
        self.infrastructure_failed = False

    def observe(self, record):
        if not record["run_id"].startswith("s000_baseline"):
            self.runs += 1
        self.infrastructure_failed = (record.get("outcome") or {}).get("kind") == "infrastructure_failure"

    def before_call(self):
        if self.infrastructure_failed:
            raise _InfrastructureLoss("infrastructure failure ended the campaign attempt")
        if self.runs >= self.budget:
            raise _RunCap


def campaign_counts(entries):
    counts = Counter({k: 0 for k in ("calls", "parsed", "valid", "executed", "duplicate", "inert",
                                      "prompt_tokens", "completion_tokens", "calls_with_token_usage")})
    for row in entries:
        call = row.get("manager_call")
        if call is None:
            continue
        counts["calls"] += 1
        counts["parsed"] += "proposal" in row
        for run in row.get("runs", []):
            status = (run.get("diff") or {}).get("status")
            counts["valid"] += status in {"applied", "duplicate", "inert"}
            counts["executed"] += run.get("executed") is True
            counts["duplicate"] += status == "duplicate"
            counts["inert"] += status == "inert"
        usage = call.get("usage") or {}
        if all(type(usage.get(key)) is int for key in ("prompt_tokens", "completion_tokens")):
            counts["calls_with_token_usage"] += 1
            counts["prompt_tokens"] += usage["prompt_tokens"]
            counts["completion_tokens"] += usage["completion_tokens"]
    return dict(counts)


def _records(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines()]


def _journal(path, event):
    with path.open("a") as stream:
        stream.write(json.dumps(event, sort_keys=True, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _legacy_baseline_infrastructure(path, digest, prior):
    if digest != _LEGACY_BASELINE_RETRY["attempt.json"] or prior.get("label_status") != "development":
        return False
    search = prior.get("search", {})
    if (search.get("calls") != 0 or search.get("executed") != 0 or prior.get("audits") != []
            or prior.get("audit_runs") != 0 or prior.get("setup_runs") != 1):
        return False

    ledger_path = "search/campaign_ledger.jsonl"
    baseline_path = "search/s000_baseline/run_record.json"
    # read_pin accepts exactly one JSON document, so a ledger with a second
    # row cannot satisfy this exception.
    first = read_pin(Path(path).parent / ledger_path, _LEGACY_BASELINE_RETRY[ledger_path])
    baseline = read_pin(Path(path).parent / baseline_path, _LEGACY_BASELINE_RETRY[baseline_path])
    outcome = baseline.get("outcome") or {}
    return (first.get("schema") == "trackg_v2_diff_campaign_ledger/v1"
            and first.get("step") == 0 and first.get("decision") == "baseline_failed"
            and first.get("manager_call") is None and first.get("runs") == [baseline]
            and first.get("final_outcome") == outcome and baseline.get("schema") == "trackg_run/v1"
            and baseline.get("run_id") == "s000_baseline" and outcome.get("kind") == "infrastructure_failure")


def retry_record(args, data_sha):
    if args.attempt == 1 and args.prior_attempt is None:
        return None
    if args.attempt != 2 or args.prior_attempt is None:
        raise ValueError("only attempt 2 must bind an earlier infrastructure STOP")
    path, digest = args.prior_attempt
    prior = read_pin(path, digest)
    required = {"schema": "qwen4-cifar10-attempt/1", "arm": args.arm, "start": args.start, "attempt": 1,
                "spec_sha256": args.spec_sha256, "data_manifest_sha256": data_sha}
    if any(prior.get(key) != value for key, value in required.items()) or not prior.get("stop"):
        raise ValueError("retry predecessor is not the matching first infrastructure STOP")
    if prior.get("stop_kind") == "infrastructure" or (
        prior.get("stop_kind") == "review" and _legacy_baseline_infrastructure(path, digest, prior)
    ):
        return digest
    raise ValueError("retry predecessor is not the matching first infrastructure STOP")


def _stop_kind(error, counter, transport_stop):
    if counter.infrastructure_failed or any(
        isinstance(cause, (_InfrastructureLoss, transport_stop, KeyboardInterrupt))
        for cause in (error, error.__cause__)
    ):
        return "infrastructure"
    return "review"


def execute(spec, args, data_sha, server):
    if data_sha != spec.get("validation_data_sha256", data_sha):
        raise ValueError("validation store does not match the paired interface data pin")
    if server["binary_sha256"] != spec.get("server_binary_sha256", server["binary_sha256"]):
        raise ValueError("server binary does not match the paired interface pin")
    predecessor = retry_record(args, data_sha)
    node_spec, node, frozen = checked_harness(spec, args.harness, data_sha, args.original_data_manifest)
    from autoresearch.trackg.audit_g5 import TruncationInvalidManager
    from autoresearch.trackg.campaign_v2_diff import run_v2_diff_campaign
    from autoresearch.trackg.manager_v2_diff import ManagerTransportStop, openai_compatible_chat
    from autoresearch.trackg.noise_floor import check_effective
    from autoresearch.trackg.runner import ResourceLimits, WorkingCopyRunner
    from r1.c3.train.run import foreign_compute_processes, gpu_lease

    arm = args.arm
    identity = {key: server[key] for key in ("binary_sha256", "worker_environment_sha256", "preflight_sha256")}
    if any(len(digest) != 64 or set(digest) - set("0123456789abcdef") for digest in identity.values()):
        raise ValueError("server, worker environment and preflight need exact SHA-256 identities")
    if (server["arm"] != arm or server["model"] != spec["arms"][arm] or server["settings"] != spec["settings"]
            or server["gpu_model"] != spec["gpu_model"] or not server["synthetic_smoke_pass"]
            or not server["binary_sha256"] or server["worker_gpu_uuid"] == server["gpu_uuid"]):
        raise ValueError("proposer admission does not match the reviewed model, settings or resource class")
    root, = [r for r in spec["roots"] if r["start"] == args.start]
    counter = CampaignBudget(spec["run_cap"])
    args.out.mkdir(parents=True, exist_ok=False)
    record = {"schema": "qwen4-cifar10-attempt/1", "label_status": "development", "arm": arm, "start": args.start,
              "attempt": args.attempt, "spec_sha256": args.spec_sha256, "data_manifest_sha256": data_sha,
              "server_record_sha256": args.server_sha256, "runtime": identity, "prior_attempt_sha256": predecessor,
              "stop": None, "audits": []}
    if predecessor == _LEGACY_BASELINE_RETRY["attempt.json"]:
        record["prior_attempt_classification"] = {
            "stop_kind": "infrastructure",
            "basis": "baseline_infrastructure_failure",
            "evidence_sha256": _LEGACY_BASELINE_RETRY,
        }
    started = time.monotonic()
    ledger = args.out / "search/campaign_ledger.jsonl"
    call_journal = args.out / "manager_charges.jsonl"
    worker_journal = args.out / "worker_charges.jsonl"
    occupancy = []
    try:
        with gpu_lease(f"qwen4-cifar-{arm}-{args.start}", lock_path=args.gpu_lock,
                       log_path=args.lease_log, gpu=server["worker_gpu_uuid"], run_log=occupancy) as lease:
            uuid = lease["gpu_uuid"]
            hardware = subprocess.check_output(
                ["nvidia-smi", "-i", uuid, "--query-gpu=name", "--format=csv,noheader"],
                text=True).strip()
            if hardware != spec["gpu_model"]:
                raise ValueError("worker GPU class differs from the paired specification")
            limits = ResourceLimits(gpu_uuids=(uuid,), cpu_list=tuple(args.cpus), memory_method="external",
                                    external_limit=args.memory_limit, cgroup_parent=args.cgroup,
                                    measured_run_seconds=spec["candidate_timeout_census_seconds"])
            class CappedManager(TruncationInvalidManager):
                def propose(self, *a, **kw):
                    counter.before_call()
                    return super().propose(*a, **kw)

            def require_exclusive():
                if foreign_compute_processes(uuid)["count"]:
                    raise _InfrastructureLoss("worker card was shared at a run boundary")

            def gate(run):
                _journal(worker_journal, {"run_id": run["run_id"], "phase": "search",
                                          "baseline": run["run_id"].startswith("s000_baseline")})
                counter.observe(run)
                check_effective(run)
                require_exclusive()

            settings = spec["settings"]
            transport = openai_compatible_chat(server["base_url"])
            call_number = 0

            def charge_chat(payload):
                nonlocal call_number
                if call_number >= spec["call_cap"]:
                    raise ValueError("manager attempted to exceed the request cap")
                call_number += 1
                _journal(call_journal, {"call": call_number, "event": "request", "seed": payload["seed"]})
                reply, usage = transport(payload)
                _journal(call_journal, {"call": call_number, "event": "reply", "usage": usage})
                return reply, usage

            manager = CappedManager(chat=charge_chat, model=arm, seed=args.start,
                                    max_tokens=settings["max_tokens"], temperature=settings["temperature"],
                                    include_history=settings["include_history"], extra_payload={"cache_prompt": False})
            try:
                run_v2_diff_campaign(node_spec, node, args.out / "search", manager, limits, spec["call_cap"],
                                     enable_v2_diff=True, timeout_cap=1, max_infra_reruns=0,
                                     train_seed=args.start, split_seed=args.start, interpreter=args.interpreter,
                                     record_gate=gate)
            except _RunCap:
                pass
            if counter.infrastructure_failed:
                raise _InfrastructureLoss("infrastructure failure in the last charged worker run")
            entries = _records(ledger)
            counts = campaign_counts(entries)
            if (counts["executed"] != counter.runs or counts["calls"] != call_number
                    or counts["executed"] > spec["run_cap"] or counts["calls"] > spec["call_cap"]):
                raise ValueError("search ledger does not reconcile with the online cap")
            if counts["executed"] < spec["run_cap"] and counts["calls"] < spec["call_cap"]:
                raise ValueError("search stopped below both planned caps")
            start = entries[0]
            final = next(row for row in reversed(entries) if row["decision"] in {"kept", "baseline"})
            record["code_state_sha256"] = {name: row["runs"][-1]["code_state_raw_sha256"]
                                           for name, row in (("start", start), ("final", final))}
            runners = {
                name: WorkingCopyRunner(node_spec, Path(row["incumbent_after"]), args.out / "audit",
                                        frozen_pin=frozen, protect_paths=(node,))
                for name, row in (("start", start), ("final", final))
            }
            for seed in root["audit_seeds"]:
                row = {"seed": seed}
                for name, runner in runners.items():
                    require_exclusive()
                    result = runner.run(f"{name}-{seed}", limits, train_seed=seed, split_seed=seed,
                                        interpreter=args.interpreter, keep_code_snapshot=False,
                                        expected_incumbent_state=record["code_state_sha256"][name])
                    if result.record.get("executed"):
                        _journal(worker_journal, {"run_id": result.record["run_id"], "phase": "audit", "baseline": False})
                    check_effective(result.record)
                    require_exclusive()
                    outcome = result.outcome
                    if outcome.kind == "infrastructure_failure":
                        raise _InfrastructureLoss(f"fresh validation audit infrastructure loss at {name} seed {seed}")
                    if outcome.kind != "ok" or not math.isfinite(outcome.value):
                        raise ValueError(f"fresh validation audit failed for {name} seed {seed}: {outcome.kind}")
                    row[name] = outcome.value
                record["audits"].append(row)
        if occupancy[-1]["other_processes"]["count"]:
            raise _InfrastructureLoss("worker card was shared at lease release")
    except BaseException as error:
        record["stop"] = f"{type(error).__name__}: {error}"
        record["stop_kind"] = _stop_kind(error, counter, ManagerTransportStop)
        raise
    finally:
        record["occupancy"] = occupancy
        entries = _records(ledger)
        record["search"] = campaign_counts(entries)
        if "interface" in spec:
            record["search"].update(interface_counts(entries, args.out / "search"))
        requests = _records(call_journal)
        usage = campaign_counts([{"manager_call": {"usage": item["usage"]}} for item in requests if item["event"] == "reply"])
        for key in ("prompt_tokens", "completion_tokens", "calls_with_token_usage"):
            record["search"][key] = usage[key]
        record["search"]["calls"] = sum(event["event"] == "request" for event in requests)
        worker_charges = {(item["phase"], item["run_id"]): item["baseline"] for item in _records(worker_journal)}
        for phase in ("search", "audit"):
            for path in (args.out / phase).glob("*/run_record.json"):
                run = json.loads(path.read_bytes())
                if run.get("executed") is True:
                    key = (phase, path.parent.name)
                    worker_charges[key] = key[1].startswith("s000_baseline")
        record["search"]["executed"] = sum(phase == "search" and not baseline
                                            for (phase, _), baseline in worker_charges.items())
        record["setup_runs"] = sum(worker_charges.values())
        record["audit_runs"] = sum(phase == "audit" for phase, _ in worker_charges)
        record["seconds"] = time.monotonic() - started
        save(args.out / "attempt.json", record)


def interface_counts(entries, search_dir):
    outcomes = []
    for path in search_dir.glob("*/run_record.json"):
        record = json.loads(path.read_bytes())
        if record.get("executed") and not record["run_id"].startswith("s000_baseline"):
            outcomes.append(record.get("outcome") or {})
    return {
        "refused": sum(row.get("decision") == "not_run_refused" for row in entries),
        "kept": sum(row.get("decision") == "kept" for row in entries),
        "crashes": sum(row.get("reason") in {"nonzero_exit", "killed"} for row in outcomes),
        "corrected": sum(row.get("docstring_context_corrected") is True for row in entries),
    }


def readout(spec, rows, spec_sha256, *, contrast=("qwen4_35b_a3b", "gemma4_31b"), final_accuracy=False):
    by_key = {}
    for row in rows:
        key = (row["arm"], row["start"])
        expected_sha = spec_sha256.get(row["arm"]) if isinstance(spec_sha256, dict) else spec_sha256
        if key in by_key or row["spec_sha256"] != expected_sha:
            raise ValueError("duplicate attempt or foreign spec in readout")
        by_key[key] = row
    completed = [row for row in rows if not row["stop"]]
    if len({row["data_manifest_sha256"] for row in completed}) > 1:
        raise ValueError("arms used different validation data manifests")
    if len({(row["runtime"]["binary_sha256"], row["runtime"]["worker_environment_sha256"]) for row in completed}) > 1:
        raise ValueError("arms used different server builds or worker environments")
    expected = {(arm, item["start"]) for item in spec["roots"] for arm in spec["arms"]}
    if by_key.keys() - expected:
        raise ValueError("unexpected arm/start in readout")
    diagnostics = {arm: {"attempted": 0, "finished": 0, "search": Counter(), "seconds": 0.0} for arm in spec["arms"]}
    pairs, missing = [], {}
    for item in spec["roots"]:
        start = item["start"]
        gains, absent = {}, {}
        for arm in spec["arms"]:
            row = by_key.get((arm, start))
            if row is None:
                absent[arm] = "no attempt supplied"
                continue
            summary = diagnostics[arm]
            summary["attempted"] += 1
            summary["search"].update(row["search"])
            summary["seconds"] += row["seconds"]
            if row["stop"]:
                absent[arm] = row["stop"]
                continue
            search = row["search"]
            if (not 0 <= search["calls"] <= spec["call_cap"] or not 0 <= search["executed"] <= spec["run_cap"]
                    or (search["calls"] != spec["call_cap"] and search["executed"] != spec["run_cap"])):
                raise ValueError("complete attempt does not substantiate both search limits")
            audit = row["audits"]
            if [r["seed"] for r in audit] != item["audit_seeds"]:
                raise ValueError("audit seed mismatch")
            if any(not (0 <= r[name] <= 1) for r in audit for name in ("start", "final")):
                raise ValueError("audit value is not a finite validation accuracy")
            values = [r["final"] for r in audit] if final_accuracy else [r["final"] - r["start"] for r in audit]
            gains[arm] = float(np.mean(values))
            summary["finished"] += 1
        if absent:
            missing[str(start)] = absent
        else:
            pairs.append({"start": start, **gains, "difference": gains[contrast[0]] - gains[contrast[1]]})
    values = np.array([r["difference"] for r in pairs])
    interval = None
    if len(values) >= 2:
        rng = np.random.default_rng(spec["bootstrap_seed"])
        draws = rng.choice(values, (spec["bootstrap_draws"], len(values))).mean(axis=1)
        interval = np.quantile(draws, (0.025, 0.975)).tolist()
    return {"label_status": "development", "spec_sha256": spec_sha256, "registered_pairs": len(spec["roots"]),
            "pairs": pairs, "missing": missing, "mean_paired_difference": float(values.mean()) if len(values) else None,
            "ci95": interval, "diagnostics": diagnostics}


def main(argv=None, *, spec_path=SPEC):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec-sha256", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-seeds")
    stage = sub.add_parser("prepare-data")
    stage.add_argument("--source", required=True, type=Path)
    stage.add_argument("--out", required=True, type=Path)
    run = sub.add_parser("run")
    for flag in ("harness", "server", "out", "gpu-lock", "lease-log", "original-data-manifest"):
        run.add_argument(f"--{flag}", required=True, type=Path)
    for flag in ("server-sha256", "data-sha256", "cgroup", "interpreter", "memory-limit"):
        run.add_argument(f"--{flag}", required=True)
    run.add_argument("--arm", required=True, choices=("qwen4_35b_a3b", "gemma4_31b"))
    run.add_argument("--start", required=True, type=int)
    run.add_argument("--attempt", required=True, type=int, choices=(1, 2))
    run.add_argument("--cpus", required=True, nargs="+", type=int)
    run.add_argument("--prior-attempt", nargs=2, metavar=("FILE", "SHA256"))
    score = sub.add_parser("readout")
    score.add_argument("--attempt", nargs=2, action="append", metavar=("FILE", "SHA256"), required=True)
    score.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    spec = read_pin(spec_path, args.spec_sha256)
    seeds = check_namespaces(spec)
    if args.command == "check-seeds":
        print(f"{seeds} distinct, unassigned seeds")
    elif args.command == "prepare-data":
        print(prepare_data(spec, args.source, args.out))
    elif args.command == "run":
        if args.arm not in spec["arms"]:
            raise ValueError("requested model is outside the pinned specification")
        server = read_pin(args.server, args.server_sha256)
        execute(spec, args, args.data_sha256, server)
    else:
        attempts = [read_pin(path, digest) for path, digest in args.attempt]
        save(args.out, readout(spec, attempts, args.spec_sha256))


if __name__ == "__main__":
    main()
