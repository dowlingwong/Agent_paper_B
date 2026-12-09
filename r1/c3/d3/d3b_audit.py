"""Stage, audit and analyse the signed two-arm D.3b campaign on the reviewed route."""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import platform
from pathlib import Path
from statistics import mean
import subprocess

from r1.c3 import audit as sweep_audit, d3_analysis as design, d3_outcome_table as table
from r1.c3.d3 import adapter, assemble, audit_launcher as shared, d3b_launch as launch
from r1.c3.d3.snapshots import config_sha256
from r1.harness import REPO

RUN_ID = "d3b-prod-20261208-a"
PAPER_COMMIT = "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3"
NOTE = "docs/r1/authorizations/d3b_20261208.md"
REVIEW = "docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md"
AUDIT_ROW = "R1-D3B-TERMINAL-AUDIT-B"
PACKAGE = "docs/r1/proposals/d3b_launch_prep_20261208"
MANIFEST = f"{PACKAGE}/campaign_manifest.draft.json"
DEPLOYMENT = f"{PACKAGE}/deployment.20261208.draft.json"
D3A_TABLE = "docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json"
D3A_REPORT = "docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json"
LOCK = Path("/work/dwong/d3a_audit_20261130/audit.lock")
ADMISSION = "admission.json"


def _authority(root):
    main = launch.published_main(root)
    note = launch.published_bytes(root, main, NOTE, "docs/r1/authorizations")
    fields = launch.note_fields(note)
    note_sha = launch.digest(note)
    plan = launch.published_bytes(root, main, launch.PLAN, "docs/r1")
    launch.plan_row(plan, launch.LAUNCH_ROW, NOTE, note_sha, PAPER_COMMIT)
    shared._check(
        fields["run_id"] == RUN_ID and fields["paper_commit"] == PAPER_COMMIT
        and fields["predeclaration"] == shared.PREDECL
        and fields["predeclaration_sha256"] == shared.PREDECL_SHA
        and fields["analysis_sha256"] == shared.P11_PINS["r1/c3/d3_analysis.py"]
        and fields["analysis_tests_sha256"] == shared.P11_PINS["r1/tests/test_d3_analysis.py"]
        and fields["d3a_run_id"] == shared.RUN_ID,
        "signed D.3b note differs from the frozen audit and pairing pins",
    )
    code = launch.git(root, "rev-parse", "HEAD").decode().strip()
    launch.git(root, "merge-base", "--is-ancestor", PAPER_COMMIT, code)
    provenance = sweep_audit.evidence_paper_provenance(root, code, REVIEW)
    shared._check(provenance["published_main"] == main, "published main changed during authority checks")
    launch.plan_row(plan, AUDIT_ROW, NOTE, note_sha, code, REVIEW, provenance["review_sha256"])
    for name, digest in {**shared.P11_PINS, shared.PREDECL: shared.PREDECL_SHA}.items():
        launch.read_pinned(root / name, digest, name)

    raw_deployment = launch.published_bytes(root, main, DEPLOYMENT, PACKAGE)
    shared._check(launch.digest(raw_deployment) == fields["deployment_manifest_sha256"],
                  "production deployment differs from the signed note")
    deployment = json.loads(raw_deployment)
    manifest = launch.published_bytes(root, main, MANIFEST, PACKAGE)
    manifest_sha = launch.digest(manifest)
    definition = adapter.load_manifest(json.loads(manifest), check_files=False)
    shared._check(deployment["campaign_manifest"]["sha256"] == manifest_sha
                  and deployment["production_run_id"] == RUN_ID
                  and definition.stage == "b" and definition.arms == design.ARMS_D3B
                  and definition.nodes == design.NODES and definition.campaign_model == launch.ADA_MODEL
                  and definition.harness_commit == fields["harness_commit"]
                  and definition.constants.sha256 == fields["constants_file_sha256"]
                  and definition.predeclaration.sha256 == shared.PREDECL_SHA,
                  "production manifest differs from the signed two-arm design")
    return fields, note, manifest, {
        "audit_commit": code, "review_sha256": provenance["review_sha256"],
        "note_sha256": note_sha, "manifest_sha256": manifest_sha,
    }


