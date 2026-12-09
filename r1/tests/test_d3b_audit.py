"""Synthetic terminal-audit checkout and no-evidence authority checks."""
import json
from pathlib import Path

import pytest

from r1.c3 import d3_analysis as design, d3_outcome_table as table
from r1.c3.d3 import audit as g6, audit_launcher as shared, d3b_audit as audit
from r1.c3.d3.campaign_chunk import sha256sums
from r1.c3.d3.snapshots import config_sha256
from test_d3_analysis import synthetic_table
from test_d3_audit_launcher import factory, sample
from test_d3b_launch_prep import usage

START = {"train.py": "1"}
END = {"train.py": "2"}
START_SHA, END_SHA = config_sha256(START), config_sha256(END)
ZERO_SHA = "0" * 64


def json_bytes(value):
    return json.dumps(value, sort_keys=True).encode()


@pytest.fixture
def campaign(tmp_path):
    source = tmp_path / "campaigns"
    manifest = (audit.REPO / audit.MANIFEST).read_bytes()
    binding = {"audit_commit": "a" * 40, "note_sha256": ZERO_SHA, "review_sha256": ZERO_SHA,
               "manifest_sha256": shared._sha(manifest)}
    seals = {}
    for arm in design.ARMS_D3B:
        for node in design.NODES:
            chunk = source / f"{arm}__{node}__r0"
            for seed in design.INSTANCE_SEEDS:
                instance = design.instance_id(node, seed)
                folder = chunk / "campaigns" / instance
                (folder / "snapshots").mkdir(parents=True)
                identity = {"stage": "b", "arm": arm, "node": node, "repetition": 0}
                w = int(seed == design.INSTANCE_SEEDS[0])
                final = END if w else START
                shared._write(folder / "snapshots/final.json", {
                    **identity, "instance_id": instance, "schema": g6.SNAPSHOT_SCHEMA, "final": True,
                    "w": w, "worker_runs": w, "ended_on": "llm_call_cap", "start_config": START,
                    "incumbent_config": final, "config_sha256": config_sha256(final),
                })
                if w:
                    (folder / "keeps").mkdir()
                    shared._write(folder / "keeps/keep-1.json",
                                  {"keep_run": 1, "files": END, "config_sha256": END_SHA})
                summary = dict.fromkeys(table.SUMMARY_KEYS, 0)
                shared._write(folder / "summary.json", {
                    **summary, **identity, "stage": "D.3b", "schema": table.SUMMARY_SCHEMA,
                    "instance_seed": seed, "status": "complete", "llm_calls": 80,
                    "worker_runs": w, "gpu_model": audit.launch.ADA_MODEL, "infra_attempts": 1,
                    "start_config_hash": START_SHA, "final_config_hash": config_sha256(final),
                    "llm_tokens_prompt": 80 * 19, "llm_tokens_completion": 80 * 4, "unfundable": False,
                    "keeps": w, "last_keep_run": 1 if w else None, "distinct_configs_executed": w,
                })
                events = [{"campaign_id": instance, **usage()} for _ in range(80)]
                if arm == "A5":
                    events.append({"campaign_id": instance, "event_type": "control_decision",
                                   "payload": {"detail": {"sidecar_compute_s": 0.125}}})
                (folder / "events.jsonl").write_bytes(b"\n".join(map(json_bytes, events)) + b"\n")
            scratch = sha256sums(chunk)
            scratch.update({"chunk.json": ZERO_SHA, "retry_ledger.json": ZERO_SHA})
            manifest_text = "".join(f"{digest}  {name}\n" for name, digest in scratch.items()).encode()
            _, _, metadata, launch = shared._chunk_files(
                manifest_text, arm, node, 0, manifest, stage="b", manifest_sha=binding["manifest_sha256"],
            )
            shared._write(chunk / "chunk.json", metadata)
            shared._write(chunk / "retry_ledger.json", {
                "schema": "r1_d3_retry_ledger/v1", "run_id": audit.RUN_ID,
                "chunk": {**{key: launch[key] for key in ("stage", "node", "arm", "repetition", "instance_seeds")},
                          "manifest_sha256": binding["manifest_sha256"], "gpu_model": metadata["gpu_model"]},
                "attempts": [{"attempt_id": "fixture-01", "state": "current"}],
            })
            sha256sums(chunk)
            seals[chunk.name] = {"seal_sha256": shared._sha((chunk / shared.SEAL).read_bytes()),
                                 "charged_runs": 1, "worker_failures": 0}
    receipt = {"schema": "r1_d3b_audit_admission/v1", "run_id": audit.RUN_ID,
               "paper_commit": audit.PAPER_COMMIT, "note_sha256": binding["note_sha256"],
               "manifest_sha256": binding["manifest_sha256"], "section_10_verdict": "PASS",
               "completion_receipt_sha256": ZERO_SHA, "driver_exit": 0, "chunks": seals}
    return source, receipt, manifest, binding


