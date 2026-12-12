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
from r1.c3 import p3_split
from r1.c3 import release as R
from r1.c3 import release_prerequisites as RP

import test_c3_a4_freeze as F
import test_c3_release as T
from test_c3_a4_freeze import paper  # reusable synthetic checkout fixture
from test_c3_release import data, world  # noqa: F401 - reused pytest fixtures


def _execution_head(p):
    """A published descendant that changes no release dependency."""
    head = T._git(p.root, "rev-parse", "HEAD")
    p.write("docs/r1/reports/EXECUTION_HEAD_SYNTHETIC.txt", head + "\n")
    commit = p.commit("synthetic execution receipt head")
    p.publish()
    return commit


def _chain_evidence(p, *, failed=False, off_main_chain=False):
    unit_path = RP.UNIT_PATHS[5]
    p.write(unit_path, "# synthetic unit 5\n")
    unit_commit = p.commit("synthetic unit 5 code")
    sweep2_commit = unit_commit
    if off_main_chain:
        dataset_path, audit_path = p.root / "r1/c3/dataset.py", p.root / "r1/c3/audit.py"
        dataset_bytes, audit_bytes = dataset_path.read_bytes(), audit_path.read_bytes()
        p.write("r1/c3/dataset.py", dataset_bytes.decode() + "\n# signed sweep-2 dataset bytes\n")
        sweep2_commit = p.commit("synthetic sweep-2 dataset release code")
        p.write("r1/c3/audit.py", audit_bytes.decode() + "\n# signed side-branch audit bytes\n")
        chain_commit = p.commit("synthetic side-branch chain checkout")
        p.write("r1/c3/dataset.py", dataset_bytes.decode())
        p.write("r1/c3/audit.py", audit_bytes.decode())
        p.commit("synthetic main-line dependencies diverge from the signed chain checkout")
    else:
        tree = T._git(p.root, "rev-parse", f"{unit_commit}^{{tree}}")
        chain_commit = T._git(p.root, "-c", "user.name=t", "-c", "user.email=t@t",
                              "commit-tree", tree, "-m", "synthetic side-branch chain checkout")
    T._git(p.root, "update-ref", "refs/remotes/origin/c1-chain-checkout-20261210", chain_commit)
    p.publish()
    unit_sha = F.sha((p.root / unit_path).read_bytes())
    review = F._accepted_review(p, {"unit": 5, "code_commit": unit_commit, "code_sha256": unit_sha},
                                "docs/r1/reviews/C1_UNIT5_SYNTHETIC_REVIEW.md")
    index_review = F._accepted_review(p, {"unit": 5, "code_commit": unit_commit, "code_sha256": unit_sha},
                                      "docs/r1/reviews/C1_INDEX_SYNTHETIC_REVIEW.md")
    p.commit("synthetic unit 5 independent reviews")
    p.publish()

    receipt_path = "docs/r1/reports/c1_synthetic/attempt-06/chain_check.json"
    binding_path = "docs/r1/reports/c1_synthetic/binding-r9.json"
    report_path = "docs/r1/reports/c1_synthetic/RUN_RECORD.md"
    sums_path = "docs/r1/reports/c1_synthetic/attempt-06/SHA256SUMS"
    binding_sha = F.write_json(p.root / binding_path, {"schema": "r1_c3_c1_binding/v1"})
    campaigns = [{"campaign_id": "sweep2:digits_mlp__s100:append_only_summary",
                  "proposal_count": 2, "kept_count": 1, "status": "pass", "failures": []}]
    failure_counts = {code: 0 for code in RP.C1_FAILURE_CODES}
    counts = {"campaigns": 1, "proposals": 2, "kept_proposals": 1, "kept_duplicates": 0,
              "kept_noops": 0, "other_decisions": 0, "campaigns_passed": 1,
              "campaigns_failed": 0, "failures": failure_counts}
    if failed:
        campaigns.append({"campaign_id": "sweep2:digits_mlp__s101:append_only_summary",
                          "proposal_count": 1, "kept_count": 1, "status": "fail",
                          "failures": ["kept_current_best_mismatch"]})
        failure_counts["kept_current_best_mismatch"] = 1
        counts.update(campaigns=2, proposals=3, kept_proposals=2, kept_duplicates=0,
                      campaigns_passed=1, campaigns_failed=1)
    ledgers1 = {f"sweep1:synthetic:{i}": f"{i+1:064x}" for i in range(288)}
    ledgers2 = {f"sweep2:synthetic:{i}": f"{i+1000:064x}" for i in range(288)}
    git1 = {name: {"blob_sha1": f"{i+1:040x}", "commit": unit_commit, "sha256": digest}
            for i, (name, digest) in enumerate(ledgers1.items())}
    inputs = {"binding_sha256": binding_sha,
              "sweep1": {"classification_paths": {"pinned": "/pinned/classification.json",
                                                  "supplied": "/supplied/classification.json"},
                         "classification_sha256": "a" * 64, "ledger_git_bindings": git1,
                         "ledgers": ledgers1,
                         "sweep_index_paths": {"pinned": "/pinned/index.json",
                                               "supplied": "/supplied/index.json"},
                         "sweep_index_sha256": "b" * 64, "table_build_sha256": "c" * 64,
                         "table_configs_sha256": "d" * 64, "table_proposals_sha256": "e" * 64},
              "sweep2": {"ledgers": ledgers2, "sweep_index_sha256": "f" * 64,
                         "table_build_sha256": "1" * 64, "table_configs_sha256": "2" * 64,
                         "table_proposals_sha256": "3" * 64, "traindev_receipt_sha256": "4" * 64}}
    receipt = {"schema": RP.CHAIN_SCHEMA, "pass": not failed, "mode": "exact",
               "label_values_read": False, "evaluation_values_read": False,
               "code_sha256": unit_sha, "amendment_sha256": RP.POSTFREEZE_SHA256,
               "code_bindings": RP._chain_code_at(chain_commit, p.root), "input_bindings": inputs,
               "campaigns": campaigns, "counts": counts}
    receipt_sha = F.write_json(p.root / receipt_path, receipt)
    p.write(sums_path, f"{receipt_sha}  {Path(receipt_path).name}\n")
    report_file = p.root / report_path
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_bytes(b"\xff\xfe synthetic opaque report; never decode this for prerequisite checks\n")
    p.commit("synthetic chain evidence")
    p.publish()
    unit_row = RP.c1_unit5_row_text(
        sha256=unit_sha, unit_commit=unit_commit, chain_commit=chain_commit,
        review_path=review[0], index_review_path=index_review[0],
        dataset_sha256=R._sha_at("r1/c3/dataset.py", chain_commit, p.root),
        sweep2_release_commit=sweep2_commit,
        release_sha256=R._sha_at(R.RELEASE_PATH, chain_commit, p.root),
        receipt_path=receipt_path, receipt_sha256=receipt_sha, campaigns=len(campaigns))
    return {"unit_row": unit_row, "chain_row": unit_row, "receipt": receipt,
            "chain_commit": chain_commit, "receipt_path": receipt_path, "sums_path": sums_path,
            "report_path": report_path, "binding_path": binding_path, "binding_sha256": binding_sha}


