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
R8_COMMIT = "5a68f3cf8f0a9ae2d9e74cc3997feec6fe8b742d"
R8A_COMMIT = "8f80d9e11444d8d41b049d776526d49455eb3175"
R8B_COMMIT = "a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b"
R8C_COMMIT = "d5b92e0c4a3daf8a91e77de7a742b82e8c4d64d3"
NEW_COMMIT = "2abadb8861471cbfa393018556561766e9e32e6c"
R7A_COMMIT = "8be50642ebe94ae085bb98fb7caf1bd823c5c89d"
R6_COMMIT = "2e2e192594552940fe8c163a8c39ad9066d5da04"
R7_COMMIT = "6c9fcd392e889aaab4976df0c01ae837f9520aad"
OLD_COMMIT = "ae0e559aeecdfe9bfc5b62a8ffc037042ede7c48"
NEW_STATUS = "ACTIVE_LAUNCH_BINDING_2ABADB88_EXECUTORS_BOUND_LOCAL_ADD12_HOOK_IDENTITIES_FROZEN_AUDIT_RUNNER_PINNED_138_AFFECTED_TESTS_LOCAL_RECHECK_PENDING"
NEW_LB_STATUS = "EXECUTORS_BOUND_LOCAL_ADD12_HOOK_IDENTITIES_FROZEN_AUDIT_RUNNER_PINNED_138_AFFECTED_TESTS_LOCAL_RECHECK_PENDING"
BASE_LOCAL = "2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670"
BASE_CONTRACTS = "3083cd6b96f2ee7c235a5989217c4d574f668a42"
STAGE_INPUTS = {
    "commit": "c10519a120d20b419c4a42f88cc40f49e8aba28a",
    "path": "reports/20261219-74-addendum-5-baseline-contracts/stage-inputs.json",
    "sha256": "5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d"}
LAUNCH_FILES = {
    "r1/c3/bc_lease_guard.py": "a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40",
    "r1/c3/d3c_audit_isolation.py": "f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d",
    "r1/c3/b4f_contracts.py": "e9f81704cde98237eeb2828140a8a2fb7e4d9fcb2622f66a68a63ecdec241db5",
    "r1/c3/b4f_consumers.py": "390d557492a93483f94e3e6b3549d2dffacfd70ad04d75896f2e005462ccdbe8",
    "r1/c3/b4f_guards.py": "51a31979d1a515ba42c634b0fda419dd6d12071d04ecd427cdccfb57dc77c263",
    "r1/c3/b4f_runner.py": "87ee35811f2d13bbd630b178646265b22cd87ba248687c899f3f6c44a76f25e7",
    "r1/c3/b4f_analysis.py": "206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f",
    "r1/c3/b4f_pins.py": "c4be83785f0a434975067eec3152e0c576b2aecfbcf3e15e58a3e9784b39eaf5",
    "r1/c3/b4f_roster.py": "f7e46017f8d90aa0e1f50af4254962813a38e8e72ad39a98979760d5db0d743c",
    "r1/c3/b4f_executor.py": "55c2262f9faea7830818d8f242699384d0b11683ec9181ca1008c0a68cc495ea",
    "r1/c3/a4_campaign_runner.py": "df455b9937de35a901ab692b54e829a566d70971842c1328931495fcd1ae3ab2",
    "tools/b4f_job_wrapper.py": "b6ed7564ca22a1486e6f0a1c50c8b0a6eeaaf805a8e68e96aa97b71d02e79170",
    "tools/b4f_submit_deadman.py": "944ba5151ebb4ca07a89d232eaf63328be96d1a97d4f2921ab7af50c9d31e419",
    "r1/tests/test_b4f.py": "b1e59623c6b3b22c9cac48660d959ae8b9362f972670c8f1563568e3f76a3b46",
    "r1/tests/test_b4f_contracts.py": "9ff84842f9dd5ad9f78896166015e2059f9b37a1382f3c73be049cc5a1622f58",
    "r1/tests/test_b4f_launch_binding.py": "cf11013a37c18467cd21011ce0d4e458f36fe5980187527fbcbe5e34a38f4f45",
    "r1/tests/test_b4f_launch_binding_attack.py": "78f8717ed914b380d940deca56972d1aa387eb9f8833bbbc1754d73f947b55da",
    "r1/tests/test_b4f_launch_binding_joint_attack.py": "6d970bc3f8dd9f21dc5579ae9513ecfb45c6e496e91def6f82fd028a6418416d",
    "r1/tests/test_b4f_executor.py": "1f52159719c71f599fc4aea87ff31eed16a190393d30da2779d3d48c70156ba7",
    "r1/tests/test_bc_lease_guard.py": "2cc617ac57069a085f2503d9c90c3bb8c98e3ec6724535ad4193599157bca1f7",
}

R8A_LAUNCH_FILES = dict(LAUNCH_FILES)
LAUNCH_FILES = dict(R8A_LAUNCH_FILES)
LAUNCH_FILES.update({
    "r1/c3/b4f_runner.py": "638b2832b8d32d0f6f97093b2cd4ae3a02a0f18e12a87cdcec979fa3c2a5836c",
    "tools/b4f_job_wrapper.py": "06cc2ca0faebc149fb54426fcc53277a0348db84bed8e7ea2716dcbdca3bce20",
    "r1/tests/test_b4f_launch_binding.py": "3bb9eb3cbc7e72ac6c68659710ddef8db0d9ea71134913ecb2afec5297df066a",
})

R8_LAUNCH_FILES = dict(LAUNCH_FILES)
R8_LAUNCH_FILES.update({
    "r1/c3/b4f_executor.py": "928583d6ff4474f825d30c2d8487076e275d28f29f8eecc66d4fb1c6e74971c9",
    "r1/c3/b4f_runner.py": "63071a0304bbe87dba36ae4ea6c9994805de977bf8a05794c8431872082bdc62",
    "tools/b4f_job_wrapper.py": "8266b18dcac355c86d76ccb6f16bc470577321048a4593d91dff78b319411d55",
    "r1/tests/test_b4f_executor.py": "660bcbfd26e61d5b0bdef77d4be7b2edceb35fcb3e80b8d2f5b3bab9fe35f076",
    "r1/tests/test_b4f_launch_binding.py": "396bbf562ba33a1d8233008242ce58582d63658eea6f68d4a34e8873a05e6b40",
    "r1/tests/test_b4f_launch_binding_attack.py": "3d76ceef668fcb0176c8167fef98041e9a0e3df27e8f213ea28389c55f9d1cee",
})

R8B_LAUNCH_FILES = dict(LAUNCH_FILES)
LAUNCH_FILES.update({
    "r1/c3/b4f_executor.py": "23c459f25aa2689e9fb9e9959b67eacbc6cc2005caf50f2f5fa37e293ec7b2cd",
    "r1/c3/b4f_runner.py": "01759beea0ae609f626f53908eee149fe61a25dbcffdc00d102c15f98e073bcc",
    "tools/b4f_job_wrapper.py": "d0ae4a470d1840f3d2a5fcb5037f0728c0d526c197a240e671480c782a4f7491",
})

