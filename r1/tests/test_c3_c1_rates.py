"""C1 unit 5: synthetic rates, refusals, chain-check receipt and end-to-end CLI.

Every fixture in this file is synthetic. No real label, evaluation, audit, ledger or evidence directory is opened.
The end-to-end test stubs the existing authority/replay boundaries (release rows, full source replay and the released
partition reader) but exercises the real C1 binding parser, chain check, audit-row validation, rate computation,
bootstrap, receipt verification and output writer.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import audit, c1_rates as C, dataset, features, p3_split, release, sweep1_compat, sweep2_batch


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_json(path: Path, obj) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, sort_keys=True) + "\n").encode()
    path.write_bytes(raw)
    return _sha(raw)


def _proposal(*, source="sweep1", node="digits_mlp", instance="digits_mlp__s100", mode="none", b=2,
              decision="kept", metric=0.6, before=0.5, delta=0.1, incumbent="r", candidate="c1",
              noop=False, duplicate=False, sigma=0.1) -> dict:
    pid = f"{source}-{mode}:{instance}:t{b:03d}"
    return {"proposal_id": pid, "node": node, "instance": instance, "memory_mode": mode,
            "budget_index": b, "decision": decision, "metric": metric, "delta_hat": delta,
            "current_best_before": before, "incumbent_hash": incumbent, "candidate_hash": candidate,
            "noop": noop, "duplicate": duplicate, "sigma_node": sigma, "sigma_cmp": sigma,
            "features": {}, "edit": {"symbol": "HIDDEN_UNITS", "old": "32", "new": "64", "path": "train.py"}}


def _ledger(row: dict, **changes) -> dict:
    out = {"budget_index": row["budget_index"], "decision": row["decision"],
           "parsed_metrics": {"val_score": row["metric"]}, "current_best_before": row["current_best_before"],
           "delta_vs_best": row["delta_hat"], "worker_mode": "worker",
           "extra": {"manager": {"structured_edit": row["edit"]}}}
    out.update(changes)
    return out


def _label(row: dict, delta: float, **changes) -> dict:
    out = {"proposal_id": row["proposal_id"], "node": row["node"], "label_kind": "audit",
           "seeds": list(C.LABEL_SEEDS), "delta_label": delta, "se_label": 0.01,
           "soft_parameters": {"inert": False, "k_label": 5, "sigma_node": row["sigma_node"],
                               "delta_label": delta, "se_label": 0.01}}
    out.update(changes)
    return out


def _evaluation(row: dict, delta: float, **changes) -> dict:
    out = {"proposal_id": row["proposal_id"], "node": row["node"], "seeds": list(C.EVALUATION_SEEDS),
           "delta_evaluation": delta, "se_evaluation": 0.01}
    out.update(changes)
    return out


def _noise(nodes=("digits_mlp",), sigma=0.1, delta_n=0.005) -> dict:
    return {node: {"sigma_node": sigma, "sigma_local": sigma, "sigma_structural": sigma,
                   "median_sd_all": sigma, "delta_n": delta_n} for node in nodes}


def _source(rows: list[dict], ledgers: dict[tuple[str, str], list[dict]], source="sweep1") -> C.SourceData:
    return C.SourceData(source, rows, ledgers, {})


def _binding(tmp_path: Path, **changes) -> C.Binding:
    base = {"path": tmp_path / "binding.json", "sha256": "a" * 64, "paper_root": tmp_path,
            "release_root": tmp_path / "release", "noise_summary": tmp_path / "noise.json",
            "sources": {source: {"table_dir": tmp_path / source, "index": tmp_path / f"{source}.json"}
                        for source in C.SOURCES},
            "receipts": {source: {} for source in C.SOURCES}, "chain_check": None}
    base.update(changes)
    return C.Binding(**base)


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _commit_synthetic_repo(root: Path) -> str:
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid",
         "commit", "-q", "-m", "synthetic C1 fixture")
    return _git(root, "rev-parse", "HEAD")


def test_ten_seed_identity_matches_audit_paired_with_stated_tolerance():
    incumbent = np.linspace(0.50, 0.56, 10)
    candidate = incumbent + np.asarray([0.01, -0.02, 0.03, 0.04, -0.01, 0.02, 0.05, -0.03, 0.01, 0.00])
    full = audit.paired(candidate.tolist(), incumbent.tolist())
    label, evaluation = audit.split_audit({"seeds": list(range(7001, 7011)),
                                           "candidate_metrics": candidate.tolist(),
                                           "incumbent_metrics": incumbent.tolist()})
    split_mean = (label["delta_audit"] + evaluation["delta_audit"]) / 2.0
    assert math.isclose(split_mean, full["delta_audit"], rel_tol=C.IDENTITY_REL_TOL,
                        abs_tol=C.IDENTITY_ABS_TOL)
    assert full["k"] == 10 and label["k"] == evaluation["k"] == 5


def test_telescoping_identity_on_shared_synthetic_runs():
    seeds = np.linspace(0.0, 1.0, 10)
    start = 0.50 + 0.01 * seeds
    first = start + 0.03 + 0.002 * seeds
    final = first + 0.02 - 0.001 * seeds
    p1 = audit.paired(first.tolist(), start.tolist())
    p2 = audit.paired(final.tolist(), first.tolist())
    terminal = audit.paired(final.tolist(), start.tolist())
    assert math.isclose(p1["delta_audit"] + p2["delta_audit"], terminal["delta_audit"],
                        rel_tol=C.IDENTITY_REL_TOL, abs_tol=C.IDENTITY_ABS_TOL)


def _two_keep_chain() -> list[dict]:
    return [
        _proposal(b=2, metric=0.75, before=0.5, delta=0.25, incumbent="r", candidate="c1"),
        _proposal(b=3, metric=1.0, before=0.75, delta=0.25, incumbent="c1", candidate="c2"),
    ]


def test_chain_check_valid_and_no_keep_campaigns():
    assert C.chain_check_campaign(_two_keep_chain())["eligible"] is True
    discarded = [_proposal(b=2, decision="discarded", metric=0.4, before=0.5, delta=-0.1,
                           incumbent="r", candidate="c1"),
                 _proposal(b=3, decision="discarded", metric=0.45, before=0.5, delta=-0.05,
                           incumbent="r", candidate="c2")]
    result = C.chain_check_campaign(discarded)
    assert result["eligible"] is True and result["kept_count"] == 0
    assert C.chain_check_campaign([])["eligible"] is True


@pytest.mark.parametrize("case,code", [
    ("pre_keep", "pre_keep_incumbent_mismatch"),
    ("first_keep", "first_keep_incumbent_mismatch"),
    ("incumbent", "kept_incumbent_hash_mismatch"),
    ("current_best", "kept_current_best_mismatch"),
    ("delta", "kept_delta_identity_mismatch"),
    ("duplicate", "kept_outside_audited"),
    ("noop", "kept_outside_audited"),
])
def test_chain_failures_are_counted_not_raised(case, code):
    if case == "pre_keep":
        rows = [_proposal(b=2, decision="discarded", metric=0.4, before=0.5, delta=-0.1,
                          incumbent="r", candidate="c0"),
                _proposal(b=3, decision="discarded", metric=0.45, before=0.5, delta=-0.05,
                          incumbent="wrong", candidate="c0b"),
                _proposal(b=4, metric=0.6, before=0.5, delta=0.1, incumbent="r", candidate="c1")]
    elif case == "first_keep":
        rows = [_proposal(b=2, decision="discarded", metric=0.4, before=0.5, delta=-0.1,
                          incumbent="r", candidate="c0"),
                _proposal(b=3, metric=0.75, before=0.5, delta=0.25, incumbent="wrong", candidate="c1")]
    else:
        rows = _two_keep_chain()
        if case == "incumbent":
            rows[1]["incumbent_hash"] = "wrong"
        elif case == "current_best":
            rows[1]["current_best_before"] = 0.61
        elif case == "delta":
            rows[1]["delta_hat"] = 0.11
        elif case == "duplicate":
            rows[0]["duplicate"] = True
        elif case == "noop":
            rows[0]["noop"] = True
    result = C.chain_check_campaign(rows)
    assert result["eligible"] is False
    assert code in result["failures"]


def test_chain_receipt_schema_has_only_ids_counts_status_and_hashes(tmp_path):
    row = _proposal(metric=0.75, before=0.5, delta=0.25)
    data = _source([row], {("digits_mlp__s100", "none"): [_ledger(row)]})
    binding = _binding(tmp_path)
    receipt = C.build_chain_receipt(binding, {"sweep1": data, "sweep2": copy.deepcopy(data)})
    assert receipt["schema"] == C.CHAIN_SCHEMA and receipt["pass"] is True
    assert receipt["mode"] == "exact"
    assert receipt["label_values_read"] is False and receipt["evaluation_values_read"] is False
    assert receipt["code_sha256"] == C._code_sha256()
    assert set(receipt["campaigns"][0]) == {"campaign_id", "proposal_count", "kept_count", "status", "failures"}
    text = json.dumps(receipt)
    for forbidden in ("delta_label", "delta_evaluation", "delta_audit", "parsed_metrics", "current_best_before"):
        assert forbidden not in text


def test_hand_computed_rates_record_bias_and_wasted_runs():
    instance = "digits_mlp__s100"
    a2 = _proposal(b=2, metric=0.6, before=0.5, delta=0.1, incumbent="r", candidate="c1")
    a3 = _proposal(b=3, decision="discarded", metric=0.45, before=0.6, delta=-0.15,
                   incumbent="c1", candidate="c2")
    b2 = _proposal(mode="append_only_summary", b=2, decision="discarded", metric=0.4, before=0.5, delta=-0.1,
                   incumbent="r", candidate="c1")
    b3 = _proposal(mode="append_only_summary", b=3, decision="discarded", metric=0.49, before=0.5, delta=-0.01,
                   incumbent="r", candidate="c2")
    rows = [a2, a3, b2, b3]
    ledgers = {
        (instance, "none"): [_ledger(a2), _ledger(a3),
                             {"budget_index": 4, "decision": "skipped", "parsed_metrics": {},
                              "worker_mode": "worker", "extra": {}},
                             {"budget_index": 5, "decision": "skipped", "parsed_metrics": {},
                              "worker_mode": "control_plane", "extra": {}}],
        (instance, "append_only_summary"): [_ledger(b2), _ledger(b3)],
    }
    deltas = {a2["proposal_id"]: 0.0, a3["proposal_id"]: 0.02,
              b2["proposal_id"]: 0.01, b3["proposal_id"]: -0.01}
    statuses = {C.campaign_id("sweep1", instance, mode): True for mode in ("none", "append_only_summary")}
    data = _source(rows, ledgers)
    node_instances, coverage = C.compute_source("sweep1", data, deltas, statuses, _noise(), {instance})
    summary = C.summarize_source("sweep1", node_instances, coverage,
                                 {"digits_mlp": {"expected_labels": 4, "labels": 4,
                                                 "expected_evaluations": 4, "evaluations": 4}}, _noise())
    rates = summary["nodes"]["digits_mlp"]["rates"]
    assert rates["FK"]["numerator"] == 1 and rates["FK"]["denominator"] == 1 and rates["FK"]["value"] == 1
    assert rates["MK"]["numerator"] == 2 and rates["MK"]["denominator"] == 3
    assert rates["MK"]["value"] == pytest.approx(2 / 3)
    assert rates["RB"]["numerator"] == pytest.approx(1.0) and rates["RB"]["denominator"] == 2
    assert rates["RB"]["value"] == pytest.approx(0.5)
    assert rates["RB_keep"]["numerator"] == pytest.approx(1.0) and rates["RB_keep"]["denominator"] == 1
    assert rates["RB_keep"]["value"] == pytest.approx(1.0)
    assert rates["FK_delta"]["value"] == 1
    assert rates["MK_delta"]["value"] == pytest.approx(2 / 3)
    assert rates["Z"]["numerator"] == 1 and rates["Z"]["denominator"] == 4
    assert rates["WR"]["numerator"] == 1 and rates["WR"]["denominator"] == 5
    runs = summary["nodes"]["digits_mlp"]["coverage"]["runs"]
    assert runs["invalid_rows"] == 2 and runs["invalid_zero_run_rows"] == 1


def test_wasted_runs_use_features_row_worker_runs():
    row = _proposal(b=2, noop=True)
    records = [_ledger(row),
               {"budget_index": 3, "decision": "skipped", "parsed_metrics": {}, "worker_mode": "control_plane",
                "extra": {}},
               {"budget_index": 4, "decision": "kept", "parsed_metrics": {"val_score": 0.7},
                "worker_mode": "worker", "extra": {"control": {"verify": {"r": 2}}}},
               {"budget_index": 5, "decision": "skipped", "parsed_metrics": {}, "worker_mode": "run_precheck",
                "extra": {}}]
    got = C._wasted_runs("sweep1", ("digits_mlp__s100", "none"), records, [row])
    assert got["total"] == sum(features.row_worker_runs(item) for item in records)
    assert got["wasted"] == features.row_worker_runs(records[0])
    assert got["noop"] == features.row_worker_runs(records[0])
    assert got["invalid_rows"] == 2 and got["invalid_zero_run_rows"] == 2


def test_other_decision_is_counted_but_enters_neither_keep_rate():
    instance = "digits_mlp__s100"
    row = _proposal(decision="review", metric=0.4, before=0.5, delta=-0.1)
    data = _source([row], {(instance, "none"): [_ledger(row)]})
    statuses = {C.campaign_id("sweep1", instance, "none"): True}
    node_instances, coverage = C.compute_source("sweep1", data, {row["proposal_id"]: 0.01},
                                                statuses, _noise(), {instance})
    summary = C.summarize_source("sweep1", node_instances, coverage,
                                 {"digits_mlp": {"expected_labels": 1, "labels": 1,
                                                 "expected_evaluations": 1, "evaluations": 1}}, _noise())
    cell = summary["nodes"]["digits_mlp"]
    assert cell["coverage"]["other_decisions"] == 1
    assert cell["rates"]["FK"]["denominator"] == cell["rates"]["MK"]["denominator"] == 0
    assert cell["rates"]["FK"]["value"] is None and cell["rates"]["MK"]["value"] is None
    assert cell["rates"]["WR"]["value"] == 0


def test_record_bias_excludes_chain_failed_campaign_but_keeps_no_keep_campaign():
    instance = "digits_mlp__s100"
    kept = _proposal(b=2, metric=0.6, before=0.5, delta=0.1, incumbent="r", candidate="c1")
    discarded = _proposal(b=2, decision="discarded", metric=0.4, before=0.5, delta=-0.1,
                          incumbent="r", candidate="c1")
    data = _source([kept, discarded], {(instance, "none"): [_ledger(kept)],
                                      (instance, "append_only_summary"): [_ledger(discarded)]})
    statuses = {C.campaign_id("sweep1", instance, "none"): False,
                C.campaign_id("sweep1", instance, "append_only_summary"): True}
    deltas = {kept["proposal_id"]: 0.0, discarded["proposal_id"]: 0.0}
    node_instances, coverage = C.compute_source("sweep1", data, deltas, statuses, _noise(), {instance})
    summary = C.summarize_source("sweep1", node_instances, coverage,
                                 {"digits_mlp": {"expected_labels": 2, "labels": 2,
                                                 "expected_evaluations": 2, "evaluations": 2}}, _noise())
    cell = summary["nodes"]["digits_mlp"]
    assert cell["coverage"]["campaigns_chain_excluded"] == 1
    assert cell["rates"]["RB"]["denominator"] == 1
    assert cell["rates"]["RB"]["numerator"] == 0.0
    assert cell["rates"]["RB_keep"]["denominator"] == 1
    assert cell["rates"]["RB_keep"]["value"] == pytest.approx(1.0)


@pytest.mark.parametrize("case", ["k_label", "label_kind", "divergent", "k_evaluation", "missing_eval",
                                  "duplicate_label", "evaluation_seeds", "duplicate_eval"])
def test_incomplete_or_malformed_audit_rows_are_refused(case):
    row = _proposal()
    labels = [_label(row, 0.02)]
    evaluations = [_evaluation(row, 0.04)]
    if case == "k_label":
        labels[0]["soft_parameters"]["k_label"] = 4
    elif case == "label_kind":
        labels[0]["label_kind"] = "rule_noop"
    elif case == "divergent":
        labels[0]["divergent_seeds"] = []
    elif case == "k_evaluation":
        evaluations[0]["k_evaluation"] = 4
    elif case == "missing_eval":
        evaluations = []
    elif case == "duplicate_label":
        labels.append(copy.deepcopy(labels[0]))
    elif case == "evaluation_seeds":
        evaluations[0]["seeds"] = [7006, 7007, 7008, 7009]
    elif case == "duplicate_eval":
        evaluations.append(copy.deepcopy(evaluations[0]))
    with pytest.raises(C.C1Refusal):
        C.prepare_audit_values([row], labels, evaluations, selected_instances={row["instance"]}, mode="full")


def test_partial_uses_label_only_and_refuses_evaluation_rows():
    row = _proposal()
    values, coverage = C.prepare_audit_values([row], [_label(row, -0.02)], [],
                                               selected_instances={row["instance"]}, mode="partial")
    assert values == {row["proposal_id"]: -0.02}
    assert coverage["expected_evaluations"] == coverage["evaluations"] == 0
    with pytest.raises(C.C1Refusal):
        C.prepare_audit_values([row], [_label(row, -0.02)], [_evaluation(row, 0.04)],
                               selected_instances={row["instance"]}, mode="partial")


def test_bootstrap_reproducible_and_zero_denominator_drops_are_counted():
    instance = "digits_mlp__s100"
    row = _proposal(decision="discarded", metric=0.4, before=0.5, delta=-0.1)
    data = _source([row], {(instance, "none"): [_ledger(row)]})
    statuses = {C.campaign_id("sweep1", instance, "none"): True}
    deltas = {row["proposal_id"]: 0.01}
    node_instances, coverage = C.compute_source("sweep1", data, deltas, statuses, _noise(), {instance})
    audit_cov = {"digits_mlp": {"expected_labels": 1, "labels": 1,
                                "expected_evaluations": 1, "evaluations": 1}}
    first = C.summarize_source("sweep1", node_instances, coverage, audit_cov, _noise())
    second = C.summarize_source("sweep1", node_instances, coverage, audit_cov, _noise())
    assert first == second
    interval = first["nodes"]["digits_mlp"]["rates"]["FK"]["interval"]
    assert interval["used"] == 0 and interval["dropped"] == C.N_RESAMPLES
    assert interval["low"] is None and interval["high"] is None


def test_t0_release_state_distinguishes_absent_from_released(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    monkeypatch.setattr(release, "_committed", lambda *_: b"# PLAN\n")
    assert C._t0_test_release_state(tmp_path) == "absent"
    plan = f"# PLAN\n| {row_id} | synthetic valid row |\n".encode()
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "author_rows", lambda _: [(row_id, "synthetic valid row")])
    monkeypatch.setattr(release, "release_row", lambda *a, **k: {"row_id": row_id})
    assert C._t0_test_release_state(tmp_path) == "released"


@pytest.mark.parametrize("decorate", ["bold", "backtick"])
def test_t0_release_state_recognizes_valid_emphasized_row_ids(tmp_path, monkeypatch, decorate):
    row_id = release.ROWS[("T0", "test")]
    shown = f"**{row_id}**" if decorate == "bold" else f"`{row_id}`"
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {shown} | synthetic valid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: {"row_id": row_id})
    assert C._t0_test_release_state(tmp_path) == "released"


@pytest.mark.parametrize("shown", ["<!-- prefix -->R1-S2-LABELS-TEST-RELEASE",
                                  "R1-S2-LABELS-TEST-RELEASE<!-- suffix -->"])
def test_t0_release_state_recognizes_comment_wrapped_row_ids(tmp_path, monkeypatch, shown):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {shown} | synthetic valid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: {"row_id": row_id})
    assert C._t0_test_release_state(tmp_path) == "released"


@pytest.mark.parametrize("shown", ["<!-- prefix -->R1-S2-LABELS-TEST-RELEASE",
                                  "R1-S2-LABELS-TEST-RELEASE<!-- suffix -->"])
def test_t0_release_state_refuses_invalid_comment_wrapped_candidates(tmp_path, monkeypatch, shown):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {shown} | synthetic invalid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic invalid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)

    def invalid_row(*args, **kwargs):
        raise release.ReleaseStop("synthetic invalid commented release row")

    monkeypatch.setattr(release, "release_row", invalid_row)
    with pytest.raises(C.C1Refusal, match="present-but-invalid"):
        C._t0_test_release_state(tmp_path)


@pytest.mark.parametrize("shape", ["no_leading_pipe", "wrong_cell_count"])
@pytest.mark.parametrize("shown", ["R1-S2-LABELS-TEST-RELEASE",
                                  "<!-- prefix -->R1-S2-LABELS-TEST-RELEASE<!-- suffix -->"])
def test_t0_release_state_refuses_malformed_candidate_lines(tmp_path, monkeypatch, shape, shown):
    row_id = release.ROWS[("T0", "test")]
    row = (f"{shown} | synthetic malformed row |" if shape == "no_leading_pipe" else
           f"| {shown} | synthetic malformed row | extra |")
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n" + row + "\n").encode()
    assert release.author_rows(plan.decode()) == []
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("malformed row reached release_row"))
    with pytest.raises(C.C1Refusal, match="present-but-invalid"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_refuses_valid_plus_malformed_duplicate(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {row_id} | synthetic valid row |\n"
            f"{row_id} | synthetic malformed duplicate |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("duplicate reached release_row"))
    with pytest.raises(C.C1Refusal, match="non-unique"):
        C._t0_test_release_state(tmp_path)


@pytest.mark.parametrize("placement", ["before", "after"])
def test_t0_release_state_refuses_malformed_candidates_outside_section_10(tmp_path, monkeypatch, placement):
    row_id = release.ROWS[("T0", "test")]
    malformed = f"{row_id} | synthetic malformed row |\n"
    section = ("## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
               "| ID | Decision |\n|---|---|\n"
               f"| {row_id} | synthetic valid row |\n")
    plan = ("# PLAN\n\n" + (malformed + section if placement == "before" else section + malformed)).encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("out-of-section duplicate reached release_row"))
    with pytest.raises(C.C1Refusal, match="non-unique"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_refuses_malformed_row_after_fenced_fake_section_heading(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n```text\n## 10. Open decisions\n```\n\n"
            f"{row_id} | synthetic malformed row |\n").encode()
    assert release.author_rows(plan.decode()) == []
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("malformed row reached release_row"))
    with pytest.raises(C.C1Refusal, match="present-but-invalid"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_accepts_valid_row_after_multiline_commented_separator(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|<!--\n-->" + f"| {row_id} | synthetic valid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: {"row_id": row_id})
    assert C._t0_test_release_state(tmp_path) == "released"


def test_t0_release_state_refuses_valid_plus_multiline_comment_duplicate(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n" + f"| {row_id} | synthetic valid row |\n" +
            "<!--\n-->" + f"{row_id} | synthetic malformed duplicate |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("duplicate reached release_row"))
    with pytest.raises(C.C1Refusal, match="non-unique"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_accepts_valid_row_after_comment_prefixed_fence(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "<!-- -->```text\n| ID | Decision |\n|---|---|\n" + f"| {row_id} | synthetic valid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: {"row_id": row_id})
    assert C._t0_test_release_state(tmp_path) == "released"


def test_t0_release_state_refuses_malformed_row_after_comment_prefixed_fence(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "<!-- -->```text\n| ID | Decision |\n|---|---|\n" + f"{row_id} | synthetic malformed row |\n").encode()
    assert release.author_rows(plan.decode()) == []
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("malformed row reached release_row"))
    with pytest.raises(C.C1Refusal, match="present-but-invalid"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_refuses_canonical_presence_mismatch(tmp_path, monkeypatch):
    row_id = release.ROWS[("T0", "test")]
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 22 November 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n" + f"| {row_id} | synthetic valid row |\n").encode()
    assert release.author_rows(plan.decode()) == [(row_id, "synthetic valid row")]
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    monkeypatch.setattr(C, "_release_row_presence", lambda *_: 0)
    monkeypatch.setattr(release, "release_row", lambda *a, **k: pytest.fail("mismatch reached release_row"))
    with pytest.raises(C.C1Refusal, match="canonical/presence mismatch"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_ignores_fully_commented_out_row(tmp_path, monkeypatch):
    plan = b"# PLAN\n<!-- | R1-S2-LABELS-TEST-RELEASE | synthetic commented row | -->\n"
    assert release.author_rows(plan.decode()) == []
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    assert C._t0_test_release_state(tmp_path) == "absent"


@pytest.mark.parametrize("case", ["duplicate", "unpublished", "dirty", "invalid"])
def test_t0_release_state_refuses_every_present_invalid_row(tmp_path, monkeypatch, case):
    row_id = release.ROWS[("T0", "test")]
    plan = f"# PLAN\n| {row_id} | synthetic row |\n".encode()
    monkeypatch.setattr(release, "_committed", lambda *_: plan)
    candidates = [(row_id, "row"), (row_id, "duplicate")] if case == "duplicate" else [(row_id, "row")]
    monkeypatch.setattr(release, "author_rows", lambda _: candidates)

    def invalid_row(*args, **kwargs):
        raise release.ReleaseStop(f"synthetic {case} release authority")

    monkeypatch.setattr(release, "release_row", invalid_row)
    with pytest.raises(C.C1Refusal, match="present-but"):
        C._t0_test_release_state(tmp_path)


def test_t0_release_state_refuses_dirty_plan_authority(tmp_path, monkeypatch):
    def dirty(*_):
        raise release.ReleaseStop("synthetic dirty PLAN authority")

    monkeypatch.setattr(release, "_committed", dirty)
    with pytest.raises(C.C1Refusal, match="authority cannot be validated"):
        C._t0_test_release_state(tmp_path)


def test_partial_requires_submission_assembly_context_and_full_rejects_it(tmp_path, monkeypatch):
    binding = _binding(tmp_path)
    monkeypatch.setattr(C, "_t0_test_release_state", lambda *_: "absent")
    with pytest.raises(C.C1Refusal, match="submission-assembly fallback context"):
        C.run_analysis(binding, "partial")

    def reached_source_loading(*_):
        raise C.C1Refusal("reached source loading")

    monkeypatch.setattr(C, "load_source", reached_source_loading)
    with pytest.raises(C.C1Refusal, match="reached source loading"):
        C.run_analysis(binding, "partial", assembly_fallback="synthetic submission assembly")
    with pytest.raises(C.C1Refusal, match="valid only for partial"):
        C.run_analysis(binding, "full", assembly_fallback="synthetic submission assembly")
    with pytest.raises(C.C1Refusal, match="full mode requires"):
        C.run_analysis(binding, "full")
    monkeypatch.setattr(C, "_t0_test_release_state", lambda *_: "released")
    with pytest.raises(C.C1Refusal, match="partial mode is refused"):
        C.run_analysis(binding, "partial", assembly_fallback="synthetic submission assembly")


def test_raw_evidence_directory_is_never_a_c1_partition_input(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "evidence_completion.json").write_text("{}\n")
    binding = _binding(tmp_path, release_root=evidence)
    with pytest.raises(C.C1Refusal, match="raw blocks and evidence directories"):
        C._partition_dir(binding, "sweep1", "traindev")


def test_sweep1_replay_dispatch_uses_compatibility_builder(tmp_path, monkeypatch):
    seen = {}

    def fake(table, paper_root, index, classification, replay_builder=None):
        seen["builder"] = replay_builder

    monkeypatch.setattr(audit, "_verify_replay", fake)
    C._verify_replay("sweep1", tmp_path / "table", tmp_path, tmp_path / "index", tmp_path / "class", None)
    assert seen["builder"] is sweep1_compat.rebuild_v2_table


def test_sweep2_replay_dispatch_verifies_batch_before_replay(tmp_path, monkeypatch):
    events = []

    def builder(*_):
        events.append("builder")

    def batch(*_):
        events.append("batch")

    def replay(*args, **kwargs):
        events.append("replay")
        assert kwargs.get("replay_builder") is None

    monkeypatch.setattr(C, "_assert_sweep2_builder", builder)
    monkeypatch.setattr(sweep2_batch, "verify", batch)
    monkeypatch.setattr(audit, "_verify_replay", replay)
    C._verify_replay("sweep2", tmp_path / "table", tmp_path, tmp_path / "index", None, {"release_commit": "a" * 40})
    assert events == ["builder", "batch", "replay"]


def test_replay_mismatch_is_an_input_refusal(tmp_path, monkeypatch):
    def mismatch(*args, **kwargs):
        raise ValueError("synthetic replay mismatch")

    monkeypatch.setattr(audit, "_verify_replay", mismatch)
    with pytest.raises(C.C1Refusal, match="full source replay refused"):
        C._verify_replay("sweep1", tmp_path / "table", tmp_path, tmp_path / "index", tmp_path / "class", None)


def test_sweep2_builder_byte_difference_is_refused(tmp_path, monkeypatch):
    receipt = {"release_commit": "a" * 40}

    def different(*args, **kwargs):
        return type("Result", (), {"stdout": b"different builder bytes"})()

    monkeypatch.setattr(C.subprocess, "run", different)
    with pytest.raises(C.C1Refusal, match="differs from the receipt"):
        C._assert_sweep2_builder(receipt, tmp_path)


def test_sweep1_wrong_sealed_builder_commit_is_refused_before_replay(tmp_path, monkeypatch):
    table = tmp_path / "table"
    table.mkdir()
    (table / "proposals.jsonl").write_text("")
    (table / "configs.json").write_text("{}\n")
    _write_json(table / "build.json", {"commit": "b" * 40, "table_sha256": {}})
    index = tmp_path / "index.json"
    _write_json(index, {"schema": dataset.SWEEP_INDEX_SCHEMA})
    classification = tmp_path / "classification.json"
    _write_json(classification, {})
    binding = _binding(tmp_path)
    binding.sources["sweep1"] = {"table_dir": table, "index": index, "classification": classification}
    monkeypatch.setattr(audit, "_verify_replay", lambda *a, **k: pytest.fail("replay must not run"))
    with pytest.raises(C.C1Refusal, match="pinned v2 builder"):
        C.load_source(binding, "sweep1")


def _sweep1_remap_world(tmp_path, monkeypatch):
    paper = tmp_path / "paper"
    paper.mkdir()
    old = Path("results/r1/pilot/C3_sweep_old")
    new = Path("results/r1/evidence") / old.name
    modes = ("none", "append_only_summary")
    instance = "digits_mlp__s100"
    ledger_paths = {}
    for mode in modes:
        path = paper / new / "provenance/ledgers/roots" / instance / "root_trials.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
        ledger_paths[mode] = path
    index = paper / "index.json"
    index_obj = {"schema": dataset.SWEEP_INDEX_SCHEMA, "nodes": ["digits_mlp"], "instances": 1, "runs": 1,
                 "sweeps": [{"memory_mode": mode, "out": str(old), "manifest": str(old / "manifest.json"),
                             "ledgers": str(old / "provenance/ledgers/roots")} for mode in modes]}
    _write_json(index, index_obj)
    classification = paper / "classification.json"
    _write_json(classification, {"schema": "r1.c3_classification/1",
                                 "sweeps": [{"memory_mode": mode, "old_dir": str(old), "new_dir": str(new)}
                                            for mode in modes]})
    table = paper / "table"
    table.mkdir()
    (table / "proposals.jsonl").write_text("")
    (table / "configs.json").write_text("{}\n")
    _write_json(table / "build.json", {
        "commit": sweep1_compat.V2_BUILDER_COMMIT,
        "sweep_index": {"path": str(index), "sha256": _sha(index.read_bytes())},
        "classification": {"path": str(classification), "sha256": _sha(classification.read_bytes())},
        "table_sha256": {"proposals.jsonl": _sha((table / "proposals.jsonl").read_bytes()),
                         "configs.json": _sha((table / "configs.json").read_bytes())},
    })
    binding = _binding(tmp_path, paper_root=paper)
    binding.sources["sweep1"] = {"table_dir": table, "index": index, "classification": classification}
    monkeypatch.setattr(audit, "_verify_replay", lambda *a, **k: None)
    monkeypatch.setattr(dataset, "load_table", lambda *_: [])
    _commit_synthetic_repo(paper)
    return binding, paper, index_obj, classification, ledger_paths


def test_sweep1_index_binding_uses_hashes_not_sealed_paths(tmp_path):
    paper = tmp_path / "paper"
    index = paper / "results/r1/pilot/index.json"
    classification = paper / "results/r1/evidence/classification.json"
    _write_json(index, {"schema": dataset.SWEEP_INDEX_SCHEMA})
    _write_json(classification, {"schema": "r1.c3_classification/1"})
    build = {
        "sweep_index": {"path": "/ceph/srv/dwong/paperb/sealed/table/index.json",
                        "sha256": _sha(index.read_bytes())},
        "classification": {"path": "/ceph/srv/dwong/paperb/sealed/table/classification.json",
                           "sha256": _sha(classification.read_bytes())},
    }
    parsed, bindings = C._index_binding("sweep1", build, index, classification, paper)
    assert parsed["schema"] == dataset.SWEEP_INDEX_SCHEMA
    assert bindings["sweep_index_paths"] == {
        "pinned": build["sweep_index"]["path"], "supplied": str(index)}
    assert bindings["classification_paths"] == {
        "pinned": build["classification"]["path"], "supplied": str(classification)}


def test_sweep1_index_binding_refuses_files_outside_paper_root(tmp_path):
    paper = tmp_path / "paper"
    paper.mkdir()
    index = tmp_path / "outside-index.json"
    classification = paper / "classification.json"
    _write_json(index, {"schema": dataset.SWEEP_INDEX_SCHEMA})
    _write_json(classification, {"schema": "r1.c3_classification/1"})
    build = {
        "sweep_index": {"path": "relative-index.json", "sha256": _sha(index.read_bytes())},
        "classification": {"path": "classification.json", "sha256": _sha(classification.read_bytes())},
    }
    with pytest.raises(C.C1Refusal, match="outside the paper root"):
        C._index_binding("sweep1", build, index, classification, paper)
    inside = paper / "index.json"
    inside.write_bytes(index.read_bytes())
    with pytest.raises(C.C1Refusal, match="outside the paper root"):
        C._index_binding("sweep1", build, inside, tmp_path / "outside-classification.json", paper)


def test_sweep2_index_binding_keeps_path_equality(tmp_path):
    paper = tmp_path / "paper"
    paper.mkdir()
    index = paper / "index.json"
    _write_json(index, {"schema": dataset.SWEEP_INDEX_SCHEMA})
    build = {"sweep_index": {"path": "/another/root/index.json", "sha256": _sha(index.read_bytes())}}
    with pytest.raises(C.C1Refusal, match="not the index pinned"):
        C._index_binding("sweep2", build, index, None, paper)


def test_sweep1_remapped_ledgers_are_discovered_and_git_bound(tmp_path, monkeypatch):
    binding, paper, _, _, ledger_paths = _sweep1_remap_world(tmp_path, monkeypatch)
    data = C.load_source(binding, "sweep1")
    assert set(data.ledgers) == {("digits_mlp__s100", mode) for mode in ("none", "append_only_summary")}
    for mode, path in ledger_paths.items():
        assert data.ledgers[("digits_mlp__s100", mode)] == []
        bound = data.bindings["ledger_git_bindings"][C.campaign_id("sweep1", "digits_mlp__s100", mode)]
        assert bound["commit"] == _git(paper, "rev-parse", "HEAD")
        assert bound["sha256"] == _sha(path.read_bytes())
        assert len(bound["blob_sha1"]) == 40


def test_sweep1_receipt_binding_survives_head_advance_with_identical_ledger_bytes(tmp_path, monkeypatch):
    binding, paper, _, _, _ = _sweep1_remap_world(tmp_path, monkeypatch)
    before = C.load_source(binding, "sweep1")
    (paper / "unrelated.txt").write_text("new commit\n")
    _git(paper, "add", "unrelated.txt")
    _git(paper, "-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid",
         "commit", "-q", "-m", "advance HEAD without changing ledgers")
    after = C.load_source(binding, "sweep1")
    old_commit = before.bindings["ledger_git_bindings"][C.campaign_id("sweep1", "digits_mlp__s100", "none")]["commit"]
    new_commit = after.bindings["ledger_git_bindings"][C.campaign_id("sweep1", "digits_mlp__s100", "none")]["commit"]
    assert old_commit != new_commit
    assert C._source_bindings_match("sweep1", before.bindings, after.bindings)


def test_sweep1_dirty_remapped_ledger_is_refused_before_ledger_rows(tmp_path, monkeypatch):
    binding, _, _, _, ledger_paths = _sweep1_remap_world(tmp_path, monkeypatch)
    ledger_paths["none"].write_text('{"budget_index": 2, "worker_mode": "changed"}\n')
    monkeypatch.setattr(C, "_ledger_rows", lambda *_: pytest.fail("dirty ledger rows must not be read"))
    with pytest.raises(C.C1Refusal, match="dirty or differs"):
        C.load_source(binding, "sweep1")


@pytest.mark.parametrize("case", ["duplicate", "missing", "extra"])
def test_sweep1_classification_requires_one_entry_per_mode(tmp_path, monkeypatch, case):
    _, _, index, classification, _ = _sweep1_remap_world(tmp_path, monkeypatch)
    obj = json.loads(classification.read_text())
    if case == "duplicate":
        obj["sweeps"].append(copy.deepcopy(obj["sweeps"][0]))
    elif case == "missing":
        obj["sweeps"].pop()
    else:
        obj["sweeps"][1]["memory_mode"] = "other"
    _write_json(classification, obj)
    with pytest.raises(C.C1Refusal, match="exactly one entry"):
        C._apply_sweep1_classification_remap(index, classification, tmp_path / "paper")


def _synthetic_world(tmp_path, monkeypatch):
    """Eight T0 nodes x one instance x two modes; all authority/replay boundaries are synthetic stubs."""
    paper = tmp_path / "paper"
    paper.mkdir()
    nodes = list(C.T0_NODES)
    noise = _noise(nodes)
    noise_path = tmp_path / "noise.json"
    _write_json(noise_path, {"synthetic": True})
    monkeypatch.setattr(C, "NOISE_SHA256", _sha(noise_path.read_bytes()))
    monkeypatch.setattr(dataset, "noise_table", lambda *_: noise)
    monkeypatch.setattr(C, "_assert_sweep2_builder", lambda *_: None)
    monkeypatch.setattr(sweep2_batch, "verify", lambda *_: {"synthetic": True})
    monkeypatch.setattr(audit, "_verify_replay", lambda *a, **k: None)
    monkeypatch.setattr(dataset, "load_table", lambda table: [json.loads(line) for line in
                                                              (Path(table) / "proposals.jsonl").read_text().splitlines()
                                                              if line.strip()])
    released = ["absent"]
    monkeypatch.setattr(C, "_t0_test_release_state", lambda *_: released[0])
    source_rows = {}
    partitions = {}
    for source in C.SOURCES:
        rows = []
        ledgers = {}
        labels_td, labels_test, evaluations = [], [], []
        assignment = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(p3_split.P3_SPLIT_SHA256)))
        for node in nodes:
            td_k = next(k for k in range(18) if assignment[p3_split.instance_id(node, p3_split.t0_instance_seed(node, k))]["split"] in {"train", "dev"})
            test_k = next(k for k in range(18) if assignment[p3_split.instance_id(node, p3_split.t0_instance_seed(node, k))]["split"] == "test")
            for k, is_test in ((td_k, False), (test_k, True)):
                instance = p3_split.instance_id(node, p3_split.t0_instance_seed(node, k))
                for mode in ("none", "append_only_summary"):
                    p2 = _proposal(source=source, node=node, instance=instance, mode=mode, b=2,
                                   metric=0.75, before=0.5, delta=0.25, incumbent=f"{node}-r", candidate=f"{node}-c1")
                    p3 = _proposal(source=source, node=node, instance=instance, mode=mode, b=3,
                                   decision="discarded", metric=0.5, before=0.75, delta=-0.25,
                                   incumbent=f"{node}-c1", candidate=f"{node}-c2")
                    rows.extend([p2, p3])
                    ledgers[(instance, mode)] = [
                        {"budget_index": 1, "decision": "kept", "parsed_metrics": {"val_score": 0.5},
                         "current_best_before": None, "delta_vs_best": None, "worker_mode": "worker", "extra": {}},
                        _ledger(p2), _ledger(p3),
                    ]
                    (labels_test if is_test else labels_td).extend([_label(p2, 0.08), _label(p3, -0.04)])
                    evaluations.extend([_evaluation(p2, 0.12), _evaluation(p3, -0.06)])
        source_rows[source] = rows
        table = paper / source / "table"
        table.mkdir(parents=True)
        raw_rows = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        (table / "proposals.jsonl").write_text(raw_rows)
        (table / "configs.json").write_text("{}\n")
        index = paper / source / "index.json"
        index_obj = {"schema": dataset.SWEEP_INDEX_SCHEMA, "nodes": nodes, "instances": 2, "runs": 3,
                     "sweeps": [{"memory_mode": mode, "out": f"{source}/sweep",
                                 "manifest": f"{source}/sweep/manifest.json",
                                 "ledgers": f"{source}/sweep/ledgers/{mode}"}
                                for mode in ("none", "append_only_summary")]}
        _write_json(index, index_obj)
        for (instance, mode), records in ledgers.items():
            path = paper / source / "sweep/ledgers" / mode / instance / "root_trials.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        classification = None
        if source == "sweep1":
            classification = paper / source / "classification.json"
            _write_json(classification, {"schema": "r1.c3_classification/1",
                                         "sweeps": [{"memory_mode": mode, "old_dir": f"{source}/sweep",
                                                     "new_dir": f"{source}/sweep"}
                                                    for mode in ("none", "append_only_summary")]})
        build = {"commit": sweep1_compat.V2_BUILDER_COMMIT if source == "sweep1" else "c" * 40,
                 "sweep_index": {"path": str(index), "sha256": _sha(index.read_bytes())},
                 "table_sha256": {"proposals.jsonl": _sha(raw_rows.encode()),
                                  "configs.json": _sha((table / "configs.json").read_bytes())}}
        if classification is not None:
            build["classification"] = {"path": str(classification), "sha256": _sha(classification.read_bytes())}
        _write_json(table / "build.json", build)
        receipts = {}
        for stage in ("traindev", "test"):
            receipt_path = paper / "release" / source / stage / "RECEIPT.json"
            receipt = {"schema": release.RECEIPT_SCHEMA, "source": source, "stage": stage, "tier": "T0",
                       "release_commit": "a" * 40, "split_sha256": p3_split.P3_SPLIT_SHA256,
                       "inputs": {"proposals_sha256": _sha(raw_rows.encode()),
                                  "label_block_sha256": _sha(b"synthetic-label-block")},
                       "outputs": {}, "counts": {}}
            receipts[stage] = {"path": str(receipt_path), "sha256": _write_json(receipt_path, receipt)}
        partitions[source] = {"traindev": {"label_block.traindev.jsonl": labels_td},
                              "test": {"label_block.test.jsonl": labels_test,
                                       "evaluation_block.all.jsonl": evaluations}}
    binding_obj = {
        "schema": C.BINDING_SCHEMA, "paper_root": str(paper), "release_root": str(paper / "release"),
        "noise_summary": str(noise_path),
        "sources": {source: {"table_dir": str(paper / source / "table"), "index": str(paper / source / "index.json"),
                             **({"classification": str(paper / source / "classification.json")}
                                if source == "sweep1" else {})} for source in C.SOURCES},
        "receipts": {}, "chain_check": None,
    }
    for source in C.SOURCES:
        binding_obj["receipts"][source] = {}
        for stage in ("traindev", "test"):
            receipt_path = paper / "release" / source / stage / "RECEIPT.json"
            binding_obj["receipts"][source][stage] = {"path": str(receipt_path),
                                                       "sha256": _sha(receipt_path.read_bytes())}

    def open_partition(part_dir, *, expect_source, expect_stage, receipt_sha256=None):
        receipt_path = Path(part_dir) / "RECEIPT.json"
        assert receipt_sha256 == _sha(receipt_path.read_bytes())
        return copy.deepcopy(partitions[expect_source][expect_stage]), json.loads(receipt_path.read_text())

    monkeypatch.setattr(release, "open_partition", open_partition)
    _commit_synthetic_repo(paper)
    return paper, binding_obj, released, source_rows


def test_synthetic_end_to_end_chain_check_full_and_partial(tmp_path, monkeypatch, capsys):
    paper, binding_obj, released, _ = _synthetic_world(tmp_path, monkeypatch)
    binding_path = tmp_path / "binding.json"
    _write_json(binding_path, binding_obj)
    chain_dir = tmp_path / "chain"
    assert C.main(["chain-check", "--binding", str(binding_path), "--out-dir", str(chain_dir)]) == 0
    chain = json.loads((chain_dir / "chain_check.json").read_text())
    assert chain["schema"] == C.CHAIN_SCHEMA and chain["pass"] is True
    assert chain["counts"]["campaigns"] == 64 and chain["counts"]["campaigns_failed"] == 0
    assert (chain_dir / "SHA256SUMS").read_text().startswith(chain["code_sha256"][:0] + _sha(
        (chain_dir / "chain_check.json").read_bytes()) + "  chain_check.json\n")
    capsys.readouterr()

    binding_obj["chain_check"] = {"path": str(chain_dir / "chain_check.json"),
                                  "sha256": _sha((chain_dir / "chain_check.json").read_bytes())}
    _write_json(binding_path, binding_obj)
    released[0] = "released"
    full_dir = tmp_path / "full"
    assert C.main(["analyze", "--binding", str(binding_path), "--mode", "full", "--out-dir", str(full_dir)]) == 0
    full = json.loads((full_dir / "c1_rates.json").read_text())
    assert full["schema"] == C.SCHEMA and full["mode"] == "full" and full["partial"] is False
    assert full["release_state"] == "released" and full["assembly_fallback"] is None
    assert full["chain_check"]["counts"] == {"campaigns": 64, "passed": 64, "failed": 0}
    for source in C.SOURCES:
        assert full["sources"][source]["pooled"]["all_eight"]["rates"]["FK"]["denominator"] == 32
        assert full["sources"][source]["pooled"]["all_eight"]["rates"]["MK"]["denominator"] == 32
        assert full["sources"][source]["pooled"]["all_eight"]["rates"]["WR"]["value"] == 0
    capsys.readouterr()

    released[0] = "absent"
    partial_dir = tmp_path / "partial"
    assert C.main(["analyze", "--binding", str(binding_path), "--mode", "partial",
                   "--assembly-fallback", "synthetic submission assembly", "--out-dir", str(partial_dir)]) == 0
    partial = json.loads((partial_dir / "c1_rates.json").read_text())
    assert partial["mode"] == "partial" and partial["partial"] is True
    assert partial["release_state"] == "absent"
    assert partial["assembly_fallback"] == "synthetic submission assembly"
    assert partial["sources"]["sweep1"]["instances"]["wasted_run_population"] == 16
    assert partial["sources"]["sweep1"]["instances"]["audit_population"] == 8
    assert partial["sources"]["sweep1"]["pooled"]["all_eight"]["audit_rows"]["expected_evaluations"] == 0


def test_chain_failure_receipt_is_valid_but_pass_false(tmp_path):
    row = _proposal(delta=0.11)
    data = _source([row], {("digits_mlp__s100", "none"): [_ledger(row)]})
    receipt = C.build_chain_receipt(_binding(tmp_path), {"sweep1": data, "sweep2": copy.deepcopy(data)})
    assert receipt["pass"] is False
    assert receipt["counts"]["campaigns_failed"] == 2
    assert receipt["counts"]["failures"]["kept_delta_identity_mismatch"] == 2


def test_cli_input_refusal_writes_no_receipt(tmp_path, capsys):
    out = tmp_path / "out"
    assert C.main(["chain-check", "--binding", str(tmp_path / "missing.json"), "--out-dir", str(out)]) == 1
    assert not out.exists()
    assert "C1 REFUSAL" in capsys.readouterr().err


def test_partial_cli_requires_assembly_fallback(tmp_path, capsys):
    binding_obj = {"schema": C.BINDING_SCHEMA, "paper_root": str(tmp_path),
                   "sources": {source: {"table_dir": str(tmp_path / source), "index": str(tmp_path / f"{source}.json"),
                                        **({"classification": str(tmp_path / "class.json")} if source == "sweep1" else {})}
                               for source in C.SOURCES}}
    binding_path = tmp_path / "binding.json"
    _write_json(binding_path, binding_obj)
    out = tmp_path / "out"
    assert C.main(["analyze", "--binding", str(binding_path), "--mode", "partial", "--out-dir", str(out)]) == 1
    assert not out.exists()
    assert "submission-assembly fallback context" in capsys.readouterr().err


def test_chain_receipt_loader_rejects_missing_attestation_and_tampered_counts(tmp_path):
    row = _proposal(metric=0.75, before=0.5, delta=0.25)
    data = _source([row], {("digits_mlp__s100", "none"): [_ledger(row)]})
    sources = {"sweep1": data, "sweep2": copy.deepcopy(data)}
    receipt = C.build_chain_receipt(_binding(tmp_path), sources)
    path = tmp_path / "chain.json"
    for mutation in ("attestation", "counts"):
        bad = copy.deepcopy(receipt)
        if mutation == "attestation":
            bad["label_values_read"] = True
        else:
            bad["counts"]["campaigns"] += 1
        digest = _write_json(path, bad)
        binding = _binding(tmp_path, chain_check={"path": path, "sha256": digest})
        with pytest.raises(C.C1Refusal):
            C._load_chain_receipt(binding, sources)


@pytest.mark.parametrize("tamper", ["flip_status", "remove_failure", "redistribute_counts"])
def test_chain_receipt_loader_recomputes_every_campaign_item(tmp_path, tamper):
    bad_rows = [_proposal(b=2, metric=0.75, before=0.5, delta=0.3, incumbent="r", candidate="c1"),
                _proposal(b=3, metric=1.0, before=0.75, delta=0.25, incumbent="wrong", candidate="c2")]
    good_row = _proposal(metric=0.75, before=0.5, delta=0.25)
    sources = {
        "sweep1": _source(bad_rows, {("digits_mlp__s100", "none"): [_ledger(row) for row in bad_rows]}),
        "sweep2": _source([good_row], {("digits_mlp__s100", "none"): [_ledger(good_row)]}, source="sweep2"),
    }
    receipt = C.build_chain_receipt(_binding(tmp_path), sources)
    bad = copy.deepcopy(receipt)
    failed = next(item for item in bad["campaigns"] if item["status"] == "fail")
    passed = next(item for item in bad["campaigns"] if item["status"] == "pass")
    if tamper == "flip_status":
        failed["status"] = "pass"
        failed["failures"] = []
        bad["pass"] = True
        bad["counts"]["campaigns_failed"] = 0
        bad["counts"]["campaigns_passed"] = 2
        bad["counts"]["failures"] = {code: 0 for code in C.FAILURE_CODES}
    elif tamper == "remove_failure":
        removed = failed["failures"].pop()
        bad["counts"]["failures"][removed] -= 1
    else:
        failed["proposal_count"] -= 1
        failed["kept_count"] -= 1
        passed["proposal_count"] += 1
        passed["kept_count"] += 1
    path = tmp_path / "chain.json"
    digest = _write_json(path, bad)
    binding = _binding(tmp_path, chain_check={"path": path, "sha256": digest})
    with pytest.raises(C.C1Refusal, match="campaign items disagree"):
        C._load_chain_receipt(binding, sources)


def test_chain_cli_exit_two_for_valid_failed_chain(tmp_path, monkeypatch, capsys):
    row = _proposal(metric=0.75, before=0.5, delta=0.3)
    data = _source([row], {("digits_mlp__s100", "none"): [_ledger(row)]})
    binding_obj = {"schema": C.BINDING_SCHEMA, "paper_root": str(tmp_path),
                   "sources": {source: {"table_dir": str(tmp_path / source), "index": str(tmp_path / f"{source}.json"),
                                        **({"classification": str(tmp_path / "class.json")} if source == "sweep1" else {})}
                               for source in C.SOURCES},
                   "receipts": {"sweep2": {"traindev": {"path": str(tmp_path / "receipt.json"), "sha256": "a" * 64}}}}
    binding_path = tmp_path / "binding.json"
    _write_json(binding_path, binding_obj)
    monkeypatch.setattr(C, "load_source", lambda *_: copy.deepcopy(data))
    out = tmp_path / "chain"
    assert C.main(["chain-check", "--binding", str(binding_path), "--out-dir", str(out)]) == 2
    receipt = json.loads((out / "chain_check.json").read_text())
    assert receipt["pass"] is False and receipt["mode"] == "exact"
    assert receipt["label_values_read"] is False and receipt["evaluation_values_read"] is False
    capsys.readouterr()