@pytest.mark.parametrize("wrapper_seal", [False, True], ids=["canonical", "a03-a04-a05"])
def test_audit_and_frozen_reporting_path(tmp_path, monkeypatch, campaign, wrapper_seal):
    source, receipt, manifest, binding = campaign
    staged, output, audit_out = (tmp_path / name for name in ("staged", "final", "audit-attempt"))
    if wrapper_seal:
        for name, row in receipt["chunks"].items():
            seal = source / name / shared.SEAL
            raw_seal = seal.read_bytes().replace(b"  ", b"  ./")
            seal.write_bytes(raw_seal)
            row["seal_sha256"] = shared._sha(raw_seal)
    raw = json_bytes(receipt)
    digest = shared._sha(raw)
    audit._stage(source, raw, digest, staged, manifest, binding)
    groups, record = audit._inputs(staged, digest, manifest, binding)
    for name, row in receipt["chunks"].items():
        original = (source / name / shared.SEAL).read_bytes()
        assert (staged / name / shared.SEAL).read_bytes() == original
        assert record["chunks"][name] == row["seal_sha256"] == shared._sha(original)

    d3a = synthetic_table(gpu_by_node=dict.fromkeys(design.NODES, audit.launch.ADA_MODEL))
    d3a["predeclaration_sha256"] = shared.PREDECL_SHA
    constants_pin = json.loads(manifest)["constants"]
    constants = json.loads((audit.REPO / constants_pin["path"]).read_bytes())
    scales = {node: constants["nodes"][node]["sigma_node"] for node in design.NODES}
    d3a["sigma_node"] = scales
    for row in d3a["rows"]:
        row["start_config_hash"] = START_SHA
    monkeypatch.setattr(table, "sigma_from_noise_source", lambda _: d3a["sigma_node"])
    monkeypatch.setattr(design, "verify_sigma_against_noise_source", lambda _: None)
    audit._check_start_pairing(groups, d3a)
    monkeypatch.setattr(shared, "_runtime", lambda *_: {})
    run_groups = shared._run_groups
    monkeypatch.setattr(shared, "_run_groups",
                        lambda *args: run_groups(*args, workers=2, runner_factory=factory, sample=sample))
    reference = tmp_path / "reference"
    reference.mkdir()
    d3a_file, prior = reference / "d3a.json", reference / "prior.json"
    shared._write(d3a_file, d3a)
    shared._write(prior, design.analyse(d3a, d3b_not_run="not_started"))
    monkeypatch.setattr(audit, "D3A_TABLE", str(d3a_file))
    monkeypatch.setattr(audit, "D3A_REPORT", str(prior))
    fields = {"d3a_sealed_table_analysis_sha256s":
              f"{shared._sha(d3a_file.read_bytes())} {shared._sha(prior.read_bytes())}"}
    audit_seal = audit._run(staged, digest, audit_out, tmp_path / "scratch", manifest, binding, fields)
    # The individual stage-b records must survive the shared runner's merge.
    path = audit_out / "b/A3/r0/final/w1/digits_mlp__s6201.json"
    assert path.is_file()
    assert design.audit_seeds(6201) == tuple(range(6701, 6711))
    audit._verify_audit(audit_out, audit_seal, staged, record)
    with pytest.raises(g6.AuditStop, match="different admitted transfer"):
        audit._verify_audit(audit_out, audit_seal, staged, {**record, "run_id": "wrong"})

    note = b"# Fixture\napproved: true\na6_entered: false\n"
    audit._finish(staged, digest, audit_out, audit_seal, output, fields, note, manifest, binding)
    results = json.loads((output / "results.json").read_bytes())
    assert len(results["paired_gain_intervals"]) == 5
    a0, _, a3, a5 = results["arm_rows"]
    assert a0["kev_sidecar_gpu_seconds"] == a3["kev_sidecar_gpu_seconds"] == "n/a"
    assert a5["kev_sidecar_gpu_seconds"] == "unmeasured"
    assert a5["kev_sidecar_service_seconds"] == 126 * 0.125
    assert a5["llm_tokens_prompt"] == 126 * 80 * 19
    assert (output / "analysis_started.json").is_file()
    with pytest.raises(FileExistsError):
        audit._finish(staged, digest, audit_out, audit_seal, output, fields, note, manifest, binding)


