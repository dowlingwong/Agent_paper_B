#!/usr/bin/env python3
"""Independent verification of the revision-5 D.3c stage packet (read-only)."""
import hashlib, json, subprocess, sys
from pathlib import Path

PACKET = Path(__file__).resolve().parent
REPORTS = PACKET.parent
REPO = Path("/Users/wongdowling/Documents/agent_paper_B")
MAIN_OLD = "d4f06c705067cbaa4ac9065ef2af6444ad79fc75"
MAIN_NOW = "8c6c59df7ed983916496dae59f8211684d9b443f"
CAND = "e5f6413b98ecbc309eee34c4063bc365c4c405a9"
REV5 = "fb31ff2817234bec94d2e37ed98da278712548fc"
REV6 = "d791ec17e82099bcf9d89388f2e693aab96586c8"
R8C = "aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808"
MERGES = {
    "candidate_d4f_plus_e5f": ("1f4593be2d9ae132cbe3fd498727fc7ef3d4b153", MAIN_OLD, CAND),
    "main_8c6_plus_rev5": ("1dc017f49c20d754688ecb4bf6edd68379efd07c", MAIN_NOW, REV5),
    "main_d4f_plus_rev5": ("5f35745ed3293a29c3d1c828f9d3f5d2425bf02d", MAIN_OLD, REV5),
    "main_d031_plus_rev5": ("10bfc535c76b2402738fe65436bcd44610f507cd", "d0316a5dd1cbead975cd552d2329b797bb1bf91a", REV5),
}


def git(*a):
    return subprocess.check_output(["git", "-C", str(REPO), *a], text=True, errors="surrogateescape")


def sha(b):
    if isinstance(b, str):
        b = b.encode("utf-8", "surrogateescape")
    return hashlib.sha256(b).hexdigest()


def git_show(c, p):
    return subprocess.check_output(["git", "-C", str(REPO), "show", f"{c}:{p}"], errors="surrogateescape")


res = {"schema": "d3c_stage_packet_verification_v6",
       "task": "compute/20261219-76 addendum 13 (revision 6)",
       "main_old_commit": MAIN_OLD, "main_now_commit": MAIN_NOW, "candidate_commit": CAND,
       "revision4_commit": "85169a97a9852e04d2aa664090a1f9b15553cd92", "revision5_commit": REV5, "current_guard_commit": REV6, "r8_commit": R8C}

# roster (unchanged)
rp = PACKET / "roster.json"; r = json.loads(rp.read_text())
ids = r["campaign_ids"]; nodes = r["nodes"]; arms = r["arms"]; inst = r["instances"]
assert len(ids) == 144 and len(set(ids)) == 144 and r["campaigns_total"] == 144 and r["roots_total"] == 36
assert len(inst) == 36 and len({x["instance_seed"] for x in inst}) == 36
assert set(r["seed_laws"]) == {"audit_seed", "instance_seeds", "smoke_excluded", "verify_seed"}
assert set(arms) == {"A0", "A2", "A3", "A5"} and nodes == ["mlab_cifar10", "mlgym_fmnist", "mlgym_breakout_minatar"]
assert {x["instance_seed"] for x in inst} == set(range(71001, 71037))
exp = []
for nd in nodes:
    dr = [d for d in r["nodes_detail"] if d["node"] == nd][0]
    lo, hi = dr["instance_seed_range"]
    for s in range(lo, hi + 1):
        for a in arms:
            exp.append(f"d3c:{a}:{nd}__s{s}")
assert ids == exp
for d in r["nodes_detail"]:
    lo, hi = d["audit_seed_range"]; assert hi - lo + 1 == 120
    lo2, hi2 = d["verify_seed_range"]; assert hi2 - lo2 + 1 == 1920
assert 79001 not in {x["instance_seed"] for x in inst} and 79002 not in {x["instance_seed"] for x in inst}
res["roster"] = {"sha256": sha(rp.read_bytes()),
                 "matches_bound": "a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda",
                 "campaign_ids": len(ids), "unique": len(set(ids)), "instances": len(inst),
                 "order_root_major": True, "smoke_seeds_excluded": True,
                 "audit_seeds": 360, "verify_seeds": 5760}