def _roster(source, manifest, admission, copy_to=None):
    groups, seals, transfer = {}, {}, {}
    manifest_sha = launch.digest(manifest)
    for arm in design.ARMS_D3B:
        cases = []
        for node in design.NODES:
            name = f"{arm}__{node}__r0"
            chunk_cases, files = shared._chunk(
                source, arm, node, 0, manifest, copy_to, stage="b", run_id=RUN_ID,
                manifest_sha=manifest_sha, seal_pin=admission["chunks"][name]["seal_sha256"],
            )
            seals[name] = files[f"{name}/{shared.SEAL}"]
            transfer.update(files)
            cases.extend(chunk_cases)
        groups[("b", arm, 0)] = sorted(cases, key=lambda case: case.instance)
    return groups, seals, transfer


def _read_admission(raw, digest, binding):
    shared._check(shared.SHA.fullmatch(digest) and launch.digest(raw) == digest,
                  "admission differs from the independent-review handoff")
    receipt = json.loads(raw)
    expected = {"schema": "r1_d3b_audit_admission/v1", "run_id": RUN_ID,
                "paper_commit": PAPER_COMMIT, "note_sha256": binding["note_sha256"],
                "manifest_sha256": binding["manifest_sha256"], "section_10_verdict": "PASS",
                "driver_exit": 0}
    shared._check(all(receipt.get(key) == value for key, value in expected.items())
                  and type(receipt.get("driver_exit")) is int
                  and shared.SHA.fullmatch(receipt.get("completion_receipt_sha256", "")),
                  "admission does not bind successful completion and the frozen §10 gates")
    names = {f"{arm}__{node}__r0" for arm in design.ARMS_D3B for node in design.NODES}
    chunks = receipt["chunks"]
    shared._check(set(chunks) == names and all(shared.SHA.fullmatch(row.get("seal_sha256", ""))
                                              for row in chunks.values()),
                  "admission does not name exactly the fourteen original seals")
    return receipt


def _admission(receipt, digest, groups, seals):
    chunks = receipt["chunks"]
    charged = dict.fromkeys(seals, 0)
    for cases in groups.values():
        for case in cases:
            charged[f"{case.arm}__{case.node}__r{case.repetition}"] += case.worker_runs
    failures = 0
    for name, seal in seals.items():
        row = chunks[name]
        shared._check(row["seal_sha256"] == seal and type(row["charged_runs"]) is int
                      and row["charged_runs"] == charged[name] and type(row["worker_failures"]) is int
                      and 0 <= row["worker_failures"] <= charged[name],
                      f"{name}: admission counts or seal differ from the accepted chunk")
        failures += row["worker_failures"]
    total = sum(charged.values())
    shared._check(10000 * failures <= 1853 * total, f"D.3b worker-failure STOP: {failures}/{total} exceeds 18.53%")
    return {"sha256": digest, "completion_receipt_sha256": receipt["completion_receipt_sha256"],
            "charged_runs": total, "worker_failures": failures}


def _record(groups, seals, receipt, digest, binding):
    return {"run_id": RUN_ID, **binding, "chunks": seals,
            "admission": _admission(receipt, digest, groups, seals)}


def _stage(source, admission, digest, out, manifest, binding):
    receipt = _read_admission(admission, digest, binding)
    out.mkdir()
    try:
        groups, seals, _ = _roster(source, manifest, receipt, copy_to=out)
        shared._write(out / shared.STAGE_RECORD, _record(groups, seals, receipt, digest, binding))
        (out / ADMISSION).write_bytes(admission)
        assemble.check_stage_b_fallbacks(_chunks(out, seals), require_manager_usage=True)
    except Exception as exc:
        _stop(out, exc)
        raise
    return shared._seal(out)


def _inputs(staged, digest, manifest, binding):
    receipt = _read_admission(shared._bytes(staged, ADMISSION), digest, binding)
    groups, seals, transfer = _roster(staged, manifest, receipt)
    raw = shared._bytes(staged, shared.STAGE_RECORD)
    record = _record(groups, seals, receipt, digest, binding)
    shared._check(json.loads(raw) == record, "staging receipt differs from the admitted snapshot roster")
    shared._check_transfer(staged, {**transfer, shared.STAGE_RECORD: launch.digest(raw), ADMISSION: digest})
    return groups, record


def _chunks(staged, seals):
    return [staged / name for name in seals]


def _stop(out, exc):
    shared._write(out / "STOP.json", {"run_id": RUN_ID, "status": "stopped", "error": str(exc)})
    shared._seal(out)


def _check_start_pairing(groups, d3a):
    starts = {(r["node"], r["instance_seed"], r["repetition"]): r["start_config_hash"]
              for r in d3a["rows"] if r["arm"] == "A2"}
    for cases in groups.values():
        for case in cases:
            final = json.loads(shared._bytes(case.source, "snapshots/final.json"))
            shared._check(config_sha256(final["start_config"]) == starts[(case.node, case.seed, case.repetition)],
                          f"{case.arm}/{case.instance}: start differs from the frozen D.3a instance")


