#!/usr/bin/env python3
"""compute/20261218-61 addendum 2: build cleared two-host fixture pairs for Local's release wrapper addendum 1.

Synthetic sealed inputs, synthetic PLAN row and a seal published to a local
bare repository on /work (visible to deepthought2 and deepthought).  No
production root, model, campaign, audit fit or protected answer is touched.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add2-work-a3")
LOCAL_BASE = Path("/var/tmp/pbc-20261218-61-add2")
SHARED = Path("/work/dwong/pbc-20261218-61-add2")
OLD = Path("/var/tmp/pbc-20261218-61-fixture-a1/root")
OLD_BASE = Path("/var/tmp/pbc-20261218-61-fixture-a1")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PROD_A = Path("/var/tmp/pbc-20261218-59-a4c")
PROD_B = Path("/work/dwong/pbc-20261218-59-a4c/campaign-copy")
CODE_COMMIT = "eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f"
RELEASE_WRAPPER_SHA = "205224289962a8cd4600607136e666f74ee549ee9159e4607ece3c0b3e68aaa2"
A4_JOB_BASE_SHA = "de3cc56338554ccb1f2cc5d395a40b991452520ce93e5abcf07daa5e2a9eec7c"
A4_JOB_PATCHED_SHA = "5aaeaeaf63919de57893d3bd35061b1e6478fead992f2048f3f07bc321977f32"
PATCH_SHA = "49663e61d54c2e17d87133c685706c008f87f70a334c25436ccf54468c506b92"
LABELS = ("normal", "probe_unwritable", "probe_timeout", "kill_between")
PLAN_TEXT = (
    "## 10. Open decisions\n\n"
    "### 18 December 2026 \u2014 cleared fixture\n\n"
    "| ID | Decision |\n|---|---|\n"
    "| R1-B-4A-CONFIRMATION | Synthetic cleared-fixture row; no authority. |\n"
)
FORECAST_REL = "reports/20261218-61-add2/forecast-digests.json"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}", flush=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wj(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def git(args, cwd=None, env=None):
    e = dict(os.environ)
    e["GIT_TERMINAL_PROMPT"] = "0"
    if env:
        e.update(env)
    proc = subprocess.run(["git", *args], cwd=cwd, env=e, text=True,
                          capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def snapshot_prod(root: Path) -> dict:
    names = ["a4_job.py", "a4_start_check.py", "launch_wrapper.py", "lease_runner.py",
             "roster.json", "observed.json", "x_model.json",
             "donor_counts_by_cell_and_fold.json", "folds.json", "clientdeps.sha256"]
    out = {}
    for n in names:
        p = root / n
        out[n] = sha(p) if p.is_file() else None
    out["entries"] = sorted(p.name for p in root.iterdir())
    out["has_pins"] = [(root / n).exists() for n in ("pins-full.json", "pins-first-pair.json")]
    out["has_analysis"] = any((root / n).exists() for n in (
        "confirmation-analysis.json", "confirmation-analysis-receipt.json",
        "confirmation-release-receipt.json", "confirmation-analysis-consumed.json"))
    return out


def make_template_src(repo: Path):
    log("fetch c231fe600 sparse r1 template")
    repo.mkdir(parents=True)
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                    "https://github.com/dowlingwong/Agent_paper_B.git"], check=True)
    subprocess.run(["git", "-C", str(repo), "fetch", "-q", "--filter=blob:none",
                    "--depth", "1", "origin",
                    "refs/heads/local-20261218-60-a4-confirmation-analysis-release"],
                   check=True)
    subprocess.run(["git", "-C", str(repo), "sparse-checkout", "init", "--cone"], check=True)
    subprocess.run(["git", "-C", str(repo), "sparse-checkout", "set", "r1", "paperC/seeds"], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "advice.detachedHead=false",
                    "checkout", "-q", "--detach", CODE_COMMIT], check=True)
    head = git(["-C", str(repo), "rev-parse", "HEAD"])
    if head != CODE_COMMIT:
        raise RuntimeError(f"template head {head} != {CODE_COMMIT}")
    if git(["-C", str(repo), "status", "--porcelain", "--untracked-files=all"]):
        raise RuntimeError("template src is dirty")
    wrapper = repo / "r1/c3/a4_confirmation_release.py"
    if not wrapper.is_file() or sha(wrapper) != RELEASE_WRAPPER_SHA:
        raise RuntimeError("release wrapper missing or digest differs")


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    if (LOCAL_BASE).exists() or SHARED.exists():
        raise RuntimeError("fixture base already exists")
    if not OLD.is_dir() or not OLD_BASE.is_dir():
        raise RuntimeError("old cleared fixture is missing")
    if not (Path("/home/dwong/anaconda3/bin/python3")).is_file():
        raise RuntimeError("python missing")
    prod_before = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    wj(WORK / "prod_before.json", prod_before)
    log(f"prod before snapshots recorded; A a4_job={prod_before['A']['a4_job.py']} B a4_job={prod_before['B']['a4_job.py']}")

    patch = WORK / "deployed-release-patch.diff"
    patched = WORK / "a4_job.patched.py"
    if sha(patch) != PATCH_SHA:
        raise RuntimeError("release patch digest differs")
    if sha(patched) != A4_JOB_PATCHED_SHA:
        raise RuntimeError("patched a4_job digest differs")

    repo_template = WORK / "src-template"
    make_template_src(repo_template)
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(repo_template))
    sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True

    from r1.c3 import a4_confirmation_analysis as CA
    from r1.c3 import a4_confirmation_exports as EX
    from r1.c3 import a4_confirmation_release as CRR
    from r1.c3 import a4_confirmation_roster as CR
    from r1.c3 import a4_exposure_map as EM
    from r1.c3 import a4_pilot_batch as PB

    check_row = CA.check_stage_plan_row_text(PLAN_TEXT)
    if not check_row.get("present") or check_row.get("id") != CA.PLAN_ROW_ID:
        raise RuntimeError("synthetic PLAN row check failed")

    roster = CR.build_confirmation_roster(112)
    roster_report = CR.check_confirmation_roster(roster)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    bundle_kwargs, raws = CA._synthetic_bundle(roster, audits)
    roster_raw = raws["roster"]
    plan_raw = raws["plan"]
    audits_raw = raws["audits"]
    constants_raw = raws["constants"]
    audits_doc = json.loads(audits_raw)
    roster_file_sha = hashlib.sha256(roster_raw).hexdigest()
    plan_sha = hashlib.sha256(plan_raw).hexdigest()
    audits_sha = hashlib.sha256(audits_raw).hexdigest()
    constants_sha = hashlib.sha256(constants_raw).hexdigest()
    canonical_plan_sha = audits_doc["plan_canonical_sha256"]
    if roster_file_sha != "b7a1669d9a5ebb61ef13f3b1445515d589a9e9d2b48cfdf06a717bc0f4cae916":
        raise RuntimeError(f"unexpected roster file sha {roster_file_sha}")
    sums_raw = f"{audits_sha}  audit_records.json\n".encode()
    forecasts_doc = {
        "schema": "paperb_a4_forecast_digests/v1",
        "entry_count": 0,
        "entries": [],
        "note": "cleared synthetic fixture for compute/20261218-61 addendum 2; no authority",
    }
    forecast_raw = (json.dumps(forecasts_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    forecast_sha = hashlib.sha256(forecast_raw).hexdigest()

    # shared bare publication repository on /work (visible to both hosts)
    SHARED.mkdir(parents=True, mode=0o755)
    LOCAL_BASE.mkdir(parents=True, mode=0o700)
    pub_bare = SHARED / "publish.git"
    git(["init", "--bare", "-q", str(pub_bare)])
    main_repo = WORK / "fixture-main-repo"
    git(["init", "-q", str(main_repo)])
    git(["-C", str(main_repo), "config", "user.email", "fixture@example.invalid"])
    git(["-C", str(main_repo), "config", "user.name", "fixture"])
    (main_repo / "docs" / "r1").mkdir(parents=True, exist_ok=True)
    (main_repo / "docs" / "r1" / "PLAN.md").write_text(PLAN_TEXT, encoding="utf-8")
    git(["-C", str(main_repo), "add", "docs/r1/PLAN.md"])
    git(["-C", str(main_repo), "commit", "-q", "-m", "fixture synthetic PLAN row"])
    git(["-C", str(main_repo), "branch", "-M", "main"])
    main_commit = git(["-C", str(main_repo), "rev-parse", "HEAD"])
    git(["-C", str(main_repo), "push", "-q", str(pub_bare), "main:refs/heads/main"])

    coord_repo = WORK / "fixture-coord-repo"
    git(["init", "-q", str(coord_repo)])
    git(["-C", str(coord_repo), "config", "user.email", "fixture@example.invalid"])
    git(["-C", str(coord_repo), "config", "user.name", "fixture"])
    fpath = coord_repo / FORECAST_REL
    fpath.parent.mkdir(parents=True, exist_ok=True)
    fpath.write_bytes(forecast_raw)
    git(["-C", str(coord_repo), "add", FORECAST_REL])
    git(["-C", str(coord_repo), "commit", "-q", "-m", "fixture publish forecast digests"])
    forecast_commit = git(["-C", str(coord_repo), "rev-parse", "HEAD"])
    if forecast_commit == main_commit:
        raise RuntimeError("forecast commit equals main commit")

    seals = {}
    for label in LABELS:
        job_id = f"fixture-add2-{label}"
        seal = {
            "schema": "paperb_a4_audit_seal/v1",
            "job_id": job_id,
            "audit_records_sha256": audits_sha,
            "audit_sums_sha256": hashlib.sha256(sums_raw).hexdigest(),
            "audit_plan_sha256": plan_sha,
            "audit_plan_canonical_sha256": canonical_plan_sha,
            "constants_sha256": constants_sha,
            "forecast_digests_sha256": forecast_sha,
            "roster_sha256": roster["roster_sha256"],
            "audit_records_path": "audit_records.json",
            "audit_sums_path": "SHA256SUMS",
            "audit_plan_path": "audit-plan.json",
            "constants_path": "constants.json",
            "audit_records_bytes": len(audits_raw),
            "audit_sums_bytes": len(sums_raw),
            "audit_plan_bytes": len(plan_raw),
            "forecast_digests_commit": forecast_commit,
            "forecast_digests_path": FORECAST_REL,
        }
        raw = (json.dumps(seal, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        seal_rel = f"reports/20261218-61-add2/{job_id}/audit-seal.json"
        dest = coord_repo / seal_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        seals[label] = {"job_id": job_id, "rel": seal_rel, "raw": raw,
                        "sha": hashlib.sha256(raw).hexdigest()}
    git(["-C", str(coord_repo), "add", "-A"])
    git(["-C", str(coord_repo), "commit", "-q", "-m", "fixture publish audit seals"])
    seal_commit = git(["-C", str(coord_repo), "rev-parse", "HEAD"])
    git(["-C", str(coord_repo), "push", "-q", str(pub_bare),
         "HEAD:refs/heads/coord/coordinator"])
    log(f"published bare: main={main_commit} forecast={forecast_commit} seal={seal_commit}")

    # point template origin at fixture bare and preflight wrapper git reads
    git(["-C", str(repo_template), "remote", "set-url", "origin", str(pub_bare)])
    git(["-C", str(repo_template), "fetch", "--no-tags", "origin",
         "refs/heads/main:refs/remotes/origin/main",
         "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"])
    plan_row = CRR._read_published_plan_row(repo_template)
    if plan_row.get("id") != CA.PLAN_ROW_ID or plan_row.get("present") is not True:
        raise RuntimeError("wrapper published plan read failed")
    for label in LABELS:
        s = seals[label]
        doc, seen_sha, seen_commit, seen_rel = CRR._read_published_audit_seal(
            repo_template, f"{seal_commit}:{s['rel']}")
        if seen_sha != s["sha"] or seen_commit != seal_commit or seen_rel != s["rel"]:
            raise RuntimeError(f"wrapper seal read failed for {label}")
    log("wrapper published git reads preflight PASS")

    limits_full = {
        "pair_hours_first": 221.19375, "pair_hours_retry": 22.119375,
        "charged_runs_first": 19740, "charged_runs_retry": 1974,
        "manager_requests_first": 78960, "manager_requests_retry": 7896,
        "audit_fits": 13160, "audit_cpu_hours": 33.68,
        "manager_request_timeout_s": 600.0, "max_attempts": 2,
        "bounded_pair_hours_per_campaign": 221.19375 / 987,
    }
    limits_first = dict(limits_full, audit_fits=40)
    full_ids = [f"{s['campaign_id']}:{arm}" for s in roster["starts"]
                for arm in s["arm_order"]]
    first_ids = [f"{roster['starts'][0]['campaign_id']}:{arm}"
                 for arm in roster["starts"][0]["arm_order"]]

    old_pins_full = json.loads((OLD / "pins-full.json").read_text())
    old_pins_first = json.loads((OLD / "pins-first-pair.json").read_text())

    def replace_strings(obj, old, new):
        if isinstance(obj, str):
            return obj.replace(old, new)
        if isinstance(obj, list):
            return [replace_strings(v, old, new) for v in obj]
        if isinstance(obj, dict):
            return {k: replace_strings(v, old, new) for k, v in obj.items()}
        return obj

    failures = []
    checks = {}

    def check(name, cond, detail=None):
        checks[name] = {"ok": bool(cond), "detail": detail}
        log(("CHECK PASS " if cond else "CHECK FAIL ") + name +
            ("" if cond else f": {detail!r}"))
        if not cond:
            failures.append(name)
        return bool(cond)

    context = {
        "task": "compute/20261218-61", "addendum": 2,
        "base_main": "18d745b3a59b97f127e8bbd3045a2fde255e9e91",
        "local_branch_commit": CODE_COMMIT,
        "release_wrapper_sha256": RELEASE_WRAPPER_SHA,
        "a4_job_base_sha256": A4_JOB_BASE_SHA,
        "a4_job_patched_sha256": A4_JOB_PATCHED_SHA,
        "release_patch_sha256": PATCH_SHA,
        "published_bare": str(pub_bare),
        "main_commit": main_commit, "forecast_commit": forecast_commit,
        "seal_commit": seal_commit,
        "roster_file_sha256": roster_file_sha,
        "roster_sha256": roster["roster_sha256"],
        "n_starts": roster["n"], "n_campaigns": len(full_ids),
        "plan_text": PLAN_TEXT,
        "plan_row": plan_row,
        "constants_sha256": constants_sha, "audits_sha256": audits_sha,
        "audit_plan_sha256": plan_sha,
        "audit_plan_canonical_sha256": canonical_plan_sha,
        "audit_sums_sha256": hashlib.sha256(sums_raw).hexdigest(),
        "forecast_sha256": forecast_sha,
        "pairs": {},
    }

    for label in LABELS:
        log(f"build pair {label}")
        s = seals[label]
        job_id = s["job_id"]
        run_root = LOCAL_BASE / f"run-{label}"
        copy_root = SHARED / f"copy-{label}"
        if run_root.exists() or copy_root.exists():
            raise RuntimeError(f"pair path exists: {label}")
        run_root.mkdir(mode=0o700)
        for d in ("scripts", "start-checks", "input-copy-receipts"):
            (run_root / d).mkdir(mode=0o755)
        (run_root / "audit" / job_id / "out").mkdir(parents=True, mode=0o700)

        # template source and deployed/patched files
        shutil.copytree(repo_template, run_root / "src", symlinks=True)
        for name in ("a4_start_check.py", "launch_wrapper.py", "lease_runner.py"):
            shutil.copy2(OLD / name, run_root / name)
            (run_root / name).chmod(0o755)
        for p in sorted((OLD / "scripts").iterdir()):
            if p.is_file():
                shutil.copy2(p, run_root / "scripts" / p.name)
                (run_root / "scripts" / p.name).chmod(0o755)
        shutil.copy2(patched, run_root / "a4_job.py")
        (run_root / "a4_job.py").chmod(0o755)
        check(f"{label}_patched_a4_job_digest", sha(run_root / "a4_job.py") == A4_JOB_PATCHED_SHA,
              sha(run_root / "a4_job.py"))
        for name in ("fake_model.gguf", "fake_llama_server", "fixture-map-input.jsonl"):
            shutil.copy2(OLD_BASE / name, run_root / name)
        (run_root / "fake_llama_server").chmod(0o755)
        shutil.copytree(OLD_BASE / "fake-sidecar-pin", run_root / "fake-sidecar-pin")
        for name in ("x_model.json", "donor_counts_by_cell_and_fold.json", "folds.json"):
            shutil.copy2(OLD / name, run_root / name)
        shutil.copy2(OLD / "observed.json", run_root / "observed.json")
        shutil.copytree(OLD / "data_cache_20261127T134927Z",
                        run_root / "data_cache_20261127T134927Z")
        shutil.copytree(OLD / "batch-output", run_root / "batch-output")

        # rewrite the copied attempt/manifest paths to this fixture run root
        old_b = str(OLD).encode()
        new_b = str(run_root).encode()
        for p in sorted((run_root / "batch-output").rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                if old_b in raw:
                    p.write_bytes(raw.replace(old_b, new_b))
        # observed may contain old root paths
        obs = json.loads((run_root / "observed.json").read_text())
        wj(run_root / "observed.json", replace_strings(obs, str(OLD), str(run_root)))

        # fix terminal manifest hashes after path rewrite
        term_files = sorted((run_root / "batch-output" / "attempts").rglob("terminal.json"))
        for t in term_files:
            doc = json.loads(t.read_text())
            mp = Path(doc["manifest_path"])
            if not mp.is_file():
                raise RuntimeError(f"manifest missing for {t}: {mp}")
            doc["manifest_sha256"] = sha(mp)
            wj(t, doc)
        check(f"{label}_attempt_terminals", len(term_files) == 6,
              [str(t.relative_to(run_root)) for t in term_files])

        # sealed inputs and identities
        (run_root / "roster.json").write_bytes(roster_raw)
        (run_root / "constants.json").write_bytes(constants_raw)
        (run_root / "forecast-digests.json").write_bytes(forecast_raw)
        audit_dir = run_root / "audit" / job_id
        (audit_dir / "audit_records.json").write_bytes(audits_raw)
        (audit_dir / "SHA256SUMS").write_bytes(sums_raw)
        (audit_dir / "audit-plan.json").write_bytes(plan_raw)
        (audit_dir / "audit-seal.json").write_bytes(s["raw"])
        wj(audit_dir / "out" / "audit_fits_state.json", {
            "schema": "paperb_a4_audit_fits_state/v1",
            "fits_started": 3360,
            "charged_cpu_seconds": 1234.5,
            "whole_audit_repeat_used": False,
            "fits_limit": 13160,
        })
        replicates = 200000 if label == "kill" else 4
        config = {
            "schema": CA.CONFIG_SCHEMA,
            "bootstrap_seed": 17,
            "bootstrap_replicates": replicates,
            "practical_margin": 0.20,
            "metric_bounds": {task: [0.0, 1.0] for task in CA.TASKS},
            "metric_bounds_source": "synthetic cleared fixture",
        }
        CA.validate_config(config)
        wj(run_root / "analysis-config.json", config)
        ipath = run_root / "fixture-map-input.jsonl"
        map_doc = EM.build_map([("fixture_train", str(ipath), sha(ipath))])
        wj(run_root / "exposure_map.json", map_doc)
        map_sha = sha(run_root / "exposure_map.json")

        # pins: old cleared-fixture PB pins updated to this pair roots and digests
        root_old = str(OLD)
        root_new = str(run_root)

        def build_pins(old, *, full: bool):
            pins = replace_strings(json.loads(json.dumps(old)), root_old, root_new)
            pins["code_commit"] = CODE_COMMIT
            pins["durable_root"] = str(run_root)
            pins["durable_copy_root"] = str(copy_root)
            pins["allowed_durable_roots"] = [str(run_root), str(copy_root)]
            pins["limits"] = dict(limits_full if full else limits_first)
            pins["admissible_campaign_ids"] = list(full_ids if full else first_ids)
            pins["first_pair_campaign_ids"] = list(first_ids)
            for tmpl in (pins["d3"], pins.get("d3_templates", {}).get("L", {})):
                tmpl["constants"] = {"path": "constants.json", "sha256": constants_sha}
            pins["runtime"]["proposer_model_path"] = str(run_root / "fake_model.gguf")
            pins["runtime"]["proposer_server_path"] = str(run_root / "fake_llama_server")
            pins["a4_pins"]["x_model"] = {
                "path": str(run_root / "x_model.json"),
                "sha256": sha(run_root / "x_model.json"),
            }
            pins["bindings"] = {
                "donor_counts": {"path": str(run_root / "donor_counts_by_cell_and_fold.json"),
                                 "sha256": sha(run_root / "donor_counts_by_cell_and_fold.json")},
                "folds": {"path": str(run_root / "folds.json"),
                          "sha256": sha(run_root / "folds.json")},
                "seed_registry": {"path": str(run_root / "roster.json"),
                                  "sha256": roster_file_sha},
                "x_model": {"path": str(run_root / "x_model.json"),
                            "sha256": sha(run_root / "x_model.json")},
            }
            pins["observed_path"] = str(run_root / "observed.json")
            pins["repo_root"] = str(run_root / "src")
            PB.validate_pins(pins, roster=roster)
            return pins

        pins_full = build_pins(old_pins_full, full=True)
        pins_first = build_pins(old_pins_first, full=False)
        wj(run_root / "pins-full.json", pins_full)
        wj(run_root / "pins-first-pair.json", pins_first)
        pins_full_sha = sha(run_root / "pins-full.json")
        pins_first_sha = sha(run_root / "pins-first-pair.json")

        wj(run_root / "batch-output" / "batch_result.json", {
            "schema": PB.RESULT_SCHEMA,
            "status": "COMPLETE",
            "pins_sha256": pins_full_sha,
            "roster_sha256": roster["roster_sha256"],
            "usage": {
                "pair_hours_first": 0.5, "pair_hours_retry": 0.0,
                "charged_runs_first": 6, "charged_runs_retry": 0,
                "manager_requests_first": 0, "manager_requests_retry": 0,
                "audit_fits": 3360,
            },
            "campaign_count": 6,
        })

        # smoke the three exports in memory before any wrapper consumption
        accounting = EX.accounting_summary(roster, [run_root / "batch-output"],
                                           plan_text=PLAN_TEXT)
        switches = EX.switch_summary(roster, [run_root / "batch-output"],
                                     plan_text=PLAN_TEXT)
        exposure = EX.exposure_summary(roster, [run_root / "batch-output"],
                                       map_doc=map_doc, arms=None,
                                       plan_text=PLAN_TEXT)
        check(f"{label}_export_smoke",
              accounting["totals"]["present"] == 6 and
              switches["overall"]["roster_starts"] == 112 and
              exposure["arms"] == ["F", "X", "L"],
              {"accounting_totals": accounting["totals"],
               "switch_overall": switches["overall"],
               "exposure_arms": exposure["arms"]})

        # copy the whole pair to the /work copy root (visible over NFS from deepthought2)
        shutil.copytree(run_root, copy_root, symlinks=True)
        if label == "probe_unwritable":
            copy_root.chmod(0o500)
        check(f"{label}_copy_root_built",
              (copy_root / "audit" / job_id / "audit-seal.json").is_file() and
              sha(copy_root / "pins-full.json") == pins_full_sha,
              str(copy_root))

        context["pairs"][label] = {
            "job_id": job_id,
            "seal_job_id": job_id,
            "run_root": str(run_root),
            "copy_root": str(copy_root),
            "seal_spec": f"{seal_commit}:{s['rel']}",
            "seal_sha256": s["sha"],
            "seal_rel": s["rel"],
            "expected_roster_sha256": roster_file_sha,
            "expected_pins_full_sha256": pins_full_sha,
            "expected_pins_first_pair_sha256": pins_first_sha,
            "expected_map_sha256": map_sha,
            "expected_config_sha256": sha(run_root / "analysis-config.json"),
            "bootstrap_replicates": replicates,
            "export_smoke": {
                "accounting_present": accounting["totals"]["present"],
                "switch_roster_starts": switches["overall"]["roster_starts"],
                "exposure_arms": exposure["arms"],
            },
        }

    prod_after = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    wj(WORK / "prod_after.json", prod_after)
    check("production_roots_unchanged", prod_before == prod_after,
          {"before": prod_before, "after": prod_after})
    check("production_roots_no_patch_no_pins_no_release",
          all(prod_after[k]["a4_job.py"] == A4_JOB_BASE_SHA and
              not any(prod_after[k]["has_pins"]) and not prod_after[k]["has_analysis"]
              for k in ("A", "B")),
          {"A_job": prod_after["A"]["a4_job.py"], "B_job": prod_after["B"]["a4_job.py"],
           "A_has_pins": prod_after["A"]["has_pins"], "B_has_pins": prod_after["B"]["has_pins"],
           "A_has_analysis": prod_after["A"]["has_analysis"],
           "B_has_analysis": prod_after["B"]["has_analysis"]})

    context["checks"] = checks
    context["failures"] = failures
    wj(WORK / "fixture_context.json", context)
    wj(SHARED / "fixture_context.json", context)
    wj(WORK / "setup_summary.json", {
        "checks": checks, "failures": failures,
        "context": {k: v for k, v in context.items() if k != "plan_text"},
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    log(f"SETUP DONE failures={failures}")
    return 0 if not failures else 1


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException as exc:
        import traceback
        WORK.mkdir(parents=True, exist_ok=True)
        (WORK / "setup_failed.log").write_text(traceback.format_exc())
        print("SETUP FATAL", repr(exc), flush=True)
        rc = 1
    raise SystemExit(rc)
