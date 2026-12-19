#!/usr/bin/env python3
"""Verify the compute/20261219-75 addendum 24 §4F stage-record packet (CPU only).

Checks the packet JSON, roster canonical digest/constraints, r4 receipt and
evidence hashes, budget/storage arithmetic, cleared extracts (<= 40 KB each),
and then writes verification.json, packet_hashes.json and SHA256SUMS.
No network, scheduler, GPU or data read is used.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
from decimal import Decimal, ROUND_FLOOR, localcontext
from pathlib import Path

PKT = Path(__file__).resolve().parent
SLOT = PKT.parents[1]  # repository root of the report-slot checkout
REPORTS = SLOT / "reports"

EXPECTED_ROSTER_FILE_SHA = "2ab820d9bbd846a47535c7bdec3bab3d7804b4cee3056cde211023140209b2d6"
EXPECTED_ROSTER_SHA = "d42d8af1891b8557dfaea86f18699563924c446c20738d59152839f3e883029c"
EXPECTED_R4_RESULT_SHA = "fa92b2c7ab0ac830319b820bf017e78987ad9c6d9196a3cd02cef7bb488c1105"
EXPECTED_R4_SUMS_SHA = "583b61631cf7e03b8fd4708ec40bbfd32759fb7bee28865aa357e4f36584978d"
EXPECTED_R4_REPORT_SHA = "d0408f08b3c3b0049c409791c6f51c047b5ab165a2caa0a3644c21923cd4778c"
TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
         "openml_ionosphere", "openml_sonar", "tabular_mlp")
ARMS = ("K", "P", "L", "X")
EXPECTED_C = 0.056427638043637596


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def main() -> int:
    checks = []

    def check(name: str, ok: bool, detail=None):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            raise AssertionError(f"{name}: {detail}")

    # 1. Parse all packet JSON
    json_files = sorted(PKT.glob("*.json"))
    docs = {}
    for p in json_files:
        docs[p.name] = json.loads(p.read_text())
    for name in ("pins.json", "roster.json", "roster_summary.json", "budget.json",
                 "storage_projection.json", "execution_plan.json", "PATH_BINDINGS.json",
                 "deployment_index.json"):
        check(f"exists:{name}", (PKT / name).is_file())
    pins = docs["pins.json"]
    roster = docs["roster.json"]
    summary = docs["roster_summary.json"]
    budget = docs["budget.json"]
    storage = docs["storage_projection.json"]
    execution = docs["execution_plan.json"]
    pathb = docs["PATH_BINDINGS.json"]
    deployment = docs["deployment_index.json"]

    # 2. Roster checks
    check("roster_file_sha", sha_file(PKT / "roster.json") == EXPECTED_ROSTER_FILE_SHA,
          sha_file(PKT / "roster.json"))
    body = {k: v for k, v in roster.items() if k != "roster_sha256"}
    recomputed = hashlib.sha256(canonical(body)).hexdigest()
    check("roster_canonical_sha", recomputed == EXPECTED_ROSTER_SHA == roster["roster_sha256"],
          recomputed)
    check("roster_n", roster["n"] == 364 and roster["starts_per_task"] == 52)
    check("roster_tasks", tuple(roster["tasks"]) == TASKS)
    check("roster_arms", tuple(roster["arms"]) == ARMS)
    check("roster_seed", roster["seed"] == 20261219)
    check("roster_blocks", roster["start_block"] == [11300001, 11300364] and
          roster["reserved_start_block"] == [11300001, 11300364] and
          roster["audit_block"] == [11400001, 11403640] and
          roster["reserved_audit_block"] == [11400001, 11403640] and
          roster["max_reserved_start_block"] == [11300001, 11300364] and
          roster["max_reserved_audit_block"] == [11400001, 11403640])
    starts = roster["starts"]
    check("roster_starts_len", len(starts) == 364)
    check("roster_start_contiguous", [r["start_seed"] for r in starts] == list(range(11300001, 11300365)))
    all_audits = []
    per_task = {t: [] for t in TASKS}
    for i, row in enumerate(starts):
        if row["order"] != i:
            check(f"row_order:{i}", False)
        task = TASKS[i // 52]
        if row["task"] != task or row["start_seed"] != 11300001 + i:
            check(f"row_task_seed:{i}", False, row)
        if row["campaign_id"] != f"{task}__s{row['start_seed']}":
            check(f"row_campaign_id:{i}", False, row["campaign_id"])
        aud = row["audit_seeds"]
        exp = list(range(11400001 + i * 10, 11400001 + i * 10 + 10))
        if aud != exp:
            check(f"row_audit_seeds:{i}", False, aud)
        all_audits.extend(aud)
        if tuple(row["arm_order"]) not in set(__import__("itertools").permutations(ARMS)):
            check(f"row_arm_perm:{i}", False, row["arm_order"])
        per_task[task].append(row)
    check("roster_audits_contiguous", all_audits == list(range(11400001, 11403641)))
    for task in TASKS:
        rows = per_task[task]
        check(f"task_count:{task}", len(rows) == 52)
        firsts = {a: sum(1 for r in rows if r["arm_order"][0] == a) for a in ARMS}
        check(f"task_first_arm_balanced:{task}", all(v == 13 for v in firsts.values()), firsts)
        perms = {}
        for r in rows:
            key = "".join(r["arm_order"])
            perms[key] = perms.get(key, 0) + 1
        check(f"task_perm_balanced:{task}", len(perms) == 24 and max(perms.values()) - min(perms.values()) <= 1)
    # §4A forbidden blocks disjoint
    forbidden = [(11000001, 11000056), (11200001, 11200560), (11100001, 11100427), (11200561, 11204830)]
    seeds = [r["start_seed"] for r in starts] + all_audits
    check("no_a4_block_overlap", not any(lo <= s <= hi for s in seeds for lo, hi in forbidden))
    # frozen formula
    with localcontext() as ctx:
        ctx.prec = 40
        raw = Decimal("260") / (Decimal("30.8") * Decimal(str(EXPECTED_C)))
        per_task_raw = int(raw.to_integral_value(rounding=ROUND_FLOOR))
    check("n_formula", per_task_raw == 149 and min(52, per_task_raw) * 7 == 364)
    check("roster_qualified_c", abs(roster["qualified_c_gpu_hours"] - EXPECTED_C) < 1e-18 and
          roster["n_formula"]["n"] == 364 and roster["n_formula"]["per_task"] == 52)
    check("roster_collision_summary", pins["frozen"]["collision_check"]["verdict"] == "PASS" and
          pins["frozen"]["collision_check"]["registries_checked"] == 110 and
          pins["frozen"]["collision_check"]["collisions"] == 0)

    # 3. Pins / qualification / model hashes
    check("pins_schema", pins["schema"] == "paperb_b4f_stage_pins_v1")
    check("pins_frozen", pins["frozen"]["n"] == 364 and pins["frozen"]["campaigns"] == 1456 and
          pins["frozen"]["audit_fits"] == 18200 and
          abs(pins["frozen"]["c_gpu_hours_per_campaign"] - EXPECTED_C) < 1e-18)
    q = pins["qualification"]
    check("qualification_pass", q["status"] == "PASS" and q["receipt"]["job_id"] == "760398.0")
    check("model_count", len(q["models"]) == 14 and all(len(v) == 64 for v in q["models"].values()))
    check("model_hash_count_deployment", deployment["models"]["total_files"] == 14)
    check("image_pin", q["image"] == "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949")
    check("llama_commit", q["llama_cpp_commit"] == "620d2225cc436ab0b001e3200e590e3b286ef9ab")
    check("bundle_pin", q["bundle_v3"]["sha256"] == "39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159")
    check("binary_pins", q["binaries"]["llama-server"] == "5ceec2eb60dce54a651d49361a076e5d3d051cf8fa87af8b0f4f801afb25185e" and
          q["binaries"]["libggml-cuda.so"] == "56bdbdc3bcfa109e57406af682c991ea4b1250d946a0ab95e6fc8135ac79859a")
    check("placement_pin", q["placement"]["host"] == "c03-001-175.gridka.de" and
          q["placement"]["gpu_model"] == "NVIDIA A100-PCIE-40GB")
    # verify the existing r4 evidence files in this checkout
    r4_dir = REPORTS / "20261219-75-addendum-23-r4-pass"
    check("r4_result_sha", sha_file(r4_dir / "receipt/result.json") == EXPECTED_R4_RESULT_SHA)
    check("r4_sums_sha", sha_file(r4_dir / "SHA256SUMS") == EXPECTED_R4_SUMS_SHA)
    check("r4_report_sha", sha_file(REPORTS / "20261219-75-addendum-23-r4-pass.md") == EXPECTED_R4_REPORT_SHA)
    result = json.loads((r4_dir / "receipt/result.json").read_text())
    check("r4_models_match_pins", result["hashes"] == q["models"])
    check("r4_fixture_pin", result["fixture_sha256"] == q["fixture_sha256"] ==
          "0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4")
    # verify r4 evidence SHA256SUMS entries for key files
    for line in (r4_dir / "SHA256SUMS").read_text().splitlines():
        if not line.strip():
            continue
        digest, rel = line.split(None, 1)
        rel = rel.lstrip("*")
        target = r4_dir / rel[2:] if rel.startswith("./") else r4_dir / rel
        if target.is_file() and target.name != "SHA256SUMS":
            if sha_file(target) != digest:
                check(f"r4_sums_entry:{rel}", False)
    check("r4_sums_verified", True)
    # r4 job file pins if rehearsal copies present
    r4job_dir = REPORTS / "20261219-75-addendum-23-rehearsal/r4_job_files"
    for fname, exp in q["job_files"].items():
        p = r4job_dir / fname
        if p.is_file():
            check(f"r4_job_file:{fname}", sha_file(p) == exp)
    # final code binding (Coordinator note ab21497f7; Local -74 addendum 4)
    FINAL_CODE_TIP = "2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670"
    FINAL_CODE_FILES = {
        "r1/c3/b4f_analysis.py": "206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f",
        "r1/c3/b4f_pins.py": "c4be83785f0a434975067eec3152e0c576b2aecfbcf3e15e58a3e9784b39eaf5",
        "r1/c3/b4f_roster.py": "f7e46017f8d90aa0e1f50af4254962813a38e8e72ad39a98979760d5db0d743c",
        "r1/tests/test_b4f.py": "b1e59623c6b3b22c9cac48660d959ae8b9362f972670c8f1563568e3f76a3b46",
    }
    cb = pins["code_binding"]
    check("code_binding_final", cb["status"] == "FINAL_LOCAL_74_ADDENDUM_4" and
          cb["record_revision"] == "2a" and
          cb["final_tip"] == FINAL_CODE_TIP and cb["current_commit"] == FINAL_CODE_TIP and
          cb["current_files"] == FINAL_CODE_FILES)
    check("code_binding_stage_inputs", cb["stage_inputs"] == {
        "commit": "3ea8b1fd5218919c7535ca8160012e5d63cd1491",
        "path": "reports/20261219-74-addendum-4-stage-binding/stage-inputs.json",
        "sha256": "0fe88fda77fa6d63f436f6d205678e2757b005853d154f98efa64bf655e02d58"})
    check("code_binding_main_publication", cb["main_publication"]["commit"] ==
          "a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a" and
          cb["main_publication"]["branch"] == "local-20261219-74-paperb-4f-implementation")
    check("code_binding_coordinator_note", cb["coordinator_note"] == {
        "commit": "ab21497f708c6c190418b1939afeee47c4adba5d",
        "path": "reports/20261219-4f-stage/COORDINATOR_NOTE.md",
        "sha256": "f191e797f46b3a7f3891dea841103a20471060e7f4221fea514b5417fe1c74c5"})
    check("guard_reuse_commit", cb["guard_reuse"]["source_commit"] == "85169a97a9852e04d2aa664090a1f9b15553cd92")
    check("guard_hashes", cb["guard_reuse"]["modules"]["r1/c3/d3c_budget.py"]["sha256"] ==
          "7e6d3b8a964b91502ae27b22d3863d7c9e05a58d5b525fc1343a44aba8f22a" and
          cb["guard_reuse"]["modules"]["r1/c3/d3c_audit_isolation.py"]["sha256"] ==
          "f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d")

    # 4. Budget arithmetic
    tm = result["timing"]["t_m_used_s"]
    ts = result["timing"]["t_s_used_s"]
    ws = result["timing"]["worker_s"]
    sp = result["timing"]["startup_proposer_isolated_s"]
    ss = result["timing"]["startup_sidecar_isolated_s"]
    c_service = (20 * tm + 3 * ts + ws) / 3600.0
    c_overhead = (274.0 + sp + ss) / (4 * 3600.0)
    check("c_recompute", abs(c_service + c_overhead - EXPECTED_C) < 1e-15)
    worst = (4 * 80 * tm + 12 * ts + 4 * ws + 274.0 + sp + ss) / 3600.0
    check("worst_start", abs(worst - budget["campaign_admission"]["measured_worst_case_unit_envelope_gpu_h"]) < 1e-12)
    check("admit_constants", budget["campaign_admission"]["U_max_gpu_h"] == 1.0 and
          budget["campaign_admission"]["R_gpu_h"] == 1.0 and
          abs(budget["campaign_admission"]["H_gpu_h"] - 60.0 / 3600.0) < 1e-15 and
          abs(budget["campaign_admission"]["admit_reserve_gpu_h"] - (2.0 + 60.0 / 3600.0)) < 1e-15)
    check("campaign_projection", abs(budget["frozen"]["campaign_projected_gpu_h"] - 1456 * EXPECTED_C) < 1e-9)
    tf = budget["campaign_admission"]["task_feasibility"]
    check("task_feasibility", tuple(tf) == TASKS and all(
        v["feasible_inside_U_max"] and v["central_unit_gpu_h"] <= 1.0 and
        v["measured_worst_case_envelope_gpu_h"] <= 1.0 and
        v["worst_case_bound_gpu_h"] <= 1.0 for v in tf.values()))
    check("caps", budget["caps"]["gpu_hours_campaigns"] == 260.0 and
          budget["caps"]["gpu_hours_refits"] == 2.0 and
          budget["caps"]["gpu_hours_engineering"] == 2.0 and
          budget["caps"]["audit_cpu_hours"] == 48.0)
    check("engineering_ledger", abs(budget["ledgers_at_record"]["engineering"]["spent_gpu_h"] - 0.84) < 1e-12 and
          budget["ledgers_at_record"]["engineering"]["closed_for_stage"] is True)
    check("audit_budget", budget["audit_admission"]["fits_total"] == 18200 and
          abs(budget["audit_admission"]["central_cpu_h"] - 18200 * 1.580525 / 3600.0) < 1e-9 and
          budget["audit_admission"]["cap_cpu_h"] == 48.0)

    # 5. Storage arithmetic
    cp_b, cp_e = 853754, 127
    ft, fb, fe = 2240, 19221276, 11972
    base_bytes = 1456 * cp_b + math.ceil(18200 * fb / ft)
    base_entries = 1456 * cp_e + math.ceil(18200 * fe / ft)
    att_bytes = 4 * cp_b + math.ceil(50 * fb / ft)
    att_entries = 4 * cp_e + math.ceil(50 * fe / ft)
    ret_bytes = 2 * 364 * att_bytes
    ret_entries = 2 * 364 * att_entries
    tot_bytes = base_bytes + ret_bytes
    tot_entries = base_entries + ret_entries
    margin = 5 * (1024 ** 3)
    check("storage_base", storage["base_projection"]["bytes"] == base_bytes and
          storage["base_projection"]["entries"] == base_entries)
    check("storage_attempt", storage["retained_partial_audits"]["attempt_worst_case"]["bytes"] == att_bytes and
          storage["retained_partial_audits"]["attempt_worst_case"]["entries"] == att_entries)
    check("storage_retained", storage["retained_partial_audits"]["retained_bytes_max"] == ret_bytes and
          storage["retained_partial_audits"]["retained_entries_max"] == ret_entries)
    check("storage_full", storage["full_projection"]["bytes"] == tot_bytes and
          storage["full_projection"]["entries"] == tot_entries and
          storage["full_projection"]["required_free_bytes"] == 2 * tot_bytes + margin and
          storage["full_projection"]["required_free_entries"] == 2 * tot_entries)

    # 6. Path bindings, deployment, execution
    check("path_schema", pathb["schema"] == "paperb_b4f_path_bindings/v1")
    check("path_isolation_key", pathb["isolation_key"] == ["admission_unit_id", "campaign_id", "attempt_id"])
    cgc = pathb["consumer_guard_calls"]
    check("path_consumer_binding", cgc["status"] == "BOUND_IN_LAUNCH_BINDING_46EB60432_PENDING_LOCAL_REVIEW" and
          cgc["guard_module"]["sha256"] == "f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d" and
          cgc["consumer_module"]["sha256"] == "758aa2b4ec50470b936cff7228f9bd4e6f679b9d05c335d85f69091d550e0121" and
          cgc["consumer_module"]["commit"] == "46eb604328dea08f111faba172193af966d1f3bd" and
          all(k in cgc["consumer_calls"] for k in ("search", "cache", "history/ledger", "audit/refit", "baseline_join")) and
          len(cgc["integration_tests"]) == 4)
    check("deployment_schema", deployment["schema"] == "paperb_b4f_deployment_index/v1")
    check("deployment_models", len(deployment["models"]["qwen_base"]["files"]) == 13 and
          deployment["models"]["qwen_base"]["file_count"] == 13)
    check("execution_granularity", execution["job_granularity"]["jobs_per_unit"] == 1 and
          execution["job_granularity"]["campaigns_per_job"] == 4 and
          execution["job_granularity"]["max_jobs"] == 364 and
          execution["job_granularity"]["max_retries"] == 0 and
          execution["job_granularity"]["attempts_per_unit"] == 1)
    check("execution_first_start", execution["first_start_checkpoint"]["start"] == starts[0]["campaign_id"] and
          execution["first_start_checkpoint"]["start_order"] == 0 and
          execution["first_start_checkpoint"]["arm_order"] == starts[0]["arm_order"])
    check("execution_publication_order", len(execution["publication_order"]) == 4 and
          "Science" in execution["publication_order"][2] and "Writer" in execution["publication_order"][3])

    # 7. Extracts
    extracts = {
        "pins": REPORTS / "20261219-4f-pins-extract.json",
        "deployment": REPORTS / "20261219-4f-deployment-index.json",
        "path": REPORTS / "20261219-4f-path-bindings.json",
    }
    for label, p in extracts.items():
        check(f"extract_exists:{label}", p.is_file())
        check(f"extract_size:{label}", p.stat().st_size <= 40000, p.stat().st_size)
    check("extract_deployment_byte_match", extracts["deployment"].read_bytes() == (PKT / "deployment_index.json").read_bytes())
    check("extract_path_byte_match", extracts["path"].read_bytes() == (PKT / "PATH_BINDINGS.json").read_bytes())
    pe = json.loads(extracts["pins"].read_text())
    check("extract_pins_models", len(pe["qualification_summary"]["models"]) == 14 and
          pe["frozen"]["n"] == 364)
    check("extract_pins_code_binding", pe["code_binding"]["status"] == "FINAL_LOCAL_74_ADDENDUM_4" and
          all(pe["code_binding"][k] == cb[k] for k in (
              "branch", "current_commit", "current_files", "final_tip", "status",
              "record_revision", "stage_inputs", "main_publication", "coordinator_note",
              "rebound_utc", "launch_binding", "guard_binding", "consumer_binding",
              "limits_binding", "worst_case_binding", "lease_release_measurement",
              "data_binding", "refit_binding", "job_binding")) and
          pe["code_binding"]["guard_reuse"] == "85169a97a9852e04d2aa664090a1f9b15553cd92")
    check("extract_pins_links", pe["path_bindings_file"] == "reports/20261219-4f-stage-record/PATH_BINDINGS.json" and
          pe["deployment_index_file"] == "reports/20261219-4f-stage-record/deployment_index.json")

    # 7b. Revision 2 checks (Science §4F stage REVISE items 1, 3 consumers, 5; Coordinator note rev 1 items 4, 6)
    LAUNCH_COMMIT = "46eb604328dea08f111faba172193af966d1f3bd"
    LAUNCH_FILES = {
        "r1/c3/b4f_guards.py": "3a609b24b9387e79091628865152835127aaaa6036f112d27aa022d7f90e5096",
        "r1/c3/b4f_runner.py": "59c27f394712095e2ceec764718dc8c80594c13dc1a329dd75f731d11ad48dc7",
        "r1/c3/b4f_consumers.py": "758aa2b4ec50470b936cff7228f9bd4e6f679b9d05c335d85f69091d550e0121",
        "r1/c3/d3c_audit_isolation.py": "f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d",
        "tools/b4f_job_wrapper.py": "9343ad3d73b300925539c24f0d0f8bdd546a89972b6072a9dda41bb5f5b47361",
        "tools/b4f_submit_deadman.py": "1e5b923f324a125efdc8f0986bd906a6e933ff2fda0707e63a34b111932b97e2",
        "r1/tests/test_b4f_launch_binding.py": "866c0ad696f552b3dfc875357a46d563718c411478553a56e7133e66d78dbc8d",
    }
    lb = cb["launch_binding"]
    check("code_binding_launch_binding", lb["branch"] == "compute-20261219-75-b4f-launch-binding" and
          lb["commit"] == LAUNCH_COMMIT and lb["files"] == LAUNCH_FILES and
          lb["status"] == "DRAFT_FOR_LOCAL_REVIEW_46EB60432")
    orig62 = "7e6d3b8a964b91502ae27b22d3863d7c9e05a58d5b525fc1343a44aba8f22a"
    corrected = "7e6d3b8a964b91502ae27b22dcc3863d7c9e05a58d5b525fc1343a44aba8f22a"
    gb = cb["guard_binding"]
    check("guard_digest_corrected", len(orig62) == 62 and len(corrected) == 64 and
          gb["original_record_value_62hex"] == orig62 and
          gb["budget_guard_corrected_sha256"] == corrected and
          len(budget["guards"]["budget_module_sha256"]) == 64 and
          budget["guards"]["budget_module_sha256"] == corrected and
          budget["guards"]["original_record_value_62hex"] == orig62 and
          gb["b4f_guard_sha256"] == LAUNCH_FILES["r1/c3/b4f_guards.py"] and
          gb["d3c_isolation_sha256"] == LAUNCH_FILES["r1/c3/d3c_audit_isolation.py"])
    # Worst-case per-start bound recomputed from the r4 receipt's worst measured steady call.
    t_m_worst = max(v for arr in result["timing"]["manager"]["steady_seconds_by_mode"].values() for v in arr)
    t_s_worst = max(v for arr in result["timing"]["sidecar"]["steady_seconds_by_mode"].values() for v in arr)
    worker_s = result["timing"]["worker_s"]
    staging_s = 274.0
    startup_s = result["timing"]["startup_proposer_isolated_s"] + result["timing"]["startup_sidecar_isolated_s"]
    wc_unit_s = 4 * (80 * t_m_worst + worker_s + 80 * t_s_worst) + staging_s + startup_s
    wc_unit_gpu_h = wc_unit_s / 3600.0
    wc_all_gpu_h = 364 * wc_unit_gpu_h
    wcp = cb["worst_case_binding"]
    check("worst_case_bound", abs(wcp["t_m_worst_s"] - t_m_worst) < 1e-15 and
          abs(wcp["t_s_worst_s"] - t_s_worst) < 1e-15 and
          abs(wcp["worst_case_unit_s"] - wc_unit_s) < 1e-9 and
          abs(wcp["worst_case_unit_gpu_h"] - wc_unit_gpu_h) < 1e-12 and
          abs(budget["campaign_admission"]["worst_case_unit_bound_gpu_h"] - wc_unit_gpu_h) < 1e-12 and
          abs(budget["campaign_admission"]["worst_case_all_364_gpu_h"] - wc_all_gpu_h) < 1e-6 and
          wc_unit_gpu_h < 1.0 and wc_all_gpu_h < 260.0 and
          budget["campaign_admission"]["per_campaign_caps"] == {"manager_calls": 80, "runs": 20, "forecasts": 80} and
          all(abs(v["worst_case_bound_gpu_h"] - wc_unit_gpu_h) < 1e-12 for v in tf.values()))
    el = budget["enforced_limits"]
    check("enforced_limits", el["refits"]["cap_gpu_h"] == 2.0 and el["refits"]["attempts_per_id"] == 1 and
          el["audits"]["cap_cpu_h"] == 48.0 and el["audits"]["fits_per_start"] == 50 and
          el["audits"]["fits_total"] == 18200 and
          abs(el["audits"]["fit_ceiling_s"] - 9.213626373626374) < 1e-12 and
          abs(el["audits"]["unit_ceiling_s"] - 50 * 9.213626373626374) < 1e-9 and
          el["campaigns"]["manager_calls"] == 80 and el["campaigns"]["runs"] == 20 and
          el["campaigns"]["forecasts_per_campaign_cap"] == 80 and
          cb["limits_binding"]["refit_cap_gpu_h"] == 2.0 and
          cb["limits_binding"]["audit_cap_cpu_h"] == 48.0)
    lr = cb["lease_release_measurement"]
    ev_dir = REPORTS / "20261219-75-addendum-26-revision2/evidence"
    check("lease_release_measurement", lr["job_id"] == "760399.0" and
          lr["host"] == "c03-001-110.gridka.de" and lr["kind"].startswith("htcondor trivial CPU-only") and
          abs(lr["condor_rm_to_free_s"] - 0.8037528991699219) < 1e-12 and
          lr["condor_rm_to_free_s"] <= 55.0 and lr["detection_latency_s"] == 5.0 and
          lr["release_after_detection_bound_s"] == 55.0 and lr["reserved_H_s"] == 60.0 and
          lr["within_H"] is True and
          abs(budget["interruption_and_release"]["condor_rm_to_free_measured_s"] - 0.8037528991699219) < 1e-12 and
          all((REPORTS / rel).is_file() for rel in (
              "20261219-75-addendum-26-revision2/evidence/cpu-release-measure.json",
              "20261219-75-addendum-26-revision2/evidence/job.760399.0.log",
              "20261219-75-addendum-26-revision2/evidence/job.jdl",
              "20261219-75-addendum-26-revision2/evidence/condor_history.txt")))
    spj = docs["storage_projection.json"]
    check("storage_copy_binding", "copy_volumes" in spj and
          "copy_host" in spj["pre_attempt_space_check"]["copy_volume_check"] and
          "output volume and its copy volume" in spj["copy_volumes"]["rule"] and
          "copy_host" in budget["storage_copy_binding"]["guard"])
    exe = docs["execution_plan.json"]
    check("checkpoint_revision2", exe["first_start_checkpoint"]["scope"].endswith("NO audit fit at the checkpoint") and
          "no audit" in exe["first_start_checkpoint"]["scope"].lower() and
          len(exe["per_start_order"]) == 5 and "sealed" in exe["per_start_order"][1].lower() and
          len(exe["during_run_reads"]) >= 5 and len(exe["forbidden_reads_until_all_terminal"]) >= 3 and
          "zero-exposure" in exe["recovery"]["rule"] and exe["recovery"]["max_recovery_per_start"] == 1 and
          exe["recovery"]["max_first_attempt_jobs"] == 364 and
          exe["evidence_preservation"]["htcondor"]["when_to_transfer_output"] == "ON_EXIT_OR_EVICT" and
          exe["evidence_preservation"]["htcondor"]["transfer_output_files"].startswith("single fresh"))
    check("extract_pins_revision2", pe["code_binding"]["guard_binding"]["budget_guard_corrected_sha256"] == corrected and
          pe["code_binding"]["launch_binding"]["commit"] == LAUNCH_COMMIT and
          pe["code_binding"]["lease_release_measurement"]["job_id"] == "760399.0")

    # 8. Fixed excerpts
    check("runbook_excerpt_sha", sha_file(PKT / "RUNBOOK_4F_EXCERPT.md") ==
          "27fe13335ffb2b806d6d7b0a21be824e160c8ccd3ded65ff275761dd0e9585e9")
    check("ruling_sha", sha_file(PKT / "B4F_DESIGN_V2_SCIENCE_RULING.md") ==
          "f2d04436a02da303e6f665fa557c6fc4045dc91364a731fa9759cb2feb2ffccc")
    check("stage_record_exists", (PKT / "B4F_STAGE_RECORD_20261219.md").is_file())

    # 9. Write verification.json, packet_hashes.json, SHA256SUMS
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verification = {
        "schema": "paperb_b4f_packet_verification/v1",
        "ok": True,
        "verified_utc": now,
        "checks_passed": len(checks),
        "checks": checks,
        "roster": {"roster_sha256": EXPECTED_ROSTER_SHA, "file_sha256": EXPECTED_ROSTER_FILE_SHA,
                   "n": 364, "starts_per_task": 52, "collisions": 0, "registries_checked": 110},
        "budget": {"c": EXPECTED_C, "n": 364, "campaigns": 1456, "campaign_projected_gpu_h": 1456 * EXPECTED_C,
                   "U_max_gpu_h": 1.0, "R_gpu_h": 1.0, "H_gpu_h": 60.0 / 3600.0,
                   "admit_reserve_gpu_h": 2.0 + 60.0 / 3600.0, "worst_start_envelope_gpu_h": worst},
        "storage": {"base_bytes": base_bytes, "base_entries": base_entries,
                    "attempt_worst_case_bytes": att_bytes, "attempt_worst_case_entries": att_entries,
                    "retained_bytes_max": ret_bytes, "retained_entries_max": ret_entries,
                    "total_bytes": tot_bytes, "total_entries": tot_entries,
                    "required_free_bytes": 2 * tot_bytes + margin},
        "code_binding": {"branch": cb["branch"], "final_tip": cb["final_tip"],
                         "current_files": cb["current_files"], "status": cb["status"],
                         "record_revision": cb["record_revision"],
                         "stage_inputs": cb["stage_inputs"],
                         "main_publication": cb["main_publication"],
                         "coordinator_note": cb["coordinator_note"],
                         "guard_reuse_source_commit": cb["guard_reuse"]["source_commit"],
                         "rebound_utc": cb["rebound_utc"]},
        "extracts": {label: {"path": str(p.relative_to(SLOT)), "bytes": p.stat().st_size,
                             "sha256": sha_file(p)} for label, p in extracts.items()},
        "note": "Independent of Local's roster builder; the roster collision scan itself was run once with Local -74's b4f_roster at 961b5d8ef and is recorded in roster_summary/pins. Revision 2a rebinds Local -74 code 2e8b31cd5/main a4c3262c6 and launch binding 46eb60432, reconciles the one canonical d3c_audit_isolation.py f7468b4f across the §4F and D.3c branches (with the pre-action final_outcome guard; 15 §4F and 57 D.3c affected tests), corrects the 62-hex budget guard digest to the 64-hex rev4 hash (original preserved), binds consumer isolation, enforced limits, worst-case bound, storage copies and the TOpAS condor_rm-to-free measurement; Science ACCEPT + PLAN and Local review remain required.",
    }
    (PKT / "verification.json").write_text(json.dumps(verification, sort_keys=True, indent=1, allow_nan=False) + "\n")

    # packet_hashes.json: all packet regular files except itself and SHA256SUMS
    files = sorted(p for p in PKT.iterdir() if p.is_file() and p.name not in ("packet_hashes.json", "SHA256SUMS"))
    packet_hashes = {
        "schema": "paperb_b4f_packet_hashes/v1",
        "generated_utc": now,
        "files": {p.name: sha_file(p) for p in files},
    }
    (PKT / "packet_hashes.json").write_text(json.dumps(packet_hashes, sort_keys=True, indent=1, allow_nan=False) + "\n")

    # SHA256SUMS: all packet regular files except SHA256SUMS itself
    sum_files = sorted(p for p in PKT.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    lines = [f"{sha_file(p)}  {p.name}\n" for p in sum_files]
    (PKT / "SHA256SUMS").write_text("".join(lines))

    print(json.dumps({"ok": True, "checks_passed": len(checks),
                      "files": len(sum_files), "packet_hashes_sha256": sha_file(PKT / "packet_hashes.json"),
                      "sha256sums_sha256": sha_file(PKT / "SHA256SUMS"),
                      "verification_sha256": sha_file(PKT / "verification.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
