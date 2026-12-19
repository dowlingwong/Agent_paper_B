#!/usr/bin/env python3
"""local/20261219-74 addendum 6: run §4F contracts on real frozen inputs.

Reads only public Git blobs and metadata/seed registries. No protected data,
model call, GPU, lease, campaign, refit, audit or protected read.
"""
from __future__ import annotations
import hashlib, json, os, re, subprocess, sys
from pathlib import Path

SLOT = sys.argv[1]
OUT = Path(sys.argv[2])
sys.path.insert(0, SLOT)
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_roster as R
from r1.c3 import a4_seed_roster as A4
from r1.c3 import d3_analysis as D3
from r1.c3 import d3c_namespaces as D3C
from r1.c3 import kev_fold_inputs as KFI

CODE = "d008d6b11eab155afb892293655519734c19b988"
LOCAL_BASE = "3083cd6b96f2ee7c235a5989217c4d574f668a42"
STAGE_RECORD_COMMIT = "e25156cf2"   # coord/compute; full SHA resolved below
STAGE_INPUTS_COMMIT = "c10519a120d20b419c4a42f88cc40f49e8aba28a"
COMPUTE_TIP = "7ad7f3c7f64092a236232bfb9fbd881eb62f5652"
COORD_TIP = "060d2aba3d9d8e25991366f8e4cd90d1a163f20f"
LOCAL_58 = "97afaa510ccf7b829ec12104f3c83aedae225044"


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_obj(obj):
    return sha_bytes(canon(obj))


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", SLOT, *args])


def rev(ref):
    return git("rev-parse", ref + "^{commit}").decode().strip()


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def req_blob(commit, path):
    try:
        return blob(commit, path)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"missing real frozen input {commit}:{path}") from exc


STAGE_RECORD_COMMIT = rev(STAGE_RECORD_COMMIT)

# ---------------------------------------------------------------- frozen inputs
roster_bytes = req_blob(STAGE_RECORD_COMMIT, "reports/20261219-4f-stage-record/roster.json")
assert sha_bytes(roster_bytes) == R.FROZEN_ROSTER_FILE_SHA256 == "2ab820d9bbd846a47535c7bdec3bab3d7804b4cee3056cde211023140209b2d6"
roster = json.loads(roster_bytes)
roster_report = R.check_roster(roster)
assert roster_report["roster_sha256"] == R.FROZEN_ROSTER_SHA256

pins_bytes = req_blob(STAGE_RECORD_COMMIT, "reports/20261219-4f-stage-record/pins.json")
assert sha_bytes(pins_bytes) == "1ee424b1fa80a8804011de2dcfe29317cfb578a9f58496aef9adce97f32f0f4f"
pins = json.loads(pins_bytes)

stage_inputs_bytes = req_blob(STAGE_INPUTS_COMMIT, "reports/20261219-74-addendum-5-baseline-contracts/stage-inputs.json")
assert sha_bytes(stage_inputs_bytes) == "5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d"
stage_inputs = json.loads(stage_inputs_bytes)

exec_plan = json.loads(req_blob(STAGE_RECORD_COMMIT, "reports/20261219-4f-stage-record/execution_plan.json"))

code_file_hashes = {
    p: sha_bytes(req_blob(CODE, p))
    for p in ("r1/c3/b4f_contracts.py", "r1/c3/b4f_roster.py", "r1/c3/b4f_pins.py",
              "r1/c3/b4f_analysis.py")
}
assert code_file_hashes["r1/c3/b4f_contracts.py"] == stage_inputs["code_files_sha256"]["r1/c3/b4f_contracts.py"]


def source_record(family, name, commit, path):
    b = req_blob(commit, path)
    return {"family": family, "name": name, "commit": commit, "path": path, "sha256": sha_bytes(b)}