def test_refuses_unreviewed_or_incomplete_admission_before_staging(tmp_path, campaign):
    source, receipt, manifest, binding = campaign
    raw = json_bytes(receipt)
    out = tmp_path / "staged"
    with pytest.raises(g6.AuditStop, match="independent-review"):
        audit._stage(source, raw, ZERO_SHA, out, manifest, binding)
    assert not out.exists()
    receipt["chunks"].pop(next(iter(receipt["chunks"])))
    raw = json_bytes(receipt)
    with pytest.raises(g6.AuditStop, match="fourteen original seals"):
        audit._stage(source, raw, shared._sha(raw), out, manifest, binding)
    assert not out.exists()


def test_refuses_foreign_seal_and_pooled_failure_stop(tmp_path, campaign):
    source, receipt, manifest, binding = campaign
    name = next(iter(receipt["chunks"]))
    receipt["chunks"][name]["worker_failures"] = 1
    for row in receipt["chunks"].values():
        row["worker_failures"] = 1
    raw = json_bytes(receipt)
    with pytest.raises(g6.AuditStop, match="worker-failure STOP"):
        audit._stage(source, raw, shared._sha(raw), tmp_path / "failures", manifest, binding)
    receipt["chunks"][name]["seal_sha256"] = ZERO_SHA
    raw = json_bytes(receipt)
    with pytest.raises(g6.AuditStop, match="seal differs from reviewed admission"):
        audit._stage(source, raw, shared._sha(raw), tmp_path / "seal", manifest, binding)


def test_refuses_unsigned_campaign_authority(monkeypatch, tmp_path):
    monkeypatch.setattr(audit.launch, "published_main", lambda _: "c" * 40)
    monkeypatch.setattr(audit.launch, "published_bytes", lambda *_: b"```text\napproved: false\n```\n")
    with pytest.raises(RuntimeError, match="signed two-arm Ada note"):
        audit._authority(tmp_path)