# pins at original candidate and at revision-4 commit
pins = json.loads((PACKET / "pins.json").read_text())
bad = []
for path, want in pins["candidate_pinned_files_sha256"].items():
    got = sha(git_show(CAND, path))
    if got != want:
        bad.append({"path": path, "want": want, "got": got})
res["candidate_pins"] = {"checked": len(pins["candidate_pinned_files_sha256"]), "bad": bad,
                         "all_match": not bad}
bad_r5 = []
for path, want in pins["revision5_code_files_sha256"].items():
    got = sha(git_show(REV5, path))
    if got != want:
        bad_r5.append({"path": path, "want": want, "got": got})
res["revision5_code"] = {"commit": REV5, "checked": len(pins["revision5_code_files_sha256"]),
                         "bad": bad_r5, "all_match": not bad_r5}
bad_mod = []
for path, want in pins["revision5_modified_candidate_files_sha256"].items():
    got = sha(git_show(REV5, path))
    if got != want:
        bad_mod.append({"path": path, "want": want, "got": got})
res["revision5_modified_candidate_files"] = {"bad": bad_mod, "all_match": not bad_mod}

# merge trees
mt = {}
for key, (expected, a, b) in MERGES.items():
    got = git("merge-tree", "--write-tree", a, b).strip()
    mt[key] = {"computed": got, "expected": expected, "match": got == expected}
res["merge_trees"] = mt

# source file hashes and cited line spans
checks = {
    "R8": "docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R8.md",
    "runbook": "docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md",
    "smoke_auth": "docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md",
    "PLAN": "docs/r1/PLAN.md", "canon_authority": "canon/SCIENTIFIC_AUTHORITY.md",
    "canon_readme": "canon/README.md", "canon_compute": "canon/COMPUTE.md",
}
res["source_hashes"] = {}
for k, p in checks.items():
    commit = R8C if k == "R8" else MAIN_OLD
    data = git_show(commit, p)
    res["source_hashes"][k] = {"path": p, "commit": commit, "sha256": sha(data),
                               "lines": len(data.splitlines())}
need = {"R8": [(14, 24), (167, 181), (188, 211), (496, 512), (559, 583), (596, 646), (648, 717),
               (757, 823), (825, 866), (980, 1037), (1043, 1137), (1152, 1158), (1211, 1263), (1267, 1308)],
        "runbook": [(135, 159), (180, 185)], "smoke_auth": [(24, 31)],
        "PLAN": [(1614, 1614), (1636, 1636), (2041, 2041), (2058, 2058), (2220, 2220), (2304, 2304),
                 (2310, 2310), (2406, 2406)],
        "canon_authority": [(13, 25), (17, 19), (24, 25), (29, 30), (96, 114), (106, 114)],
        "canon_readme": [(55, 56)], "canon_compute": [(85, 86), (96, 97)]}
spans = {}
for k, ranges in need.items():
    n = res["source_hashes"][k]["lines"]
    spans[k] = [{"start": a, "end": b, "valid": a >= 1 and b <= n} for a, b in ranges]
res["cited_line_spans"] = spans

# prior report commits/paths
prior = {
    "linux_a_launch": ("fe3d368720fc0e2b5790d82cca0906f58e9430b3", "reports/20261215-10-linux-receipts-b-launch.md"),
    "linux_b_stop": ("10d9b4a3f0e2641b83940f73ce5fedf4100b6c08", "reports/20261215-10-linux-receipts-b-stop.md"),
    "linux_c_status": ("00c39fa2d78d828b703790a453da0d0b57f838e7", "reports/20261219-75-76-status.md"),
}
res["prior_reports"] = {}
for k, (c, p) in prior.items():
    data = git_show(c, p)
    res["prior_reports"][k] = {"commit": c, "path": p, "sha256": sha(data), "lines": len(data.splitlines())}