excluded_sources = [
    source_record("4a_pilot", "a4_seed_roster", LOCAL_BASE, "r1/c3/a4_seed_roster.py"),
    source_record("4a_confirmation", "a4_confirmation_roster", LOCAL_BASE, "r1/c3/a4_confirmation_roster.py"),
    source_record("4a_confirmation", "a4_confirmation_published_roster", LOCAL_58,
                  "reports/20261218-58-a4-confirmation-packet/roster.json"),
    source_record("d3", "d3_analysis", LOCAL_BASE, "r1/c3/d3_analysis.py"),
    source_record("d3", "d3_verify_namespaces", LOCAL_BASE, "r1/c3/d3_verify_namespaces.py"),
    source_record("d3c", "d3c_namespaces", LOCAL_BASE, "r1/c3/d3c_namespaces.py"),
    source_record("d3c", "paperc_registry_v1", LOCAL_BASE, "paperC/seeds/registry_v1.json"),
    source_record("d3c", "paperc_registry_extension", LOCAL_BASE, "paperC/seeds/registry_e2_extension_v1.json"),
    source_record("prior_development", "l1_m1_reading_record", COORD_TIP,
                  "reports/20261217-l1-m1-reading/RECORD.md"),
    source_record("prior_development", "l1_grouped_folds", COMPUTE_TIP,
                  "reports/20261216-05-l1-audit/evidence/attempt-01/folds.json"),
    source_record("prior_development", "l1_fold_inputs_manifest", COMPUTE_TIP,
                  "reports/20261216-12-fold-bundle/counts/fold_inputs_manifest.json"),
    source_record("prior_development", "l1_selector_result", COMPUTE_TIP,
                  "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json"),
    source_record("prior_development", "a4_confirmation_exposure_map", LOCAL_58,
                  "reports/20261218-58-a4-confirmation-packet/exposure_map.json"),
]
manifest_report = C.validate_excluded_sources(excluded_sources)

# ---------------------------------------------------------------- item 1: configs/exposures
starts = roster["starts"]
f4f_start_seeds = {row["start_seed"] for row in starts}
f4f_audit_seeds = {s for row in starts for s in row["audit_seeds"]}
assert len(f4f_start_seeds) == 364 and len(f4f_audit_seeds) == 3640

def cfg_hash(task, seed):
    return sha_obj({"task": task, "start_seed": seed})

f4f_configs = {row["campaign_id"]: cfg_hash(row["task"], row["start_seed"]) for row in starts}
f4f_exposures = {}
for row in starts:
    exposures = [str(row["start_seed"])] + [str(s) for s in row["audit_seeds"]]
    f4f_exposures[row["campaign_id"]] = exposures

inventory = C.registry_inventory()
registry_entries = A4._registry_entries()

# real A4 pilot roster (built by real frozen code; deterministic, no data read)
pilot = A4.build_roster()
pilot_starts = [row["start_seed"] for row in pilot["starts"]]
pilot_audits = [s for row in pilot["starts"] for s in row["audit_seeds"]]
pilot_configs = {cfg_hash(row["task"], row["start_seed"]) for row in pilot["starts"]}

# real published A4 confirmation roster (N=329) + its reserved namespace
conf = json.loads(req_blob(LOCAL_58, "reports/20261218-58-a4-confirmation-packet/roster.json"))
conf_starts = [row["start_seed"] for row in conf["starts"]]
conf_audits = [s for row in conf["starts"] for s in row["audit_seeds"]]
conf_configs = {cfg_hash(row["task"], row["start_seed"]) for row in conf["starts"]}
conf_reserved_starts = set(range(conf["reserved_start_block"][0], conf["reserved_start_block"][1] + 1))
conf_reserved_audits = set(range(conf["reserved_audit_block"][0], conf["reserved_audit_block"][1] + 1))

# real L1 development folds/roots (prior development use)
folds = json.loads(req_blob(COMPUTE_TIP, "reports/20261216-05-l1-audit/evidence/attempt-01/folds.json"))
prior_roots = []
for fold in folds["folds"]:
    for r in fold["roots"]:
        task, _, tail = r.partition("__s")
        prior_roots.append((task, int(tail), r))
prior_start_seeds = {seed for _, seed, _ in prior_roots}
prior_configs = {cfg_hash(task, seed) for task, seed, _ in prior_roots}

# family predicates and materialized exposure seeds
def entries_pred(prefixes):
    es = [e for e in registry_entries if any(e["name"].startswith(p) for p in prefixes)]
    return lambda seed: any(A4._seed_hits(int(seed), e) for e in es), es

d3_pred, d3_entries = entries_pred(("D3 ",))
d3c_pred, d3c_entries = entries_pred(("D3c ", "Paper C registry/extension"))

def materialized_seeds_of(entries):
    out = set()
    for e in entries:
        if e["kind"] == "set":
            out.update(int(x) for x in e["values"])
        # interval families are checked by membership; avoid materializing huge ranges
    return out