def test_requires_published_audit_row_for_exact_checkout(monkeypatch):
    manifest = (audit.REPO / audit.MANIFEST).read_bytes()
    deployment = json_bytes({
        "campaign_manifest": {"sha256": shared._sha(manifest)}, "production_run_id": audit.RUN_ID,
    })
    definition = json.loads(manifest)
    fields = {
        "approved": "true", "signed_by": "author", "label": "EVIDENCE", "phase": "d3b_closed_loop",
        "a6_entered": "false", "sidecar_decision": "R1-D3B-SIDECAR",
        "sidecar_route": "ada_direct_p4_venv_same_job", "run_id": audit.RUN_ID,
        "paper_commit": audit.PAPER_COMMIT, "predeclaration": shared.PREDECL,
        "predeclaration_sha256": shared.PREDECL_SHA,
        "analysis_sha256": shared.P11_PINS["r1/c3/d3_analysis.py"],
        "analysis_tests_sha256": shared.P11_PINS["r1/tests/test_d3_analysis.py"],
        "d3a_run_id": shared.RUN_ID, "deployment_manifest_sha256": shared._sha(deployment),
        "harness_commit": definition["harness_commit"], "constants_file_sha256": definition["constants"]["sha256"],
    }
    note = ("```text\n" + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "```\n").encode()
    note_sha, head, main = shared._sha(note), "a" * 40, "b" * 40
    plan = ("## 10. Open decisions\n\n### 8 December 2026 (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| R1-D3B-LAUNCH | `{audit.NOTE}` `{note_sha}` `{audit.PAPER_COMMIT}` |\n")
    files = {audit.NOTE: note, audit.DEPLOYMENT: deployment, audit.MANIFEST: manifest}
    monkeypatch.setattr(audit.launch, "published_main", lambda _: main)
    monkeypatch.setattr(audit.launch, "published_bytes", lambda _, commit, name, directory:
                        plan.encode() if name == audit.launch.PLAN else files[name])
    monkeypatch.setattr(audit.launch, "git", lambda *_: head.encode())
    monkeypatch.setattr(audit.sweep_audit, "evidence_paper_provenance",
                        lambda *_: {"published_main": main, "review_sha256": ZERO_SHA})
    with pytest.raises(RuntimeError, match="R1-D3B-TERMINAL-AUDIT"):
        audit._authority(audit.REPO)
    old_row = (f"| R1-D3B-TERMINAL-AUDIT | `{audit.NOTE}` `{note_sha}` "
               f"`{head}` `{audit.REVIEW}` `{ZERO_SHA}` |\n")
    plan += old_row
    with pytest.raises(RuntimeError, match="R1-D3B-TERMINAL-AUDIT-B"):
        audit._authority(audit.REPO)
    audit_row = (f"| R1-D3B-TERMINAL-AUDIT-B | `{audit.NOTE}` `{note_sha}` "
                 f"`{head}` `{audit.REVIEW}` `{ZERO_SHA}` |\n")
    plan += audit_row.replace(head, main)
    with pytest.raises(RuntimeError, match="R1-D3B-TERMINAL-AUDIT"):
        audit._authority(audit.REPO)
    plan = plan.removesuffix(audit_row.replace(head, main)) + audit_row
    _, _, _, binding = audit._authority(audit.REPO)
    assert binding["audit_commit"] == head
    assert binding["note_sha256"] == note_sha


def test_wrapper_generated_manifest():
    seal = Path(__file__).with_name("fixtures") / "d3b_a05_style_chunk_sha256sums.txt"
    data = seal.read_bytes()
    with pytest.raises(g6.AuditStop, match="invalid or repeated source seal entry"):
        shared._entries(data)
    expected_names = {"chunk.json", "retry_ledger.json", *(
        f"campaigns/digits_mlp__s6201/{name}"
        for name in ("events.jsonl", "summary.json", "snapshots/final.json")
    )}
    assert shared._entries(data, allow_dot_prefix=True) == dict.fromkeys(expected_names, shared._sha(b"{}\n"))


@pytest.mark.parametrize("name", [
    "././chunk.json", ".//chunk.json", "./campaigns//chunk.json", "./campaigns/./chunk.json",
    "./../chunk.json", "./campaigns/../chunk.json", "/chunk.json", "./", "./.",
])
def test_wrapper_prefix_does_not_allow_other_aliases(name):
    with pytest.raises(g6.AuditStop, match="invalid or repeated source seal entry"):
        shared._entries(f"{ZERO_SHA}  {name}\n".encode(), allow_dot_prefix=True)


def test_wrapper_prefix_collision_refuses():
    data = f"{ZERO_SHA}  ./chunk.json\n{ZERO_SHA}  chunk.json\n".encode()
    with pytest.raises(g6.AuditStop, match="invalid or repeated source seal entry"):
        shared._entries(data, allow_dot_prefix=True)