def _install_chain(p, info):
    rows = [(RP.UNIT_ROWS[5], info["unit_row"])]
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
        base_rows = [(RP.UNIT_ROWS[5], chain_info["unit_row"])] + base_rows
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
    preselect_nodes = sorted(set(p3_split.T0_NODES) | set(primary["t1"]["suites"]))
    preselect = {"schema": AF.PRESELECT_SCHEMA, "choice": "A4", "dev_values": {"A4": 0.125},
                 "per_node": {node: 0.125 for node in preselect_nodes}, "left_out": {}}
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
            "base_rows": base_rows, "row_kwargs": row_kwargs, "supersession": supersession}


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


def test_row_commit_ignores_fenced_decoy_authority(paper):
    row_text = paper.row("T0", "test")
    decoy = f"\n```\n| {R.ROWS[('T0', 'test')]} | {row_text} |\n```\n"
    paper.plan([], raw=decoy)
    canonical = paper.plan([(R.ROWS[("T0", "test")], row_text)])
    assert RP._row_commit(paper.root, R.ROWS[("T0", "test")]) == canonical


def test_row_commit_tracks_the_current_remove_and_readd_run(paper):
    row_text = paper.row("T0", "test")
    first = paper.plan([(R.ROWS[("T0", "test")], row_text)])
    paper.plan([])
    readded = paper.plan([(R.ROWS[("T0", "test")], row_text)])
    assert readded != first
    assert RP._row_commit(paper.root, R.ROWS[("T0", "test")]) == readded