# deployment bindings
idx = json.loads((PACKET / "deployment_bindings" / "INDEX.json").read_text())
bad_bind = []
for b in idx["bindings"]:
    fp = PACKET / "deployment_bindings" / b["packet_file"]
    if not (fp.is_file() and sha(fp.read_bytes()) == b["sha256"] and fp.stat().st_size == b["bytes"]):
        bad_bind.append(b["packet_file"])
res["deployment_bindings"] = {
    "count": len(idx["bindings"]), "all_match": not bad_bind, "bad": bad_bind,
    "r8_sha256": sha((PACKET / "deployment_bindings" / "D3C_PREDECLARATION_DRAFT_20261215_R8.md").read_bytes()),
    "index_sha256": sha((PACKET / "deployment_bindings" / "INDEX.json").read_bytes()),
    "pins_sha256": sha((PACKET / "deployment_bindings" / "DEPLOYMENT_PINS.json").read_bytes())}

# evidence index and copied code/tests
code_idx = json.loads((PACKET / "evidence" / "d3c_budget_isolation" / "INDEX.json").read_text())
bad_code = []
for f in code_idx["files"]:
    fp = PACKET / "evidence" / "d3c_budget_isolation" / Path(f["file"]).name
    if not (fp.is_file() and sha(fp.read_bytes()) == f["sha256"] and fp.stat().st_size == f["bytes"]):
        bad_code.append(f["file"])
res["code_evidence"] = {"commit": code_idx.get("commit"), "expected_commit": REV6,
                        "commit_match": code_idx.get("commit") == REV6,
                        "files": len(code_idx["files"]),
                        "all_match": not bad_code, "bad": bad_code, "tests": code_idx.get("tests")}

# path bindings / storage / budget
pb = json.loads((PACKET / "PATH_BINDINGS.json").read_text())
res["paths"] = {
    "schema": pb["schema"], "isolation_key": pb.get("isolation_key"),
    "read_roots": len(pb["permitted_read_roots"]), "write_roots": len(pb["permitted_write_roots"]),
    "sealed_paths": len(pb["sealed_paths"]), "sealed_markers": len(pb["sealed_markers"]),
    "cache_roots": len(pb["shared_cache_roots"]),
    "consumer_guard_calls": pb.get("consumer_guard_calls")}
spj = json.loads((PACKET / "storage_projection.json").read_text())
res["storage"] = {
    "schema": spj["schema"], "per_campaign_MiB": spj["per_campaign_MiB"],
    "campaigns": spj["campaigns"], "total_GiB": spj["total_output_tree_GiB"],
    "host_required_each_GiB": spj["host_required_each_GiB"],
    "retained_partial_audits_per_attempt": spj["components_bytes"]["retained_partial_audits_per_attempt"],
    "attempt_worst_case_bytes": spj["attempt_worst_case_bytes"],
    "further_attempt_rule": spj["further_attempt_rule"],
    "math_ok": (spj["per_campaign_bytes"] == spj["components_bytes"]["search_per_campaign"] +
                spj["components_bytes"]["terminal_audits_per_campaign"] +
                spj["components_bytes"]["retained_failed_attempts_base"] *
                (spj["components_bytes"]["retained_attempt_search_per_attempt"] +
                 spj["components_bytes"]["retained_partial_audits_per_attempt"]) and
                spj["campaigns"] * spj["per_campaign_bytes"] == spj["total_output_tree_bytes"] and
                spj["host_required_each_bytes"] == 2 * spj["total_output_tree_bytes"] + spj["host_margin_bytes"])}
bud = json.loads((PACKET / "budget.json").read_text())
res["budget"] = {
    "schema": bud["schema"], "U_max_gpu_h": bud["revision2_budget_guard"]["U_max_gpu_h"],
    "H_gpu_h": bud["revision2_budget_guard"]["H_gpu_h"],
    "admit_reserve": bud["revision2_budget_guard"]["admission_reserve_gpu_h"],
    "future_skew_tolerance_s": bud["revision2_budget_guard"]["future_skew_tolerance_s"],
    "deadman": bud["revision2_budget_guard"]["independent_deadman_release"],
    "deadman_math_ok": bud["revision2_budget_guard"]["independent_deadman_release"]["detection_latency_s"] +
                       bud["revision2_budget_guard"]["independent_deadman_release"]["poll_interval_s_max"] +
                       bud["revision2_budget_guard"]["independent_deadman_release"]["release_after_detection_bound_s"] == 60.0}