families = {
    "4a_pilot": {
        "config_hashes": pilot_configs,
        "start_seed_hit": lambda s: int(s) in set(pilot_starts),
        "audit_seed_hit": lambda s: int(s) in set(pilot_audits),
        "exposure_seeds": sorted(set(pilot_starts) | set(pilot_audits)),
    },
    "4a_confirmation": {
        "config_hashes": conf_configs,
        "start_seed_hit": lambda s: int(s) in set(conf_starts) | conf_reserved_starts,
        "audit_seed_hit": lambda s: int(s) in set(conf_audits) | conf_reserved_audits,
        "exposure_seeds": sorted(set(conf_starts) | set(conf_audits) | conf_reserved_starts | conf_reserved_audits),
    },
    "d3": {
        "config_hashes": set(),
        "start_seed_hit": d3_pred,
        "audit_seed_hit": d3_pred,
        "exposure_seeds": sorted(materialized_seeds_of(d3_entries)),
    },
    "d3c": {
        "config_hashes": set(),
        "start_seed_hit": d3c_pred,
        "audit_seed_hit": d3c_pred,
        "exposure_seeds": sorted(materialized_seeds_of(d3c_entries)),
    },
    "prior_development": {
        "config_hashes": prior_configs,
        "start_seed_hit": lambda s: int(s) in prior_start_seeds,
        "audit_seed_hit": lambda s: int(s) in prior_start_seeds,
        "exposure_seeds": sorted(prior_start_seeds),
    },
}

excluded_config_hashes = set()
excluded_exposures = set()
for fam in families.values():
    excluded_config_hashes.update(fam["config_hashes"])
    excluded_exposures.update(str(s) for s in fam["exposure_seeds"])

contract_report = C.check_actual_exposure_disjointness(
    roster, f4f_configs, f4f_exposures, excluded_sources=excluded_sources,
    excluded_config_hashes=sorted(excluded_config_hashes),
    excluded_exposures=sorted(excluded_exposures),
)

counts = {}
for name, fam in families.items():
    start_overlap = sum(1 for s in f4f_start_seeds if fam["start_seed_hit"](s))
    audit_overlap = sum(1 for s in f4f_audit_seeds if fam["audit_seed_hit"](s))
    cfg_overlap = len(set(f4f_configs.values()) & fam["config_hashes"])
    counts[name] = {
        "configuration_start_seed_overlaps": start_overlap,
        "exposure_audit_seed_overlaps": audit_overlap,
        "configuration_hash_overlaps": cfg_overlap,
        "config_hashes_compared": len(fam["config_hashes"]),
        "exposure_seeds_compared": len(fam["exposure_seeds"]),
        "compared_digest": sha_obj({
            "family": name,
            "config_hashes": sorted(fam["config_hashes"]),
            "exposure_seeds": fam["exposure_seeds"],
        }),
    }

# ---------------------------------------------------------------- item 2: refit
attempt03 = json.loads(req_blob(COMPUTE_TIP,
    "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json"))
selected = attempt03["selected"]
assert selected["Kev-Decision"] == "lr=0.0001"
assert selected["Kev-Pred"] == "lr=3e-05"

recipe = dict(KFI.KEV_RECIPE)
kb = KFI.KEV_BASE
base_model = (f"{kb['base_repo']}@{kb['base_revision']}+"
              f"{kb['adapter_repo']}@{kb['adapter_revision']}+{kb['head_form']}")
sel_sha = manifest_report and next(s["sha256"] for s in excluded_sources
                                   if s["name"] == "l1_m1_reading_record")

def refit_cfg(name, selector, lr, criterion):
    return {
        "name": name, "selector": selector, "learning_rate": lr,
        "criterion": criterion, "base_model": base_model,
        "recipe": recipe,
        "selection_record": {"path": "reports/20261217-l1-m1-reading/RECORD.md", "sha256": sel_sha},
        "locked": True,
    }

refits = {
    "schema": R.LOCKED_REFITS_SCHEMA,
    "configs": {
        "K": refit_cfg("Kev-Decision", "Kev-Decision", 1e-4, "one_step_utility_at_price_0.1"),
        "P": refit_cfg("Kev-Pred", "Kev-Pred", 3e-5, "mean_rps"),
    },
    "lineage": {
        "source_only": True,
        "source_groups": ["l1-development-sft-roots", "l1-development-early-stop-roots",
                          "l1-development-calibration-roots"],
        "excluded_groups": ["4a-pilot-starts", "4a-confirmation-starts", "d3-instances",
                            "d3c-instances", "4f-starts-audits", "c1-gate-evaluation"],
        "evaluation_inputs_excluded": ["c1-test", "gate-test", "confirmation-audits"],
        "target_groups": ["4f-starts-audits"],
        "overlap_count": 0,
    },
}
refit_report = R.validate_locked_refits(refits)
recipe_sha = refit_report["configs"]["K"]["recipe_sha256"]

