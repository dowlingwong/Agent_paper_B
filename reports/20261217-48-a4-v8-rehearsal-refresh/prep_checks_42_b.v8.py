#!/home/dwong/anaconda3/bin/python3
"""No-service checks for the §4A /work root (compute/20261216-21)."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("A4_ROOT", "/work/dwong/pbc-20261216-19-a4"))
SRC = ROOT / "src"
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PREP = Path(os.environ.get("A4_PREP_DIR", "/tmp/pbc-20261217-27-prep"))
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
    ["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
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
EXPECTED_AUDIT_CACHE_TREES = {
    "openml_breast_w": "c07486003c351332ada3af669be284a94d929dba0568f7f6f87c2cd2ec0c623d",
    "openml_climate": "20bae0312d3750efc45632fe893e7b6a2719a907e3bfad46b47af5b8ad900c96",
    "openml_credit_approval": "f8560292acaba9713915f19307ea85c34d95c8a636463cef977bd134f6fa679a",
    "openml_ionosphere": "d6c036c746ef15dccd56637c1fa166430612bb6c95bc133ba217b4b2b0239635",
    "openml_sonar": "7946ab0063d6a627c59f3f9363a976377f7277fc4a02490a69a0517ca76f3cb3",
    "openml_wdbc": "0050c06b866ce8663b4b91654274d381115341a63151639509ac2dc8cc55a2a1",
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
    script_files = ["scripts/" + n for n in (
        "allocation_backstop.py", "allocation_common.py", "allocation_scope.py",
        "make_publication_list.sh", "pair_hours_watchdog.py", "resume_after_stop.sh",
        "run_audit.sh", "run_blinded_summary.sh", "start_continuation.sh",
        "start_first_pair.sh", "start_services.sh", "stop_services.sh")]
    check("scripts_present", all((ROOT / n).is_file() for n in script_files),
          sorted(n for n in script_files if not (ROOT / n).is_file()))
    # controller clientdeps folder and digest list
    cd_dir = ROOT / "clientdeps"
    cd_list = ROOT / "clientdeps.sha256"
    cd_inventory = sorted(p.relative_to(ROOT).as_posix() for p in cd_dir.rglob("*") if p.is_file()) if cd_dir.is_dir() else []
    cd_rows = []
    cd_bad = []
    if cd_list.is_file():
        for line in cd_list.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2 or len(parts[0]) != 64 or any(c not in "0123456789abcdef" for c in parts[0]):
                cd_bad.append("malformed:" + line[:80])
                continue
            digest, rel = parts
            cd_rows.append((digest, rel))
            target = ROOT / rel
            if (rel.startswith("/") or "\\" in rel or ".." in rel.split("/")
                    or not rel.startswith("clientdeps/") or target.is_symlink() or not target.is_file()):
                cd_bad.append("unsafe_or_missing:" + rel)
            elif not str(target.resolve()).startswith(str(cd_dir.resolve()) + os.sep):
                cd_bad.append("escapes:" + rel)
            elif sha(target) != digest:
                cd_bad.append("digest:" + rel)
    check("clientdeps_list_matches_folder",
          cd_dir.is_dir() and cd_list.is_file() and len(cd_rows) > 0
          and not cd_bad and sorted(rel for _d, rel in cd_rows) == cd_inventory,
          {"files": len(cd_inventory), "listed": len(cd_rows), "bad": cd_bad[:5],
           "missing_from_list": sorted(set(cd_inventory) - {rel for _d, rel in cd_rows})[:5],
           "extra_in_list": sorted({rel for _d, rel in cd_rows} - set(cd_inventory))[:5],
           "digest_list_sha256": sha(cd_list) if cd_list.is_file() else None})
    # src clone
    head = subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
    porcelain = subprocess.check_output(["git", "-C", str(SRC), "status", "--porcelain"], text=True).strip()
    check("src_head", head == CODE, head)
    check("src_clean", porcelain == "", porcelain)
    # pins validation and values
    pin_docs = {}
    for fname in ("pins-full.json", "pins-first-pair.json"):
        raw_pin_doc = json.loads((ROOT / fname).read_text())
        pins, pins_dir, pins_sha = PB.load_pins(ROOT / fname)
        pin_docs[fname] = pins
        def _same_path(a, b):
            return isinstance(a, str) and str(Path(a).resolve()) == str(Path(b).resolve())
        limits = pins["limits"]
        expected_limits = dict(EXPECTED_LIMITS)
        expected_limits["audit_fits"] = 40 if fname == "pins-first-pair.json" else 2240
        check(f"{fname}_limits", limits == expected_limits,
              {"actual": limits, "expected": expected_limits})
        check(f"{fname}_code_commit", pins.get("code_commit") == CODE, pins.get("code_commit"))
        check(f"{fname}_paths",
              _same_path(pins.get("repo_root"), SRC) and pins.get("harness_root") == str(HARNESS)
              and _same_path(pins.get("observed_path"), ROOT / "observed.json")
              and _same_path(pins.get("durable_root"), ROOT)
              and _same_path(pins.get("batch_output_root"), ROOT / "batch-output"),
              {k: pins.get(k) for k in ("repo_root", "harness_root", "observed_path", "durable_root", "batch_output_root")})
        check(f"{fname}_cpu_affinity",
              pins.get("cpu_affinity") == "80-87" and pins.get("cpu_affinity_list") == list(range(80, 88))
              and pins["d3"]["route"].get("cpu_affinity") == "80-87",
              {"cpu_affinity": pins.get("cpu_affinity"), "route": pins["d3"]["route"].get("cpu_affinity")})
        bind_ok = True
        bind_detail = {}
        for key, (fname_b, digest) in EXPECTED_BIND.items():
            entry = pins["bindings"].get(key)
            ok = (isinstance(entry, dict) and _same_path(entry.get("path"), ROOT / fname_b)
                  and entry.get("sha256") == digest and sha(ROOT / fname_b) == digest)
            bind_detail[key] = entry
            bind_ok = bind_ok and ok
        check(f"{fname}_bindings", bind_ok, bind_detail)
        check(f"{fname}_wrapper_and_lease",
              isinstance(pins.get("launch_wrapper"), dict) and _same_path(pins["launch_wrapper"].get("path"), ROOT / "launch_wrapper.py")
              and pins["launch_wrapper"].get("sha256") == sha(ROOT / "launch_wrapper.py")
              and isinstance(pins.get("lease_runner"), dict) and _same_path(pins["lease_runner"].get("path"), ROOT / "lease_runner.py")
              and pins["lease_runner"].get("sha256") == sha(ROOT / "lease_runner.py"),
              {"launch_wrapper": pins.get("launch_wrapper"), "lease_runner": pins.get("lease_runner")})
        check(f"{fname}_clientdeps_pin",
              isinstance(pins.get("clientdeps"), dict)
              and _same_path(pins["clientdeps"].get("path"), ROOT / "clientdeps")
              and _same_path(pins["clientdeps"].get("list_path"), ROOT / "clientdeps.sha256")
              and pins.get("clientdeps") == {
                  "path": pins["clientdeps"].get("path"),
                  "list_path": pins["clientdeps"].get("list_path"),
                  "sha256": sha(ROOT / "clientdeps.sha256") if (ROOT / "clientdeps.sha256").is_file() else None,
                  "file_count": len(cd_inventory),
              },
              pins.get("clientdeps"))
        adm = pins.get("admissible_campaign_ids")
        check(f"{fname}_admissible", isinstance(adm, list) and len(adm) == (2 if fname == "pins-first-pair.json" else 112)
              and len(set(adm)) == len(adm), len(adm) if isinstance(adm, list) else adm)
        def _has_tmp_path(v):
            if isinstance(v, dict):
                return any(_has_tmp_path(x) for x in v.values())
            if isinstance(v, list):
                return any(_has_tmp_path(x) for x in v)
            if isinstance(v, str):
                return v == "/tmp" or v.startswith("/tmp/") or " /tmp/" in v or v.endswith(" /tmp")
            return False
        check(f"{fname}_no_tmp_path", not _has_tmp_path(pins), None)
        check(f"{fname}_raw_sha_known", len(pins_sha) == 64, pins_sha)
    full = pin_docs["pins-full.json"]
    first = pin_docs["pins-first-pair.json"]
    check("first_pair_ids",
          first.get("first_pair_campaign_ids") == full.get("first_pair_campaign_ids")
          == first.get("admissible_campaign_ids")
          and full.get("admissible_campaign_ids", [])[:2] == first.get("admissible_campaign_ids"),
          first.get("first_pair_campaign_ids"))
    prefix = "/var/tmp/pbc-20261217-39-a4"
    raw_ok = True; raw_bad = []
    for fname in ("pins-full.json", "pins-first-pair.json"):
        raw = json.loads((ROOT / fname).read_text())
        for pathval in [raw.get("repo_root"), raw.get("observed_path"), raw.get("durable_root"),
                        raw.get("batch_output_root"), raw.get("launch_wrapper", {}).get("path"),
                        raw.get("lease_runner", {}).get("path"),
                        raw.get("clientdeps", {}).get("path"), raw.get("clientdeps", {}).get("list_path"),
                        raw.get("a4_pins", {}).get("x_model", {}).get("path")]:
            if not isinstance(pathval, str) or not (pathval == prefix or pathval.startswith(prefix + "/")):
                raw_ok = False; raw_bad.append((fname, pathval))
        for entry in (raw.get("bindings") or {}).values():
            pv = entry.get("path") if isinstance(entry, dict) else None
            if not isinstance(pv, str) or not (pv == prefix or pv.startswith(prefix + "/")):
                raw_ok = False; raw_bad.append((fname, pv))
    check("pins_raw_alias_paths_unchanged", raw_ok, raw_bad[:8])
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
    job_scripts = ("make_publication_list.sh", "resume_after_stop.sh", "run_audit.sh",
                   "run_blinded_summary.sh", "start_continuation.sh", "start_first_pair.sh")
    scope_wrapped = {"start_continuation.sh", "start_first_pair.sh", "resume_after_stop.sh"}
    guard_paths = ("batch-output", "audit", "start-checks", "service-records", "service-logs",
                   "r1_locks", "allocation-token")
    before_guard = {n: (ROOT / n).exists() for n in guard_paths}
    for name in job_scripts:
        script = ROOT / "scripts" / name
        proc = subprocess.run(["bash", str(script)], capture_output=True, text=True, timeout=30)
        ref = {"returncode": proc.returncode,
               "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()}
        # Task -48 v8: start_continuation/start_first_pair/resume_after_stop are
        # wrapped by allocation_scope.py. On a host whose systemd-run lacks
        # RuntimeMaxSec (deepthought, systemd 239) the wrapper must STOP before
        # anything starts; on deepthought2 (252) it enters a scope and the inner
        # script refuses the missing job id. Both are safe refusals; only the
        # exact safe messages are accepted.
        if name in scope_wrapped:
            direct = proc.returncode == 64 and "launcher job id is required" in proc.stderr
            scope_stop = (proc.returncode != 0 and
                          "Unknown assignment: RuntimeMaxSec" in proc.stderr)
            ref["safe_refusal"] = direct or scope_stop
            ref["scope_stop"] = scope_stop
        else:
            ref["safe_refusal"] = (proc.returncode == 64 and
                                   "launcher job id is required" in proc.stderr)
        script_refs[name] = ref
    after_guard = {n: (ROOT / n).exists() for n in guard_paths}
    lease_files = sorted(p.name for p in (ROOT / "lease-records").glob("*"))         if (ROOT / "lease-records").is_dir() else []
    lease_only_scope = all(n.startswith("allocation-scope-") and n.endswith(".scope.json")
                           for n in lease_files)
    check("scripts_missing_job_id_refused",
          len(script_refs) == len(job_scripts)
          and all(v.get("safe_refusal") for v in script_refs.values())
          and before_guard == after_guard
          and not any(after_guard.values())
          and lease_only_scope,
          {"scripts": script_refs, "guard_before": before_guard,
           "guard_after": after_guard, "lease_files": lease_files,
           "lease_only_scope": lease_only_scope})
    dump("missing_job_id_refusals.json",
         {"batch": batch_ref, "scripts": script_refs,
          "guard_before": before_guard, "guard_after": after_guard,
          "lease_files": lease_files})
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
        "scripts_sha256": {p.name: sha(p) for p in sorted((ROOT / "scripts").iterdir())
                           if p.is_file() and p.suffix in (".sh", ".py")},
    })
    cache_pins = full.get("audit_data_caches") or {}
    cache_tree = cache_pins.get("tree_sha256") if isinstance(cache_pins, dict) else None
    check("audit_cache_record_all_openml_entries",
          isinstance(cache_tree, dict) and cache_tree == EXPECTED_AUDIT_CACHE_TREES
          and cache_pins.get("root") == full["d3"].get("data_cache_root"),
          {"root": cache_pins.get("root") if isinstance(cache_pins, dict) else None,
           "tree": cache_tree})
    # Local-26 audit environment pins validated against route, cache files and constants.
    try:
        import r1.c3.a4_audit_runner as AR
        audit_env = AR.validate_audit_environment(
            audit_worker=full.get("audit_worker"),
            audit_data_caches=full.get("audit_data_caches"),
            audit_thread_vars=full.get("audit_thread_vars"),
            route_environment=full["d3"]["route"]["environment"],
            data_cache_root=full["d3"].get("data_cache_root"),
            tasks=full["d3"]["nodes"], check_cache_files=True)
        audit_env_ok, audit_env_detail = True, {"worker": audit_env["worker"].get("worker_python"), "cache_root": audit_env["data_caches"].get("root"), "tasks": sorted(audit_env["data_caches"].get("tree_sha256", {}))}
    except Exception as exc:
        audit_env_ok, audit_env_detail = False, f"{type(exc).__name__}: {exc}"
    check("audit_environment_pins_valid", audit_env_ok, audit_env_detail)
    constants_rel = full["d3"]["constants"]["path"]
    constants_digest = full["d3"]["constants"]["sha256"]
    try:
        actual_const = sha(SRC / constants_rel)
    except Exception:
        actual_const = None
    check("constants_pin_matches_src", actual_const == constants_digest == "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93",
          {"pin": constants_digest, "actual": actual_const, "path": constants_rel})
    dump("prep_checks_result.json", out)
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out["ok"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
