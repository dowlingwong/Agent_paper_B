#!/usr/bin/env python3
"""Addendum 3 point 3 plants: audit completeness and observation/cache binding.

Usage: p3_test.py <stage_dir> <work_base> <mode after|before>
Builds small synthetic roots from the existing rehearsal fixture only; no real
production root or data is touched.
"""
from __future__ import annotations
import copy, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
MODE = sys.argv[3]
STAGE_SRC = Path(os.environ.get("A4_P3_STAGE_SRC", "/var/tmp/pbc-20261217-42-staging/src"))
FIXTURE_TOOL = Path(os.environ.get("A4_P3_FIXTURE_TOOL", str(Path(__file__).resolve().parent / "make_fixture.py")))
WORK.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("AR_HARNESS_ROOT", "/ceph/dwong/pbc-20261216-16-a4/harness")
sys.path.insert(0, str(STAGE_SRC))

spec = importlib.util.spec_from_file_location("a4_job_under_test", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec); spec.loader.exec_module(AJ)
from r1.c3 import a4_audit_plan as AP


def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def write_json(path, obj):
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(raw); return raw
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def new_fixture(name):
    target = WORK / name
    if target.exists():
        shutil.rmtree(target)
    proc = subprocess.run([sys.executable, str(FIXTURE_TOOL), str(target)],
                          capture_output=True, text=True,
                          env={**os.environ, "AR_HARNESS_ROOT": "/ceph/dwong/pbc-20261216-16-a4/harness"})
    if proc.returncode != 0:
        raise RuntimeError(f"fixture failed: {proc.stderr[-500:]}")
    root = target / "root"
    AJ.ROOT = root; AJ.SRC = root / "src"; AJ.BATCH_OUT = root / "batch-output"
    AJ.AUDIT_ROOT = root / "audit"; AJ.START_CHECKS = root / "start-checks"
    AJ.PINS_FULL = root / "pins-full.json"; AJ.PINS_FIRST = root / "pins-first-pair.json"
    AJ.ROSTER = root / "roster.json"
    return target, root


def latest_attempt_dirs(root):
    out = []
    for cdir in sorted((root / "batch-output" / "attempts").iterdir()):
        for adir in sorted(p for p in cdir.iterdir() if p.is_dir()):
            atts = sorted(p for p in adir.glob("attempt-*") if p.is_dir())
            if atts:
                out.append(atts[-1])
    return out


def published_map(root):
    doc = json.loads((root / "forecast-digests.json").read_text())
    return {(e["campaign_id"], e["arm"], int(e["attempt"])): e["ledger_sha256"]
            for e in doc["entries"]}


def reload_root(root):
    AJ.ROOT = root; AJ.SRC = root / "src"; AJ.BATCH_OUT = root / "batch-output"
    AJ.AUDIT_ROOT = root / "audit"; AJ.START_CHECKS = root / "start-checks"
    AJ.PINS_FULL = root / "pins-full.json"; AJ.PINS_FIRST = root / "pins-first-pair.json"
    AJ.ROSTER = root / "roster.json"


def selftest_preflight(root):
    """Return None on success or exception on refusal."""
    pins = json.loads((root / "pins-full.json").read_text())
    pub = published_map(root)
    if hasattr(AJ, "_reconcile_assigned_sources"):
        try:
            _rd, starts, contexts = AJ._reconcile_assigned_sources(
                root / "roster.json", pins, pub, check_pair_checks=True)
            dirs = [contexts[k]["attempt_dir"] for k in sorted(contexts)]
            plan = AP.build_pilot_audit_plan(dirs)
            AJ._validate_plan_rows(plan, starts, pins, contexts)
            return None
        except Exception as exc:
            return exc
    else:
        dirs = latest_attempt_dirs(root)
        try:
            plan = AP.build_pilot_audit_plan(dirs)
        except Exception as exc:
            return exc
        try:
            AJ._validate_plan_against_sources(plan, root / "roster.json", pins, pub)
            return None
        except Exception as exc:
            return exc