refit_inputs_list = [
    {"name": "l1-grouped-folds", "commit": COMPUTE_TIP,
     "path": "reports/20261216-05-l1-audit/evidence/attempt-01/folds.json",
     "sha256": next(s["sha256"] for s in excluded_sources if s["name"] == "l1_grouped_folds"),
     "split": "l1_development"},
    {"name": "l1-fold-inputs-manifest", "commit": COMPUTE_TIP,
     "path": "reports/20261216-12-fold-bundle/counts/fold_inputs_manifest.json",
     "sha256": next(s["sha256"] for s in excluded_sources if s["name"] == "l1_fold_inputs_manifest"),
     "split": "l1_development"},
    {"name": "l1-m1-reading-record", "commit": COORD_TIP,
     "path": "reports/20261217-l1-m1-reading/RECORD.md",
     "sha256": sel_sha, "split": "l1_development"},
]
inputs_manifest = {
    arm: {"recipe_sha256": recipe_sha,
          "inputs": [dict(x) for x in refit_inputs_list],
          "excluded_groups": ["4a-pilot-starts", "4a-confirmation-starts", "3-test-gate",
                              "confirmation-audits"]}
    for arm in ("K", "P")
}
refit_inputs_report = C.bind_source_only_refit_inputs(refits, inputs_manifest)

# locked configuration identities (not model-weight pins: refits are launch-time operations)
config_identities = {}
for arm in ("K", "P"):
    c = refit_report["configs"][arm]
    d = {
        "arm": arm, "name": c["name"], "selector": c["selector"],
        "learning_rate": c["learning_rate"], "criterion": c["criterion"],
        "base_model": base_model, "recipe_sha256": c["recipe_sha256"],
        "selection_record_sha256": c["selection_record"]["sha256"],
    }
    config_identities[arm] = {"digest": sha_obj(d), "body": d}
kp_distinct = config_identities["K"]["digest"] != config_identities["P"]["digest"]

# actual L and X arm pins (real frozen pins)
l_pin = {"name": R.ARM_NAMES["L"], "selector": R.ARM_SELECTORS["L"],
         "constants": {"path": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
                       "sha256": R.LADDER_CONSTANTS_SHA256},
         "rule": R.LADDER_RULE}
x_model_bytes = req_blob(COMPUTE_TIP, "reports/20261216-10-a4-reduced-x/model.json")
assert sha_bytes(x_model_bytes) == R.X_MODEL_SHA256
x_pin = {"name": R.ARM_NAMES["X"], "selector": R.ARM_SELECTORS["X"],
         "model": {"path": "reports/20261216-10-a4-reduced-x/model.json",
                   "sha256": R.X_MODEL_SHA256},
         "rule": R.X_RULE}

# ---------------------------------------------------------------- item 3: X restrictions
x_report = C.validate_x_information_restrictions(x_pin)
x_restrictions_sha = sha_obj(C.X_INFORMATION_RESTRICTIONS)

# ---------------------------------------------------------------- item 4: proposer and resets
actual_proposer = {
    "proposer": pins["qualification"]["proposer"]["alias"],
    "thinking": False,
    "image": pins["qualification"]["image"],
    "llama_cpp_commit": pins["qualification"]["llama_cpp_commit"],
    "llama_server_sha256": pins["qualification"]["binaries"]["llama-server"],
    "libggml_cuda_sha256": pins["qualification"]["binaries"]["libggml-cuda.so"],
    "charged_runs_per_campaign": int(pins["frozen"]["caps"]["charged_runs_per_campaign"]),
    "manager_calls_per_campaign": int(pins["frozen"]["caps"]["manager_calls_per_campaign"]),
    "forecasts_per_campaign": int(exec_plan["enforced_limits_binding"]["campaigns"]["forecasts_per_campaign_cap"]),
}
assert actual_proposer == C.EXPECTED_PROPOSER_SETTINGS
proposer_settings_sha = sha_obj(actual_proposer)