def test_actual_signed_c1_row_and_committed_receipt_shape():
    plan = (T.REPO / "docs/r1/PLAN.md").read_text()
    rows = [decision for key, decision in R.author_rows(plan) if key == RP.UNIT_ROWS[5]]
    assert len(rows) == 1
    match = RP._c1_row_match(rows[0])
    assert T._git(T.REPO, "rev-parse", "refs/remotes/origin/c1-chain-checkout-20261210") == \
        match.group("chain_commit")
    receipt_path = T.REPO / match.group("receipt_path")
    receipt = json.loads(receipt_path.read_text())
    assert RP._valid_chain_input_bindings(receipt["input_bindings"])
    expected_code = RP._chain_code_at(match.group("chain_commit"), T.REPO)
    assert receipt["code_bindings"] == expected_code
    binding_path = receipt_path.parent.parent / "binding-r9.json"
    binding_sha = F.sha(binding_path.read_bytes())
    assert receipt["input_bindings"]["binding_sha256"] == binding_sha
    assert RP._validate_chain_receipt(receipt, unit5_sha256=match.group("sha256"),
                                      expected_code=expected_code, binding_sha256=binding_sha) == 0
    assert RP._chain_code_bindings(receipt, execution_commit=T._git(T.REPO, "rev-parse", "HEAD"),
                                  authority_commit=T._git(T.REPO, "rev-parse", "HEAD"),
                                  chain_commit=match.group("chain_commit"),
                                  unit5_sha256=match.group("sha256"), root=T.REPO) == expected_code


def test_chain_receipt_uses_signed_checkout_when_main_dependencies_drift(paper):
    info = _chain_evidence(paper, off_main_chain=True)
    row, proof, _ = _install_chain(paper, info)
    head = T._git(paper.root, "rev-parse", "HEAD")
    assert info["receipt"]["code_bindings"]["dataset"] != RP._chain_code_at(head, paper.root)["dataset"]
    assert info["receipt"]["code_bindings"]["audit"] != RP._chain_code_at(head, paper.root)["audit"]
    assert info["receipt"]["code_bindings"]["c1_rates"] == RP._chain_code_at(head, paper.root)["c1_rates"]
    assert info["chain_commit"] != head
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", row, proof, root=paper.root,
                                       release_commit=execution) == proof
    paper.write(RP.UNIT_PATHS[5], "# unsigned unit-5 execution change\n")
    changed = paper.commit("synthetic unsigned unit-5 change after the test row")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match="unit 5 execution code|signed C1 code hash"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=changed)



