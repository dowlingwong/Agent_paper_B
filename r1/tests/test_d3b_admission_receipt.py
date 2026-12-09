"""Accounting-only fixtures for the D.3b admission builder."""
import json
from pathlib import Path

import pytest

from r1.c3.d3 import d3b_admission_receipt as receipt


def raw(document):
    return json.dumps(document, sort_keys=True).encode()


@pytest.fixture
def production(tmp_path, monkeypatch):
    root = tmp_path / "production"
    roots, classes = {}, {}
    roster = [(arm, node) for node in receipt.NODES for arm in ("A3", "A5")]
    for index, (tag, (arm, node)) in enumerate(zip(receipt.TAGS, roster, strict=True)):
        attempt = receipt.ATTEMPTS[0 if index < 7 else 1 if index == 7 else 2]
        path = root / attempt / "chunks" / f"{tag}-{arm}-{node}"
        path.mkdir(parents=True)
        instances = [f"{node}__s{seed}" for seed in range(6201, 6219)]
        identity = {"stage": "b", "arm": arm, "node": node, "repetition": 0}
        chunk = {**identity, "schema": "r1_d3_chunk/v1", "status": "complete",
                 "W": 20, "llm_cap": 80, "instances": instances}
        summary = {**identity, "schema": "r1_d3_chunk_summary/v1", "campaigns": 18,
                   "worker_runs": 360, "campaigns_detail": [
                       {**identity, "instance_id": name, "ended_on": "worker_runs",
                        "worker_runs": 20, "llm_calls": 60} for name in instances
                   ]}
        entries = []
        for member, document in [("chunk.json", chunk), ("summary.json", summary)]:
            data = raw(document)
            (path / member).write_bytes(data)
            entries.append(f"{receipt.digest(data)}  ./{member}\n")
        seal = "".join(entries).encode()
        (path / "SHA256SUMS").write_bytes(seal)
        seal_sha = receipt.digest(seal)
        roots[tag] = {"arm": arm, "node": node, "run_root": str(path),
                      "state": "sealed", "seal_sha256": seal_sha}
        classes[tag] = {"seal_sha256": seal_sha, "chunk_exit": 0, "successes": 350,
                        "invalid_config": 10, "other_worker_failures": 0,
                        "proposal_precondition_failed": 8, "runtime_errors": [],
                        "evidence_sha256": "e" * 64}
    current = root / receipt.ATTEMPTS[2]
    (current / "DONE").write_text("DONE\n")
    (current / "RUN_ID").write_text(receipt.RUN_ID + "\n")
    (current / "chunk_roots.json").write_bytes(raw(roots))
    allowlist = raw({"seals": {tag: roots[tag]["seal_sha256"] for tag in receipt.TAGS[:8]}})
    monkeypatch.setattr(receipt, "ALLOWLIST_SHA", receipt.digest(allowlist))
    completion = {"schema": "r1_d3b_production_completion/v1", "run_id": receipt.RUN_ID,
                  "paper_commit": receipt.PAPER_COMMIT, "journal_id": f"{receipt.RUN_ID}-a05",
                  "driver_exit": 0, "other_section_10_checks": "PASS",
                  "chunk_roots_sha256": receipt.digest(raw(roots)), "chunks": classes}
    return root, allowlist, completion, roots


def build(production):
    root, allowlist, completion, _ = production
    data = raw(completion)
    return receipt.build(root, allowlist, data, receipt.digest(data))