res["pins"] = {
    "schema": pins["schema"], "candidate_commit": pins["candidate_commit"],
    "guard_integration_commit": pins["guard_integration_commit"],
    "current_guard_commit": pins.get("current_guard_commit"),
    "integration_code_present": "integration_code" in pins,
    "storage_projection": pins["storage_projection"], "path_bindings": pins["path_bindings"]}
# revision-6 active cross-reference checks: all references regenerated from files, no stale active hash
stale_hashes = ("1d3119e9c53672e2347265ddfcba35fb2cbe5f252b43503f11de9aa190636738",
                "31e773c44b359e039ce0852737778e81398bb06d1c4d587269b9734ee85a90d2",
                "9ffb67cfe8283d8bdf18ff295316b9f108bded34e8899903f052235afc4ba201")
pb_file_sha = sha((PACKET / "PATH_BINDINGS.json").read_bytes())
sp_file_sha = sha((PACKET / "storage_projection.json").read_bytes())
pins_file_sha = sha((PACKET / "pins.json").read_bytes())
bud_file = json.loads((PACKET / "budget.json").read_text())
ce = json.loads((REPORTS / "20261219-76-d3c-pins-extract.json").read_text())
active_docs = {"budget.json": bud_file, "pins.json": pins, "extract": ce}
stale_hits = []
for name, doc in active_docs.items():
    blob = json.dumps(doc, sort_keys=True)
    for h in stale_hashes:
        if h in blob:
            stale_hits.append({"doc": name, "hash": h})
ref_ok = (bud_file["path_bindings"]["sha256"] == pb_file_sha and
          bud_file["storage_projection"]["sha256"] == sp_file_sha and
          pins["path_bindings"]["sha256"] == pb_file_sha and
          pins["storage_projection"]["sha256"] == sp_file_sha and
          ce["path_bindings"]["sha256"] == pb_file_sha and
          ce["storage_projection"]["sha256"] == sp_file_sha and
          ce["source_sha256"] == pins_file_sha and
          ce["guard_integration_commit"] == REV6 and
          pins["guard_integration_commit"] == REV6 and
          pins.get("current_guard_commit") == REV6 and
          not stale_hits and
          "projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h" in bud_file["revision6_note"]["admission_predicate_verbatim"] and
          ce["revision6"]["admission_predicate_verbatim"] == pins["revision6"]["admission_predicate_verbatim"])
res["revision6_cross_refs"] = {"pb_file_sha": pb_file_sha, "sp_file_sha": sp_file_sha,
                               "pins_file_sha": pins_file_sha, "stale_hits": stale_hits,
                               "ok": bool(ref_ok)}
res["revision6_launch"] = {
    "module_sha256": pins["revision6"]["files"].get("r1/c3/d3c_launch_binding.py"),
    "tests_sha256": pins["revision6"]["files"].get("r1/tests/test_d3c_revision6.py"),
    "predicate_quoted": bool(pins["revision6"]["admission_predicate_verbatim"]),
    "per_host_bound_seconds": 5.0 + 1.0 + 54.0,
    "H_gpu_h": bud_file["revision2_budget_guard"]["H_gpu_h"],
}

# stage required terms
stage = (PACKET / "D3C_STAGE_RECORD_20261219.md").read_text()
terms = ["No separate directional prediction", "No cross-node pooling", "Explicit numerical divergence",
         "U_max", "d3c_budget.py", "d3c_audit_isolation.py", "storage_projection.json",
         "deployment_bindings/INDEX.json", "150 MiB", "retained partial audits",
         "FUTURE_SKEW_TOLERANCE_S = 2.0", "DeadmanLeaseRelease", "D3CStorageGuard",
         "ProductionHarnessCampaign.run", "D3CController._prefix", "Cache.put",
         "pre_attempt_check", "actual_spent_card_seconds", "Revision 5",
         "held-card wall time", "dead-man timer", "50/50",
         "Revision 6", "B = 128 - S - Q >= 9.3446785", "D3CLeaseLaunchBinding",
         "detection 5 s", "poll interval 1 s", "release <= 54 s", "final_outcome"]