def seal_files(root):
    ad = root / "audit" / "test-job-23-audit-exact"
    return (ad / "audit-plan.json", ad / "out" / "audit_records.json",
            ad / "out" / "SHA256SUMS", ad / "out" / "cache.jsonl",
            root / "pins-full.json", root / "roster.json",
            root / "src" / "docs/r1/reports/d3_g2_20261127/d3_constants.json")


def refresh_sums_and_seal(root, *, plan_doc=None, audit_doc=None, cache_bytes=None):
    plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
    if plan_doc is not None:
        plan_raw = write_json(plan_path, plan_doc)
    else:
        plan_doc = json.loads(plan_path.read_text()); plan_raw = plan_path.read_bytes()
    if audit_doc is None:
        audit_doc = json.loads(aud_path.read_text())
    aud_raw = write_json(aud_path, audit_doc)
    if cache_bytes is not None:
        cache_path.write_bytes(cache_bytes)
    plan_sha = sha_bytes(plan_raw)
    audit_doc["plan_sha256"] = plan_sha
    audit_doc["plan_canonical_sha256"] = sha_bytes(canon(plan_doc))
    aud_raw = write_json(aud_path, audit_doc)
    aud_sha = sha_bytes(aud_raw)
    cache_sha = sha_bytes(cache_path.read_bytes())
    state_path = aud_path.parent / "audit_fits_state.json"
    state_sha = sha_bytes(state_path.read_bytes())
    sums = f"{aud_sha}  audit_records.json\n{cache_sha}  cache.jsonl\n{state_sha}  audit_fits_state.json\n"
    sums_path.write_text(sums)
    seal = json.loads((root / "audit" / "test-job-23-audit-exact" / "audit-seal.json").read_text())
    seal.update({
        "audit_records_sha256": aud_sha, "audit_sums_sha256": sha_bytes(sums_path.read_bytes()),
        "audit_plan_sha256": plan_sha, "audit_plan_canonical_sha256": sha_bytes(canon(plan_doc)),
    })
    write_json(root / "audit" / "test-job-23-audit-exact" / "audit-seal.json", seal)
    return seal, plan_sha


def selftest_seal(root):
    plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
    ad = plan_path.parent
    seal = json.loads((ad / "audit-seal.json").read_text())
    pub = published_map(root)
    plan_doc = json.loads(plan_path.read_text())
    aud_doc = json.loads(aud_path.read_text())
    pins = json.loads(pins_path.read_text())
    try:
        if hasattr(AJ, "_validate_audit_observations"):
            AJ._validate_audit_seal_inputs(
                seal=seal, audits=aud_path, audit_sums=sums_path, plan=plan_path,
                plan_sha256=seal["audit_plan_sha256"], constants=const_path,
                constants_sha256=seal["constants_sha256"], pins=pins_path,
                roster=roster_path, forecast_digests=pub,
                forecast_digests_sha256=seal["forecast_digests_sha256"])
        else:
            # old code: plan/cache observation check absent; call old validator
            AJ._validate_audit_seal_inputs(
                seal=seal, audits=aud_path, audit_sums=sums_path, plan=plan_path,
                plan_sha256=seal["audit_plan_sha256"], constants=const_path,
                constants_sha256=seal["constants_sha256"], pins=pins_path,
                roster=roster_path, forecast_digests=pub,
                forecast_digests_sha256=seal["forecast_digests_sha256"])
        return None
    except Exception as exc:
        return exc