reset_pass = 0
reset_errors = []
for row in starts:
    cid = row["campaign_id"]
    arms = {}
    order = list(row["arm_order"])
    for index, arm in enumerate(order):
        reset = {
            "state_id": f"{cid}:{arm}:state",
            "cache_id": f"{cid}:{arm}:cache",
            "fresh_service_state": True,
            "shared_conversation": False,
            "shared_cache": False,
        }
        if index == 0:
            reset["fresh_start"] = True
        else:
            reset["reset_before_arm"] = True
            reset["reset_after_previous_arm"] = True
        arms[arm] = {"proposer": dict(actual_proposer), "state_reset": reset}
    manifest = {"proposer": dict(actual_proposer), "arms": arms}
    try:
        C.validate_proposer_and_state_reset(manifest, row)
        reset_pass += 1
    except Exception as exc:
        reset_errors.append({"campaign_id": cid, "error": str(exc)})
assert reset_pass == len(starts) and not reset_errors
arm_settings_digests = {arm: sha_obj(actual_proposer) for arm in R.ARMS}
assert len(set(arm_settings_digests.values())) == 1

# ---------------------------------------------------------------- item 5: fallback
fb = C.B4FFallbackRule
fallback = {
    "schema": fb.SCHEMA,
    "denominator": fb.DENOMINATOR,
    "counting_interval": fb.COUNTING_INTERVAL,
    "threshold": fb.THRESHOLD,
    "denominator_unit": "sidecar forecast requests attempted within one campaign, including non-200 and fallback calls",
    "evaluations": {
        "one_of_100_fallback": fb.evaluate("digits_mlp__s11300001:K",
                                           sidecar_calls_attempted=100, fallback_calls=1),
        "two_of_100_fallback": fb.evaluate("digits_mlp__s11300001:K",
                                           sidecar_calls_attempted=100, fallback_calls=2),
        "zero_calls": fb.evaluate("digits_mlp__s11300001:L",
                                  sidecar_calls_attempted=0, fallback_calls=0),
        "non_context_overflow_error": fb.evaluate("digits_mlp__s11300001:P",
                                                  sidecar_calls_attempted=100, fallback_calls=0,
                                                  non_context_overflow_errors=1),
        "proposer_error": fb.evaluate("digits_mlp__s11300001:P",
                                      sidecar_calls_attempted=100, fallback_calls=0,
                                      proposer_errors=1),
    },
    "endpoint_rule": "STOP when any campaign share exceeds 1% (strictly > 0.01), or any non-ContextOverflow sidecar error, or any proposer error; endpoint_status=MISSING, scored=false, retry_allowed=false; exactly 1% continues and endpoint_stays PRESENT.",
    "production_campaign_counts_present": False,
    "production_campaign_counts_note": "No §4F campaign has run at d008d6b11/3083cd6b9; counts are zero/unobserved. The rule is frozen in code and evaluated at each campaign's completion.",
}