def test_complete_receipt_matches_bound_audit_schema(production):
    from r1.c3.d3 import d3b_audit

    _, _, completion, _ = production
    row = completion["chunks"]["03"]
    row["invalid_config"] -= 1
    row["runtime_errors"].append({
        "trial_id": "openml_breast_w__s6202-trial-012", "exception_class": "yaml.parser.ParserError",
        "diagnosis": "truncated_mapping_value",
    })
    admission, disclosure = build(production)
    data = raw(admission)
    binding = {key: receipt.digest(Path(getattr(d3b_audit, filename)).read_bytes())
               for key, filename in (("note_sha256", "NOTE"), ("manifest_sha256", "MANIFEST"))}
    assert d3b_audit._read_admission(data, receipt.digest(data), binding) == admission
    assert admission["chunks"]["A3__openml_breast_w__r0"] == {
        "seal_sha256": row["seal_sha256"], "charged_runs": 360, "worker_failures": 10,
    }
    assert len(admission["chunks"]) == 14
    assert disclosure == [{"tag": "03", **row["runtime_errors"][0], "counted_as": "invalid_config"}]


@pytest.mark.parametrize("exception,diagnosis", [
    ("yaml.parser.ParserError", "different_yaml_error"),
    ("TypeError", "other_null_value"),
    ("ImportError", "missing_module"),
])
def test_other_runtime_errors_stop(production, exception, diagnosis):
    row = production[2]["chunks"]["03"]
    row["invalid_config"] -= 1
    row["runtime_errors"].append({"trial_id": "openml_breast_w__s6202-trial-012",
                                  "exception_class": exception, "diagnosis": diagnosis})
    with pytest.raises(ValueError, match="non-admitted runtime_error"):
        build(production)


def test_pooled_gate_is_integer_and_excludes_pre_execution_failures(production):
    # With 5,040 charged runs, 933 failures pass and 934 exceed 18.53%.
    classes = production[2]["chunks"]
    for row in classes.values():
        row.update(successes=294, invalid_config=66)
    classes["14"].update(successes=285, invalid_config=75)
    admission, _ = build(production)
    assert sum(row["worker_failures"] for row in admission["chunks"].values()) == 933
    classes["14"].update(successes=284, invalid_config=76)
    with pytest.raises(ValueError, match="934/5040 exceeds 18.53%"):
        build(production)


def test_missing_tag_refuses(production):
    del production[2]["chunks"]["14"]
    with pytest.raises(ValueError, match="tags 01–14"):
        build(production)


def test_manual_classification_cannot_override_sealed_counts(production):
    production[2]["chunks"]["03"]["successes"] += 1
    with pytest.raises(ValueError, match="does not reconcile"):
        build(production)


def test_tampered_summary_refuses(production):
    path = production[3]["14"]["run_root"]
    (Path(path) / "summary.json").write_text("{}")
    with pytest.raises(ValueError, match="metadata SHA-256 differs"):
        build(production)


def test_wrong_prior_seal_is_refused_even_when_completion_agrees(production):
    root, _, completion, roots = production
    roots["01"]["seal_sha256"] = completion["chunks"]["01"]["seal_sha256"] = "0" * 64
    (root / receipt.ATTEMPTS[2] / "chunk_roots.json").write_bytes(raw(roots))
    completion["chunk_roots_sha256"] = receipt.digest(raw(roots))
    with pytest.raises(ValueError, match="accepted attempt root or seal differs"):
        build(production)


@pytest.mark.parametrize("alias", ["./chunk.json", "././chunk.json", "../chunk.json"])
def test_seal_member_alias_or_duplicate_refuses(alias):
    with pytest.raises(ValueError, match="invalid or repeated seal member"):
        receipt.seal_entries(f"{'a' * 64}  chunk.json\n{'b' * 64}  {alias}\n".encode())


def test_nonzero_driver_exit_refuses(production):
    production[2]["driver_exit"] = 1
    with pytest.raises(ValueError, match="successful a05 exit"):
        build(production)


def test_other_signed_runtime_diagnosis_is_admitted(production):
    row = production[2]["chunks"]["04"]
    row["invalid_config"] -= 1
    row["runtime_errors"].append({
        "trial_id": "openml_breast_w__s6203-trial-011", "exception_class": "TypeError",
        "diagnosis": "max_depth_null_benchmark.py:164",
    })
    _, disclosure = build(production)
    assert disclosure == [{"tag": "04", **row["runtime_errors"][0], "counted_as": "invalid_config"}]