# revision6 extra terms must appear in the revision-6 section, not only historical text
rev6_stage = ("## Revision 6" + stage.split("## Revision 6", 1)[-1]) if "## Revision 6" in stage else ""
terms += ["projected <= U_max", "cumulative actual uncapped spend", "released", "final_outcome"]
res["stage_required_terms"] = {t: (t in stage) for t in terms}
res["stage_revision6_terms"] = {t: (t in rev6_stage) for t in ("Revision 6", "projected <= U_max", "B = 128 - S - Q >= 9.3446785", "cumulative actual uncapped spend", "D3CLeaseLaunchBinding", "final_outcome", "57 passed")}

# top-level extracts under reports/ each <= 40 KiB and byte-match packet copies
extracts = {}
for name, source in (
        ("20261219-76-d3c-deployment-index.json", PACKET / "deployment_bindings/INDEX.json"),
        ("20261219-76-d3c-deployment-pins.json", PACKET / "deployment_bindings/DEPLOYMENT_PINS.json"),
        ("20261219-76-d3c-path-bindings.json", PACKET / "PATH_BINDINGS.json")):
    fp = REPORTS / name
    extracts[name] = {"exists": fp.is_file(), "bytes": fp.stat().st_size if fp.is_file() else None,
                      "under_40KiB": fp.is_file() and fp.stat().st_size <= 40960,
                      "matches_packet": fp.is_file() and sha(fp.read_bytes()) == sha(source.read_bytes())}
fp = REPORTS / "20261219-76-d3c-pins-extract.json"
pe = json.loads(fp.read_text()) if fp.is_file() else {}
extracts[fp.name] = {"exists": fp.is_file(), "bytes": fp.stat().st_size if fp.is_file() else None,
                     "under_40KiB": fp.is_file() and fp.stat().st_size <= 40960,
                     "guard_commit_matches": pe.get("guard_integration_commit") == REV6,
                     "source_sha_matches_packet": pe.get("source_sha256") == sha((PACKET / "pins.json").read_bytes())}
res["top_level_extracts"] = extracts

# packet files (excluding verification itself; packet_hashes/SHA256SUMS built after)
res["packet_files"] = {}
for f in sorted(PACKET.rglob("*")):
    if f.is_file() and f.name not in ("SHA256SUMS", "packet_hashes.json") and "__pycache__" not in f.parts:
        res["packet_files"][str(f.relative_to(PACKET))] = {"bytes": f.stat().st_size, "sha256": sha(f.read_bytes())}
# checks
ok = (not bad and not bad_r5 and not bad_mod and all(v["match"] for v in mt.values()) and
      not bad_bind and not bad_code and res["code_evidence"]["commit_match"] and
      all(v for v in res["stage_required_terms"].values()) and
      all(res["stage_revision6_terms"].values()) and
      all(v["under_40KiB"] and v["exists"] for v in extracts.values()) and
      res["storage"]["math_ok"] and res["budget"]["deadman_math_ok"] and
      ref_ok and all(v["valid"] for vals in spans.values() for v in vals))
res["ok"] = bool(ok)
(PACKET / "verification.json").write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")
print(json.dumps({"ok": res["ok"], "root_bad": bad, "rev5_bad": bad_r5, "merges": {k: v["match"] for k, v in mt.items()},
                  "pins_checked": len(pins["candidate_pinned_files_sha256"]),
                  "stage_terms_ok": all(res["stage_required_terms"].values()),
                  "stage_revision6_terms_ok": all(res["stage_revision6_terms"].values()),
                  "cross_refs_ok": ref_ok, "stale_hits": stale_hits,
                  "extracts_ok": all(v["under_40KiB"] and v["exists"] for v in extracts.values())}, sort_keys=True))
sys.exit(0 if res["ok"] else 1)
