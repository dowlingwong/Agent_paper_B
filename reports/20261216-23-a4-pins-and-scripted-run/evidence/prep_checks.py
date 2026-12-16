#!/home/dwong/anaconda3/bin/python3
"""No-service checks for the §4A /work root (compute/20261216-21)."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path("/work/dwong/pbc-20261216-19-a4")
SRC = ROOT / "src"
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PREP = Path("/tmp/pbc-20261216-23-prep")
EV = PREP / "evidence"
TMP = PREP / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
EV.mkdir(parents=True, exist_ok=True)
for p in (HARNESS / "src", SRC, PYDEPS):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import r1.c3.a4_pilot_batch as PB
import r1.c3.a4_campaign_runner as R
import r1.c3.d3.adapter as A
import r1.c3.d3.campaign_chunk as CC

CODE = os.environ.get("A4_CODE_COMMIT") or subprocess.check_output(
    ["git", "-C", "/work/dwong/pbc-20261216-19-a4/src", "rev-parse", "HEAD"], text=True).strip()
EXPECTED_BIND = {
    "x_model": ("x_model.json", "cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d"),
    "donor_counts": ("donor_counts_by_cell_and_fold.json", "73b81bbfa75baf4318c0db055dd332542e46371622a589530cf94b47b405a4e4"),
    "folds": ("folds.json", "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984"),
    "seed_registry": ("roster.json", "499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb"),
}
EXPECTED_LIMITS = {
    "pair_hours_first": 25.1, "pair_hours_retry": 2.5,
    "charged_runs_first": 2240, "charged_runs_retry": 224,
    "manager_requests_first": 8960, "manager_requests_retry": 896,
    "audit_cpu_hours": 4.3, "max_attempts": 2,
    "manager_request_timeout_s": 600.0,
    "bounded_pair_hours_per_campaign": 25.1 / 112,
}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(name, obj):
    (EV / name).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
    return obj

def main() -> int:
    out = {"ok": True, "checks": {}, "errors": []}
    def check(name, cond, detail=None):
        out["checks"][name] = {"ok": bool(cond), "detail": detail}
        if not cond:
            out["ok"] = False
            out["errors"].append(name)
    # Root file digests and root layout
    root_files = ["a4_job.py", "a4_start_check.py", "donor_counts_by_cell_and_fold.json",
                  "folds.json", "launch_wrapper.py", "lease_runner.py", "observed.json",
                  "pins-first-pair.json", "pins-full.json", "roster.json", "x_model.json"]
    root_sha = {n: sha(ROOT / n) for n in root_files if (ROOT / n).is_file()}
    dump("root_sha256.json", root_sha)
    check("root_files_present", all((ROOT / n).is_file() for n in root_files),
          sorted(set(root_files) - set(root_sha)))
    # src clone
    head = subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
    porcelain = subprocess.check_output(["git", "-C", str(SRC), "status", "--porcelain"], text=True).strip()
    check("src_head", head == CODE, head)
    check("src_clean", porcelain == "", porcelain)
    # pins validation and values
    pin_docs = {}
    for fname in ("pins-full.json", "pins-first-pair.json"):
        pins, pins_dir, pins_sha = PB.load_pins(ROOT / fname)
        pin_docs[fname] = pins
        limits = pins["limits"]
        expected_limits = dict(EXPECTED_LIMITS)
        expected_limits["audit_fits"] = 40 if fname == "pins-first-pair.json" else 2240
        check(f"{fname}_limits", limits == expected_limits,
              {"actual": limits, "expected": expected_limits})
        check(f"{fname}_code_commit", pins.get("code_commit") == CODE, pins.get("code_commit"))
        check(f"{fname}_paths",
              pins.get("repo_root") == str(SRC) and pins.get("harness_root") == str(HARNESS)
              and pins.get("observed_path") == str(ROOT / "observed.json")
              and pins.get("durable_root") == str(ROOT)
              and pins.get("batch_output_root") == str(ROOT / "batch-output"),
              {k: pins.get(k) for k in ("repo_root", "harness_root", "observed_path", "durable_root", "batch_output_root")})
        check(f"{fname}_cpu_affinity",
              pins.get("cpu_affinity") == "80-87" and pins.get("cpu_affinity_list") == list(range(80, 88))
              and pins["d3"]["route"].get("cpu_affinity") == "80-87",
              {"cpu_affinity": pins.get("cpu_affinity"), "route": pins["d3"]["route"].get("cpu_affinity")})
        bind_ok = True
        bind_detail = {}
        for key, (fname_b, digest) in EXPECTED_BIND.items():
            entry = pins["bindings"].get(key)
            ok = (isinstance(entry, dict) and entry.get("path") == str(ROOT / fname_b)
                  and entry.get("sha256") == digest and sha(ROOT / fname_b) == digest)
            bind_detail[key] = entry
            bind_ok = bind_ok and ok
        check(f"{fname}_bindings", bind_ok, bind_detail)
        check(f"{fname}_wrapper_and_lease",
              pins.get("launch_wrapper") == {"path": str(ROOT / "launch_wrapper.py"), "sha256": sha(ROOT / "launch_wrapper.py")}
              and pins.get("lease_runner") == {"path": str(ROOT / "lease_runner.py"), "sha256": sha(ROOT / "lease_runner.py")},
              {"launch_wrapper": pins.get("launch_wrapper"), "lease_runner": pins.get("lease_runner")})
        adm = pins.get("admissible_campaign_ids")
        check(f"{fname}_admissible", isinstance(adm, list) and len(adm) == (2 if fname == "pins-first-pair.json" else 112)
              and len(set(adm)) == len(adm), len(adm) if isinstance(adm, list) else adm)
        check(f"{fname}_no_tmp_path", "/tmp" not in json.dumps(pins), None)
        check(f"{fname}_raw_sha_known", len(pins_sha) == 64, pins_sha)
    full = pin_docs["pins-full.json"]
    first = pin_docs["pins-first-pair.json"]
    check("first_pair_ids",
          first.get("first_pair_campaign_ids") == full.get("first_pair_campaign_ids")
          == first.get("admissible_campaign_ids")
          and full.get("admissible_campaign_ids", [])[:2] == first.get("admissible_campaign_ids"),
          first.get("first_pair_campaign_ids"))
    # observed at rest
    observed = json.loads((ROOT / "observed.json").read_text())
    check("observed_at_rest_lease_false", observed.get("lease") is False, observed.get("lease"))
    check("observed_host_class", observed.get("real_host") == "deepthought2"
          and observed.get("proposer_model") == "gemma4_31b" and observed.get("model") == "NVIDIA L40S",
          {"real_host": observed.get("real_host"), "model": observed.get("model"), "proposer_model": observed.get("proposer_model")})
    # dry-run outputs from wrapper calls
    full_plan = json.loads((EV / "dryrun_full.json").read_text())
    first_plan = json.loads((EV / "dryrun_first.json").read_text())
    check("dryrun_schema", full_plan.get("dry_run") is True and first_plan.get("dry_run") is True, None)
    check("dryrun_counts", full_plan.get("campaigns") == 112 and len(full_plan.get("manifests", [])) == 112
          and first_plan.get("campaigns") == 2 and len(first_plan.get("manifests", [])) == 2,
          {"full": full_plan.get("campaigns"), "first": first_plan.get("campaigns")})
    full_map = {(m["campaign_id"], m["arm"]): m for m in full_plan.get("manifests", [])}
    first_map = {(m["campaign_id"], m["arm"]): m for m in first_plan.get("manifests", [])}
    common = sorted(set(full_map) & set(first_map))
    common_match = all(full_map[k]["manifest_sha256"] == first_map[k]["manifest_sha256"] for k in common)
    check("dryrun_common_manifest_digests",
          len(common) == 2 and common_match and set(first_map).issubset(set(full_map))
          and len(full_map) == 112,
          {"common": common, "common_count": len(common), "common_match": common_match,
           "first_subset_of_full": set(first_map).issubset(set(full_map))})
    check("dryrun_first_pair_are_first_two",
          (first_plan["manifests"][0]["campaign_id"], first_plan["manifests"][0]["arm"]) == tuple(first["first_pair_campaign_ids"][0].split(":"))
          and (first_plan["manifests"][1]["campaign_id"], first_plan["manifests"][1]["arm"]) == tuple(first["first_pair_campaign_ids"][1].split(":")),
          first["first_pair_campaign_ids"])
    check("dryrun_full_unique_digests",
          len({m["manifest_sha256"] for m in full_plan["manifests"]}) == 112, None)
    (EV / "manifest_digests_full.txt").write_text(
        "".join(f"{m['order']:03d}\t{m['campaign_id']}:{m['arm']}\t{m['manifest_sha256']}\n" for m in full_plan["manifests"]))
    (EV / "manifest_digests_first_pair.txt").write_text(
        "".join(f"{m['order']:03d}\t{m['campaign_id']}:{m['arm']}\t{m['manifest_sha256']}\n" for m in first_plan["manifests"]))
    dump("manifest_digests_full.json", full_plan["manifests"])
    dump("manifest_digests_first_pair.json", first_plan["manifests"])
    # real binding files all read with right digest
    roster = json.loads((ROOT / "roster.json").read_text())
    items = PB.build_plan(roster, full, repo_root=SRC)
    info = R.validate_manifest(items[0]["manifest_doc"], base_dir=ROOT, repo_root=SRC)
    try:
        verified = R.verify_binding_files(info)
        bind_refusal = {"ok": True, "verified": verified}
    except Exception as exc:
        bind_refusal = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    check("binding_files_verify", bind_refusal["ok"], bind_refusal)
    # at-rest observed record refused by released check_hardware
    try:
        chunk_manifest = info.d3.chunk_manifest()
        spec = CC.ChunkSpec(
            stage=R.STAGE, arm=info.arm, node=info.task, repetition=info.repetition,
            instance_seeds=(info.start_seed,), W=A.W, llm_cap=A.LLM_CAP,
            launcher=str(info.doc.get("a4", {}).get("launcher", "direct")),
            host=str(info.doc.get("a4", {}).get("host", "local")),
            campaign_model_source=dict(info.d3.campaign_model_source),
            notes={"a4_manifest_sha256": items[0]["manifest_sha256"],
                   "a4_manifest_path": "manifest_digests_first_pair.json",
                   "a4_binding": {"bindings": verified}},
        )
        try:
            CC.check_hardware(spec, observed, chunk_manifest)
            at_rest = {"refused": False}
        except CC.ChunkStop as exc:
            at_rest = {"refused": True, "error_type": "ChunkStop", "error": str(exc)}
    except Exception as exc:
        at_rest = {"refused": False, "error_type": type(exc).__name__, "error": str(exc)}
    check("at_rest_record_refused",
          at_rest.get("refused") is True and "lease" in str(at_rest.get("error", "")).lower(),
          at_rest)
    dump("at_rest_refusal.json", at_rest)
    # changed binding file refused
    changed = TMP / "x_model_changed.json"
    changed.write_bytes((ROOT / "x_model.json").read_bytes() + b"\n")
    changed_doc = json.loads(json.dumps(items[0]["manifest_doc"]))
    changed_doc["a4"]["bindings"]["x_model"]["path"] = str(changed)
    mpath = TMP / "manifest-changed-binding.json"
    mbytes = (json.dumps(changed_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    mpath.write_bytes(mbytes)
    msha = hashlib.sha256(mbytes).hexdigest()
    try:
        info2 = R.validate_manifest_for_load(mpath, msha, repo_root=SRC)
        R.verify_binding_files(info2)
        changed_binding = {"refused": False}
    except Exception as exc:
        changed_binding = {"refused": True, "error_type": type(exc).__name__, "error": str(exc)}
    check("changed_binding_refused", changed_binding.get("refused") is True, changed_binding)
    dump("changed_binding_refusal.json", changed_binding)
    # missing job id refused (batch API and all six shell scripts)
    missing_out = TMP / "missing-job-id-out"
    if missing_out.exists():
        import shutil; shutil.rmtree(missing_out)
    try:
        PB.run_batch(ROOT / "roster.json", ROOT / "pins-full.json", missing_out,
                     dry_run=False, job_id=None, repo_root=SRC, harness_root=HARNESS)
        batch_ref = {"refused": False}
    except Exception as exc:
        batch_ref = {"refused": True, "error_type": type(exc).__name__, "error": str(exc)}
    check("batch_missing_job_id_refused",
          batch_ref.get("refused") is True and not missing_out.exists(), batch_ref)
    script_refs = {}
    for script in sorted((ROOT / "scripts").glob("*.sh")):
        proc = subprocess.run(["bash", str(script)], capture_output=True, text=True, timeout=30)
        script_refs[script.name] = {"returncode": proc.returncode,
                                    "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()}
    check("scripts_missing_job_id_refused",
          len(script_refs) == 6 and all(v["returncode"] == 64 and "launcher job id is required" in v["stderr"]
                                        for v in script_refs.values()), script_refs)
    dump("missing_job_id_refusals.json", {"batch": batch_ref, "scripts": script_refs})
    # pin-file equivalence for shared keys
    diff_keys = sorted(k for k in set(full) | set(first) if full.get(k) != first.get(k))
    check("pin_files_differ_only_admissible_and_audit_fits",
          sorted(diff_keys) == ["admissible_campaign_ids", "limits"]
          and full["limits"]["audit_fits"] == 2240 and first["limits"]["audit_fits"] == 40,
          diff_keys)
    dump("pins_summary.json", {
        "pins_full_sha256": sha(ROOT / "pins-full.json"),
        "pins_first_pair_sha256": sha(ROOT / "pins-first-pair.json"),
        "launch_wrapper_sha256": sha(ROOT / "launch_wrapper.py"),
        "lease_runner_sha256": sha(ROOT / "lease_runner.py"),
        "a4_job_sha256": sha(ROOT / "a4_job.py"),
        "a4_start_check_sha256": sha(ROOT / "a4_start_check.py"),
        "code_commit": CODE,
        "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
        "x_model_sha256": EXPECTED_BIND["x_model"][1],
        "donor_counts_sha256": EXPECTED_BIND["donor_counts"][1],
        "folds_sha256": EXPECTED_BIND["folds"][1],
        "seed_registry_file_sha256": EXPECTED_BIND["seed_registry"][1],
        "first_pair_campaign_ids": first["first_pair_campaign_ids"],
        "admissible_full": 112,
        "admissible_first_pair": 2,
        "scripts_sha256": {p.name: sha(p) for p in sorted((ROOT / "scripts").glob("*.sh"))},
    })
    dump("prep_checks_result.json", out)
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out["ok"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