def setup_git_and_summary(root, case):
    """Prepare git publication and call cmd_summary; return (rc, out_exists, stdout)."""
    plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
    ad = plan_path.parent
    seal = json.loads((ad / "audit-seal.json").read_text())
    # durable copy list on the mutated root
    dc = subprocess.run([sys.executable, "-B", str(root / "scripts" / "durable_copy.py"),
                         "build-final-list", "--root", str(root)],
                        capture_output=True, text=True,
                        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if dc.returncode != 0:
        raise RuntimeError(f"durable_copy build failed: {dc.stderr[-400:]}")
    # git fixture under root/src
    src = root / "src"
    bare = root.parent / f"origin-{case}.git"
    if bare.exists():
        shutil.rmtree(bare)
    subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
    for cmd in (["git", "-C", str(src), "init", "-q"],
                ["git", "-C", str(src), "config", "user.email", "test@example.com"],
                ["git", "-C", str(src), "config", "user.name", "test"]):
        subprocess.run(cmd, check=True, capture_output=True)
    const_rel = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
    subprocess.run(["git", "-C", str(src), "add", const_rel], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "init fixture"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(src), "remote", "add", "origin", str(bare)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True, capture_output=True)
    forecast = json.loads((root / "forecast-digests.json").read_text())
    forecast_rel = "reports/20261217-42-add3-test/forecast-digests.json"
    fraw = write_json(src / forecast_rel, forecast)
    subprocess.run(["git", "-C", str(src), "add", forecast_rel], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "forecast"], check=True, capture_output=True)
    fcommit = subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True, capture_output=True)
    seal["forecast_digests_sha256"] = sha_bytes(fraw)
    write_json(ad / "audit-seal.json", seal)
    seal_rel = "reports/20261217-42-add3-test/audit-seal.json"
    write_json(src / seal_rel, seal)
    subprocess.run(["git", "-C", str(src), "add", seal_rel], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "seal"], check=True, capture_output=True)
    scommit = subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True, capture_output=True)
    out = root / f"summary-{case}.json"
    buf = []
    import contextlib, io
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        rc = AJ.cmd_summary("test-job-23-audit-exact", aud_path, plan_path, seal["audit_plan_sha256"], out,
                            f"{scommit}:{seal_rel}", forecast_digests_commit=f"{fcommit}:{forecast_rel}",
                            audit_sums=sums_path, roster=roster_path, constants=const_path,
                            constants_sha256=seal["constants_sha256"], pins=pins_path)
    return rc, out.exists(), stdout.getvalue()


results = {}
def record(name, ok, detail=None):
    results[name] = {"ok": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" {detail}"))


def expect_refused(name, exc, code, root=None, secrets=()):
    text = str(exc) if exc is not None else "NO EXCEPTION"
    ok = exc is not None and code in text and not any(s and s in text for s in secrets)
    record(name, ok, {"error": text[:300]})


# ---------------------------------------------------------------- preflight: complete
_, root = new_fixture("p3_complete")
exc = selftest_preflight(root)
record("preflight_complete_passes", exc is None, {"error": str(exc) if exc else None})
if MODE == "after":
    # also seal validation complete
    exc_s = selftest_seal(root)
    record("seal_complete_passes", exc_s is None, {"error": str(exc_s) if exc_s else None})
    rc, exists, txt = setup_git_and_summary(root, "complete")
    record("summary_complete_runs", rc in (0, 2) and "audit_seal_refused" not in txt,
           {"rc": rc, "out_exists": exists, "stdout": txt[-200:]})
    # --campaign must not narrow the assigned set; refused before any output.
    src = root / "src"
    log = subprocess.check_output(
        ["git", "-C", str(src), "log", "--format=%H", "--",
         "reports/20261217-42-add3-test/forecast-digests.json"], text=True).split()
    fcommit = log[-1]
    rel = "reports/20261217-42-add3-test/forecast-digests.json"
    one = sorted((root / "batch-output" / "attempts").glob("*/*/attempt-*"))[0]
    try:
        AJ.cmd_audit("test-subset", None, [one], f"{fcommit}:{rel}", None,
                     pins=root / "pins-full.json")
        subset_ok = False; subset_detail = "accepted"
    except SystemExit as exc:
        subset_ok = "campaign_set_mismatch" in str(exc)
        subset_detail = str(exc)
    record("campaign_subset_refused",
           subset_ok and not (root / "audit" / "test-subset").exists(),
           {"error": subset_detail})