def test_t0_and_t1_require_the_identical_a4_tuple_and_t1_accepts(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    rows = list(world["base_rows"])
    t0 = paper.row("T0", "test", **world["row_kwargs"])
    t1 = paper.row("T1", "test", **world["row_kwargs"])
    paper.plan(rows + [(R.ROWS[("T0", "test")], t0), (R.ROWS[("T1", "test")], t1)])
    row0 = R.release_row("T0", "test")
    row1 = R.release_row("T1", "test")
    assert RP.check_prerequisites("T0", row0, root=paper.root)["a4"]["status"] == "supplementary"
    assert RP.check_prerequisites("T1", row1, root=paper.root)["a4"]["status"] == "supplementary"
    for key in ("arms_frozen_path", "arms_frozen_sha256", "a4_disposition_path", "a4_disposition_sha256",
                "a4_amendment_path", "a4_amendment_sha256", "g5_code_pin_supersession_path",
                "g5_code_pin_supersession_sha256"):
        assert row0[key] == row1[key]

    cases = {"arms_path": "docs/r1/arms_frozen/OTHER.md", "arms": "0" * 64,
             "a4_path": "docs/r1/arms_frozen/OTHER_A4.md", "a4": "0" * 64,
             "a4_amendment_path": "docs/r1/authorizations/OTHER_AMENDMENT.md",
             "a4_amendment": "0" * 64,
             "supersession_path": "docs/r1/authorizations/OTHER_SUPERSESSION.md",
             "supersession": "0" * 64}
    for key, bad in cases.items():
        different = dict(world["row_kwargs"])
        different[key] = bad
        paper.plan(rows + [(R.ROWS[("T0", "test")], t0),
                           (R.ROWS[("T1", "test")], paper.row("T1", "test", **different))])
        with pytest.raises(R.ReleaseStop, match="different primary/A4 dispositions"):
            R.release_row("T0", "test")


def test_t1_omission_route_accepts_the_shared_tuple(paper, tmp_path, monkeypatch):
    world = _omission_world(paper, tmp_path, monkeypatch)
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"])),
                                     (R.ROWS[("T1", "test")], paper.row("T1", "test", **world["row_kwargs"]))])
    row = R.release_row("T1", "test")
    assert RP.check_prerequisites("T1", row, root=paper.root)["a4"]["status"] == "omission"