def _run(staged, digest, out, scratch, manifest, binding, fields):
    out.mkdir()
    try:
        groups, record = _inputs(staged, digest, manifest, binding)
        d3a_sha, _ = fields["d3a_sealed_table_analysis_sha256s"].split()
        d3a_path = REPO / D3A_TABLE
        launch.read_pinned(d3a_path, d3a_sha, "D.3a sealed outcome")
        d3a = design.load_table(d3a_path, "D.3a")
        _check_start_pairing(groups, d3a)
        definition = json.loads(manifest)
        pin = definition["constants"]
        constants = json.loads(launch.read_pinned(REPO / pin["path"], pin["sha256"], "G2 constants"))
        sigmas = {node: constants["nodes"][node]["sigma_node"] for node in design.NODES}
        shared._check(all(type(sigma) in (float, int) and math.isfinite(sigma) and sigma > 0
                          for sigma in sigmas.values()) and sigmas == d3a["sigma_node"],
                      "G2 sigma_node is invalid or differs from the paired D.3a table")
        runtime = shared._runtime(REPO, definition)
        scratch.mkdir()
        shared._write(out / "PREFLIGHT.json", {"run_id": RUN_ID, "runtime": runtime, "staged": record,
                      "sigma_node": sigmas, "workers": shared.WORKERS,
                      "staging_seal_sha256": launch.digest(shared._bytes(staged, shared.SEAL))})
        count = shared._run_groups(groups, out, scratch, sigmas, runtime)
        shared._write(out / "COMPLETE.json", {"run_id": RUN_ID, "campaigns": count,
                      "groups": len(groups), "status": "complete"})
    except shared.CapacityUnavailable as exc:
        shared._write(out / "CAPACITY.json", {"run_id": RUN_ID, "status": "capacity_unavailable", "error": str(exc)})
        shared._seal(out)
        raise
    except Exception as exc:
        _stop(out, exc)
        raise
    return shared._seal(out)


def _verify_audit(audit, digest, staged, record):
    sums = shared._bytes(audit, shared.SEAL)
    shared._check(shared.SHA.fullmatch(digest) and launch.digest(sums) == digest,
                  "audit seal differs from the independently checked handoff")
    entries = shared._entries(sums)
    shared._check_transfer(audit, entries)
    for name, pin in entries.items():
        launch.read_pinned(shared._path(audit, name), pin, name)
    completion = json.loads(shared._bytes(audit, "COMPLETE.json"))
    shared._check(completion == {"run_id": RUN_ID, "campaigns": 252, "groups": 2, "status": "complete"}
                  and {"COMPLETE.json", "PREFLIGHT.json", *shared.AGGREGATES}.issubset(entries)
                  and "STOP.json" not in entries and "CAPACITY.json" not in entries,
                  "audit does not seal a complete two-arm run")
    preflight = json.loads(shared._bytes(audit, "PREFLIGHT.json"))
    shared._check(preflight["staged"] == record and preflight["staging_seal_sha256"]
                  == launch.digest(shared._bytes(staged, shared.SEAL)),
                  "audit belongs to a different admitted transfer")


def _results(d3a, d3b, report, sidecar_seconds):
    metrics = ("worker_runs", "llm_calls", "llm_tokens_prompt", "llm_tokens_completion",
               "rule_skips", "value_skips", "keeps", "distinct_configs_executed")
    rows = []
    for arm, outcome in (("A0", d3a), ("A2", d3a), ("A3", d3b), ("A5", d3b)):
        group = [row for row in outcome["rows"] if row["arm"] == arm and row["repetition"] == 0]
        shared._check(len(group) == 126, f"{arm}: wrong campaign denominator")
        row = {"arm": arm, "campaigns": len(group),
               "mean_audited_final_gain_sigma": mean(r["y_raw"] / outcome["sigma_node"][r["node"]] for r in group),
               "kev_sidecar_gpu_seconds": "unmeasured" if arm == "A5" else "n/a",
               "kev_sidecar_service_seconds": sidecar_seconds if arm == "A5" else "n/a"}
        for key in metrics:
            values = [r[key] for r in group]
            missing_tokens = key.startswith("llm_tokens_") and any(
                value == 0 and r["llm_calls"] > 0 for value, r in zip(values, group, strict=True)
            )
            row[key] = "unmeasured" if missing_tokens else sum(values)
        rows.append(row)
    return {"arm_rows": rows, "paired_gain_intervals": report["families"]["D.3b"]["contrasts"],
            "aggregation": "Count and service columns sum 126 paired campaigns per arm. "
                           "Gain is a mean in sigma_node units. Intervals are frozen paired contrasts."}