# ---------------------------------------------------------------- preflight: omitted pair
_, root = new_fixture("p3_omit_pair")
for arm in ("F", "X"):
    cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
    shutil.rmtree(root / "batch-output" / "attempts" / cid / arm)
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("omit_pair_refused", exc, "attempt_missing:2", root, secrets=("digits_mlp", "openml_breast_w", "13000009"))
else:
    record("omit_pair_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- preflight: failed attempt with snapshot
_, root = new_fixture("p3_failed_snapshot")
cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
term = root / "batch-output" / "attempts" / cid / "X" / "attempt-02" / "terminal.json"
doc = json.loads(term.read_text()); doc["status"] = "STOP"; doc["retry_allowed"] = False
write_json(term, doc)
assert (term.parent / "chunk" / "campaigns" / cid / "snapshots" / "final.json").is_file()
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("failed_snapshot_refused", exc, "attempt_not_complete:1", root,
                   secrets=(cid, "13000009"))
else:
    record("failed_snapshot_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- preflight: superseded attempt invalid
_, root = new_fixture("p3_superseded")
cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
a1 = root / "batch-output" / "attempts" / cid / "X" / "attempt-01" / "terminal.json"
doc = json.loads(a1.read_text()); doc["status"] = "STOP"; doc["retry_allowed"] = False
write_json(a1, doc)
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("superseded_nonretryable_refused", exc, "attempt_superseded_invalid:1", root,
                   secrets=(cid,))
else:
    record("superseded_nonretryable_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- preflight: missing pair check
_, root = new_fixture("p3_pair_missing")
cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
(root / "batch-output" / "pair-checks" / f"{cid}.json").unlink()
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("pair_check_missing_refused", exc, "pair_check_missing:1", root, secrets=(cid,))
else:
    record("pair_check_missing_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- preflight: failed pair check
_, root = new_fixture("p3_pair_failed")
cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
pp = root / "batch-output" / "pair-checks" / f"{cid}.json"
doc = json.loads(pp.read_text()); doc["status"] = "start_digest_mismatch"
write_json(pp, doc)
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("pair_check_failed_refused", exc, "pair_check_failed:1", root, secrets=(cid,))
else:
    record("pair_check_failed_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- preflight: pair check not bound to attempts
_, root = new_fixture("p3_pair_binding")
cid = sorted(p.name for p in (root / "batch-output" / "attempts").iterdir())[1]
ledger = root / "batch-output" / "attempts" / cid / "X" / "attempt-02" / "chunk" / "campaigns" / cid / "ledger.jsonl"
lines = ledger.read_text().splitlines()
rec = json.loads(lines[0])
pm = rec.get("parsed_metrics") or {}
pm["val_score"] = float(pm.get("val_score", 0.0)) + 0.12345
rec["parsed_metrics"] = pm
lines[0] = json.dumps(rec, sort_keys=True)
ledger.write_text("\n".join(lines) + "\n")
exc = selftest_preflight(root)
if MODE == "after":
    expect_refused("pair_check_binding_refused", exc, "pair_check_failed:1", root, secrets=(cid,))
else:
    record("pair_check_binding_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- observation: duplicate one seed observation
_, root = new_fixture("p3_dup_obs")
plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
aud = json.loads(aud_path.read_text())
rec = next(r for r in aud["campaigns"] if r["arm"] == "F")
rec["runs"][1]["final"] = copy.deepcopy(rec["runs"][0]["final"])
rec["runs"][1]["delta"] = rec["runs"][1]["final"]["metric"] - rec["runs"][1]["start"]["metric"]
y_raw = sum(float(x["delta"]) for x in rec["runs"]) / len(rec["runs"])
sigma = float(rec["sigma_node"])
rec["y_raw"] = y_raw; rec["Y"] = y_raw / sigma
rec["record_sha256"] = hashlib.sha256(canon({
    "campaign_id": rec["campaign_id"], "arm": rec["arm"], "node": rec["node"],
    "start_seed": rec["start_seed"], "audit_seeds": rec["audit_seeds"],
    "y_raw": y_raw, "Y": rec["Y"], "runs": rec["runs"]})).hexdigest()
refresh_sums_and_seal(root, audit_doc=aud)
exc = selftest_seal(root)
if MODE == "after":
    expect_refused("duplicate_observation_refused", exc, "differs from audit cache", root,
                   secrets=(cid,))
    rc, exists, txt = setup_git_and_summary(root, "dup")
    record("duplicate_observation_no_N", rc == 2 and not exists and "audit_seal_refused" in txt,
           {"rc": rc, "out_exists": exists, "stdout": txt[-200:]})
else:
    record("duplicate_observation_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- observation: F runs put into X record
_, root = new_fixture("p3_swap_runs")
plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
aud = json.loads(aud_path.read_text())
rf = next(r for r in aud["campaigns"] if r["arm"] == "F" and r["campaign_id"] == "digits_mlp__s13000001")
rx = next(r for r in aud["campaigns"] if r["arm"] == "X" and r["campaign_id"] == "digits_mlp__s13000001")
rx["runs"] = copy.deepcopy(rf["runs"])
rx["y_raw"] = rf["y_raw"]; rx["Y"] = rf["Y"]
rx["record_sha256"] = rf["record_sha256"]
# plan header unchanged; recompute all audit digests and seal
refresh_sums_and_seal(root, audit_doc=aud)
exc = selftest_seal(root)
if MODE == "after":
    expect_refused("substituted_F_runs_for_X_refused", exc, "differs from audit cache", root,
                   secrets=(cid,))
    rc, exists, txt = setup_git_and_summary(root, "swap")
    record("substituted_F_runs_for_X_no_N", rc == 2 and not exists and "audit_seal_refused" in txt,
           {"rc": rc, "out_exists": exists, "stdout": txt[-200:]})
else:
    record("substituted_F_runs_for_X_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- observation: cache key extra
_, root = new_fixture("p3_cache_extra")
plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
crawl = cache_path.read_text()
row = json.loads(crawl.splitlines()[0]); row["seed"] = 99999999
cache_path.write_text(crawl + json.dumps(row, sort_keys=True) + "\n")
refresh_sums_and_seal(root)
exc = selftest_seal(root)
if MODE == "after":
    expect_refused("cache_extra_key_refused", exc, "audit cache keys differ from plan", root,
                   secrets=(cid,))
else:
    record("cache_extra_key_passed_before", exc is None, {"error": str(exc) if exc else None})

# ---------------------------------------------------------------- observation: duplicate campaign record
_, root = new_fixture("p3_dup_campaign")
plan_path, aud_path, sums_path, cache_path, pins_path, roster_path, const_path = seal_files(root)
aud = json.loads(aud_path.read_text())
aud["campaigns"].append(copy.deepcopy(aud["campaigns"][0]))
refresh_sums_and_seal(root, audit_doc=aud)
exc = selftest_seal(root)
if MODE == "after":
    expect_refused("duplicate_campaign_record_refused", exc, "duplicate campaign audit record", root,
                   secrets=(cid,))
else:
    record("duplicate_campaign_record_passed_before", exc is None, {"error": str(exc) if exc else None})

out_doc = {"mode": MODE, "ok": all(v["ok"] for v in results.values()),
           "checks": results}
out_text = json.dumps(out_doc, indent=1, sort_keys=True)
out_path = os.environ.get("A4_TEST_RESULT_JSON")
if out_path:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(out_text + "\n")
print(out_text)
sys.exit(0 if out_doc["ok"] else 1)
