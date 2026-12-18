#!/usr/bin/env python3
"""compute/20261218-61 cleared-fixture check of the deployed patched three-arm path.

No production model, study attempt, sealed input or production root is used.
Runs on a scratch copy root with a synthetic N=112 confirmation test roster and
scripted manager/worker/sidecar/audit models. Substitutions are recorded.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
SRC_FROM = Path(sys.argv[2]).resolve()
DEPLOYED = Path(sys.argv[3]).resolve()
HARNESS_ARG = Path(sys.argv[4]).resolve()
OUT = Path(sys.argv[5]).resolve()
REPO = ROOT / "src"
BASE.mkdir(parents=True, exist_ok=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
RESULT = {"task": "compute/20261218-61", "mode": "three_arm_path_fixture",
          "host": socket.gethostname().split(".")[0], "base": str(BASE),
          "root": str(ROOT), "repo_root": str(REPO), "src_from": str(SRC_FROM),
          "deployed_dir": str(DEPLOYED),
          "harness": str(HARNESS_ARG), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
          "substitutions": [], "checks": {}, "failures": []}
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rj(path):
    return json.loads(Path(path).read_text())


def wj(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def check(name, cond, detail=None):
    RESULT["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond:
        RESULT["failures"].append(name)
    log(("CHECK PASS " if cond else "CHECK FAIL ") + name + ("" if cond else f": {detail!r}"))
    return bool(cond)


def save_result():
    RESULT["finished_utc"] = utc()
    RESULT["log"] = LOG
    wj(OUT, RESULT)


def main():
    log(f"START host={RESULT['host']} base={BASE}")
    if ROOT.exists():
        raise SystemExit(f"refusing existing fixture root {ROOT}")
    ROOT.mkdir(mode=0o700)
    (ROOT / "scripts").mkdir(mode=0o755)
    (ROOT / "input-copy-receipts").mkdir(mode=0o755)
    # isolated fixture source checkout copied from the cleared source tree (never modifies source)
    if not SRC_FROM.is_dir():
        raise SystemExit(f"SRC_FROM is not a directory: {SRC_FROM}")
    subprocess.run(["cp", "-a", str(SRC_FROM), str(REPO)], check=True)
    log(f"fixture src copied: {SRC_FROM} -> {REPO}")
    # copy patched deployed files from the deployed directory (root A read-only in remote)
    for name in ("a4_job.py", "a4_start_check.py", "launch_wrapper.py", "lease_runner.py"):
        shutil.copy2(DEPLOYED / name, ROOT / name)
        (ROOT / name).chmod(0o755)
    for p in sorted((DEPLOYED / "scripts").glob("*")):
        if p.is_file():
            shutil.copy2(p, ROOT / "scripts" / p.name)
            (ROOT / "scripts" / p.name).chmod(0o755)
    if not (REPO / "r1").is_dir():
        raise SystemExit(f"fixture repo root has no r1: {REPO}")
    HARNESS = HARNESS_ARG
    for p in (str(HARNESS / "src"), str(REPO)):
        if Path(p).is_dir() and p not in sys.path:
            sys.path.insert(0, p)
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
    if PYDEPS.is_dir() and str(PYDEPS) not in sys.path:
        sys.path.insert(0, str(PYDEPS))
    sys.dont_write_bytecode = True

    from r1.c3 import a4_audit_plan as AP
    from r1.c3 import a4_audit_runner as AR
    from r1.c3 import a4_campaign_runner as R
    from r1.c3 import a4_confirmation_analysis as CA
    from r1.c3 import a4_confirmation_exports as EX
    from r1.c3 import a4_confirmation_roster as CR
    from r1.c3 import a4_exposure_map as EM
    from r1.c3 import a4_pair_check as PC
    from r1.c3 import a4_pilot_batch as PB
    from r1.c3 import live_ablation as LA
    from r1.c3 import p3_split
    from r1.c3 import a4_live_binding as LB
    from r1.c3.d3 import adapter as A
    from r1.c3.d3 import audit as G6
    from r1.c3.d3.snapshots import config_sha256
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    from r1.headroom.scripted_manager import ScriptedRandomManager
    from r1.scripts.c3_env_replay import tree_digest
    from r1.tests.c3_campaign_fixtures import HARNESS as TEST_HARNESS, SeededConfigMetricWorker
    import r1.tests.test_a4_campaign_runner as CT

    log(f"repo code loaded: r1={Path(R.__file__).resolve()} harness={HARNESS}")
    check("deployed_a4_job_hash",
          sha(ROOT / "a4_job.py") == "de3cc56338554ccb1f2cc5d395a40b991452520ce93e5abcf07daa5e2a9eec7c",
          sha(ROOT / "a4_job.py"))
    check("deployed_a4_start_check_hash",
          sha(ROOT / "a4_start_check.py") == "978fab44d48ff2b49f133be824448cd9209dae22b7416f3ce47703f4fdb60d01",
          sha(ROOT / "a4_start_check.py"))
    check("deployed_launch_wrapper_hash",
          sha(ROOT / "launch_wrapper.py") == "0b671b5257d6aff400dffc5cb2da33932b37f6a6ba69f969bea404745bef15a9",
          sha(ROOT / "launch_wrapper.py"))
    check("deployed_start_first_pair_hash",
          sha(ROOT / "scripts" / "start_first_pair.sh") == "285ecb60dca414d039e0bd91a46a90d85fbcdf998930cad4ffe93f292857bef7",
          sha(ROOT / "scripts" / "start_first_pair.sh"))
    check("harness_root_expected", str(TEST_HARNESS.resolve()) == str(HARNESS.resolve()),
          {"test": str(TEST_HARNESS), "arg": str(HARNESS)})

    # --- synthetic cleared fixture inputs ------------------------------------
    roster = CR.build_confirmation_roster(112)
    roster_path = ROOT / "roster.json"
    wj(roster_path, roster)
    first = roster["starts"][0]
    second = roster["starts"][1]
    starts = [first, second]
    first_ids = [f"{first['campaign_id']}:{a}" for a in first["arm_order"]]
    full_ids = [f"{s['campaign_id']}:{a}" for s in starts for a in s["arm_order"]]
    check("test_roster_fixture_shape",
          roster["n"] == 112 and len(roster["starts"]) == 112 and
          len(first_ids) == 3 and len(full_ids) == 6 and
          sorted(first["arm_order"]) == ["F", "L", "X"],
          {"first": first_ids, "full_count": len(full_ids), "roster_sha": roster["roster_sha256"]})

    # synthetic model/server files
    model = BASE / "fake_model.gguf"
    model.write_bytes(b"fixture fake model bytes 61\n")
    server = BASE / "fake_llama_server"
    server.write_bytes(b"fixture fake server bytes 61\n")
    server.chmod(0o755)
    # synthetic x_model payload (same shape as the released reduced-X model)
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base_features = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    x_payload = {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "task61 cleared fixture",
        "features": features, "base_features": base_features,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base_features),
                                 "sds": [1.0] * len(base_features),
                                 "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
    }
    x_model = ROOT / "x_model.json"
    x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    donor = ROOT / "donor_counts_by_cell_and_fold.json"
    donor.write_text('{"fixture": true}\n')
    folds = ROOT / "folds.json"
    folds.write_text('{"fixture": true}\n')
    # data cache directories required by the audit-environment validation
    cache_root = ROOT / "data_cache_20261127T134927Z"
    cache_trees = {}
    for node in ("openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "openml_wdbc"):
        d = cache_root / node / "data_cache"
        d.mkdir(parents=True, exist_ok=True)
        (d / "payload.csv").write_text(f"{node} fixture\n", encoding="utf-8")
        cache_trees[node] = tree_digest(d)
    route_env = {"python": "/opt/worker/bin/python3", "prefix": "/opt/worker",
                 "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                              "scikit-learn": "1.8.0", "scipy": "1.17.1"},
                 "package_list_sha256": "e" * 64}
    constants_rel = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
    noise_rel = "results/r1/noise/D28_REPAIR_20261027/summary.json"
    predecl_rel = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
    split_rel = "r1/c3/splits/c3_p3_split_v1.json"

    def d3_template(stage):
        arms = list(A.D3A_ARMS) if stage == "a" else ["A3", "A5"]
        return {
            "schema": A.SCHEMA, "stage": stage, "campaign_model": "NVIDIA L40S",
            "campaign_model_source": {"path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
                                      "sha256": "b" * 64},
            "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                         "base_url": "http://127.0.0.1:18097/v1", "model_sha256": sha(model),
                         "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
            "harness_commit": A.HARNESS_PIN,
            "constants": {"path": constants_rel, "sha256": sha(REPO / constants_rel)},
            "noise": {"path": noise_rel, "sha256": sha(REPO / noise_rel)},
            "predeclaration": {"path": predecl_rel, "sha256": sha(REPO / predecl_rel)},
            "split": {"path": split_rel, "sha256": sha(REPO / split_rel)},
            "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
            "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
            "nodes": list(A.D3_NODES), "arms": arms,
            "route": {"llama_server_sha256": sha(server), "environment": copy.deepcopy(route_env),
                      "host": "deepthought2", "cpu_affinity": "80-87"},
            "data_cache_root": str(cache_root),
        }

    observed_d3 = d3_template("b")
    observed_doc = {"model": observed_d3["campaign_model"], "proposer_model": observed_d3["proposer"]["model"],
                    "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-FIXTURE-PROPOSER",
                    "driver": "fixture", "memory_total": 24564, "memory_free": 24000,
                    "other_processes_start": 0, "other_processes_end": 0,
                    "request": "task61 cleared fixture", "scope": "tier-2 cleared fixture",
                    "environment_freeze": "fixture", "host_class": RESULT["host"],
                    "lease_path": str(ROOT / "r1_locks" / "GPU-FIXTURE-PROPOSER.lock"),
                    "chunk_start_utc": "2026-12-16T00:00:00Z"}
    observed_path = ROOT / "observed.json"
    wj(observed_path, observed_doc)
    # actual final limits from the task card; campaign bound is computed 221.19375/987
    limits_final = {
        "pair_hours_first": 221.19375, "pair_hours_retry": 22.119375,
        "charged_runs_first": 19740, "charged_runs_retry": 1974,
        "manager_requests_first": 78960, "manager_requests_retry": 7896,
        "audit_fits": 13160, "audit_cpu_hours": 33.68,
        "manager_request_timeout_s": 600.0, "max_attempts": 2,
        "bounded_pair_hours_per_campaign": 221.19375 / 987,
    }

    # sidecar for scripted F/X arms; L never contacts it
    pin = Pin.load(write_fake_pin(BASE / "fake-sidecar-pin"))
    sidecar = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sidecar.start()
    log(f"scripted sidecar started at {url}")
    try:
        def make_pins(label, admissible, first_pair, audit_fits):
            d3 = d3_template("b")
            ltmpl = d3_template("a")
            pins = {
                "schema": PB.PINS_SCHEMA, "code_commit": "18d745b3a59b97f127e8bbd3045a2fde255e9e91",
                "d3": d3, "d3_templates": {"L": ltmpl},
                "audit_worker": {"worker_python": route_env["python"], "worker_prefix": route_env["prefix"],
                                 "worker_versions": dict(route_env["packages"]),
                                 "package_list_sha256": route_env["package_list_sha256"]},
                "audit_data_caches": {"root": str(cache_root), "tree_sha256": cache_trees},
                "audit_thread_vars": {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                                      "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"},
                "a4_pins": {"sidecar": {"url": url, "expected_digest": pin.digest},
                            "x_model": {"path": str(x_model), "sha256": sha(x_model)}},
                "runtime": {"proposer_model_path": str(model), "proposer_server_path": str(server),
                            "sidecar_health_url": url.rstrip("/") + "/health",
                            "proposer_health_url": "http://127.0.0.1:18097/health"},
                "memory": {"proposer_gpu_uuid": "GPU-FIXTURE-PROPOSER",
                           "sidecar_gpu_uuid": "GPU-FIXTURE-SIDECAR",
                           "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
                           "proposer_running_min_free_mib": 2048, "sidecar_running_min_free_mib": 2048,
                           "poll_seconds": 0.01},
                "limits": dict(limits_final, audit_fits=audit_fits),
                "bindings": {
                    "x_model": {"path": str(x_model), "sha256": sha(x_model)},
                    "donor_counts": {"path": str(donor), "sha256": sha(donor)},
                    "folds": {"path": str(folds), "sha256": sha(folds)},
                    "seed_registry": {"path": str(roster_path), "sha256": sha(roster_path)},
                },
                "admissible_campaign_ids": list(admissible),
                "first_pair_campaign_ids": list(first_pair),
                "repo_root": str(REPO),
                "harness_root": str(HARNESS),
                "observed_path": str(observed_path),
                "durable_root": str(ROOT),
                "durable_copy_root": str(ROOT),
            }
            path = ROOT / ("pins-first-pair.json" if label == "first-pair" else "pins-full.json")
            wj(path, pins)
            PB.validate_pins(pins, roster=roster)
            return path, pins

        pins_first_path, pins_first = make_pins("first-pair", first_ids, first_ids, 40)
        pins_full_path, pins_full = make_pins("full", full_ids, first_ids, 13160)
        check("fixture_pins_valid_final_limits",
              pins_full["limits"] == limits_final and
              pins_full["limits"]["bounded_pair_hours_per_campaign"] == 221.19375 / 987 and
              pins_first["limits"]["audit_fits"] == 40 and
              pins_full["limits"]["audit_fits"] == 13160 and
              pins_full["limits"]["audit_cpu_hours"] == 33.68,
              {"full": pins_full["limits"], "first_audit_fits": pins_first["limits"]["audit_fits"],
               "bounded": pins_full["limits"]["bounded_pair_hours_per_campaign"]})

        # load the deployed patched a4_job.py from the scratch root
        spec = importlib.util.spec_from_file_location("a4_job_fixture_61", ROOT / "a4_job.py")
        job = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(job)
        check("deployed_job_root_binding", job.ROOT == ROOT and job.PINS_FIRST == ROOT / "pins-first-pair.json"
              and job.PINS_FULL == ROOT / "pins-full.json" and job.ROSTER == ROOT / "roster.json",
              {"ROOT": str(job.ROOT)})
        check("deployed_job_admitted_ids_dynamic",
              job._admitted_ids(job.PINS_FIRST, first_pair=True) == first_ids and
              job._admitted_ids(job.PINS_FULL) == full_ids,
              {"first": first_ids, "full": full_ids})

        # scripted campaign runner via released campaign code; no real model
        def fake_make_f(ctx, tokenizers, sidecar_prior, **kw):
            prior = LB.SuppliedVectorPrior(
                lambda view, row: {"vector": [0.0] * 10 + [0.5, 0.5]}, arm="F",
                version="F/fixture/v1", digest="f" * 64)
            from r1.c3.d3_sidecar import D3SidecarRuleController
            controller = D3SidecarRuleController(
                prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
                sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
                split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
            return LB.LiveA4Arm("F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
                                prior=prior, shadow_x=lambda view, row: {"vector": [1.0 / 12] * 12},
                                model_pin=kw.get("model_pin") or {"arm": "F"},
                                calibration_pin=kw.get("calibration_pin") or {
                                    "temperature_applied": False, "bin0": "as_served",
                                    "sidecar_released_unchanged": True},
                                shadow_log_path=kw.get("shadow_log_path"))

        from r1.c3 import a4_live_binding as LBmod
        _make_x_real = LBmod.make_x_arm
        LBmod.make_f_arm_orig = LBmod.make_f_arm
        LBmod.make_x_arm_orig = LBmod.make_x_arm
        LBmod.make_f_arm = fake_make_f
        LBmod.make_x_arm = lambda ctx, tokenizers, supply=None, **kw: _make_x_real(
            ctx, tokenizers, lambda view, row: {"vector": [0.0] * 10 + [0.5, 0.5]}, **kw)
        # keep make_f/make_x rebound inside campaign runner module if imported there
        if hasattr(R, "LB"):
            R.LB.make_f_arm = LBmod.make_f_arm
            R.LB.make_x_arm = LBmod.make_x_arm

        PB.verify_checkout = lambda root, commit: None
        PB.verify_harness = lambda root, commit: None
        PB.verify_runtime_digests = lambda p, **kw: {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64}
        PB.wait_for_memory = lambda p, **kw: {"proposer_free_mib": 25000.0,
                                              "sidecar_free_mib": 15000.0, "waits": 0}
        R.SEARCH_RUN_LIMIT_S = 3600.0
        RESULT["substitutions"] = [
            "scripted FakeLoader sidecar and SuppliedVectorPrior for F/X; L uses released LadderController",
            "scripted deterministic manager (ScriptedRandomManager) and SeededConfigMetricWorker (no real model/training)",
            "PB checkout/harness/runtime-digest/memory checks stubbed for scratch fixture; actual released code still runs",
            "durable-copy verification stubbed in a4_job (pair copy already proven by -54/-59 receipts)",
            "services/allocation-token/pair-hours/watchdog hooks stubbed for fixture continuation; actual a4_start_check runs",
            "forecast-digests published to a local temporary bare Git repo, not origin/coord/coordinator",
            "synthetic audit runner returns deterministic metrics; no real audit fit or sealed input",
            "synthetic confirmation analysis inputs (CA._synthetic_audits) for receipt/publication checks",
        ]

        def tokenizers():
            from r1.c3.train.serialize import POOL
            tok = lambda text, **kwargs: {"input_ids": text.split()}
            return dict.fromkeys(POOL, tok)

        def scripted_runner(manifest_path, attempt_dir, **kw):
            kw.pop("harness", None)
            kw.pop("repo_root", None)
            return R.run_campaign_from_manifest(
                manifest_path, attempt_dir,
                worker_factory=lambda node, seed: SeededConfigMetricWorker(node),
                manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
                tokenizers=tokenizers(), harness=HARNESS, apply_env=False, **kw)

        # count pairwise comparisons inside released PC.check_pair
        compare_calls = []
        orig_compare = PC._compare_arm_pair
        def counted_compare(a, b):
            compare_calls.append((a.get("arm"), b.get("arm")))
            return orig_compare(a, b)
        PC._compare_arm_pair = counted_compare

        # ---- 1. first start: 3 arms COMPLETE + three pair checks ------------
        log("RUN first-pair batch (3 arms scripted)")
        first_out = ROOT / "batch-output"
        first_res = PB.run_batch(roster_path, ROOT / "pins-first-pair.json", first_out,
                                 job_id="fixture-first-pair",
                                 observed=observed_doc,
                                 campaign_runner=scripted_runner)
        wj(BASE / "first_pair_batch_result.json", first_res)
        check("first_pair_batch_complete_3",
              first_res.get("status") == "COMPLETE" and first_res.get("campaigns_total") == 3
              and first_res.get("campaigns_completed") == 3 and first_res.get("attempts_run") == 3,
              {k: first_res.get(k) for k in ("status", "campaigns_total", "campaigns_completed",
                                             "attempts_run", "stop_reason")})
        pcs = first_res.get("pair_checks") or []
        check("first_pair_three_arm_pair_check_pass",
              len(pcs) == 1 and pcs[0].get("status") == "pass" and
              pcs[0].get("arms") == ["F", "X", "L"],
              {"pair_checks": pcs, "first_arm_order": first["arm_order"]})
        check("three_pairwise_comparisons_executed",
              len(compare_calls) == 3 and sorted(tuple(sorted(x)) for x in compare_calls) ==
              [("F", "L"), ("F", "X"), ("L", "X")],
              {"calls": compare_calls})
        terms = {}
        for arm in first["arm_order"]:
            tp = first_out / "attempts" / first["campaign_id"] / arm / "attempt-01" / "terminal.json"
            terms[arm] = rj(tp).get("status") if tp.is_file() else None
        check("first_start_three_terminals_complete", terms == {"F": "COMPLETE", "L": "COMPLETE", "X": "COMPLETE"}, terms)

        # ---- 2. deployed continuation gate (positive + planted negatives) ----
        log("CHECK deployed continuation gate")
        gate_ok = False
        try:
            job._require_first_pair_complete()
            gate_ok = True
            gate_err = None
        except BaseException as exc:  # noqa: BLE001
            gate_err = str(exc)
        check("continuation_gate_accepts_3_complete", gate_ok, gate_err)
        check("continuation_gate_first_pair_campaigns_complete", job._first_pair_campaigns_complete() is True)
        br = rj(ROOT / "batch-output" / "batch_result.json")
        check("continuation_gate_batch_result_binds_three",
              br.get("campaigns_total") == 3 and br.get("campaigns_completed") == 3 and
              br.get("first_pair_campaign_ids") == first_ids if "first_pair_campaign_ids" in br else
              br.get("campaigns_total") == 3 and br.get("campaigns_completed") == 3,
              {"campaigns_total": br.get("campaigns_total"), "campaigns_completed": br.get("campaigns_completed")})
        check("continuation_remaining_need_dynamic",
              job._remaining_batch_need() == (3, 13160),
              {"remaining": job._remaining_batch_need()})
        # planted negative 1: batch_completed 2/3
        br_keep = (ROOT / "batch-output" / "batch_result.json").read_bytes()
        br_bad = copy.deepcopy(br)
        br_bad["campaigns_completed"] = 2
        wj(ROOT / "batch-output" / "batch_result.json", br_bad)
        neg1 = None
        try:
            job._require_first_pair_complete()
        except SystemExit as exc:
            neg1 = str(exc)
        (ROOT / "batch-output" / "batch_result.json").write_bytes(br_keep)
        check("continuation_gate_refuses_2_of_3", neg1 is not None and "not COMPLETE (3/3)" in neg1, neg1)
        # planted negative 2: one of three terminals not COMPLETE
        l_term = first_out / "attempts" / first["campaign_id"] / "L" / "attempt-01" / "terminal.json"
        l_keep = l_term.read_bytes()
        l_bad = rj(l_term)
        l_bad["status"] = "INFRASTRUCTURE_STOP"
        wj(l_term, l_bad)
        neg2 = None
        try:
            job._require_first_pair_complete()
        except SystemExit as exc:
            neg2 = str(exc)
        l_term.write_bytes(l_keep)
        check("continuation_gate_refuses_noncomplete_arm",
              neg2 is not None and "not exactly three COMPLETE campaigns" in neg2, neg2)
        # restore gate state
        job._require_first_pair_complete()

        # ---- 3. deployed continuation -> remaining three campaigns ----------
        log("RUN continuation (deployed cmd_continuation with scripted runner)")
        job._require_running_services = lambda: None
        job._require_allocation_token = lambda: None
        job._require_first_pair_copy_verified = lambda: None
        job._pair_hours_before = lambda job_id, tag: 0.0
        job._watchdog_guarded_runner = lambda: scripted_runner
        buf = io.StringIO()
        cont_rc = None
        cont_err = None
        try:
            with contextlib.redirect_stdout(buf):
                cont_rc = job.cmd_continuation("fixture-continuation")
        except BaseException as exc:  # noqa: BLE001
            cont_err = f"{type(exc).__name__}: {exc}"
        check("continuation_cmd_ok", cont_rc == 0, cont_err)
        cont_res = rj(ROOT / "batch-output" / "batch_result.json")
        wj(BASE / "continuation_batch_result.json", cont_res)
        check("continuation_batch_complete_6",
              cont_res.get("status") == "COMPLETE" and cont_res.get("campaigns_total") == 6
              and cont_res.get("campaigns_completed") == 6 and cont_res.get("attempts_run") == 3,
              {k: cont_res.get(k) for k in ("status", "campaigns_total", "campaigns_completed",
                                             "attempts_run", "stop_reason")})
        cont_pcs = cont_res.get("pair_checks") or []
        check("continuation_two_starts_pair_checks_pass",
              len(cont_pcs) == 2 and all(p.get("status") == "pass" and p.get("arms") == ["F", "X", "L"]
                                         for p in cont_pcs),
              cont_pcs)
        # continuation start check receipt uses patched a4_start_check and final limits
        sc_receipts = sorted((ROOT / "start-checks").glob("continuation-*.json"))
        sc_doc = rj(sc_receipts[0]) if sc_receipts else {}
        check("continuation_start_check_accepts_13160_no_2240_cap",
              len(sc_receipts) == 1 and sc_doc.get("pass") is True and
              sc_doc.get("remaining_campaigns") == 3 and sc_doc.get("remaining_audit_fits") == 13160,
              {"receipt": str(sc_receipts[0]) if sc_receipts else None,
               "pass": sc_doc.get("pass"), "remaining_campaigns": sc_doc.get("remaining_campaigns"),
               "remaining_audit_fits": sc_doc.get("remaining_audit_fits")})
        check("deployed_job_remaining_need_after_continuation",
              job._remaining_batch_need()[0] == 0, {"remaining": job._remaining_batch_need()})

        # restore compare wrapper
        PC._compare_arm_pair = orig_compare

        # ---- 4. L accounting (terminal charges; no sidecar/verify calls) -----
        log("CHECK L accounting and terminal charges")
        l_attempts = sorted((ROOT / "batch-output" / "attempts").glob("*/L/attempt-01"))
        check("two_L_attempts_present", len(l_attempts) == 2, [str(p) for p in l_attempts])
        l_details = []
        l_all_ok = True
        for att in l_attempts:
            term = rj(att / "terminal.json")
            cdir = Path(term["campaign_dir"])
            ledger = [json.loads(x) for x in (cdir / "ledger.jsonl").read_text().splitlines() if x.strip()]
            a4_rows = [json.loads(x) for x in (cdir / "a4_ledger.jsonl").read_text().splitlines() if x.strip()]
            events = [json.loads(x) for x in (cdir / "events.jsonl").read_text().splitlines() if x.strip()] \
                if (cdir / "events.jsonl").is_file() else []
            term_runs = int(term["spending"]["worker_runs"])
            term_req = int(term["spending"]["manager_requests"])
            exec_runs = sum(1 for row in ledger if PC._executed_row(row))
            verify_runs = sum(PC._charged_runs_of(row) - (1 if PC._executed_row(row) else 0) for row in ledger)
            decisions = Counter(str(row.get("decision")) for row in ledger)
            verify_extras = sum(1 for row in ledger
                                if isinstance((row.get("extra") or {}).get("control"), dict)
                                and "verify" in (row.get("extra") or {}).get("control", {}))
            a4_actions = Counter(str(((r.get("record") or {}).get("randomization") or {}).get("action_selected"))
                                 for r in a4_rows)
            sidecar_events = sum(1 for ev in events if ev.get("event_type") == "sidecar_waiting")
            counts_ok = isinstance(term["spending"].get("counts"), dict) and all(
                isinstance(v, dict) and len(v) >= 2 and len(set(v.values())) == 1
                for v in term["spending"]["counts"].values())
            ok = (term.get("schema") == R.TERMINAL_SCHEMA and term.get("status") == "COMPLETE"
                  and term.get("spending_reconciled") is True
                  and term["spending"].get("reconciled") is True and counts_ok
                  and term_runs == exec_runs + verify_runs
                  and verify_runs == 0 and verify_extras == 0
                  and sidecar_events == 0
                  and not any(a4_actions.get(a) for a in ("verify",))
                  and term_runs == 20 and exec_runs == 20
                  and len(ledger) == 20 and len(a4_rows) == 60
                  and str(term.get("arm")) == "L")
            l_all_ok = l_all_ok and ok
            l_details.append({"attempt": str(att), "campaign_id": term.get("campaign_id"),
                              "terminal_status": term.get("status"), "spending": term.get("spending"),
                              "counts_ok": counts_ok,
                              "executed_runs": exec_runs, "verify_runs": verify_runs,
                              "verify_extras": verify_extras,
                              "worker_runs": term_runs, "manager_requests": term_req,
                              "decisions": dict(decisions), "a4_actions": dict(a4_actions),
                              "sidecar_waiting_events": sidecar_events,
                              "events": len(events), "ok": ok,
                              "manifest_arm": rj(att / "intent.json").get("arm")})
        check("L_terminal_charges_reconciled_no_verify_no_sidecar", l_all_ok, l_details)
        # manifests for L are stage-a LADDER and no sidecar prior in events
        l_manifest_ok = True
        for att in l_attempts:
            intent = rj(att / "intent.json")
            manifest = rj(intent["manifest_path"])
            d3 = manifest["d3"]
            l_manifest_ok = l_manifest_ok and manifest["a4"]["arm"] == "L" and d3["stage"] == "a" \
                and "LADDER" in d3["arms"]
        check("L_manifests_stage_a_ladder", l_manifest_ok)

        # ---- 5. L accounting and exposure exports ----------------------------
        log("CHECK L accounting and exposure exports")
        PLAN_TEXT = ("## 10. Open decisions\n\n"
                     "### 18 December 2026 - cleared fixture\n\n"
                     "| ID | Decision |\n|---|---|\n"
                     "| R1-B-4A-CONFIRMATION | Synthetic cleared-fixture row; no authority. |\n")
        accounting = EX.accounting_summary(roster, [ROOT / "batch-output"], plan_text=PLAN_TEXT)
        wj(BASE / "accounting_summary.json", accounting)
        acct_rows = accounting["rows"]
        l_rows = [r for r in acct_rows if r["arm"] == "L" and r["task"] == "digits_mlp"]
        check("L_accounting_rows_zero_verify", len(l_rows) == 1 and
              l_rows[0]["present"] == 2 and l_rows[0]["complete"] == 2 and
              l_rows[0]["verify_runs"] == 0 and l_rows[0]["worker_runs"] == 40 and
              l_rows[0]["executed_runs"] == 40 and l_rows[0]["trials"] == 40,
              [{"task": r["task"], "arm": r["arm"], "present": r["present"], "complete": r["complete"],
                "worker_runs": r["worker_runs"], "executed_runs": r["executed_runs"],
                "verify_runs": r["verify_runs"], "manager_requests": r["manager_requests"],
                "keeps": r["keeps"], "trials": r["trials"]} for r in l_rows])
        check("accounting_totals_reconcile",
              accounting["totals"]["present"] == 6 and
              accounting["totals"]["worker_runs"] == accounting["totals"]["executed_runs"] + accounting["totals"]["verify_runs"],
              {"totals": accounting["totals"]})

        opportunities = EX.extract_opportunities(roster, [ROOT / "batch-output"],
                                                 arms=("F", "X", "L"), plan_text=PLAN_TEXT)
        l_opps = [r for r in opportunities if r.get("arm") == "L"]
        check("L_opportunities_extracted", len(l_opps) > 0 and
              sum(1 for r in opportunities if r.get("arm") == "L") ==
              sum(r["trials"] for r in l_rows),
              {"l_opportunities": len(l_opps), "all": len(opportunities),
               "l_ledger_rows": sum(r["trials"] for r in l_rows)})
        # build a cleared map from the first F/X opportunity's prompt and split instance
        row0 = next(r for r in opportunities if r.get("arm") in ("F", "X"))
        insts = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"][row0["node"]]["train"]
        ipath = BASE / "fixture-map-input.jsonl"
        raw = (json.dumps({"proposal_id": "fixture:t", "instance": insts[0],
                           "node": row0["node"], "prompt": row0["prompt"]},
                          sort_keys=True, separators=(",", ":")) + "\n").encode()
        ipath.write_bytes(raw)
        map_doc = EM.build_map([("fixture_train", str(ipath), hashlib.sha256(raw).hexdigest())])
        exposure = EX.exposure_summary(roster, [ROOT / "batch-output"], map_doc=map_doc,
                                       arms=None, plan_text=PLAN_TEXT)
        wj(BASE / "exposure_summary.json", exposure)
        l_exposure = exposure["totals"]["L"]
        l_offers = sum(c["offers"] for c in l_exposure.values())
        l_runs = sum(c["runs"] for c in l_exposure.values())
        l_keeps = sum(c["keeps"] for c in l_exposure.values())
        check("L_in_exposure_export",
              exposure["arms"] == ["F", "X", "L"] and
              l_offers == sum(r["trials"] for r in l_rows) and
              l_runs == sum(r["executed_runs"] for r in l_rows) and
              l_keeps == sum(r["keeps"] for r in l_rows) and
              exposure["reconciliation"]["a4_exposure_map_classify_checked"] is True,
              {"arms": exposure["arms"], "L_offers": l_offers, "L_runs": l_runs,
               "L_keeps": l_keeps, "reconciliation": exposure["reconciliation"],
               "L_by_class": l_exposure})

        # ---- 6. forecast-digest step with three arms -------------------------
        log("RUN deployed forecast-digests step")
        fd_buf = io.StringIO()
        fd_rc = None
        fd_err = None
        try:
            with contextlib.redirect_stdout(fd_buf):
                fd_rc = job.cmd_forecast_digests("fixture-fd", None)
        except BaseException as exc:  # noqa: BLE001
            fd_err = f"{type(exc).__name__}: {exc}"
        fd_doc = rj(ROOT / "forecast-digests.json") if (ROOT / "forecast-digests.json").is_file() else {}
        fd_entries = fd_doc.get("entries") or []
        fd_arms = Counter(str(e.get("arm")) for e in fd_entries)
        check("forecast_digests_three_arms",
              fd_rc == 0 and len(fd_entries) == 6 and set(fd_arms) == {"F", "X", "L"}
              and fd_doc.get("entry_count") == 6,
              {"rc": fd_rc, "err": fd_err, "entry_count": fd_doc.get("entry_count"),
               "arms": dict(fd_arms), "sha": sha(ROOT / "forecast-digests.json")
               if (ROOT / "forecast-digests.json").is_file() else None})
        # verify every ledger digest entry matches its attempt ledger
        fd_match = True
        for e in fd_entries:
            att = ROOT / "batch-output" / "attempts" / e["campaign_id"] / e["arm"] / f"attempt-{int(e['attempt']):02d}"
            term = rj(att / "terminal.json")
            cdir = Path(term["campaign_dir"])
            if sha(cdir / "a4_ledger.jsonl") != e["ledger_sha256"]:
                fd_match = False
        check("forecast_digests_match_ledgers", fd_match)
        # publish to local temp bare repo and read through deployed reader
        pub_bare = BASE / "publication.git"
        pub_repo = BASE / "publication-repo"
        subprocess.run(["git", "init", "--bare", "-q", str(pub_bare)], check=True)
        subprocess.run(["git", "init", "-q", str(pub_repo)], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "config", "user.email", "fixture@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "config", "user.name", "fixture"], check=True)
        pub_rel = "reports/20261218-61-fixture/forecast-digests.json"
        dest = pub_repo / pub_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "forecast-digests.json", dest)
        subprocess.run(["git", "-C", str(pub_repo), "add", pub_rel], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "commit", "-q", "-m", "fixture publish forecast digests"], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "branch", "-M", "coordinator"], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "push", "-q", str(pub_bare),
                        "coordinator:refs/heads/coord/coordinator"], check=True)
        pub_commit = subprocess.check_output(["git", "-C", str(pub_repo), "rev-parse", "HEAD"], text=True).strip()
        # fixture repo at ROOT/src gets a remote to the temp bare repo for the deployed reader
        remotes = subprocess.run(["git", "-C", str(ROOT / "src"), "remote"], capture_output=True, text=True, check=True).stdout.split()
        if "origin" in remotes:
            subprocess.run(["git", "-C", str(ROOT / "src"), "remote", "set-url", "origin", str(pub_bare)], check=True)
        else:
            subprocess.run(["git", "-C", str(ROOT / "src"), "remote", "add", "origin", str(pub_bare)], check=True)
        subprocess.run(["git", "-C", str(ROOT / "src"), "update-ref", "-d",
                        "refs/remotes/origin/coord/coordinator"], check=False)
        published, pub_sha, pub_commit_seen, pub_path_seen = job._read_published_forecast_digests(
            f"{pub_commit}:{pub_rel}")
        check("forecast_digests_published_read_three_arms",
              pub_commit_seen == pub_commit and len(published) == 6 and
              all(any(k[1] == arm for k in published) for arm in ("F", "X", "L")),
              {"commit": pub_commit_seen, "entries": len(published), "sha": pub_sha})

        # ---- 7. complete-roster audit gate (missing campaign refused) --------
        log("CHECK complete-roster audit gate")
        job._verify_copy_records = lambda: None
        forecast_spec = f"{pub_commit}:{pub_rel}"
        # positive admission: all 6 attempts present, but stop before a real audit by patching runner later
        # first planted negative A: move one campaign attempt aside
        moved_from = ROOT / "batch-output" / "attempts" / second["campaign_id"] / second["arm_order"][-1] / "attempt-01"
        held = BASE / "held-attempt"
        held.parent.mkdir(parents=True, exist_ok=True)
        if held.exists():
            raise RuntimeError("held-attempt exists")
        shutil.move(str(moved_from), str(held))
        miss_err = None
        try:
            job.cmd_audit("fixture-audit-missing", None, [], forecast_spec, None)
        except SystemExit as exc:
            miss_err = str(exc)
        audit_exists_after_missing = (ROOT / "audit").exists()
        shutil.move(str(held), str(moved_from))
        check("audit_refuses_missing_campaign",
              miss_err is not None and "audit refused" in miss_err and "attempt_missing" in miss_err
              and not audit_exists_after_missing,
              {"error": miss_err, "audit_dir_created": audit_exists_after_missing})
        # planted negative B: explicit campaign list omits one campaign
        all_dirs = []
        for s in starts:
            for arm in s["arm_order"]:
                att = ROOT / "batch-output" / "attempts" / s["campaign_id"] / arm / "attempt-01"
                if att.is_dir():
                    all_dirs.append(str(att))
        subset_err = None
        try:
            job.cmd_audit("fixture-audit-subset", None, all_dirs[:-1], forecast_spec, None)
        except SystemExit as exc:
            subset_err = str(exc)
        check("audit_refuses_campaign_subset",
              subset_err is not None and "audit refused" in subset_err and
              "campaign_set_mismatch" in subset_err,
              {"error": subset_err})

        # ---- 8. released audit plan/runner on the two three-arm starts --------
        log("RUN released audit plan and scripted audit runner on fixture attempts")
        accepted_dirs = []
        for s in starts:
            for arm in s["arm_order"]:
                accepted_dirs.append(ROOT / "batch-output" / "attempts" / s["campaign_id"] / arm / "attempt-01")
        plan = AP.build_pilot_audit_plan(accepted_dirs)
        plan_path = BASE / "fixture-audit-plan.json"
        wj(plan_path, plan)
        plan_sha = sha(plan_path)
        planned_fits = int(AR.planned_audit_fits(plan))
        check("fixture_audit_plan_three_arms",
              plan.get("campaign_count") == 6 and planned_fits == 80 and
              {r["arm"] for r in plan["campaigns"]} == {"F", "X", "L"} and
              len(plan["starts"]) if isinstance(plan.get("starts"), list) else True,
              {"campaign_count": plan.get("campaign_count"), "planned_fits": planned_fits,
               "arms": sorted({r["arm"] for r in plan["campaigns"]})})

        def fake_audit_runner(node, files, seeds):
            digest = config_sha256(files)
            base = 1.0 + int(digest[:4], 16) / 65536.0
            return [G6.Run(seed=int(seed), metric=base + 0.001 * int(seed),
                           run_sha256=hashlib.sha256(f"{digest}:{seed}".encode()).hexdigest())
                    for seed in seeds]

        constants_path = REPO / constants_rel
        constants = rj(constants_path)
        audit_out = BASE / "fixture-audit"
        audit_records = AR.run_audit_plan(
            str(plan_path), audit_out, plan_sha256=plan_sha,
            sigma_by_task=AR.sigma_from_constants(constants, list(CA.TASKS)),
            runner=fake_audit_runner,
            audit_worker=pins_full["audit_worker"],
            route_environment=pins_full["d3"]["route"]["environment"],
            audit_data_caches=pins_full["audit_data_caches"],
            audit_thread_vars=pins_full["audit_thread_vars"],
            pins=pins_full)
        check("fixture_audit_runner_three_arms_complete",
              audit_records.get("status") == "COMPLETE" and
              len(audit_records.get("starts")) == 2 and len(audit_records.get("campaigns")) == 6 and
              audit_records.get("audit_fits", {}).get("used") == 80 and
              audit_records.get("audit_fits", {}).get("limit") == 13160 and
              audit_records.get("audit_cpu", {}).get("limit_hours") == 33.68,
              {"status": audit_records.get("status"),
               "starts": len(audit_records.get("starts", [])),
               "campaigns": len(audit_records.get("campaigns", [])),
               "audit_fits": audit_records.get("audit_fits"),
               "audit_cpu_limit": audit_records.get("audit_cpu", {}).get("limit_hours")})

        # ---- 9. confirmation receipt and publication list with patched job ---
        log("RUN confirmation analysis receipt and patched publication list")
        synthetic_audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
        config = {"schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 17, "bootstrap_replicates": 4,
                  "practical_margin": 0.20,
                  "metric_bounds": {task: [0.0, 1.0] for task in CA.TASKS},
                  "metric_bounds_source": "synthetic cleared fixture"}
        bundle_kwargs, bundle_raws = CA._synthetic_bundle(roster, synthetic_audits)
        bound_dir = BASE / "confirmation-analysis-inputs"
        bound_dir.mkdir(parents=True, exist_ok=True)
        for key in ("plan", "constants", "pins", "roster"):
            (bound_dir / f"{key}.json").write_bytes(bundle_raws[key])
        (bound_dir / "audit_records.json").write_bytes(bundle_raws["audits"])
        (bound_dir / "SHA256SUMS").write_text(
            f"{bundle_kwargs['audit_records_sha256']}  audit_records.json\n", encoding="utf-8")
        wj(bound_dir / "config.json", config)
        # fake plan repo with committed synthetic R1-B-4A-CONFIRMATION row
        plan_repo = BASE / "fixture-plan-repo"
        (plan_repo / "docs" / "r1").mkdir(parents=True, exist_ok=True)
        (plan_repo / "docs" / "r1" / "PLAN.md").write_text(PLAN_TEXT)
        for cmd in (["git", "init", "-q", str(plan_repo)],
                    ["git", "-C", str(plan_repo), "config", "user.email", "fixture@example.invalid"],
                    ["git", "-C", str(plan_repo), "config", "user.name", "fixture"],
                    ["git", "-C", str(plan_repo), "add", "docs/r1/PLAN.md"],
                    ["git", "-C", str(plan_repo), "commit", "-q", "-m", "fixture plan row"]):
            subprocess.run(cmd, check=True)
        result_path = ROOT / "confirmation-analysis.json"
        receipt_path = ROOT / "confirmation-analysis-receipt.json"
        cli_args = [
            "--audits", str(bound_dir / "audit_records.json"),
            "--audit-sums", str(bound_dir / "SHA256SUMS"),
            "--roster", str(bound_dir / "roster.json"),
            "--config", str(bound_dir / "config.json"),
            "--plan", str(bound_dir / "plan.json"),
            "--plan-sha256", bundle_kwargs["plan_sha256"],
            "--constants", str(bound_dir / "constants.json"),
            "--constants-sha256", bundle_kwargs["constants_sha256"],
            "--pins", str(bound_dir / "pins.json"),
            "--out", str(result_path), "--receipt", str(receipt_path),
            "--repo-root", str(plan_repo),
            "--private-errors", str(BASE / "confirmation-analysis.private.jsonl"),
        ]
        ca_buf = io.StringIO()
        ca_rc = None
        with contextlib.redirect_stdout(ca_buf):
            ca_rc = CA.main(cli_args)
        result_sha = sha(result_path) if result_path.is_file() else None
        receipt_doc = rj(receipt_path) if receipt_path.is_file() else {}
        check("confirmation_analysis_receipt_created",
              ca_rc == 0 and result_path.is_file() and receipt_path.is_file() and
              receipt_doc.get("schema") == CA.RECEIPT_SCHEMA and
              receipt_doc.get("result_sha256") == result_sha and
              receipt_doc.get("roster_sha256") == roster["roster_sha256"] and
              receipt_doc.get("stage_plan_row", {}).get("id") == CA.PLAN_ROW_ID,
              {"rc": ca_rc, "receipt_schema": receipt_doc.get("schema"),
               "result_sha256": result_sha, "receipt_result_sha": receipt_doc.get("result_sha256"),
               "printed": ca_buf.getvalue().strip()[:300]})
        # publication-list normal path accepts the receipt-bound confirmation result
        pub_job = "fixture-pub-ok"
        pub_out = ROOT / "publication-list.json"
        pub_rc = None
        pub_err = None
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                pub_rc = job.cmd_publication_list(pub_job, None, result_path)
        except BaseException as exc:  # noqa: BLE001
            pub_err = f"{type(exc).__name__}: {exc}"
        pub_doc = rj(pub_out) if pub_out.is_file() else {}
        cat_rows = [e for e in pub_doc.get("entries", [])
                    if e.get("category") == "released-confirmation-analysis"]
        check("publication_list_accepts_bound_confirmation_result",
              pub_rc == 0 and len(cat_rows) == 1 and
              cat_rows[0].get("relative") == "confirmation-analysis.json" and
              cat_rows[0].get("sha256") == result_sha and
              "audit_records" not in json.dumps(pub_doc),
              {"rc": pub_rc, "err": pub_err, "category_rows": cat_rows})
        # negative: changed byte
        keep_result = result_path.read_bytes()
        result_path.write_bytes(keep_result[:-1] + b" ")
        neg_changed = None
        bad_out = ROOT / "pub-bad-changed.json"
        try:
            job.cmd_publication_list("fixture-pub-bad1", bad_out, result_path)
        except SystemExit as exc:
            neg_changed = str(exc)
        result_path.write_bytes(keep_result)
        check("publication_list_refuses_changed_result",
              neg_changed is not None and "not the verified blinded summary" in neg_changed and
              not bad_out.exists() and sha(result_path) == result_sha, neg_changed)
        # negative: copy of result at another path
        copy_path = ROOT / "confirmation-analysis-copy.json"
        copy_path.write_bytes(keep_result)
        neg_copy = None
        bad_out2 = ROOT / "pub-bad-copy.json"
        try:
            job.cmd_publication_list("fixture-pub-bad2", bad_out2, copy_path)
        except SystemExit as exc:
            neg_copy = str(exc)
        check("publication_list_refuses_result_copy",
              neg_copy is not None and "not the verified blinded summary" in neg_copy and
              not bad_out2.exists(), neg_copy)
        # negative: missing receipt
        receipt_keep = receipt_path.read_bytes()
        receipt_path.unlink()
        neg_missing = None
        bad_out3 = ROOT / "pub-bad-missing.json"
        try:
            job.cmd_publication_list("fixture-pub-bad3", bad_out3, result_path)
        except SystemExit as exc:
            neg_missing = str(exc)
        receipt_path.write_bytes(receipt_keep)
        check("publication_list_refuses_missing_receipt",
              neg_missing is not None and "not the verified blinded summary" in neg_missing and
              not bad_out3.exists(), neg_missing)

        # final root inventory snapshot
        wj(BASE / "fixture_checks.json", {
            "base": str(BASE), "checks": RESULT["checks"], "failures": RESULT["failures"],
            "final_root_entries": sorted(p.name for p in ROOT.iterdir()),
            "pair_compare_calls": compare_calls,
        })
        log(f"DONE failures={RESULT['failures']}")
        save_result()
        return 0 if not RESULT["failures"] else 1
    finally:
        try:
            sidecar.stop()
        except Exception as exc:  # noqa: BLE001
            log(f"sidecar stop warning: {exc!r}")


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException as exc:  # noqa: BLE001
        RESULT["failures"].append("fatal")
        RESULT["fatal"] = f"{type(exc).__name__}: {exc}"
        import traceback
        RESULT["traceback"] = traceback.format_exc()
        log(f"FATAL {RESULT['fatal']}")
        save_result()
        rc = 1
    raise SystemExit(rc)