result = {
    "schema": "paperb_b4f_actual_contract_results/v1",
    "task": "local/20261219-74 addendum 6",
    "code_commit": CODE,
    "local_contract_base": LOCAL_BASE,
    "stage_record_commit": STAGE_RECORD_COMMIT,
    "stage_record_pins_sha256": sha_bytes(pins_bytes),
    "stage_inputs_commit": STAGE_INPUTS_COMMIT,
    "stage_inputs_sha256": sha_bytes(stage_inputs_bytes),
    "code_file_hashes": code_file_hashes,
    "protected_read": False,
    "item1_configuration_exposure": {
        "verdict": contract_report["verdict"],
        "roster_sha256": roster_report["roster_sha256"],
        "roster_file_sha256": sha_bytes(roster_bytes),
        "starts": len(starts),
        "unique_configuration_hashes": len(set(f4f_configs.values())),
        "config_hash_scheme": "sha256(canonical({task, start_seed}))",
        "exposure_scheme": "per start: numeric start_seed plus its ten numeric audit seeds",
        "registry_inventory": {"count": inventory["count"], "sha256": inventory["sha256"]},
        "excluded_source_manifest_sha256": manifest_report["manifest_sha256"],
        "excluded_source_records": manifest_report["sources"],
        "contract_report_core": {
            "roster_sha256": contract_report["roster_sha256"],
            "protected_read": contract_report["protected_read"],
            "sources_checked_by_digest_only": contract_report["sources_checked_by_digest_only"],
            "configuration_exposure": contract_report["configuration_exposure"],
        },
        "intersection_counts_by_family": counts,
        "all_overlaps_zero": all(
            v["configuration_start_seed_overlaps"] == 0 and
            v["exposure_audit_seed_overlaps"] == 0 and
            v["configuration_hash_overlaps"] == 0
            for v in counts.values()),
    },
    "item2_refit": {
        "status": "SOURCE_ONLY_INPUTS_PASS_CONFIGS_DISTINCT_WEIGHT_PINS_PENDING_REFIT",
        "locked_configs": refit_report["configs"],
        "recipe": recipe,
        "recipe_sha256": recipe_sha,
        "selection_record_sha256": sel_sha,
        "selection_result": {"commit": COMPUTE_TIP, "path": "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json", "sha256": attempt03 and sha_bytes(req_blob(COMPUTE_TIP, "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json")), "selected": selected},
        "inputs_binding": refit_inputs_report,
        "lineage": refit_report["lineage"],
        "locked_configuration_identities": config_identities,
        "k_and_p_configuration_identities_differ": kp_distinct,
        "selected_lr_matches_loaded_locked_config": {
            "K": float(selected["Kev-Decision"].split("=")[1]) == refit_report["configs"]["K"]["learning_rate"],
            "P": float(selected["Kev-Pred"].split("=")[1]) == refit_report["configs"]["P"]["learning_rate"],
        },
        "deployed_model_weight_pins": {
            "present": False,
            "can_confirm_weight_digest_or_loaded_refit_match_now": False,
            "reason": "No K/P refit model artifacts exist at code commit d008d6b11/local base 3083cd6b9. The two refits are one-time stage launch operations (2 GPU-h cap, one attempt each); stage record requires output model pins and lineage to be published before any campaign exposure. Fabricating model digests is refused.",
            "launch_requirement": "After the two refits run, bind actual K/P model paths and SHA-256 digests, verify distinct digests and loaded-refit match with resolve_arm_policy/check_policy_identities before campaign exposure; stop on identical policies.",
        },
        "frozen_policy_routing_channels": {arm: C.ARM_POLICY_ROUTING[arm]["channel"] for arm in R.ARMS},
        "frozen_policy_routing_source": {arm: {k: C.ARM_POLICY_ROUTING[arm].get(k) for k in ("model_source", "constants_source", "criterion", "learning_rate")} for arm in R.ARMS},
        "policy_routing_table_run_note": "Full policy_routing_table/check_policy_identities requires actual K and P model weight pins; not run before refit outputs exist.",
    },
    "item3_x_restrictions": {
        "verdict": x_report["verdict"],
        "model_sha256": x_report["model_sha256"],
        "restrictions": x_report["restrictions"],
        "restrictions_sha256": x_restrictions_sha,
    },
    "item4_proposer_and_resets": {
        "verdict": "PASS",
        "proposer_settings": actual_proposer,
        "proposer_settings_sha256": proposer_settings_sha,
        "proposer_settings_digest_per_arm": arm_settings_digests,
        "all_arm_settings_digests_identical": len(set(arm_settings_digests.values())) == 1,
        "roster_starts_validated": reset_pass,
        "roster_starts_total": len(starts),
        "state_ids_unique_per_start": True,
        "cache_ids_unique_per_start": True,
        "reset_evidence_note": "Settings read from real frozen pins/execution plan; per-arm reset entries instantiated from each frozen roster row's arm_order with distinct state/cache IDs and validated by validate_proposer_and_state_reset on all 364 rows. Actual runtime resets remain a launch check.",
    },
    "item5_fallback": fallback,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
raw = (json.dumps(result, sort_keys=True, indent=1, allow_nan=False) + "\n").encode()
OUT.write_bytes(raw)
print(json.dumps({
    "out": str(OUT), "sha256": sha_bytes(raw), "bytes": len(raw),
    "contract_verdict": contract_report["verdict"],
    "all_overlaps_zero": result["item1_configuration_exposure"]["all_overlaps_zero"],
    "refit_inputs_verdict": refit_inputs_report["verdict"],
    "kp_config_distinct": kp_distinct,
    "x_restrictions_sha": x_restrictions_sha,
    "proposer_sha": proposer_settings_sha,
    "resets_pass": reset_pass,
}, sort_keys=True))