def _finish(staged, digest, audit, audit_digest, out, fields, note, manifest, binding):
    _, record = _inputs(staged, digest, manifest, binding)
    _verify_audit(audit, audit_digest, staged, record)
    d3a_path, prior_path = REPO / D3A_TABLE, REPO / D3A_REPORT
    d3a_sha, prior_sha = fields["d3a_sealed_table_analysis_sha256s"].split()
    launch.read_pinned(d3a_path, d3a_sha, "D.3a sealed outcome")
    prior = json.loads(launch.read_pinned(prior_path, prior_sha, "D.3a frozen analysis"))
    d3a = design.load_table(d3a_path, "D.3a")
    out.mkdir()
    try:
        local_note = out / "signed_d3b_note.md"
        local_note.write_bytes(note)
        chunks = _chunks(staged, record["chunks"])
        usage = assemble.check_stage_b_fallbacks(chunks, require_manager_usage=True)
        d3b = assemble.build("D.3b", chunks, (audit,), d3b_note=local_note,
                             predeclaration_path=REPO / shared.PREDECL)
        design.check_pair(d3a, d3b)
        d3b_path = table.write_table(d3b, out / "r1_d3_outcome_v2.json")
        shared._write(out / "analysis_started.json", {**binding, "audit_sha256": audit_digest,
                      "d3a_sha256": d3a_sha, "d3b_sha256": launch.digest(d3b_path.read_bytes())})
        analysis = out / "analysis.json"
        status = design.main(["analyse", "--d3a", str(d3a_path), "--d3b", str(d3b_path),
                              "--d3b-note", str(local_note), "--predeclaration", str(REPO / shared.PREDECL),
                              "--out", str(analysis)])
        shared._check(status == 0, "single frozen analysis invocation refused")
        report = json.loads(analysis.read_bytes())
        shared._check(report["families"]["D.3a"] == prior["families"]["D.3a"],
                      "frozen D.3a family differs from its published analysis")
        sidecar_seconds = (usage["sidecar_reported_compute_seconds"]
                           if usage["sidecar_compute_measurements"] else "unmeasured")
        shared._write(out / "results.json", _results(d3a, d3b, report, sidecar_seconds))
        shared._write(out / "COMPLETE.json", {"run_id": RUN_ID, "status": "complete", "campaigns": 252})
    except Exception as exc:
        _stop(out, exc)
        raise
    return shared._seal(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    stage, run, finish = (commands.add_parser(name) for name in ("stage", "run", "finish"))
    for command in (stage, run, finish):
        command.add_argument("--out", type=Path, required=True)
        command.add_argument("--admission-sha256", required=True)
    stage.add_argument("--campaigns", type=Path, required=True)
    stage.add_argument("--admission", type=Path, required=True)
    for command in (run, finish):
        command.add_argument("--staged", type=Path, required=True)
    run.add_argument("--scratch", type=Path, required=True)
    finish.add_argument("--audit", type=Path, required=True)
    finish.add_argument("--audit-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        paths = {name: value.absolute() for name, value in vars(args).items() if isinstance(value, Path)}
        for path in paths.values():
            design.refuse_input_path(path)
            shared._check(path.resolve() == path, f"{path}: aliased or symlink path")
        shared._check(not any(a == b or a.is_relative_to(b) or b.is_relative_to(a)
                              for i, a in enumerate(paths.values()) for b in list(paths.values())[i + 1:]),
                       "inputs, output and scratch must be disjoint")
        fields, note, manifest, binding = _authority(REPO)
        digest = args.admission_sha256
        if args.command == "stage":
            result = _stage(paths["campaigns"], paths["admission"].read_bytes(), digest,
                            paths["out"], manifest, binding)
        elif args.command == "run":
            shared._check(platform.node().split(".")[0] == shared.HOST, "D.3b terminal audit runs on deepthought")
            with LOCK.open("a") as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise shared.CapacityUnavailable("deepthought D.3 audit lease is already held") from exc
                result = _run(paths["staged"], digest, paths["out"], paths["scratch"], manifest, binding, fields)
        else:
            result = _finish(paths["staged"], digest, paths["audit"], args.audit_sha256,
                             paths["out"], fields, note, manifest, binding)
    except shared.CapacityUnavailable as exc:
        print(f"WAIT: {exc}")
        return 3
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps({"out": str(paths["out"]), "sha256sums": result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
