"""Synthetic regressions for sealed C3 release-prerequisite proofs.

Only synthetic metadata and hashes are used.  The opaque chain report is invalid
UTF-8 on purpose: prerequisite checks must bind its bytes without decoding it.
"""
import copy
import json
import re
from pathlib import Path

import pytest

from r1.c3 import a4_freeze as AF
from r1.c3 import release as R
from r1.c3 import release_prerequisites as RP

import test_c3_a4_freeze as F
import test_c3_release as T
from test_c3_a4_freeze import paper  # reusable synthetic checkout fixture


def _execution_head(p):
    """A published descendant that changes no release dependency."""
    head = T._git(p.root, "rev-parse", "HEAD")
    p.write("docs/r1/reports/EXECUTION_HEAD_SYNTHETIC.txt", head + "\n")
    commit = p.commit("synthetic execution receipt head")
    p.publish()
    return commit


def _code_bindings(p):
    return {name: F.sha((p.root / f"r1/c3/{name}.py").read_bytes()) for name in RP.CHAIN_CODE_NAMES}


def _chain_evidence(p, *, failed=False):
    unit_path = RP.UNIT_PATHS[5]
    p.write(unit_path, "# synthetic unit 5\n")
    unit_commit = p.commit("synthetic unit 5 code")
    unit_sha = F.sha((p.root / unit_path).read_bytes())
    review = F._accepted_review(p, {"unit": 5, "code_commit": unit_commit, "code_sha256": unit_sha},
                                "docs/r1/reviews/C1_UNIT5_SYNTHETIC_REVIEW.md")
    p.commit("synthetic unit 5 independent review")
    p.publish()

    receipt_path = "docs/r1/reports/c1_synthetic/chain_check.json"
    binding_path = "docs/r1/reports/c1_synthetic/BINDING.json"
    binding_sha = F.write_json(p.root / binding_path, {"schema": "r1_c3_c1_binding/v1"})
    campaigns = [{"campaign_id": "sweep2:digits_mlp__s100:append_only_summary",
                  "proposal_count": 2, "kept_count": 1, "status": "pass", "failures": []}]
    counts = {"campaigns": 1, "proposals": 2, "kept_proposals": 1, "kept_duplicates": 0,
              "kept_noops": 0, "other_decisions": 0, "campaigns_passed": 1,
              "campaigns_failed": 0, "failures": {}}
    if failed:
        campaigns.append({"campaign_id": "sweep2:digits_mlp__s101:append_only_summary",
                          "proposal_count": 1, "kept_count": 1, "status": "fail",
                          "failures": ["kept_duplicate"]})
        counts.update(campaigns=2, proposals=3, kept_proposals=2, kept_duplicates=1,
                      campaigns_passed=1, campaigns_failed=1, failures={"kept_duplicate": 1})
    receipt = {"schema": RP.CHAIN_SCHEMA, "pass": not failed, "mode": "exact",
               "label_values_read": False, "evaluation_values_read": False,
               "code_sha256": unit_sha, "amendment_sha256": RP.POSTFREEZE_SHA256,
               "code_bindings": _code_bindings(p),
               "input_bindings": {"binding_sha256": binding_sha,
                                  "sweep1": {"ledgers": {"sweep1:digits_mlp__s100:none": "b" * 64}},
                                  "sweep2": {"ledgers": {"sweep2:digits_mlp__s100:none": "c" * 64}}},
               "campaigns": campaigns, "counts": counts}
    receipt_sha = F.write_json(p.root / receipt_path, receipt)
    sums_path = "docs/r1/reports/c1_synthetic/SHA256SUMS"
    p.write(sums_path, f"{receipt_sha}  {Path(receipt_path).name}\n")
    sums_sha = F.sha((p.root / sums_path).read_bytes())
    report_path = "docs/r1/reports/c1_synthetic/REPORT.md"
    report_file = p.root / report_path
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_bytes(b"\xff\xfe synthetic opaque report; never decode this for prerequisite checks\n")
    report_sha = F.sha(report_file.read_bytes())
    p.commit("synthetic chain evidence")
    p.publish()
    unit_row = RP.unit_confirm_row_text(5, path=unit_path, commit=unit_commit, sha256=unit_sha,
                                        review_path=review[0], review_sha256=review[1])
    chain_row = RP.chain_check_row_text(path=receipt_path, sha256=receipt_sha, sums_path=sums_path,
                                        sums_sha256=sums_sha, report_path=report_path,
                                        report_sha256=report_sha, binding_path=binding_path,
                                        binding_sha256=binding_sha, unit5_sha256=unit_sha)
    return {"unit_row": unit_row, "chain_row": chain_row, "receipt": receipt,
            "receipt_path": receipt_path, "sums_path": sums_path, "report_path": report_path,
            "binding_path": binding_path, "binding_sha256": binding_sha}