def test_a4_test_row_refused_without_supersession_or_confirm(paper, tmp_path, monkeypatch):
    world = _omission_world(paper, tmp_path, monkeypatch, legacy_release=True)
    t0 = paper.row("T0", "test", **world["row_kwargs"])
    without_supersession = [(key, text) for key, text in world["base_rows"] if key != AF.SUPERSESSION_ROW]
    paper.plan(without_supersession + [(R.ROWS[("T0", "test")], t0)])
    with pytest.raises(R.ReleaseStop, match="does not bind r1/c3/release.py"):
        R.release_row("T0", "test", writing=True)

    without_confirm = [(key, text) for key, text in world["base_rows"] if key != AF.OMISSION_CONFIRM_ROW]
    paper.plan(without_confirm + [(R.ROWS[("T0", "test")], t0)])
    row = R.release_row("T0", "test")
    with pytest.raises((AF.A4FreezeError, RP.PrerequisiteStop), match="confirmed|confirmation|R1-A4-OMISSION"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_same_bytes_descendant_cannot_replace_the_signed_supersession_commit(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    execution = _execution_head(paper)
    row_text = paper.row("T0", "test", **dict(world["row_kwargs"], commit=execution))
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "test")], row_text)])
    row = R.release_row("T0", "test", writing=True)
    with pytest.raises(RP.PrerequisiteStop, match="implementation is not the test-row release commit"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_invalid_supersession_calendar_time_is_refused_live(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    path, _ = world["supersession"]
    text = (paper.root / path).read_text()
    text = re.sub(r"^frozen_utc: .+$", "frozen_utc: 2026-13-01T00:00:30Z", text, flags=re.M)
    paper.write(path, text)
    paper.commit("synthetic invalid supersession timestamp")
    paper.publish()
    digest = F.sha((paper.root / path).read_bytes())
    rows = [(key, value) for key, value in world["base_rows"] if key != AF.SUPERSESSION_ROW]
    rows.append((AF.SUPERSESSION_ROW, AF.supersession_row_text(path, digest, paper.code)))
    row_kwargs = dict(world["row_kwargs"], supersession=digest)
    paper.plan(rows)
    paper.plan(rows + [(R.ROWS[("T0", "test")], paper.row("T0", "test", **row_kwargs))])
    row = R.release_row("T0", "test", writing=True)
    with pytest.raises(RP.PrerequisiteStop, match="timestamp is invalid"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_late_same_byte_primary_record_is_refused(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    primary = paper.root / AF.PRIMARY_RECORD_PATH
    mode = primary.stat().st_mode
    primary.chmod(0o644 if mode & 0o111 else 0o755)
    paper.commit("synthetic late same-byte primary record")
    paper.publish()
    row = R.release_row("T0", "test", writing=True)
    with pytest.raises(RP.PrerequisiteStop, match="primary record.*not committed before|was not committed before"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_unpublished_head_is_refused_before_protected_reads(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    paper.write("docs/r1/reports/UNPUBLISHED_HEAD_SYNTHETIC.txt", "synthetic\n")
    paper.commit("synthetic unpublished head")
    row = R.release_row("T0", "test", writing=True)
    with pytest.raises(RP.PrerequisiteStop, match="HEAD is not published"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_failed_prerequisites_open_no_protected_partition(paper, tmp_path, monkeypatch, data):
    world = _omission_world(paper, tmp_path, monkeypatch, legacy_release=True)
    rows = [(key, text) for key, text in world["base_rows"] if key != AF.SUPERSESSION_ROW]
    rows.append((R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"])))
    paper.plan(rows)
    original = Path.read_bytes
    protected = {"proposals.jsonl", "label_block.jsonl", "evaluation_block.jsonl"}
    def guarded(path):
        if path.name in protected:
            raise AssertionError(f"protected input opened before prerequisites: {path}")
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", guarded)
    with pytest.raises(R.ReleaseStop, match="does not bind r1/c3/release.py"):
        T._release("test", data)
    assert not (data[2] / "sweep2").exists()


def test_supplementary_route_end_to_end_release_and_read(paper, tmp_path, monkeypatch, data):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    tail = F.sha((paper.root / R.G5_TAILS_AMENDMENT_PATH).read_bytes())
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "traindev")],
                                     paper.row("T0", "traindev", tail_amendment=tail))])
    T._release("traindev", data)
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "traindev")],
                                     paper.row("T0", "traindev", tail_amendment=tail)),
                                    (R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"]))])
    receipt = T._release("test", data)
    assert receipt["prerequisites"]["a4"]["status"] == "supplementary"
    part = data[2] / "sweep2" / "test"
    opened = R.open_partition(part, expect_source="sweep2", expect_stage="test")[1]
    assert opened["prerequisites"]["a4"]["status"] == "supplementary"


def test_omission_route_end_to_end_release_and_read(paper, tmp_path, monkeypatch, data):
    world = _omission_world(paper, tmp_path, monkeypatch)
    tail = F.sha((paper.root / R.G5_TAILS_AMENDMENT_PATH).read_bytes())
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "traindev")],
                                     paper.row("T0", "traindev", tail_amendment=tail))])
    T._release("traindev", data)
    paper.plan(world["base_rows"] + [(R.ROWS[("T0", "traindev")],
                                     paper.row("T0", "traindev", tail_amendment=tail)),
                                    (R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"]))])
    receipt = T._release("test", data)
    assert receipt["prerequisites"]["a4"]["status"] == "omission"
    part = data[2] / "sweep2" / "test"
    opened = R.open_partition(part, expect_source="sweep2", expect_stage="test")[1]
    assert opened["prerequisites"]["a4"]["status"] == "omission"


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


def test_sealed_proof_accepts_the_signed_amendment_annotation(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    plain = AF.amendment_row_text(world["row_kwargs"]["a4_amendment_path"],
                                  world["row_kwargs"]["a4_amendment"])
    annotated = plain.replace(f"(sha256 `{world['row_kwargs']['a4_amendment']}`).",
                              f"(sha256 `{world['row_kwargs']['a4_amendment']}`; accepted draft "
                              "`13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b` @ "
                              "`77b028dbe`).", 1)
    rows = [(key, annotated if key == AF.AMENDMENT_ROW else text) for key, text in world["base_rows"]]
    paper.plan(rows)
    authority = paper.plan(rows + [(R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"]))])
    row = R.release_row("T0", "test", writing=True)
    proof = RP.check_prerequisites("T0", row, root=paper.root)
    assert RP.check_prerequisite_proof("T0", row, proof, root=paper.root,
                                       release_commit=authority) == proof


def test_preselect_covers_wdbc_even_when_primary_t0_nodes_omit_it(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    primary = json.loads((paper.root / AF.PRIMARY_RECORD_PATH).read_text().split("```json\n", 1)[1]
                         .split("\n```", 1)[0])
    assert "openml_wdbc" not in primary["t0_nodes"]
    assert "openml_wdbc" in world["preselect"]["per_node"]
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                       release_commit=execution) == world["proof"]
    preselect = copy.deepcopy(world["preselect"])
    preselect["per_node"].pop("openml_wdbc")
    row, proof, execution = _recommit_supplementary(paper, world, preselect=preselect)
    with pytest.raises(RP.PrerequisiteStop, match="PRE-SELECT"):
        RP.check_prerequisite_proof("T0", row, proof, root=paper.root, release_commit=execution)


def test_live_supersession_row_requires_the_exact_signed_text(paper, tmp_path, monkeypatch):
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    rows = [(key, text + " Unsigned editorial suffix." if key == AF.SUPERSESSION_ROW else text)
            for key, text in world["base_rows"]]
    paper.plan(rows)
    paper.plan(rows + [(R.ROWS[("T0", "test")], paper.row("T0", "test", **world["row_kwargs"]))])
    row = R.release_row("T0", "test", writing=True)
    with pytest.raises(RP.PrerequisiteStop, match="exact signed text"):
        RP.check_prerequisites("T0", row, root=paper.root)


def test_d8_and_a4_failures_are_release_stops(paper, tmp_path, monkeypatch, data):
    paper.plan(T.T0_ROWS(paper), v31=False)
    with pytest.raises(R.ReleaseStop, match="D8 confirmation"):
        T._release("traindev", data)
    world = _supplementary_world(paper, tmp_path, monkeypatch)
    row = R.release_row("T0", "test", writing=True)
    def fail(_root=None):
        raise AF.A4FreezeError("synthetic A4 failure")
    monkeypatch.setattr(AF, "check_supersession", fail)
    with pytest.raises(RP.PrerequisiteStop, match="A4|supersession"):
        RP.check_prerequisites("T0", row, root=paper.root)



def test_chain_receipt_binds_historical_checkout_not_later_release_pin(paper, tmp_path, monkeypatch):
    info = _chain_evidence(paper, failed=True)
    world = _omission_world(paper, tmp_path, monkeypatch, chain_info=info, legacy_release=True)
    row_text = dict(world["base_rows"])[RP.CHAIN_ROW]
    match = RP._c1_row_match(row_text)
    assert info["receipt"]["code_bindings"]["release"] == match.group("release_sha256")
    assert F.sha((paper.root / R.RELEASE_PATH).read_bytes()) != match.group("release_sha256")
    execution = _execution_head(paper)
    assert RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                       release_commit=execution)["unit5_chain_check"]["pass"] is False
    paper.write(R.RELEASE_PATH, (paper.root / R.RELEASE_PATH).read_text() + "\n# unsigned execution change\n")
    changed = paper.commit("synthetic unsigned release.py change after the test row")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match="effective code pin.*release.py|release changed after the test row"):
        RP.check_prerequisite_proof("T0", world["row"], world["proof"], root=paper.root,
                                    release_commit=changed)