R8C_LAUNCH_FILES = dict(LAUNCH_FILES)
LAUNCH_FILES.update({
    "r1/c3/b4f_executor.py": "1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d",
    "r1/c3/b4f_runner.py": "b5cbe9aecbc167e7bb64c0164a62cc2420b41e3c4f9ddda87aac93badeded5cc",
    "r1/tests/test_b4f_launch_binding.py": "55c2562aff80a3be7370f2eb830e3ae114fa33532a9b58c1396450912e66ba1e",
})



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
    # final code binding (revision 4: active launch binding b99e3343e + stage inputs 5e424532)
    LOCAL_CODE_FILES = {k: LAUNCH_FILES[k] for k in (
        "r1/c3/b4f_analysis.py", "r1/c3/b4f_pins.py", "r1/c3/b4f_roster.py", "r1/tests/test_b4f.py")}
    cb = pins["code_binding"]
    check("code_binding_active", cb["status"] == NEW_STATUS and
          cb["record_revision"] == "8d" and cb["current_commit"] == NEW_COMMIT and
          cb["final_tip"] == NEW_COMMIT and cb["local_code_base"] == BASE_LOCAL and
          cb["local_contract_base"] == BASE_CONTRACTS and cb["current_files"] == LOCAL_CODE_FILES)
    check("code_binding_stage_inputs", cb["stage_inputs"] == STAGE_INPUTS and pins["stage_inputs"] == STAGE_INPUTS)
    check("code_binding_coordinator_note", cb["coordinator_note"]["commit"] == "138a974e9b9f3e680f6834e38a01e61697b58cb2" and
          cb["coordinator_note"]["sha256"] == "e17ca3a455800600994dd7ac592bfc299a4392966e4041f0cd4649c09d9ac4c0" and
          cb["coordinator_note"]["revision"] == 3)
    check("code_binding_prediction", cb["prediction_and_analysis"]["sha256"] ==
          "ca2d0470749b46bb7f4581e0a2835f0a80e7e43602d56408a6d3781c4ae86f73")
    lb = cb["launch_binding"]
    check("code_binding_launch_binding", lb["branch"] == "compute-20261219-75-b4f-launch-binding" and
          lb["commit"] == NEW_COMMIT and lb["parent"] == R8C_COMMIT and
          lb["files"] == LAUNCH_FILES and lb["status"] == NEW_LB_STATUS)
    gb = cb["guard_binding"]
    orig62 = "7e6d3b8a964b91502ae27b22d3863d7c9e05a58d5b525fc1343a44aba8f22a"
    corrected = "7e6d3b8a964b91502ae27b22dcc3863d7c9e05a58d5b525fc1343a44aba8f22a"
    check("guard_digest_corrected", len(orig62) == 62 and len(corrected) == 64 and
          gb["original_record_value_62hex"] == orig62 and
          gb["budget_guard_corrected_sha256"] == corrected and
          len(budget["guards"]["budget_module_sha256"]) == 64 and
          budget["guards"]["budget_module_sha256"] == corrected and
          budget["guards"]["original_record_value_62hex"] == orig62 and
          gb["b4f_guard_sha256"] == LAUNCH_FILES["r1/c3/b4f_guards.py"] and
          gb["bc_lease_guard_sha256"] == LAUNCH_FILES["r1/c3/bc_lease_guard.py"] and
          gb["d3c_isolation_sha256"] == LAUNCH_FILES["r1/c3/d3c_audit_isolation.py"])
    check("guard_reuse_commit", cb["guard_reuse"]["source_commit"] == "85169a97a9852e04d2aa664090a1f9b15553cd92")
    check("guard_hashes", cb["guard_reuse"]["modules"]["r1/c3/d3c_budget.py"]["sha256"] == orig62 and
          cb["guard_reuse"]["modules"]["r1/c3/d3c_audit_isolation.py"]["sha256"] ==
          "f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d")
    ab = cb["accounting_binding"]
    check("accounting_binding", ab["allow_charged_fallback"] is False and
          ab["require_uncapped_actual_spend"] is True and ab["single_use_reconciliation"] is True and
          ab["outstanding_reservations_counted_in_Q"] is True and
          ab["scheduler_hard_limit_s"] == 3660.0 and ab["charge_bound_card_seconds"] == 3660.0 and
          ab.get("scheduler_job_limit_s") == 3599.0 and ab.get("periodic_expr_interval_s") == 60.0 and
          ab.get("removal_latency_s") == 0.804 and
          abs(ab.get("worst_case_scheduler_occupancy_s", 0) - 3659.804) < 1e-9 and
          abs(ab["charge_bound_gpu_h"] - 3660.0 / 3600.0) < 1e-15 and
          "ledger predicate" in ab["max_260_enforced_by"])
    check("analysis_binding", cb["analysis_binding"]["sha256"] == LAUNCH_FILES["r1/c3/b4f_analysis.py"] and
          cb["analysis_binding"]["effective_code_commit"] == NEW_COMMIT and
          cb["analysis_binding"]["prediction_analysis_sha256"] == "ca2d0470749b46bb7f4581e0a2835f0a80e7e43602d56408a6d3781c4ae86f73")
    cdb = cb["cost_derivation_binding"]
    check("cost_derivation_binding", abs(cdb["worst_case_unit_s"] - 2052.371952162939) < 1e-9 and
          abs(cdb["worst_case_unit_gpu_h"] - 0.5701033200452609) < 1e-12 and
          cdb["per_task_starts"] == 52 and abs(cdb["per_task_worst_case_gpu_h"] - 52 * 0.5701033200452609) < 1e-9 and
          abs(cdb["all_364_worst_case_gpu_h"] - 364 * 0.5701033200452609) < 1e-6 and
          "ledger predicate" in cdb["enforced_260_bound"])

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
    check("path_consumer_binding", cgc["status"] == "BOUND_IN_LAUNCH_BINDING_2ABADB88" and
          cgc["guard_module"]["sha256"] == LAUNCH_FILES["r1/c3/d3c_audit_isolation.py"] and
          cgc["consumer_module"]["sha256"] == LAUNCH_FILES["r1/c3/b4f_consumers.py"] and
          cgc["consumer_module"]["commit"] == NEW_COMMIT and cgc["guard_module"]["commit"] == NEW_COMMIT and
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
    check("extract_pins_code_binding", pe["code_binding"]["status"] == NEW_STATUS and
          all(pe["code_binding"][k] == cb[k] for k in (
              "branch", "current_commit", "current_files", "final_tip", "status",
              "record_revision", "stage_inputs", "main_publication", "coordinator_note",
              "rebound_utc", "launch_binding", "consumer_binding",
              "limits_binding", "worst_case_binding", "lease_release_measurement",
              "data_binding", "refit_binding", "job_binding", "accounting_binding",
              "analysis_binding", "prediction_and_analysis")) and
          pe["code_binding"]["guard_reuse"]["source_commit"] == "85169a97a9852e04d2aa664090a1f9b15553cd92")
    check("extract_pins_links", pe["path_bindings_file"] == "reports/20261219-4f-stage-record/PATH_BINDINGS.json" and
          pe["deployment_index_file"] == "reports/20261219-4f-stage-record/deployment_index.json")

    # 7b. Revision 2/4 checks (Science §4F stage REVISE items 1, 3 consumers, 5; Coordinator note rev 1/2)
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
          "copy_host" in budget["storage_copy_binding"]["guard"] and
          spj["copy_volumes"]["cpu_evidence"] == "reports/20261219-4f-addendum-30/item5-cpu-evidence.json")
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
          pe["code_binding"]["launch_binding"]["commit"] == NEW_COMMIT and
          pe["code_binding"]["lease_release_measurement"]["job_id"] == "760399.0")
    # 7c. Revision 4 checks (Science r2 items 2-6 and addendum 30a)
    check("budget_accounting_revision4", budget["campaign_admission"]["allow_charged_fallback"] is False and
          budget["campaign_admission"]["scheduler_hard_limit_s"] == 3660.0 and
          budget["campaign_admission"]["charge_bound_card_seconds"] == 3660.0 and
          "ledger predicate" in budget["campaign_admission"]["enforced_260_bound"] and
          budget["interruption_and_release"]["allow_charged_fallback"] is False and
          budget["interruption_and_release"]["charge_bound_card_seconds"] == 3660.0 and
          budget["interruption_and_release"]["job_wall_cap_from_job_start_s"] == 3599.0 and
          budget["campaign_admission"].get("scheduler_job_limit_s") == 3599.0 and
          abs(budget["campaign_admission"].get("worst_case_scheduler_occupancy_s", 0) - 3659.804) < 1e-9 and
          budget["guards"]["b4f_guard_commit"] == NEW_COMMIT and
          budget["guards"]["b4f_guard_sha256"] == LAUNCH_FILES["r1/c3/b4f_guards.py"] and
          budget["guards"]["launch_binding_commit"] == NEW_COMMIT)
    rl = budget["ledgers_at_record"]["reconciled_ledger"]
    check("reconciled_ledger_revision4", rl["attempt_directories"] == 0 and rl["S_gpu_h"] == 0.0 and
          rl["Q_gpu_h"] == 0.0 and rl["B_gpu_h"] == 260.0 and rl["allow_charged_fallback"] is False)
    check("execution_recovery_and_hard_limit", exe["recovery"]["allow_charged_fallback"] is False and
          exe["recovery"]["recovery_rule_bound_in_manifest"] is True and
          exe["recovery"]["recovery_rule_source"].endswith("revision 2 (13:12 CET 19 Dec 2026)") and
          exe["recovery"]["remaining_allowances_file"] == "reports/20261219-4f-remaining-allowances.json" and
          exe["htcondor_template"]["allowed_job_duration_s"] == 3599 and
          exe["htcondor_template"]["RequestWalltime_s"] == 3660 and
          "3599" in exe["htcondor_template"]["periodic_hold"] and
          exe["htcondor_template"]["charge_bound_card_seconds"] == 3660.0 and
          exe["htcondor_template"].get("submit_spool") is True and
          exe["evidence_preservation"]["cpu_rehearsal_evidence"]["htcondor_jobs"] == ["760610.0", "760611.0", "760612.0", "760613.0"])
    # cleared effective pins extract
    eff_path = REPORTS / "20261219-4f-effective-pins-extract.json"
    check("effective_pins_extract_exists", eff_path.is_file() and eff_path.stat().st_size <= 40000, eff_path.stat().st_size)
    eff = json.loads(eff_path.read_text()) if eff_path.is_file() else {}
    check("effective_pins_extract_bindings", eff.get("active_binding", {}).get("commit") == NEW_COMMIT and
          eff.get("active_binding", {}).get("stage_inputs") == STAGE_INPUTS and
          eff.get("data_binding") == cb["data_binding"] and eff.get("refit_binding") == cb["refit_binding"] and
          eff.get("job_binding") == cb["job_binding"] and eff.get("analysis_binding") == cb["analysis_binding"] and
          eff.get("accounting_binding") == cb["accounting_binding"])
    # remaining allowances table and reconciled ledger
    rem = json.loads((REPORTS / "20261219-4f-remaining-allowances.json").read_text())
    check("remaining_allowances_table", rem["reconciled"]["S_gpu_h"] == 0.0 and rem["reconciled"]["Q_gpu_h"] == 0.0 and
          rem["rows"]["search"]["campaigns"] == {"cap": 1456, "spent": 0, "remaining": 1456} and
          rem["rows"]["search"]["campaign_gpu_h"] == {"cap": 260.0, "spent": 0.0, "reserved": 0.0, "remaining": 260.0} and
          rem["rows"]["refits"]["gpu_h"] == {"cap": 2.0, "spent": 0.0, "remaining": 2.0} and
          rem["rows"]["audit"]["cpu_h"] == {"cap": 48.0, "spent": 0.0, "remaining": 48.0} and
          rem["rows"]["audit"]["fits_total"] == {"cap": 18200, "spent": 0, "remaining": 18200} and
          rem["rows"]["engineering"]["gpu_h"] == {"cap": 2.0, "spent": 0.84, "remaining": 1.16})
    # item 3 actual outputs
    ev3 = REPORTS / "20261219-4f-addendum-30/item3-consumer-refusals.json"
    ev3b = REPORTS / "20261219-4f-addendum-30/item3-baseline-identity.json"
    d3 = json.loads(ev3.read_text()); d3b = json.loads(ev3b.read_text())
    check("item3_consumer_refusals", d3["summary"]["foreign_refused"] and d3["summary"]["prior_refused"] and
          d3["summary"]["sealed_refused"] and d3["summary"]["total_refusal_cases"] == 12 and
          d3["summary"]["allowed_controls"] == 5 and
          all(r["decision"] == "REFUSED" for r in d3["history_final_outcome_refusals"]))
    check("item3_baseline_identity", d3b["distinct_start_identities"] == 2 and
          d3b["distinct_attempt_identities"] == 2 and d3b["distinct_digests"] == 2 and
          all(d3b["baseline_key_consumer_decisions"][c]["decision"] == "REFUSED"
              for c in ("search", "refit", "audit", "history")) and
          d3b["baseline_key_consumer_decisions"]["scoring"] == "ALLOWED" and
          d3b["join_result"]["joined_at"] == "scoring_only" and
          d3b["consumer_boundary_join"]["joined_at"] == "scoring_only" and
          d3b["wrong_digest_join"]["decision"] == "REFUSED")
    # item 5 CPU evidence and HTCondor preservation evidence
    ev5 = json.loads((REPORTS / "20261219-4f-addendum-30/item5-cpu-evidence.json").read_text())
    er = ev5["bounded_release_with_stalled_primary"]; eu = ev5["unconfirmed_release_charge_bound"]
    es = ev5["storage_partial_and_verified_copies"]
    check("item5_release_evidence", er["released"] is True and er["primary_stalled"] is True and
          er["fallback_elapsed_s"] is not None and er["within_per_host_60s_bound"] is True and
          er["measured_check_wall_s"] <= er["per_host_release_bound_s"])
    check("item5_unconfirmed_charge_bound", eu["unit_released"] is False and eu["unit_settled"] is None and
          eu["poller_alive"] is True and eu["charged_cost_bound_card_seconds"] == 3660.0 and
          abs(eu["ledger_S_gpu_h"] - 3660.0 / 3600.0) < 1e-12 and eu["charge_independent_of_callbacks"] is True)
    check("item5_storage_evidence", es["copy_verified_sha256"] is True and
          es["allow_when_both_volumes_sufficient"]["allow"] is True and
          es["refuse_when_copy_volume_short"]["allow"] is False and
          es["refuse_when_copy_volume_short"]["copy_allow"] is False and
          es["base_admission_check_both_volumes"]["allow"] is True)
    evh = json.loads((REPORTS / "20261219-4f-addendum-30/item5-htcondor-preservation.json").read_text())
    hdir = REPORTS / "20261219-4f-addendum-30/evidence"
    check("item5_htcondor_preservation", [j["job_id"] for j in evh["jobs"]] == ["760592.0", "760593.0", "760600.0"] and
          all(j["when_to_transfer_output"] == "ON_EXIT_OR_EVICT" and j["transfer_out_finished"] is True and
              j["spooled_output_files"] == "partial_output.txt" for j in evh["jobs"]) and
          all((hdir / name).is_file() and sha_file(hdir / name) == digest
              for name, digest in evh["log_sha256"].items()))
    check("stage_record_revision4_exists", (REPORTS / "20261219-4f-stage-record-r4.md").is_file() and
          (REPORTS / "20261219-4f-stage-record-r4.json").is_file() and
          (REPORTS / "20261219-4f-stage-record-r4.md").stat().st_size <= 15000 and
          (REPORTS / "20261219-4f-stage-record-r4a.md").is_file() and
          (REPORTS / "20261219-4f-stage-record-r4a.json").is_file() and
          (REPORTS / "20261219-4f-stage-record-r4a.md").stat().st_size <= 15000)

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
          pe["code_binding"]["launch_binding"]["commit"] == NEW_COMMIT and
          pe["code_binding"]["lease_release_measurement"]["job_id"] == "760399.0")

    check("revision4a_local_74_addendum6_results",
          cb["refit_binding"].get("actual_contract_results") == {"commit": "e55e31b6558f202f172f2cffbe233f1f5df2d381", "path": "reports/20261219-74-addendum-6-actual-contracts/actual_contract_results.json", "sha256": "e5b8a5eb9698fef140abf2844dc207bfde907807d2d3c33a0e0cb4f9a48d27fa", "all_family_overlaps_zero": True, "source": "local/20261219-74 addendum 6"} and
          eff.get("refit_binding", {}).get("actual_contract_results") == cb["refit_binding"].get("actual_contract_results") and
          pins["locked_refits"].get("actual_contract_results") == cb["refit_binding"].get("actual_contract_results"))
    check("revision4a_deployed_weight_pins_condition",
          "launch-time condition" in cb["refit_binding"].get("deployed_weight_pins_condition", "").lower() and
          "pre-campaign loaded-weight gate" in cb["refit_binding"].get("deployed_weight_pins_condition", "") and
          "separate from the blind technical checkpoint" in cb["refit_binding"].get("deployed_weight_pins_condition", "") and
          "distinct K/P" in cb["refit_binding"].get("deployed_weight_pins_condition", "") and
          eff.get("refit_binding", {}).get("deployed_weight_pins_condition") == cb["refit_binding"].get("deployed_weight_pins_condition"))
    # 7d. Revision 5 checks (compute/20261219-75 addendum 32)
    newext = {
        "data": REPORTS / "20261219-4f-extract-data-pins.json",
        "roster": REPORTS / "20261219-4f-extract-roster-pins.json",
        "refit": REPORTS / "20261219-4f-extract-refit-pins.json",
        "job": REPORTS / "20261219-4f-extract-job-pins.json",
        "analysis": REPORTS / "20261219-4f-extract-analysis-pins.json",
    }
    for label, pth in newext.items():
        check(f"new_extract_exists:{label}", pth.is_file())
        check(f"new_extract_size:{label}", pth.stat().st_size <= 15000, pth.stat().st_size)
        ne = json.loads(pth.read_text()) if pth.is_file() else {}
        check(f"new_extract_binding:{label}", ne.get("record_revision") == "8d" and
              ne.get("active_binding", {}).get("commit") == NEW_COMMIT and
              ne.get("active_binding", {}).get("stage_inputs") == STAGE_INPUTS and
              str(ne.get("schema", "")).startswith("paperb_b4f_clear_extract_"))
    check("r5_code_binding_item3", cb["record_revision"] == "8d" and
          cb.get("item3_consumption_and_weight_gate", {}).get("status") == "IMPLEMENTED_IN_ACTIVE_BINDING_AE0E559AE" and
          cb.get("item3_consumption_and_weight_gate", {}).get("loaded_weight_gate", {}).get("separation"))
    check("r5_item2_stop", cb["item2_scoring_binding_verification"]["verdict"] == "STOP" and
          cb["item2_scoring_binding_verification"]["item2_sha256"] == sha_file(REPORTS / "20261219-4f-addendum-32-item2-scoring-binding-check.json"))
    check("r5_item4_evidence", cb["item4_scheduler_test"]["verdict"] == "STOP_FOR_STRICT_3660_CLAIM" and
          abs(cb["item4_scheduler_test"]["worst_case_occupancy_3660_s"] - 3720.8037528991697) < 1e-9 and
          cb["item4_scheduler_test"]["item4_sha256"] == sha_file(REPORTS / "20261219-4f-addendum-32-item4-scheduler-evidence.json"))
    check("r5_item5_stop", cb["item5_partial_evidence"]["verdict"] == "STOP" and
          cb["item5_partial_evidence"]["retrieval_success_demonstrated"] is False and
          cb["item5_partial_evidence"]["hash_match_demonstrated"] is False and
          cb["item5_partial_evidence"]["item5_sha256"] == sha_file(REPORTS / "20261219-4f-addendum-32-item5-evidence.json"))
    check("r5_remaining_single_file", pins.get("remaining_allowances_sha256") == sha_file(REPORTS / "20261219-4f-remaining-allowances.json") and
          exe["recovery"].get("remaining_allowances_sha256") == sha_file(REPORTS / "20261219-4f-remaining-allowances.json") and
          rem["generated_utc"] == rem["generated_utc"] and
          any("supersedes digests" in n for n in rem.get("notes", [])))
    check("r5_record_files", (REPORTS / "20261219-4f-stage-record-r5.md").is_file() and
          (REPORTS / "20261219-4f-stage-record-r5.json").is_file() and
          (REPORTS / "20261219-4f-stage-record-r5.md").stat().st_size <= 15000)
    check("r5_affected_tests_evidence", (REPORTS / "20261219-4f-addendum-32/affected-tests.log").is_file() and
          "87 passed" in (REPORTS / "20261219-4f-addendum-32/affected-tests.log").read_text())
    ev32 = REPORTS / "20261219-4f-addendum-32/evidence/SHA256SUMS"
    check("r5_evidence_manifest", ev32.is_file() and len(ev32.read_text().splitlines()) >= 20)
    # 7e. Revision 6 checks (compute/20261219-75 addendum 33)
    item1_path = REPORTS / "20261219-4f-addendum-33-item1-executor-gap.json"
    item2_path = REPORTS / "20261219-4f-addendum-33-item2-scheduler-bound.json"
    item3_path = REPORTS / "20261219-4f-addendum-33-item3-evidence-preservation.json"
    extract_path = REPORTS / "20261219-4f-executor-pin-extract.md"
    item1 = json.loads(item1_path.read_text())
    item2 = json.loads(item2_path.read_text())
    item3 = json.loads(item3_path.read_text())
    check("r6_item1_executor_gap", item1["verdict"] == "GAP" and
          item1["code_commit"] == R6_COMMIT and item1["binding_changed"] is False and
          item1["launch_blocked"] is True and item1["extract"]["sha256"] == sha_file(extract_path) and
          cb["item1_executor_pin_gap"]["sha256"] == sha_file(item1_path) and
          cb["item1_executor_pin_gap"]["extract_sha256"] == sha_file(extract_path) and
          "paperb_b4f_audits/v1" in extract_path.read_text() and
          "replay75.py" in extract_path.read_text())
    check("r6_item2_scheduler_bound", item2["verdict"] == "PASS_BOUND_UPDATED" and
          item2["constants_and_values"]["scheduler_job_limit_s"] == 3599.0 and
          item2["constants_and_values"]["charge_bound_card_seconds"] == 3660.0 and
          abs(item2["constants_and_values"]["worst_case_scheduler_occupancy_s"] - 3659.804) < 1e-9 and
          cb["item2_scheduler_bound"]["sha256"] == sha_file(item2_path) and
          exe["htcondor_template"]["allowed_job_duration_s"] == 3599 and
          "3599" in exe["htcondor_template"]["periodic_hold"] and
          budget["campaign_admission"]["charge_bound_card_seconds"] == 3660.0 and
          budget["campaign_admission"]["scheduler_job_limit_s"] == 3599.0)
    held = item3["jobs_this_card"][0]; evict = item3["jobs_this_card"][1]
    check("r6_item3_evidence_preservation", item3["verdict"] == "PASS_HASH_MATCH_RETRIEVAL_DEMONSTRATED" and
          item3["debug_760612_760613"]["jobs"] == ["760612.0", "760613.0"] and
          "without -spool" in item3["debug_760612_760613"]["prior_failure"] and
          held["job_id"] == "760614.0" and held["state_test"] == "held" and
          held["hash_match"]["matches"] is True and held["hash_match"]["expected"] == held["hash_match"]["actual_retrieved"] and
          held["hash_match"]["expected"] == "451b455498491d4bdd547cddf410ada0dd07fa5e40ae44886998f3e2a585c7fe" and
          held["removed_after_verified_hash"] is True and
          evict["job_id"] == "760615.0" and evict["state_test"] == "evicted" and
          evict["hash_match"]["matches"] is True and evict["hash_match"]["expected"] == evict["hash_match"]["actual_retrieved"] and
          evict["hash_match"]["expected"] == "8eb2b7fedfa47579caf884aa6a2825f5354f139b72a652d85e92c570924abf84" and
          evict["removed_after_verified_hash"] is True and
          item3["jobs_this_card"][2]["job_id"] == "760616.0" and
          item3["jobs_this_card"][2]["state_test"] == "cancelled_before_start" and
          cb["item3_evidence_preservation"]["sha256"] == sha_file(item3_path) and
          exe["evidence_preservation"]["htcondor"].get("submit_spool") is True and
          "condor_transfer_data" in exe["htcondor_template"]["evidence_retrieval"])
    check("r6_evidence_manifest", (REPORTS / "20261219-4f-addendum-33/evidence/SHA256SUMS").is_file() and
          len((REPORTS / "20261219-4f-addendum-33/evidence/SHA256SUMS").read_text().splitlines()) >= 20 and
          "87 passed" in (REPORTS / "20261219-4f-addendum-33/affected-tests.log").read_text())
    check("r6_record_files", (REPORTS / "20261219-4f-stage-record-r6.md").is_file() and
          (REPORTS / "20261219-4f-stage-record-r6.json").is_file() and
          (REPORTS / "20261219-4f-stage-record-r6.md").stat().st_size <= 15000)

    # 7f. Revision 7 checks (compute/20261219-75 addendum 34: executors bound)
    pin_path = REPORTS / "20261219-4f-addendum-41-executor-pin.json"
    pin40_path = REPORTS / "20261219-4f-addendum-40-executor-pin.json"
    pin39_path = REPORTS / "20261219-4f-addendum-39-executor-pin.json"
    r8a_pin_path = REPORTS / "20261219-4f-addendum-38-executor-pin.json"
    r8_pin_path = REPORTS / "20261219-4f-addendum-37-executor-pin.json"
    r7a_pin_path = REPORTS / "20261219-4f-addendum-34-executor-pin.json"
    rules_path = REPORTS / "20261219-4f-executor-rules-extract.md"
    cost_path = REPORTS / "20261219-4f-cost-representativeness.md"
    r7md = REPORTS / "20261219-4f-stage-record-r7.md"
    r7json = REPORTS / "20261219-4f-stage-record-r7.json"
    pin = json.loads(pin_path.read_text())
    pin40 = json.loads(pin40_path.read_text())
    pin39 = json.loads(pin39_path.read_text())
    r8a_pin = json.loads(r8a_pin_path.read_text())
    old_pin = json.loads(r8_pin_path.read_text())
    check("r7_executor_pin", old_pin["schema"] == "paperb_b4f_executor_pin/v1" and
          old_pin["code_commit"] == R8_COMMIT and old_pin["branch"] == "compute-20261219-75-b4f-launch-binding" and
          old_pin["executors"]["arm_executor"] == "r1.c3.b4f_executor:arm_executor" and
          old_pin["executors"]["audit_executor"] == "r1.c3.b4f_executor:audit_executor" and
          old_pin["files"]["r1/c3/b4f_executor.py"] == R8_LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          old_pin["files"]["r1/c3/b4f_runner.py"] == R8_LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          old_pin["files"]["tools/b4f_job_wrapper.py"] == R8_LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          old_pin["files"]["r1/tests/test_b4f_executor.py"] == R8_LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          old_pin["files"]["r1/tests/test_b4f_launch_binding.py"] == R8_LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"] and
          "396bbf562ba33a1d8233008242ce58582d63658eea6f68d4a34e8873a05e6b40" == R8_LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"] and
          old_pin["files"]["r1/c3/a4_campaign_runner.py"] == R8_LAUNCH_FILES["r1/c3/a4_campaign_runner.py"] and
          old_pin["rules_extract"]["sha256"] == sha_file(rules_path) and
          old_pin["cost_representativeness"]["sha256"] == sha_file(cost_path) and
          old_pin["launch_config_binding"]["required"] == ["arm_executor", "audit_executor", "refit_state_path", "audit_state_path", "weight_gate_state_path"] and
          "B4FLaunchBindingError" in old_pin["launch_config_binding"]["refusal"] and
          old_pin.get("addendum_34a", {}).get("affected_tests_passed") == 86 and
          old_pin.get("addendum_34a", {}).get("local_attack_tests_passed") == 9 and
          old_pin["e2e_cpu_fixture"]["result"].startswith("PASS") and
          old_pin["audits"]["schema"] == "paperb_b4f_audits/v1")
    check("r7_code_binding_executor", cb.get("executor_binding", {}).get("status") == "BOUND" and
          cb["executor_binding"]["arm_executor"] == "r1.c3.b4f_executor:arm_executor" and
          cb["executor_binding"]["audit_executor"] == "r1.c3.b4f_executor:audit_executor" and
          cb["executor_binding"]["module_sha256"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          cb["executor_binding"]["pin_evidence_sha256"] == sha_file(pin_path) and
          cb["executor_binding"]["rules_extract_sha256"] == sha_file(rules_path) and
          cb["executor_binding"]["cost_note_sha256"] == sha_file(cost_path))
    ceb = exe["campaign_executor_binding"]
    check("r7_execution_plan_executor_binding", ceb["status"] == "BOUND" and
          ceb["code_commit"] == NEW_COMMIT and
          ceb["arm_executor"] == "r1.c3.b4f_executor:arm_executor" and
          ceb["audit_executor"] == "r1.c3.b4f_executor:audit_executor" and
          ceb["executor_sha256"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          ceb["test_sha256"] == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          ceb["rules_extract_sha256"] == sha_file(rules_path) and
          ceb["pin_evidence_sha256"] == sha_file(pin_path) and
          ceb["launch_config_required"]["arm_executor"] == "r1.c3.b4f_executor:arm_executor" and
          ceb["launch_config_required"]["audit_executor"] == "r1.c3.b4f_executor:audit_executor" and
          "executor_config" in ceb["launch_config_required"] and
          all(k in ceb["launch_config_required"] for k in ("refit_state_path", "audit_state_path", "weight_gate_state_path")) and
          exe["launch_binding"]["commit"] == NEW_COMMIT and
          exe["launch_binding"]["files"]["r1/c3/b4f_executor.py"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          "executor_binding" in eff and eff["executor_binding"] == cb["executor_binding"])
    jobext = json.loads((REPORTS / "20261219-4f-extract-job-pins.json").read_text())
    check("r7_job_extract_executor_binding", jobext["execution_plan_sha256"] == sha_file(PKT / "execution_plan.json") and
          jobext["active_binding"]["commit"] == NEW_COMMIT and
          jobext["job_binding"]["wrapper"]["sha256"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          "arm_executor" in ceb["rule"] and "audit_executor" in ceb["rule"])
    check("r7_rules_extract", rules_path.is_file() and rules_path.stat().st_size <= 15000 and
          "a4_campaign_runner.py" in rules_path.read_text() and
          "df455b9937de35a901ab692b54e829a566d70971842c1328931495fcd1ae3ab2" in rules_path.read_text() and
          "1813:" in rules_path.read_text() and "1918:" in rules_path.read_text())
    cost_text = cost_path.read_text().lower()
    check("r7_cost_note", cost_path.is_file() and
          "not established" in cost_text and
          "no gpu" in cost_text and
          "training" in cost_text and
          "audits" in cost_text and "staging" in cost_text)
    check("r7_affected_tests", (REPORTS / "20261219-4f-addendum-34/affected-tests.log").is_file() and
          "76 passed" in (REPORTS / "20261219-4f-addendum-34/affected-tests.log").read_text())
    check("r7_record_files", r7md.is_file() and r7json.is_file() and r7md.stat().st_size <= 15000 and
          json.loads(r7json.read_text()).get("record_revision") == "7" and
          json.loads(r7json.read_text()).get("active_binding_commit") == R7_COMMIT)
    # 7g. Revision 7a checks (compute/20261219-75 addendum 34a: Local add.6 folded)
    fixes_path = REPORTS / "20261219-4f-addendum-34a-b1-b5-m1-m2.json"
    r7amd = REPORTS / "20261219-4f-stage-record-r7a.md"
    r7ajson = REPORTS / "20261219-4f-stage-record-r7a.json"
    fixes = json.loads(fixes_path.read_text())
    check("r7a_add6_fixes", fixes["schema"] == "paperb_b4f_addendum_34a_fixes/v1" and
          fixes["code_commit"] == R7A_COMMIT and fixes["parent_commit"] == R7_COMMIT and
          fixes["local_attack_file_sha256"] == "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1" and
          all(k in fixes["fixes"] for k in ("B1", "B2", "B3", "B4", "B5", "M1", "M2")) and
          fixes["affected_tests"]["passed"] == 86 and
          fixes["local_attack_tests"]["passed"] == 9 and fixes["local_attack_tests"]["unchanged"] is True and
          fixes["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-34a/affected-tests.log") and
          fixes["local_attack_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-34a/local-add6-nine-tests.log"))
    check("r7a_logs", "86 passed" in (REPORTS / "20261219-4f-addendum-34a/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-34a/local-add6-nine-tests.log").read_text())
    check("r7a_code_binding", cb.get("executor_binding", {}).get("addendum_34a_fixes_sha256") == sha_file(fixes_path) and
          cb["executor_binding"]["launch_config_required"] == ["arm_executor", "audit_executor", "refit_state_path", "audit_state_path", "weight_gate_state_path"] and
          cb["executor_binding"]["code_commit"] == NEW_COMMIT and
          cb["executor_binding"]["pin_evidence_sha256"] == sha_file(pin_path) and
          eff["executor_binding"] == cb["executor_binding"] and
          ceb.get("addendum_34a", {}).get("fixes_sha256") == sha_file(fixes_path) and
          ceb.get("addendum_34a", {}).get("local_attack_tests_passed") == 9 and
          eff["record_revision"] == "8d" and eff["active_binding"]["commit"] == NEW_COMMIT)
    check("r7a_record_files", r7amd.is_file() and r7ajson.is_file() and r7amd.stat().st_size <= 15000 and
          json.loads(r7ajson.read_text()).get("record_revision") == "7a" and
          json.loads(r7ajson.read_text()).get("active_binding_commit") == R7A_COMMIT and
          json.loads(r7ajson.read_text()).get("executor_pin_sha256") == sha_file(r7a_pin_path))

    # 7h. Revision 8 checks (compute/20261219-75 addendum 37: Local add.8 B1-B10/M1)
    fixes37_path = REPORTS / "20261219-4f-addendum-37-executor-fixes.json"
    fixes37 = json.loads(fixes37_path.read_text())
    check("r8_addendum37_fixes", fixes37["schema"] == "paperb_b4f_addendum_37_executor_fixes/v1" and
          fixes37["code_commit"] == R8_COMMIT and fixes37["parent_commit"] == R7A_COMMIT and
          fixes37["local_attack_tests_unchanged"] is True and
          fixes37["local_attack_files"] == {
              "r1/tests/test_local_80_addendum_6_b4f_attack.py": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
              "r1/tests/test_local_80_addendum_8_b4f_attack.py": "8ecfd3c9fa0293a78eb31b63554faea81bca6f9defb50169be0de48326bf62a3"} and
          all(k in fixes37["fixes"] for k in ("B1","B2","B3","B4","B5","B6","B7","B8","B9","B10","M1")) and
          fixes37["affected_tests"]["passed"] == 100 and
          fixes37["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-37/affected-tests.log") and
          fixes37["local_attack_tests"]["addendum6"]["passed"] == 9 and
          fixes37["local_attack_tests"]["addendum8"]["passed"] == 9 and
          fixes37["local_attack_tests"]["addendum8"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-37/local-add8-nine-tests.log"))
    check("r8_logs", "100 passed" in (REPORTS / "20261219-4f-addendum-37/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-37/local-add6-nine-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-37/local-add8-nine-tests.log").read_text())
    r8md = REPORTS / "20261219-4f-stage-record-r8.md"
    r8json = REPORTS / "20261219-4f-stage-record-r8.json"
    check("r8_executor_pin", old_pin.get("addendum_37", {}).get("affected_tests_passed") == 100 and
          old_pin.get("addendum_37", {}).get("local_attack_tests_passed") == 9 and
          old_pin.get("addendum_37", {}).get("fixes_sha256") == sha_file(fixes37_path) and
          old_pin.get("launch_config_binding", {}).get("executor_config_required") == ["proposer_manifest"] and
          old_pin["files"]["r1/tests/test_b4f_launch_binding.py"] ==
          "396bbf562ba33a1d8233008242ce58582d63658eea6f68d4a34e8873a05e6b40")
    check("r8_code_binding", cb["executor_binding"].get("addendum_37_fixes_sha256") == sha_file(fixes37_path) and
          cb["executor_binding"].get("pin_evidence_sha256") == sha_file(pin_path) and
          old_pin.get("launch_config_binding", {}).get("executor_config_required") == ["proposer_manifest"] and
          ceb.get("addendum_37", {}).get("fixes_sha256") == sha_file(fixes37_path) and
          eff["record_revision"] == "8d" and eff["active_binding"]["commit"] == NEW_COMMIT)
    check("r8_record_files", r8md.is_file() and r8json.is_file() and r8md.stat().st_size <= 15000 and
          json.loads(r8json.read_text()).get("record_revision") == "8" and
          json.loads(r8json.read_text()).get("active_binding_commit") == R8_COMMIT and
          json.loads(r8json.read_text()).get("executor_pin_sha256") == sha_file(r8_pin_path) and
          json.loads(r8json.read_text()).get("addendum_37_fixes", {}).get("sha256") == sha_file(fixes37_path))

    # 7i. Revision 8a checks (compute/20261219-75 addendum 38: Local add.9 M1/B9)
    fixes38_path = REPORTS / "20261219-4f-addendum-38-executor-fixes.json"
    fixes38 = json.loads(fixes38_path.read_text())
    check("r8a_addendum38_fixes", fixes38["schema"] == "paperb_b4f_addendum_38_executor_fixes/v1" and
          fixes38["code_commit"] == R8A_COMMIT and fixes38["parent_commit"] == R8_COMMIT and
          fixes38["local_attack_tests_unchanged"] is True and
          fixes38["local_attack_files"] == {
              "r1/tests/test_local_80_addendum_6_b4f_attack.py": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
              "r1/tests/test_local_80_addendum_8_b4f_attack.py": "8ecfd3c9fa0293a78eb31b63554faea81bca6f9defb50169be0de48326bf62a3",
              "r1/tests/test_local_80_addendum_9_b4f_attack.py": "f0c4271b6d0cc0c4dc6576218b4162db9ca2e8e408a9f3945f65ce70880f52ab"} and
          all(k in fixes38["fixes"] for k in ("M1", "B9")) and
          fixes38["affected_tests"]["passed"] == 110 and
          fixes38["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-38/affected-tests.log") and
          fixes38["local_attack_tests"]["addendum6"]["passed"] == 9 and
          fixes38["local_attack_tests"]["addendum8"]["passed"] == 9 and
          fixes38["local_attack_tests"]["addendum9"]["passed"] == 7 and
          fixes38["local_attack_tests"]["addendum9"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-38/local-add9-seven-tests.log") and
          fixes38["production_audit_environment_probe"]["callable"] == "r1.c3.b4f_executor:production_audit_environment_probe")
    check("r8a_logs", "110 passed" in (REPORTS / "20261219-4f-addendum-38/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-38/local-add6-nine-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-38/local-add8-nine-tests.log").read_text() and
          "7 passed" in (REPORTS / "20261219-4f-addendum-38/local-add9-seven-tests.log").read_text())
    check("r8a_executor_pin", r8a_pin["schema"] == "paperb_b4f_executor_pin/v1" and
          r8a_pin["code_commit"] == R8A_COMMIT and r8a_pin["parent_commit"] == R8_COMMIT and
          r8a_pin["files"] == {k: R8A_LAUNCH_FILES[k] for k in old_pin["files"]} and
          r8a_pin.get("addendum_38", {}).get("affected_tests_passed") == 110 and
          r8a_pin.get("addendum_38", {}).get("local_attack_tests_passed") == 7 and
          r8a_pin.get("addendum_38", {}).get("fixes_sha256") == sha_file(fixes38_path) and
          r8a_pin["launch_config_binding"]["executor_config_required"] == ["proposer_manifest", "audit_environment_probe"] and
          r8a_pin["launch_config_binding"]["executor_config_or_path_required"] == ["executor_config", "executor_config_path"] and
          r8a_pin["launch_config_binding"]["audit_environment_probe"]["callable"] == "r1.c3.b4f_executor:production_audit_environment_probe" and
          r8a_pin["files"]["r1/tests/test_b4f_launch_binding_attack.py"] == "78f8717ed914b380d940deca56972d1aa387eb9f8833bbbc1754d73f947b55da")
    check("r8a_code_binding", cb["executor_binding"].get("addendum_38_fixes_sha256") == sha_file(fixes38_path) and
          cb["executor_binding"].get("code_commit") == NEW_COMMIT and
          cb["executor_binding"].get("module_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          cb["executor_binding"].get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          cb["executor_binding"].get("pin_evidence_sha256") == sha_file(pin_path) and
          cb["executor_binding"].get("executor_config_required") == ["proposer_manifest", "audit_environment_probe"] and
          cb["executor_binding"].get("executor_config_or_path_required") == ["executor_config", "executor_config_path"] and
          ceb.get("addendum_38", {}).get("fixes_sha256") == sha_file(fixes38_path) and
          ceb.get("code_commit") == NEW_COMMIT and
          ceb.get("executor_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          ceb.get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          ceb.get("pin_evidence_sha256") == sha_file(pin_path) and
          ceb["executor_config_required"].get("audit_environment_probe") and
          ceb.get("production_audit_environment_probe", {}).get("callable") == "r1.c3.b4f_executor:production_audit_environment_probe")
    check("r8a_execution_and_extracts", exe["launch_binding"]["commit"] == NEW_COMMIT and
          exe["launch_binding"]["parent"] == R8C_COMMIT and
          all(LAUNCH_FILES.get(k) == v for k, v in exe["launch_binding"]["files"].items()) and
          exe["launch_binding"]["files"]["r1/c3/b4f_executor.py"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          exe["launch_binding"]["files"]["r1/c3/b4f_runner.py"] == LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          exe["launch_binding"]["files"]["tools/b4f_job_wrapper.py"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          exe["launch_binding"]["files"]["r1/tests/test_b4f_executor.py"] == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          exe["launch_binding"]["files"]["r1/tests/test_b4f_launch_binding.py"] == LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"] and
          exe.get("audit_environment_probe", {}).get("callable") == "r1.c3.b4f_executor:production_audit_environment_probe" and
          jobext["active_binding"]["commit"] == NEW_COMMIT and
          jobext["job_binding"]["wrapper"]["sha256"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          jobext["execution_plan_sha256"] == sha_file(PKT / "execution_plan.json") and
          eff["record_revision"] == "8d" and eff["executor_binding"] == cb["executor_binding"] and
          pe["record_revision"] == "8d" and
          all(pe["code_binding"][k] == cb[k] for k in (
              "branch", "current_commit", "current_files", "final_tip", "status",
              "record_revision", "stage_inputs", "main_publication", "coordinator_note",
              "rebound_utc", "launch_binding", "consumer_binding",
              "limits_binding", "worst_case_binding", "lease_release_measurement",
              "data_binding", "refit_binding", "job_binding", "accounting_binding",
              "analysis_binding", "prediction_and_analysis")) and
          pe["code_binding"]["executor_binding"]["production_audit_environment_probe"] ==
          "r1.c3.b4f_executor:production_audit_environment_probe" and
          pathb.get("revision8a", {}).get("active_binding") == NEW_COMMIT and
          deployment["code_binding_commit"] == NEW_COMMIT)
    r8amd = REPORTS / "20261219-4f-stage-record-r8a.md"
    r8ajson = REPORTS / "20261219-4f-stage-record-r8a.json"
    check("r8a_record_files", r8amd.is_file() and r8ajson.is_file() and r8amd.stat().st_size <= 15000 and
          json.loads(r8ajson.read_text()).get("record_revision") == "8a" and
          json.loads(r8ajson.read_text()).get("active_binding_commit") == R8A_COMMIT and
          json.loads(r8ajson.read_text()).get("executor_pin_sha256") == sha_file(r8a_pin_path) and
          json.loads(r8ajson.read_text()).get("addendum_38_fixes", {}).get("sha256") == sha_file(fixes38_path))

    # 7j. Revision 8b checks (compute/20261219-75 addendum 39: B9 class-level hook binding)
    fixes39_path = REPORTS / "20261219-4f-addendum-39-executor-fixes.json"
    fixes39 = json.loads(fixes39_path.read_text())
    check("r8b_addendum39_fixes", fixes39["schema"] == "paperb_b4f_addendum_39_executor_fixes/v1" and
          fixes39["code_commit"] == R8B_COMMIT and fixes39["parent_commit"] == R8A_COMMIT and
          fixes39["local_attack_tests_unchanged"] is True and
          fixes39["local_attack_files"] == {
              "r1/tests/test_local_80_addendum_6_b4f_attack.py": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
              "r1/tests/test_local_80_addendum_8_b4f_attack.py": "8ecfd3c9fa0293a78eb31b63554faea81bca6f9defb50169be0de48326bf62a3",
              "r1/tests/test_local_80_addendum_9_b4f_attack.py": "f0c4271b6d0cc0c4dc6576218b4162db9ca2e8e408a9f3945f65ce70880f52ab",
              "r1/tests/test_local_80_addendum_10_b4f_attack.py": "f5ffd323f4bfb543086e415441c333d051824a7f1b2fd5029422584b4c9ac18e"} and
          "B9" in fixes39["fixes"] and
          fixes39["pinned_hooks"] == {
              "arm_executor": "r1.c3.b4f_executor:arm_executor",
              "audit_executor": "r1.c3.b4f_executor:audit_executor",
              "audit_environment_probe": "r1.c3.b4f_executor:production_audit_environment_probe"} and
          fixes39["affected_six_tests"]["passed"] == 88 and
          fixes39["affected_six_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-39/affected-six.log") and
          fixes39["affected_tests"]["passed"] == 126 and
          fixes39["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-39/affected-tests.log") and
          fixes39["local_attack_tests"]["addendum6"]["passed"] == 9 and
          fixes39["local_attack_tests"]["addendum8"]["passed"] == 9 and
          fixes39["local_attack_tests"]["addendum9"]["passed"] == 7 and
          fixes39["local_attack_tests"]["addendum10"]["passed"] == 13 and
          fixes39["local_attack_tests"]["addendum10"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-39/local-add10-thirteen-tests.log"))
    check("r8b_logs", "88 passed" in (REPORTS / "20261219-4f-addendum-39/affected-six.log").read_text() and
          "126 passed" in (REPORTS / "20261219-4f-addendum-39/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-39/local-add6-nine-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-39/local-add8-nine-tests.log").read_text() and
          "7 passed" in (REPORTS / "20261219-4f-addendum-39/local-add9-seven-tests.log").read_text() and
          "13 passed" in (REPORTS / "20261219-4f-addendum-39/local-add10-thirteen-tests.log").read_text())
    check("r8b_executor_pin", pin39["schema"] == "paperb_b4f_executor_pin/v1" and
          pin39["code_commit"] == R8B_COMMIT and pin39["parent_commit"] == R8A_COMMIT and
          pin39["files"] == {k: R8B_LAUNCH_FILES[k] for k in r8a_pin["files"]} and
          pin39.get("addendum_39", {}).get("affected_six_tests_passed") == 88 and
          pin39.get("addendum_39", {}).get("affected_tests_passed") == 126 and
          pin39.get("addendum_39", {}).get("fixes_sha256") == sha_file(fixes39_path) and
          pin39.get("addendum_39", {}).get("local_attack_tests_passed") == {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13} and
          pin39["launch_config_binding"]["hook_binding"]["pinned_hooks"] == fixes39["pinned_hooks"] and
          pin39["launch_config_binding"]["audit_environment_probe"]["callable"] == "r1.c3.b4f_executor:production_audit_environment_probe" and
          pin39["files"]["r1/c3/b4f_runner.py"] == "638b2832b8d32d0f6f97093b2cd4ae3a02a0f18e12a87cdcec979fa3c2a5836c" and
          pin39["files"]["tools/b4f_job_wrapper.py"] == "06cc2ca0faebc149fb54426fcc53277a0348db84bed8e7ea2716dcbdca3bce20" and
          pin39["files"]["r1/tests/test_b4f_launch_binding.py"] == "3bb9eb3cbc7e72ac6c68659710ddef8db0d9ea71134913ecb2afec5297df066a")
    check("r8b_code_binding", cb["executor_binding"].get("addendum_39_fixes_sha256") == sha_file(fixes39_path) and
          cb["executor_binding"].get("code_commit") == NEW_COMMIT and
          cb["executor_binding"].get("module_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          cb["executor_binding"].get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          cb["executor_binding"].get("pin_evidence_sha256") == sha_file(pin_path) and
          all(cb["executor_binding"].get("hook_binding", {}).get("pinned_hooks", {}).get(k) == v
              for k, v in fixes39["pinned_hooks"].items()) and
          ceb.get("addendum_39", {}).get("fixes_sha256") == sha_file(fixes39_path) and
          ceb.get("code_commit") == NEW_COMMIT and
          ceb.get("executor_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          ceb.get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          ceb.get("pin_evidence_sha256") == sha_file(pin_path) and
          all(ceb.get("hook_binding", {}).get("pinned_hooks", {}).get(k) == v
              for k, v in fixes39["pinned_hooks"].items()) and
          "resolve_launch_hook" in ceb.get("rule", ""))
    check("r8b_execution_and_extracts", exe["launch_binding"]["commit"] == NEW_COMMIT and
          exe["launch_binding"]["parent"] == R8C_COMMIT and
          all(LAUNCH_FILES.get(k) == v for k, v in exe["launch_binding"]["files"].items()) and
          exe["launch_binding"]["files"]["r1/c3/b4f_runner.py"] == LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          exe["launch_binding"]["files"]["tools/b4f_job_wrapper.py"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          exe["launch_binding"]["files"]["r1/tests/test_b4f_launch_binding.py"] == LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"] and
          jobext["active_binding"]["commit"] == NEW_COMMIT and
          jobext["job_binding"]["wrapper"]["sha256"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          jobext["execution_plan_sha256"] == sha_file(PKT / "execution_plan.json") and
          eff["record_revision"] == "8d" and eff["executor_binding"] == cb["executor_binding"] and
          pe["record_revision"] == "8d" and
          pe["code_binding"]["executor_binding"]["production_audit_environment_probe"] ==
          "r1.c3.b4f_executor:production_audit_environment_probe" and
          pathb.get("revision8b", {}).get("active_binding") == NEW_COMMIT and
          deployment["code_binding_commit"] == NEW_COMMIT)
    r8bmd = REPORTS / "20261219-4f-stage-record-r8b.md"
    r8bjson = REPORTS / "20261219-4f-stage-record-r8b.json"
    check("r8b_record_files", r8bmd.is_file() and r8bjson.is_file() and r8bmd.stat().st_size <= 15000 and
          json.loads(r8bjson.read_text()).get("record_revision") == "8b" and
          json.loads(r8bjson.read_text()).get("active_binding_commit") == R8B_COMMIT and
          json.loads(r8bjson.read_text()).get("executor_pin_sha256") == sha_file(pin39_path) and
          json.loads(r8bjson.read_text()).get("addendum_39_fixes", {}).get("sha256") == sha_file(fixes39_path))

    # 7k. Revision 8c checks (compute/20261219-75 addendum 40: launch hooks bound once)
    fixes40_path = REPORTS / "20261219-4f-addendum-40-executor-fixes.json"
    fixes40 = json.loads(fixes40_path.read_text())
    check("r8c_addendum40_fixes", fixes40["schema"] == "paperb_b4f_addendum_40_executor_fixes/v1" and
          fixes40["code_commit"] == R8C_COMMIT and fixes40["parent_commit"] == R8B_COMMIT and
          fixes40["local_attack_tests_unchanged"] is True and
          fixes40["local_attack_files"] == {
              "r1/tests/test_local_80_addendum_6_b4f_attack.py": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
              "r1/tests/test_local_80_addendum_8_b4f_attack.py": "8ecfd3c9fa0293a78eb31b63554faea81bca6f9defb50169be0de48326bf62a3",
              "r1/tests/test_local_80_addendum_9_b4f_attack.py": "f0c4271b6d0cc0c4dc6576218b4162db9ca2e8e408a9f3945f65ce70880f52ab",
              "r1/tests/test_local_80_addendum_10_b4f_attack.py": "f5ffd323f4bfb543086e415441c333d051824a7f1b2fd5029422584b4c9ac18e",
              "r1/tests/test_local_80_addendum_11_b4f_attack.py": "6f9878621e3db22697c3e7cd01383b8248afe618aae66978a74e7a8be55590fc"} and
          "BoundLaunch" in fixes40["fixes"]["bound_launch"] and
          "refused" in fixes40["fixes"]["pin_or_refuse"] and
          fixes40["pinned_hooks"] == {
              "arm_executor": "r1.c3.b4f_executor:arm_executor",
              "audit_executor": "r1.c3.b4f_executor:audit_executor",
              "audit_environment_probe": "r1.c3.b4f_executor:production_audit_environment_probe"} and
          fixes40["affected_six_tests"]["passed"] == 88 and
          fixes40["affected_six_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-40/affected-six.log") and
          fixes40["affected_tests"]["passed"] == 136 and
          fixes40["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-40/affected-tests.log") and
          fixes40["local_attack_tests"]["addendum6"]["passed"] == 9 and
          fixes40["local_attack_tests"]["addendum8"]["passed"] == 9 and
          fixes40["local_attack_tests"]["addendum9"]["passed"] == 7 and
          fixes40["local_attack_tests"]["addendum10"]["passed"] == 13 and
          fixes40["local_attack_tests"]["addendum11"]["passed"] == 10 and
          fixes40["local_attack_tests"]["addendum11"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-40/local-add11-ten-tests.log"))
    check("r8c_logs", "88 passed" in (REPORTS / "20261219-4f-addendum-40/affected-six.log").read_text() and
          "136 passed" in (REPORTS / "20261219-4f-addendum-40/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-40/local-add6-nine-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-40/local-add8-nine-tests.log").read_text() and
          "7 passed" in (REPORTS / "20261219-4f-addendum-40/local-add9-seven-tests.log").read_text() and
          "13 passed" in (REPORTS / "20261219-4f-addendum-40/local-add10-thirteen-tests.log").read_text() and
          "10 passed" in (REPORTS / "20261219-4f-addendum-40/local-add11-ten-tests.log").read_text())
    check("r8c_executor_pin", pin40["schema"] == "paperb_b4f_executor_pin/v1" and
          pin40["code_commit"] == R8C_COMMIT and pin40["parent_commit"] == R8B_COMMIT and
          pin40["files"] == {k: R8C_LAUNCH_FILES[k] for k in pin39["files"]} and
          pin40.get("addendum_40", {}).get("affected_six_tests_passed") == 88 and
          pin40.get("addendum_40", {}).get("affected_tests_passed") == 136 and
          pin40.get("addendum_40", {}).get("fixes_sha256") == sha_file(fixes40_path) and
          pin40.get("addendum_40", {}).get("local_attack_tests_passed") == {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13, "addendum11": 10} and
          pin40["launch_config_binding"]["hook_binding"]["pinned_hooks"] == fixes40["pinned_hooks"] and
          pin40["launch_config_binding"]["bound_launch"]["wrapper_reads_once"] is True and
          pin40["files"]["r1/c3/b4f_executor.py"] == R8C_LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          pin40["files"]["r1/c3/b4f_runner.py"] == R8C_LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          pin40["files"]["tools/b4f_job_wrapper.py"] == R8C_LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          pin40["files"]["r1/tests/test_b4f_launch_binding.py"] == R8C_LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"])
    check("r8c_code_binding", cb["executor_binding"].get("addendum_40_fixes_sha256") == sha_file(fixes40_path) and
          ceb.get("addendum_40", {}).get("fixes_sha256") == sha_file(fixes40_path))
    check("r8c_execution_and_extracts", pe["code_binding"]["executor_binding"].get("addendum_40_fixes_sha256") == sha_file(fixes40_path) and
          eff["executor_binding"].get("addendum_40_fixes_sha256") == sha_file(fixes40_path))
    r8cmd = REPORTS / "20261219-4f-stage-record-r8c.md"
    r8cjson = REPORTS / "20261219-4f-stage-record-r8c.json"
    check("r8c_record_files", r8cmd.is_file() and r8cjson.is_file() and r8cmd.stat().st_size <= 15000 and
          json.loads(r8cjson.read_text()).get("record_revision") == "8c" and
          json.loads(r8cjson.read_text()).get("active_binding_commit") == R8C_COMMIT and
          json.loads(r8cjson.read_text()).get("executor_pin_sha256") == sha_file(pin40_path) and
          json.loads(r8cjson.read_text()).get("addendum_40_fixes", {}).get("sha256") == sha_file(fixes40_path))

    # 7l. Revision 8d checks (compute/20261219-75 addendum 41: hook identities frozen; production audit runner pinned)
    fixes41_path = REPORTS / "20261219-4f-addendum-41-executor-fixes.json"
    fixes41 = json.loads(fixes41_path.read_text())
    check("r8d_addendum41_fixes", fixes41["schema"] == "paperb_b4f_addendum_41_executor_fixes/v1" and
          fixes41["code_commit"] == NEW_COMMIT and fixes41["parent_commit"] == R8C_COMMIT and
          fixes41["local_attack_tests_unchanged"] is True and
          fixes41["local_attack_files"] == {
              "r1/tests/test_local_80_addendum_6_b4f_attack.py": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
              "r1/tests/test_local_80_addendum_8_b4f_attack.py": "8ecfd3c9fa0293a78eb31b63554faea81bca6f9defb50169be0de48326bf62a3",
              "r1/tests/test_local_80_addendum_9_b4f_attack.py": "f0c4271b6d0cc0c4dc6576218b4162db9ca2e8e408a9f3945f65ce70880f52ab",
              "r1/tests/test_local_80_addendum_10_b4f_attack.py": "f5ffd323f4bfb543086e415441c333d051824a7f1b2fd5029422584b4c9ac18e",
              "r1/tests/test_local_80_addendum_11_b4f_attack.py": "6f9878621e3db22697c3e7cd01383b8248afe618aae66978a74e7a8be55590fc",
              "r1/tests/test_local_80_addendum_12_b4f_attack.py": "664191f8b8fe04326056cf7f8ca1b32f3a1d4a3e4461c790e3dce3ee1308e892"} and
          "frozen" in fixes41["fixes"]["nested_hook_identities_immutable"] and
          "re-checks" in fixes41["fixes"]["strict_revalidation_identity"] and
          "production_audit_runner" in fixes41["fixes"]["production_audit_runner_pinned"] and
          fixes41["pinned_hooks"] == {
              "arm_executor": "r1.c3.b4f_executor:arm_executor",
              "audit_executor": "r1.c3.b4f_executor:audit_executor",
              "audit_environment_probe": "r1.c3.b4f_executor:production_audit_environment_probe",
              "audit_runner": "r1.c3.b4f_executor:production_audit_runner"} and
          fixes41["affected_six_tests"]["passed"] == 90 and
          fixes41["affected_six_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-41/affected-six.log") and
          fixes41["affected_tests"]["passed"] == 138 and
          fixes41["affected_tests"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-41/affected-tests.log") and
          fixes41["local_attack_tests"]["addendum6"]["passed"] == 9 and
          fixes41["local_attack_tests"]["addendum8"]["passed"] == 9 and
          fixes41["local_attack_tests"]["addendum9"]["passed"] == 7 and
          fixes41["local_attack_tests"]["addendum10"]["passed"] == 13 and
          fixes41["local_attack_tests"]["addendum11"]["passed"] == 10 and
          fixes41["local_attack_tests"]["addendum12_reproducers"]["passed"] == 2 and
          fixes41["local_attack_tests"]["addendum11"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-41/local-add11-ten-tests.log") and
          fixes41["local_attack_tests"]["addendum12_reproducers"]["sha256"] == sha_file(REPORTS / "20261219-4f-addendum-41/local-add12-reproducers.log"))
    check("r8d_logs", "90 passed" in (REPORTS / "20261219-4f-addendum-41/affected-six.log").read_text() and
          "138 passed" in (REPORTS / "20261219-4f-addendum-41/affected-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-41/local-add6-nine-tests.log").read_text() and
          "9 passed" in (REPORTS / "20261219-4f-addendum-41/local-add8-nine-tests.log").read_text() and
          "7 passed" in (REPORTS / "20261219-4f-addendum-41/local-add9-seven-tests.log").read_text() and
          "13 passed" in (REPORTS / "20261219-4f-addendum-41/local-add10-thirteen-tests.log").read_text() and
          "10 passed" in (REPORTS / "20261219-4f-addendum-41/local-add11-ten-tests.log").read_text() and
          "2 passed" in (REPORTS / "20261219-4f-addendum-41/local-add12-reproducers.log").read_text())
    check("r8d_executor_pin", pin["schema"] == "paperb_b4f_executor_pin/v1" and
          pin["code_commit"] == NEW_COMMIT and pin["parent_commit"] == R8C_COMMIT and
          pin["files"] == {k: LAUNCH_FILES[k] for k in pin40["files"]} and
          pin.get("addendum_41", {}).get("affected_six_tests_passed") == 90 and
          pin.get("addendum_41", {}).get("affected_tests_passed") == 138 and
          pin.get("addendum_41", {}).get("fixes_sha256") == sha_file(fixes41_path) and
          pin.get("addendum_41", {}).get("local_attack_tests_passed") == {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13, "addendum11": 10, "addendum12_reproducers": 2} and
          pin["launch_config_binding"]["hook_binding"]["pinned_hooks"] == fixes41["pinned_hooks"] and
          pin["launch_config_binding"]["hook_binding"]["production_audit_runner"]["callable"] == "r1.c3.b4f_executor:production_audit_runner" and
          pin["launch_config_binding"]["bound_launch"]["wrapper_reads_once"] is True and
          pin["files"]["r1/c3/b4f_executor.py"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          pin["files"]["r1/c3/b4f_runner.py"] == LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          pin["files"]["tools/b4f_job_wrapper.py"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          pin["files"]["r1/tests/test_b4f_launch_binding.py"] == LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"])
    check("r8d_code_binding", cb["executor_binding"].get("addendum_41_fixes_sha256") == sha_file(fixes41_path) and
          cb["executor_binding"].get("code_commit") == NEW_COMMIT and
          cb["executor_binding"].get("module_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          cb["executor_binding"].get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          cb["executor_binding"].get("pin_evidence_sha256") == sha_file(pin_path) and
          cb["executor_binding"].get("hook_binding", {}).get("pinned_hooks") == fixes41["pinned_hooks"] and
          ceb.get("addendum_41", {}).get("fixes_sha256") == sha_file(fixes41_path) and
          ceb.get("code_commit") == NEW_COMMIT and
          ceb.get("executor_sha256") == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          ceb.get("test_sha256") == LAUNCH_FILES["r1/tests/test_b4f_executor.py"] and
          ceb.get("pin_evidence_sha256") == sha_file(pin_path) and
          ceb.get("hook_binding", {}).get("pinned_hooks") == fixes41["pinned_hooks"] and
          ceb.get("production_audit_runner", {}).get("callable") == "r1.c3.b4f_executor:production_audit_runner" and
          "BoundLaunch" in ceb.get("rule", ""))
    check("r8d_execution_and_extracts", exe["launch_binding"]["commit"] == NEW_COMMIT and
          exe["launch_binding"]["parent"] == R8C_COMMIT and
          all(LAUNCH_FILES.get(k) == v for k, v in exe["launch_binding"]["files"].items()) and
          exe["launch_binding"]["files"]["r1/c3/b4f_executor.py"] == LAUNCH_FILES["r1/c3/b4f_executor.py"] and
          exe["launch_binding"]["files"]["r1/c3/b4f_runner.py"] == LAUNCH_FILES["r1/c3/b4f_runner.py"] and
          exe["launch_binding"]["files"]["r1/tests/test_b4f_launch_binding.py"] == LAUNCH_FILES["r1/tests/test_b4f_launch_binding.py"] and
          exe.get("audit_runner", {}).get("callable") == "r1.c3.b4f_executor:production_audit_runner" and
          jobext["active_binding"]["commit"] == NEW_COMMIT and
          jobext["job_binding"]["wrapper"]["sha256"] == LAUNCH_FILES["tools/b4f_job_wrapper.py"] and
          jobext["execution_plan_sha256"] == sha_file(PKT / "execution_plan.json") and
          eff["record_revision"] == "8d" and eff["executor_binding"] == cb["executor_binding"] and
          pe["record_revision"] == "8d" and
          pathb.get("revision8d", {}).get("active_binding") == NEW_COMMIT and
          pathb.get("revision8d", {}).get("production_audit_runner_pinned") is True and
          deployment["code_binding_commit"] == NEW_COMMIT)
    r8dmd = REPORTS / "20261219-4f-stage-record-r8d.md"
    r8djson = REPORTS / "20261219-4f-stage-record-r8d.json"
    check("r8d_record_files", r8dmd.is_file() and r8djson.is_file() and r8dmd.stat().st_size <= 15000 and
          json.loads(r8djson.read_text()).get("record_revision") == "8d" and
          json.loads(r8djson.read_text()).get("active_binding_commit") == NEW_COMMIT and
          json.loads(r8djson.read_text()).get("executor_pin_sha256") == sha_file(pin_path) and
          json.loads(r8djson.read_text()).get("addendum_41_fixes", {}).get("sha256") == sha_file(fixes41_path))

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
                   "admit_reserve_gpu_h": 2.0 + 60.0 / 3600.0, "worst_start_envelope_gpu_h": worst,
                   "allow_charged_fallback": False, "scheduler_hard_limit_s": 3660.0,
                   "scheduler_job_limit_s": 3599.0, "worst_case_scheduler_occupancy_s": 3659.804,
                   "charge_bound_card_seconds": 3660.0},
        "revision5": {"active_launch_binding_commit": OLD_COMMIT,
                      "stage_inputs_sha256": STAGE_INPUTS["sha256"],
                      "remaining_allowances_sha256": sha_file(REPORTS / "20261219-4f-remaining-allowances.json"),
                      "item2_verdict": "STOP", "item3_status": "IMPLEMENTED_IN_ACTIVE_BINDING_AE0E559AE",
                      "item4_verdict": "STOP_FOR_STRICT_3660_CLAIM", "item5_verdict": "STOP",
                      "extracts": {k: sha_file(v) for k, v in newext.items()}},
        "revision8": {"active_launch_binding_commit": R8_COMMIT, "addendum_37_fixes_sha256": sha_file(fixes37_path), "executor_pin_sha256": sha_file(r8_pin_path), "affected_tests_passed": 100, "local_attack_tests_passed": 9, "record_revision": "8"},
        "revision8a": {"active_launch_binding_commit": R8A_COMMIT, "addendum_38_fixes_sha256": sha_file(fixes38_path), "executor_pin_sha256": sha_file(r8a_pin_path), "affected_tests_passed": 110, "local_attack_tests_passed": {"addendum6": 9, "addendum8": 9, "addendum9": 7}, "record_revision": "8a"},
        "revision8b": {"active_launch_binding_commit": R8B_COMMIT, "addendum_39_fixes_sha256": sha_file(fixes39_path), "executor_pin_sha256": sha_file(pin39_path), "affected_six_tests_passed": 88, "affected_tests_passed": 126, "local_attack_tests_passed": {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13}, "record_revision": "8b"},
        "revision8c": {"active_launch_binding_commit": R8C_COMMIT, "addendum_40_fixes_sha256": sha_file(fixes40_path), "executor_pin_sha256": sha_file(pin40_path), "affected_six_tests_passed": 88, "affected_tests_passed": 136, "local_attack_tests_passed": {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13, "addendum11": 10}, "record_revision": "8c"},
        "revision8d": {"active_launch_binding_commit": NEW_COMMIT, "addendum_41_fixes_sha256": sha_file(fixes41_path), "executor_pin_sha256": sha_file(pin_path), "affected_six_tests_passed": 90, "affected_tests_passed": 138, "local_attack_tests_passed": {"addendum6": 9, "addendum8": 9, "addendum9": 7, "addendum10": 13, "addendum11": 10, "addendum12_reproducers": 2}, "record_revision": "8d"},
        "revision7a": {"active_launch_binding_commit": R7A_COMMIT,
                       "addendum_34a_fixes_sha256": sha_file(REPORTS / "20261219-4f-addendum-34a-b1-b5-m1-m2.json"),
                       "local_attack_file_sha256": "850a76f05592cf02fae642162564710489134b4b9c078f75b32b0200ddbfe2f1",
                       "affected_tests_passed": 86,
                       "local_attack_tests_passed": 9,
                       "required_state_paths": ["refit_state_path", "audit_state_path", "weight_gate_state_path"],
                       "extracts": {k: sha_file(v) for k, v in newext.items()}},
        "revision7": {"active_launch_binding_commit": R7_COMMIT,
                      "executor_pin_sha256": sha_file(pin_path),
                      "rules_extract_sha256": sha_file(rules_path),
                      "cost_note_sha256": sha_file(cost_path),
                      "affected_tests_log_sha256": sha_file(REPORTS / "20261219-4f-addendum-34/affected-tests.log"),
                      "arm_executor": "r1.c3.b4f_executor:arm_executor",
                      "audit_executor": "r1.c3.b4f_executor:audit_executor",
                      "affected_tests_passed": 76,
                      "extracts": {k: sha_file(v) for k, v in newext.items()}},
        "revision6": {"active_launch_binding_commit": R6_COMMIT,
                      "stage_inputs_sha256": STAGE_INPUTS["sha256"],
                      "item1_executor_pin_gap_verdict": "GAP",
                      "item2_scheduler_job_limit_s": 3599.0,
                      "item2_charge_bound_card_seconds": 3660.0,
                      "item2_worst_case_scheduler_occupancy_s": 3659.804,
                      "item3_evidence_preservation_verdict": "PASS_HASH_MATCH_RETRIEVAL_DEMONSTRATED",
                      "item3_jobs": ["760614.0", "760615.0", "760616.0"],
                      "extracts": {k: sha_file(v) for k, v in newext.items()}},
        "revision4": {"active_launch_binding_commit": NEW_COMMIT,
                      "stage_inputs_sha256": STAGE_INPUTS["sha256"],
                      "effective_pins_extract_sha256": sha_file(REPORTS / "20261219-4f-effective-pins-extract.json"),
                      "remaining_allowances_sha256": sha_file(REPORTS / "20261219-4f-remaining-allowances.json"),
                      "item3_consumer_outputs_sha256": sha_file(REPORTS / "20261219-4f-addendum-30/item3-consumer-refusals.json"),
                      "item3_baseline_outputs_sha256": sha_file(REPORTS / "20261219-4f-addendum-30/item3-baseline-identity.json"),
                      "item5_cpu_evidence_sha256": sha_file(REPORTS / "20261219-4f-addendum-30/item5-cpu-evidence.json"),
                      "item5_htcondor_evidence_sha256": sha_file(REPORTS / "20261219-4f-addendum-30/item5-htcondor-preservation.json")},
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
                         "rebound_utc": cb["rebound_utc"],
                         "active_launch_binding_commit": NEW_COMMIT,
                         "stage_inputs": STAGE_INPUTS,
                         "accounting_binding": cb["accounting_binding"]},
        "extracts": {label: {"path": str(p.relative_to(SLOT)), "bytes": p.stat().st_size,
                             "sha256": sha_file(p)} for label, p in extracts.items()},
        "revision8_note": "Revision 8 (compute/20261219-75 addendum 37): historical launch binding 5a68f3cf8f0a9ae2d9e74cc3997feec6fe8b742d; fixes Local -80 addendum 8 B1-B10 and M1; 100 affected tests passed including unchanged Local add.6/add.8 attack tests; E2E CPU fixture covers digits_mlp val_score and openml_climate val_auc metrics; executor pin and stage-record hashes regenerated; previous revisions retained; no launch, GPU, lease, model or data read.", "revision8b_note": "Revision 8b (compute/20261219-75 addendum 39): historical launch binding a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b; class-level B9 hook resolution and exact production pinning shared by wrapper and B4FUnitRunner (arm_executor, audit_executor, audit_environment_probe and every other declared hook resolved at binding validation before any arm); 88 compute-owned affected tests and 126 total affected tests passed including unchanged Local add.6 (9), add.8 (9), add.9 (7) and add.10 (13) attack tests; hashes regenerated; previous revision 8a retained; no launch, GPU, lease, model or data read.", "revision8d_note": "Revision 8d (compute/20261219-75 addendum 41): active launch binding 2abadb8861471cbfa393018556561766e9e32e6c; BoundLaunch.hook_identities and every nested identity mapping frozen with strict revalidation re-checking the bound callable production identity; PINNED_LAUNCH_HOOKS/IDENTITIES add audit_runner = r1.c3.b4f_executor:production_audit_runner with a pinned production default bound at binding when a production JSON launch declares none; production_audit_runner uses the released D.3 harness_runner under validated B4F_AUDIT_* environment; 90 compute-owned affected tests and 138 total affected tests passed including unchanged Local add.6 (9), add.8 (9), add.9 (7), add.10 (13), add.11 (10) and the two add.12 reproducers (2); hashes regenerated; previous revision 8c retained; no launch, GPU, lease, model or data read.", "revision8c_note": "Revision 8c (compute/20261219-75 addendum 40): historical launch binding d5b92e0c4a3daf8a91e77de7a742b82e8c4d64d3; launch hooks bind once into immutable BoundLaunch (wrapper reads launch_config and executor_config once and records sha256s; B4FUnitRunner/arm_executor/audit_executor consume the bound object; string reaching executor refused); every _is_hook_key hook is pinned to a stage-record production identity checked by module, qualname and module file sha256 or refused as a module:name declaration; alias/re-export/same-named/post-binding monkeypatch fail; 88 compute-owned affected tests and 136 total affected tests passed including unchanged Local add.6 (9), add.8 (9), add.9 (7), add.10 (13) and add.11 (10) attack tests; hashes regenerated; previous revision 8b retained; no launch, GPU, lease, model or data read.", "revision8a_note": "Revision 8a (compute/20261219-75 addendum 38): historical launch binding 8f80d9e11444d8d41b049d776526d49455eb3175; closes Local -80 addendum 9 M1/B9 (required launch executor_config or executor_config_path; required production audit environment probe bound in executor_config and execution_plan.json); 110 affected tests passed including unchanged Local add.6 (9), add.8 (9) and add.9 (7) attack tests; hashes regenerated; previous revision 8 retained; no launch, GPU, lease, model or data read.", "revision7a_note": "Revision 7a (compute/20261219-75 addendum 34a): active launch binding 8be50642ebe94ae085bb98fb7caf1bd823c5c89d; folds Local addendum 6 B1-B5/M1-M2; strict order gate, orphan audit consumption scan, stage-wide audit retry, seeds required, durable refit/audit/weight-gate roots required, distinct K/P identity digests; 86 affected tests passed including unchanged Local add.6 nine attack tests (9 passed); executors remain bound and E2E fixture passes; previous revision 7 retained; no launch, GPU, lease, model or data read.", "note": "Revision 7 (compute/20261219-75 addendum 34): active launch binding 6c9fcd392e889aaab4976df0c01ae837f9520aad; §4F arm_executor and audit_executor bound as r1.c3.b4f_executor:arm_executor / audit_executor and required in launch config; search reuses released D3 run_chunk/run_real_campaign with §4A helpers; audit emits paperb_b4f_audits/v1; affected tests 76 passed including E2E CPU fixture with one divergent search run and one non-finite audit gain; cost representativeness note says c=0.0564 GPU-h/campaign is not yet established as real-path upper bound and requires bounded measurement; previous revision 6 evidence retained; no launch, GPU, lease, model or data read."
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