def _install_chain(p, info):
    rows = [(RP.UNIT_ROWS[5], info["unit_row"]), (RP.CHAIN_ROW, info["chain_row"])]
    p.plan(rows)
    authority = p.plan(rows + [(R.ROWS[("T0", "test")], p.row("T0", "test"))])
    row = R.release_row("T0", "test")
    proof = RP.check_prerequisites("T0", row, root=p.root)
    return row, proof, authority


def _a4_row_kwargs(p, record_path, record_sha, amendment, supersession):
    return {"arms_path": AF.PRIMARY_RECORD_PATH, "arms": AF.PRIMARY_RECORD_SHA256,
            "tail_amendment": F.sha((p.root / R.G5_TAILS_AMENDMENT_PATH).read_bytes()),
            "a4_path": record_path, "a4": record_sha, "a4_amendment_path": amendment[0],
            "a4_amendment": amendment[1], "supersession_path": supersession[0],
            "supersession": supersession[1]}


def _legacy_supersession(p, amendment):
    """Change release.py while keeping the original signed G.5 tail-law pin."""
    p.code = T._git(p.root, "rev-parse", "HEAD")
    original_code = p.code
    original_release_sha = F.sha((p.root / R.RELEASE_PATH).read_bytes())
    p.write(R.RELEASE_PATH, (p.root / R.RELEASE_PATH).read_text() + "\n# signed synthetic supersession\n")
    p.code = p.commit("synthetic replacement release.py")
    pin_paths = dict(R.G5_TAILS_CODE_PINS)
    pin_paths.update(a4_contract_sha256=AF.A4_CONTRACT_PATH,
                     a4_supplementary_sha256=AF.A4_FREEZE_PATH,
                     release_prerequisites_sha256=AF.RELEASE_PREREQUISITES_PATH)
    review_path = "docs/r1/reviews/G5_LEGACY_SUPERSESSION_REVIEW_SYNTHETIC.md"
    review_binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", "code_commit": p.code}
    p.write(review_path, "# Synthetic legacy supersession review\n\n```json\n" +
            json.dumps(review_binding, indent=1, sort_keys=True) +
            "\n```\n\nFINAL VERDICT: ACCEPTED @ synthetic\n")
    review_commit = p.commit("synthetic legacy supersession review")
    p.publish()
    fields = {"frozen": "true", "base_preregistration_sha256": p.prereg_sha,
              "original_amendment_sha256": F.sha((p.root / R.G5_TAILS_AMENDMENT_PATH).read_bytes()),
              "implementation_commit": p.code, "code_review_commit": review_commit,
              **{key: F.sha((p.root / path).read_bytes()) for key, path in pin_paths.items()},
              "signed_by": "synthetic author", "frozen_utc": "2026-12-10T00:00:30Z"}
    path = "docs/r1/authorizations/G5_SUPERSESSION_SYNTHETIC.md"
    p.write(path, "# Synthetic signed G.5 supersession\n\n**Signed by the synthetic author.**\n\n```text\n" +
            "".join(f"{key}: {value}\n" for key, value in fields.items()) + "```\n")
    digest = F.sha((p.root / path).read_bytes())
    p.commit("synthetic signed G.5 code-pin supersession")
    p.plan([(R.G5_TAILS_AMENDMENT_ROW, F.g5_tail_row(p, original_code)),
            (AF.STAGED_ROW, "synthetic staged freeze"),
            (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
            (AF.SUPERSESSION_ROW, AF.supersession_row_text(path, digest, p.code))])
    return path, digest, original_release_sha


def _omission_world(p, tmp_path, monkeypatch, *, chain_info=None, legacy_release=False):
    F._primary(p, tmp_path, monkeypatch)
    amendment = F._amendment(p)
    if legacy_release:
        supersession = _legacy_supersession(p, amendment)
        supersession_path, supersession_sha, original_release_sha = supersession
    else:
        supersession_path, supersession_sha = F._supersession(p, amendment)
        original_release_sha = None
    supersession = (supersession_path, supersession_sha)
    omission_path = "docs/r1/authorizations/A4_OMISSION_SYNTHETIC.md"
    omission = {"schema": AF.OMISSION_SCHEMA,
                "primary_record": {"path": AF.PRIMARY_RECORD_PATH, "sha256": AF.PRIMARY_RECORD_SHA256},
                "amendment": {"path": amendment[0], "sha256": amendment[1]},
                "reason": "synthetic A4 was not frozen before release", "approved": True, "frozen": True,
                "signed_by": "synthetic author", "signed_utc": "2026-12-10T00:03:00Z"}
    p.write(omission_path, AF.OMISSION_HEADER + "\n\n```json\n" + json.dumps(omission, indent=1, sort_keys=True) +
            "\n```\n")
    omission_sha = F.sha((p.root / omission_path).read_bytes())
    p.commit("synthetic A4 omission")
    review = F._accepted_review(p, {"record_sha256": omission_sha, "amendment_sha256": amendment[1]})
    confirm = AF.omission_confirm_row_text(record_path=omission_path, record_sha256=omission_sha,
                                           review_path=review[0], review_sha256=review[1])
    base_rows = [(R.G5_TAILS_AMENDMENT_ROW, F.g5_tail_row(p)),
                 (AF.STAGED_ROW, "synthetic staged freeze"),
                 (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
                 (AF.SUPERSESSION_ROW, AF.supersession_row_text(supersession_path, supersession_sha, p.code)),
                 (AF.OMISSION_CONFIRM_ROW, confirm)]
    if chain_info is not None:
        base_rows = [(RP.UNIT_ROWS[5], chain_info["unit_row"]), (RP.CHAIN_ROW, chain_info["chain_row"])] + base_rows
    row_kwargs = _a4_row_kwargs(p, omission_path, omission_sha, amendment, supersession)
    p.plan(base_rows)
    authority = p.plan(base_rows + [(R.ROWS[("T0", "test")], p.row("T0", "test", **row_kwargs))])
    row = R.release_row("T0", "test")
    proof = RP.check_prerequisites("T0", row, root=p.root)
    return {"row": row, "proof": proof, "authority": authority, "amendment": amendment,
            "supersession": supersession, "omission_path": omission_path, "omission": omission,
            "review": review, "base_rows": base_rows, "row_kwargs": row_kwargs,
            "original_release_sha": original_release_sha, "chain_info": chain_info}


def _recommit_omission(p, world, record):
    path = world["omission_path"]
    p.write(path, AF.OMISSION_HEADER + "\n\n```json\n" + json.dumps(record, indent=1, sort_keys=True) +
            "\n```\n")
    digest = F.sha((p.root / path).read_bytes())
    review = F._accepted_review(p, {"record_sha256": digest,
                                    "amendment_sha256": world["amendment"][1]}, world["review"][0])
    confirm = AF.omission_confirm_row_text(record_path=path, record_sha256=digest,
                                           review_path=review[0], review_sha256=review[1])
    base_rows = [(key, text) for key, text in world["base_rows"] if key != AF.OMISSION_CONFIRM_ROW]
    base_rows.append((AF.OMISSION_CONFIRM_ROW, confirm))
    kwargs = dict(world["row_kwargs"], a4=digest)
    p.plan(base_rows)
    authority = p.plan(base_rows + [(R.ROWS[("T0", "test")], p.row("T0", "test", **kwargs))])
    row = R.release_row("T0", "test")
    proof = copy.deepcopy(world["proof"])
    proof["test_row_commit"] = authority
    proof["a4"]["sha256"] = digest
    return row, proof, _execution_head(p)


def _supplementary_world(p, tmp_path, monkeypatch):
    _, _, _, primary, _ = F._primary(p, tmp_path, monkeypatch)
    amendment = F._amendment(p)
    supersession = F._supersession(p, amendment)
    auth_path, _ = F._authorization(p, amendment, supersession, "1" * 64, primary)
    execution_code = T._git(p.root, "rev-parse", "HEAD")
    code_review = F._accepted_review(p, {"code_commit": execution_code},
                                     "docs/r1/reviews/A4_CODE_REVIEW_SYNTHETIC.md")
    code_review_commit = p.commit("synthetic review-only A4 code commit")
    p.publish()
    text = (p.root / auth_path).read_text()
    text = re.sub(r"^code_commit: .+$", f"code_commit: {execution_code}", text, flags=re.M)
    text = re.sub(r"^code_review_commit: .+$", f"code_review_commit: {code_review_commit}", text, flags=re.M)
    p.write(auth_path, text)
    auth_sha = F.sha((p.root / auth_path).read_bytes())
    p.commit("synthetic A4 authorization with ordered code review")
    p.publish()

    preselect_path = "docs/r1/arms_frozen/A4_PRESELECT_SYNTHETIC.json"
    preselect = {"schema": AF.PRESELECT_SCHEMA, "choice": "A4", "dev_values": {"A4": 0.125},
                 "per_node": {"digits_mlp": 0.125, "mlab_cifar10": 0.125}, "left_out": {}}
    preselect_sha = F.write_json(p.root / preselect_path, preselect)
    record_path = "docs/r1/arms_frozen/A4_SUPPLEMENTARY_SYNTHETIC.md"
    record = {"schema": AF.SCHEMA,
              "primary_record": {"path": AF.PRIMARY_RECORD_PATH, "sha256": AF.PRIMARY_RECORD_SHA256},
              "amendment": {"path": amendment[0], "sha256": amendment[1]},
              "authorization": {"path": auth_path, "sha256": auth_sha},
              "inputs_manifest": {"path": "inputs_manifest.json", "sha256": "1" * 64},
              "completion_receipt": {"path": "completion.json", "sha256": "2" * 64},
              "arm": {"name": "A4", "role": "secondary", "calibration_mode": "isotonic",
                      "code_commit": execution_code,
                      "checkpoint": {"path": "runtime.json", "sha256": "3" * 64},
                      "calibration": {"path": "calibration.json", "sha256": "4" * 64},
                      "predictions": {"path": "predictions.json", "sha256": "5" * 64},
                      "n_predictions": 6658, "preselect": {"path": preselect_path, "sha256": preselect_sha}}}
    p.write(record_path, AF.render_record(record))
    record_sha = F.sha((p.root / record_path).read_bytes())
    p.commit("synthetic A4 supplementary record")
    host_path = "docs/r1/reports/a4_synthetic/HOST_CHECK.json"
    host_sha = F.write_json(p.root / host_path, {
        "schema": AF.HOST_CHECK_SCHEMA, "pass": True, "record_sha256": record_sha,
        "code_commit": execution_code, "n_predictions": 6658, "artifacts_verified": True,
        "host_evidence_verified": True, "checker_code_sha256": F.sha((p.root / AF.A4_FREEZE_PATH).read_bytes()),
        "verification_scope": AF.VERIFICATION_SCOPE})
    p.commit("synthetic A4 host check")
    review = F._accepted_review(p, {"record_sha256": record_sha, "code_commit": execution_code,
                                    "checker_code_sha256": F.sha((p.root / AF.A4_FREEZE_PATH).read_bytes()),
                                    "host_check_sha256": host_sha},
                                "docs/r1/reviews/A4_SUPPLEMENTARY_SYNTHETIC_REVIEW.md")
    p.commit("synthetic A4 independent review")
    p.publish()
    confirm = AF.supplementary_confirm_row_text(record_path=record_path, record_sha256=record_sha,
                                                host_check_path=host_path, host_check_sha256=host_sha,
                                                review_path=review[0], review_sha256=review[1],
                                                implementation_commit=execution_code)
    base_rows = [(R.G5_TAILS_AMENDMENT_ROW, F.g5_tail_row(p)),
                 (AF.STAGED_ROW, "synthetic staged freeze"),
                 (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
                 (AF.SUPERSESSION_ROW, AF.supersession_row_text(supersession[0], supersession[1], p.code)),
                 (AF.AUTH_ROW, AF.auth_row_text(auth_path, auth_sha)),
                 (AF.SUPPLEMENTARY_CONFIRM_ROW, confirm)]
    row_kwargs = _a4_row_kwargs(p, record_path, record_sha, amendment, supersession)
    p.plan(base_rows)
    authority = p.plan(base_rows + [(R.ROWS[("T0", "test")], p.row("T0", "test", **row_kwargs))])
    row = R.release_row("T0", "test")
    proof = RP.check_prerequisites("T0", row, root=p.root)
    return {"row": row, "proof": proof, "authority": authority, "record_path": record_path,
            "record": record, "preselect_path": preselect_path, "preselect": preselect,
            "host_path": host_path, "review": review, "execution_code": execution_code,
            "base_rows": base_rows, "row_kwargs": row_kwargs}


def _recommit_supplementary(p, world, *, record=None, preselect=None):
    record = copy.deepcopy(record or world["record"])
    preselect = copy.deepcopy(preselect or world["preselect"])
    preselect_sha = F.write_json(p.root / world["preselect_path"], preselect)
    record["arm"]["preselect"]["sha256"] = preselect_sha
    p.write(world["record_path"], AF.render_record(record))
    record_sha = F.sha((p.root / world["record_path"]).read_bytes())
    host = json.loads((p.root / world["host_path"]).read_text())
    host["record_sha256"] = record_sha
    host_sha = F.write_json(p.root / world["host_path"], host)
    review = F._accepted_review(p, {"record_sha256": record_sha, "code_commit": world["execution_code"],
                                    "checker_code_sha256": F.sha((p.root / AF.A4_FREEZE_PATH).read_bytes()),
                                    "host_check_sha256": host_sha}, world["review"][0])
    confirm = AF.supplementary_confirm_row_text(record_path=world["record_path"], record_sha256=record_sha,
                                                host_check_path=world["host_path"], host_check_sha256=host_sha,
                                                review_path=review[0], review_sha256=review[1],
                                                implementation_commit=world["execution_code"])
    base_rows = [(key, text) for key, text in world["base_rows"] if key != AF.SUPPLEMENTARY_CONFIRM_ROW]
    base_rows.append((AF.SUPPLEMENTARY_CONFIRM_ROW, confirm))
    kwargs = dict(world["row_kwargs"], a4=record_sha)
    p.plan(base_rows)
    authority = p.plan(base_rows + [(R.ROWS[("T0", "test")], p.row("T0", "test", **kwargs))])
    row = R.release_row("T0", "test")
    proof = copy.deepcopy(world["proof"])
    proof["test_row_commit"] = authority
    proof["a4"]["sha256"] = record_sha
    proof["a4"]["preselect"]["sha256"] = preselect_sha
    return row, proof, _execution_head(p)


def test_consistent_failed_chain_receipt_is_committed_evidence(paper):
    info = _chain_evidence(paper, failed=True)
    row, proof, _ = _install_chain(paper, info)
    assert proof["unit5_chain_check"]["pass"] is False
    assert proof["unit5_chain_check"]["failed_campaigns"] == 1
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", row, proof, root=paper.root,
                                       release_commit=execution)["unit5_chain_check"]["pass"] is False
    forged = copy.deepcopy(proof)
    forged["unit5_chain_check"]["pass"] = True
    with pytest.raises(RP.PrerequisiteStop, match="proof pass differs"):
        RP.check_prerequisite_proof("T0", row, forged, root=paper.root, release_commit=execution)


@pytest.mark.parametrize("case", ["missing_unit", "extra_top_level", "non_boolean_pass", "extra_unit_field",
                                  "omission_reason_object"])
def test_malformed_proof_is_refused(paper, case):
    info = _chain_evidence(paper)
    row, proof, _ = _install_chain(paper, info)
    execution = _execution_head(paper)
    forged = copy.deepcopy(proof)
    if case == "missing_unit":
        forged["units"].pop(3)
    elif case == "extra_top_level":
        forged["unexpected"] = "not values-free proof schema"
    elif case == "extra_unit_field":
        forged["units"][3]["unexpected"] = "not in the exact unit schema"
    elif case == "omission_reason_object":
        forged["units"][3]["reason"] = {"delta": 0.123}
    else:
        forged["unit5_chain_check"]["pass"] = "true"
    with pytest.raises(RP.PrerequisiteStop):
        RP.check_prerequisite_proof("T0", row, forged, root=paper.root, release_commit=execution)


def test_post_staged_no_a4_test_row_is_refused(paper):
    paper.plan(T.T0_ROWS(paper))
    row = R.release_row("T0", "test")
    proof = RP.check_prerequisites("T0", row, root=paper.root)
    plan_path = paper.root / "docs/r1/PLAN.md"
    paper.write("docs/r1/PLAN.md", plan_path.read_text() + f"| {AF.STAGED_ROW} | synthetic staged freeze |\n")
    authority = paper.commit("synthetic staged freeze before historical proof")
    paper.publish()
    forged = copy.deepcopy(proof)
    forged["test_row_commit"] = authority
    with pytest.raises(RP.PrerequisiteStop, match="historical A4 staged-freeze state"):
        RP.check_prerequisite_proof("T0", row, forged, root=paper.root, release_commit=authority)


def test_execution_head_effective_pin_change_is_refused_when_unit5_is_omitted(paper):
    paper.plan(T.T0_ROWS(paper))
    row = R.release_row("T0", "test")
    proof = RP.check_prerequisites("T0", row, root=paper.root)
    assert proof["units"][5]["status"] == "omitted"
    paper.write(R.RELEASE_PATH, (paper.root / R.RELEASE_PATH).read_text() + "\n# execution-head pin tamper\n")
    execution = paper.commit("synthetic execution-head release pin change")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match="effective code pin"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution)


@pytest.mark.parametrize("case", ["chain_row", "evidence_commit", "missing_evidence", "extra_evidence"])
def test_authority_and_evidence_commit_forgery_is_refused(paper, case):
    info = _chain_evidence(paper)
    row, proof, authority = _install_chain(paper, info)
    execution = _execution_head(paper)
    forged = copy.deepcopy(proof)
    chain = forged["unit5_chain_check"]
    if case == "chain_row":
        chain["chain_row_commit"] = authority
    elif case == "evidence_commit":
        chain["evidence_commits"][info["receipt_path"]] = authority
    elif case == "missing_evidence":
        chain["evidence_commits"].pop(info["report_path"])
    else:
        chain["evidence_commits"]["docs/r1/reports/c1_synthetic/EXTRA.json"] = authority
    with pytest.raises(RP.PrerequisiteStop, match="commit"):
        RP.check_prerequisite_proof("T0", row, forged, root=paper.root, release_commit=execution)


def test_published_execution_descendant_with_unchanged_code_is_accepted(paper):
    info = _chain_evidence(paper)
    row, proof, _ = _install_chain(paper, info)
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution) == proof


@pytest.mark.parametrize("path", [R.GATE_PATH, R.BUILDER_PATH, "r1/c3/audit.py", R.RELEASE_PATH])
def test_execution_head_dependency_code_is_bound(paper, path):
    info = _chain_evidence(paper)
    row, proof, _ = _install_chain(paper, info)
    paper.write(path, (paper.root / path).read_text() + "\n# synthetic execution-head tamper\n")
    execution = paper.commit("synthetic dependency change at execution head")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match="code|dependency"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution)


def test_execution_head_must_be_a_published_descendant(paper):
    info = _chain_evidence(paper)
    row, proof, authority = _install_chain(paper, info)
    # The release step may run on the test-row commit itself; Git ancestry is
    # inclusive here, while authority-row/evidence ordering above is strict.
    assert RP.check_prerequisite_proof("T0", row, proof, root=paper.root,
                                       release_commit=authority) == proof
    paper.write("docs/r1/reports/UNPUBLISHED_EXECUTION.txt", "synthetic\n")
    unpublished = paper.commit("synthetic unpublished execution head")
    with pytest.raises(RP.PrerequisiteStop, match="published-main"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=unpublished)


def test_chain_receipt_rejects_inconsistent_counts_and_outcome_fields(paper):
    info = _chain_evidence(paper, failed=True)
    expected = info["receipt"]["code_bindings"]
    bad_counts = copy.deepcopy(info["receipt"])
    bad_counts["counts"]["campaigns_failed"] = 0
    with pytest.raises(RP.PrerequisiteStop, match="pass/count"):
        RP._validate_chain_receipt(bad_counts, unit5_sha256=info["receipt"]["code_sha256"],
                                   expected_code=expected, binding_sha256=info["binding_sha256"])
    values = copy.deepcopy(info["receipt"])
    values["campaigns"][0]["metric"] = 0.125
    with pytest.raises(RP.PrerequisiteStop, match="values-free"):
        RP._validate_chain_receipt(values, unit5_sha256=info["receipt"]["code_sha256"],
                                   expected_code=expected, binding_sha256=info["binding_sha256"])


@pytest.mark.parametrize("case", ["utc", "extra_key", "empty_reason", "primary_pin"])
def test_omission_structural_tamper_with_updated_hashes_is_refused(paper, tmp_path, monkeypatch, case):
    world = _omission_world(paper, tmp_path, monkeypatch)
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                       release_commit=execution)["a4"]["status"] == "omission"
    record = copy.deepcopy(world["omission"])
    if case == "utc":
        record["signed_utc"] = "2026-13-01T00:00:00Z"
    elif case == "extra_key":
        record["unexpected"] = "forbidden"
    elif case == "empty_reason":
        record["reason"] = ""
    else:
        record["primary_record"]["sha256"] = "0" * 64
    row, proof, execution = _recommit_omission(paper, world, record)
    with pytest.raises(RP.PrerequisiteStop, match="omission record"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution)


@pytest.mark.parametrize("case", ["arm_role", "preselect_coverage"])
def test_supplementary_structural_tamper_with_updated_hashes_is_refused(paper, tmp_path, monkeypatch, case):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                       release_commit=execution)["a4"]["status"] == "supplementary"
    record = copy.deepcopy(world["record"])
    preselect = copy.deepcopy(world["preselect"])
    if case == "arm_role":
        record["arm"]["role"] = "primary"
    else:
        preselect["per_node"].pop("mlab_cifar10")
        preselect["dev_values"]["A4"] = 0.125
    row, proof, execution = _recommit_supplementary(paper, world, record=record, preselect=preselect)
    with pytest.raises(RP.PrerequisiteStop, match="record is malformed|PRE-SELECT"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution)


def test_supplementary_proof_preselect_pin_rejects_extra_fields(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    execution = _execution_head(paper)
    forged = copy.deepcopy(world["proof"])
    forged["a4"]["preselect"]["delta"] = 0.123
    with pytest.raises(RP.PrerequisiteStop, match="PRE-SELECT"):
        RP.check_prerequisite_proof("T0", world["row"], forged, root=paper.root, release_commit=execution)


def test_legacy_chain_release_pin_requires_the_historical_signed_supersession(paper, tmp_path, monkeypatch):
    info = _chain_evidence(paper, failed=True)
    world = _omission_world(paper, tmp_path, monkeypatch, chain_info=info, legacy_release=True)
    assert info["receipt"]["code_bindings"]["release"] == world["original_release_sha"]
    assert F.sha((paper.root / R.RELEASE_PATH).read_bytes()) != world["original_release_sha"]
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                       release_commit=execution)["unit5_chain_check"]["pass"] is False
    paper.write(R.RELEASE_PATH, (paper.root / R.RELEASE_PATH).read_text() + "\n# unsigned execution change\n")
    changed = paper.commit("synthetic unsigned release.py change after the test row")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match="effective code pin.*release.py|release changed after the test row"):
        RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                    release_commit=changed)
