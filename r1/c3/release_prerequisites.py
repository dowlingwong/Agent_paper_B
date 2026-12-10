"""Fail-closed prerequisites for the first C3 test/evaluation release.

R1-POSTFREEZE-READS-CHOICES binds units 3--5 by CONFIRM-type author rows before
the test release, or leaves them omitted.  If unit 5 is bound, its label-free
chain-check receipt must already be committed.  R1-A4-STAGED-FREEZE additionally
requires a published A4 supplementary record or a signed omission.  This module
checks metadata and hashes only; it opens no label or evaluation partition.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from r1.c3 import a4_contract as C

UNIT_PATHS = {3: "r1/c3/descriptive_rows.py", 4: "r1/c3/dispersion_estimate.py", 5: "r1/c3/c1_rates.py"}
UNIT_ROWS = {unit: f"R1-POSTFREEZE-UNIT{unit}-CONFIRM" for unit in UNIT_PATHS}
CHAIN_ROW = "R1-POSTFREEZE-UNIT5-CHAIN-CHECK"
CHAIN_SCHEMA = "r1_c3_c1_chain_check/v1"
POSTFREEZE_PATH = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
POSTFREEZE_SHA256 = "ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51"
HEX = r"[0-9a-f]{64}"
COMMIT = r"[0-9a-f]{40}"
REVIEW_PATH = r"docs/r1/reviews/[A-Za-z0-9_./-]+\.md"
RECEIPT_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+\.json"
REPORT_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+\.(?:md|json)"
SUMS_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+/SHA256SUMS"


class PrerequisiteStop(RuntimeError):
    """A release prerequisite failed; no protected partition is opened."""


def unit_confirm_row_text(unit: int, *, path: str, commit: str, sha256: str, review_path: str,
                          review_sha256: str) -> str:
    if unit not in UNIT_PATHS or path != UNIT_PATHS[unit]:
        raise ValueError("unknown post-freeze unit or path")
    return (f"Post-freeze unit {unit} `{path}` @ `{commit}`, sha256 `{sha256}`, is bound under A§12 item 22; "
            f"independent review `{review_path}` sha256 `{review_sha256}` accepted the unit.")


def chain_check_row_text(*, path: str, sha256: str, sums_path: str, sums_sha256: str, report_path: str,
                         report_sha256: str, binding_path: str, binding_sha256: str, unit5_sha256: str) -> str:
    return (f"The label-free unit-5 chain check `{path}` sha256 `{sha256}`, `SHA256SUMS` `{sums_path}` "
            f"sha256 `{sums_sha256}`, run report `{report_path}` sha256 `{report_sha256}`, and input binding "
            f"`{binding_path}` sha256 `{binding_sha256}` are committed for `r1/c3/c1_rates.py` sha256 "
            f"`{unit5_sha256}` before test release; campaign ids and counts only, no label or evaluation values.")


def _unit_pattern(unit: int):
    path = re.escape(UNIT_PATHS[unit])
    return (rf"Post-freeze unit {unit} `{path}` @ `(?P<commit>{COMMIT})`, sha256 `(?P<sha256>{HEX})`, "
            rf"is bound under A§12 item 22; independent review `(?P<review_path>{REVIEW_PATH})` "
            rf"sha256 `(?P<review_sha256>{HEX})` accepted the unit\.")


def _chain_pattern():
    return (rf"The label-free unit-5 chain check `(?P<path>{RECEIPT_PATH})` sha256 `(?P<sha256>{HEX})`, "
            rf"`SHA256SUMS` `(?P<sums_path>{SUMS_PATH})` "
            rf"sha256 `(?P<sums_sha256>{HEX})`, run report `(?P<report_path>{REPORT_PATH})` "
            rf"sha256 `(?P<report_sha256>{HEX})`, and input binding `(?P<binding_path>{RECEIPT_PATH})` "
            rf"sha256 `(?P<binding_sha256>{HEX})` are committed for `r1/c3/c1_rates\.py` "
            rf"sha256 `(?P<unit5_sha256>{HEX})` before test release; campaign ids and counts only, "
            "no label or evaluation values.")


def _release():
    from r1.c3 import release
    return release


def _sha(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


def _git(*args, root):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)


def _row_commit(root: Path, row_id: str) -> str:
    from r1.c3 import a4_freeze
    a4_freeze._authority_row(root, row_id)
    plan = _release()._committed("docs/r1/PLAN.md", root).decode("utf-8")
    line_no = None
    for number, line in enumerate(plan.splitlines(), 1):
        cells = line.strip().split("|")
        if len(cells) >= 3 and cells[1].strip().strip("*` ") == row_id:
            line_no = number
            break
    if line_no is None:
        raise PrerequisiteStop(f"STOP: cannot locate {row_id} in committed PLAN")
    try:
        blame = _git("blame", "--porcelain", "-L", f"{line_no},{line_no}", "--", "docs/r1/PLAN.md", root=root).decode()
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop("STOP: cannot establish the test-row commit order") from exc
    match = re.match(r"([0-9a-f]{40}) \d+ \d+(?: \d+)?\n", blame)
    if match is None:
        raise PrerequisiteStop("STOP: malformed git blame for the test row")
    return match.group(1)


def _require_before_row(path: str, root: Path, row_commit: str) -> str:
    try:
        commit = _git("log", "-1", "--format=%H", "--", path, root=root).decode().strip()
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or commit == row_commit:
            raise PrerequisiteStop(f"STOP: {path} was not committed before the test-release row")
        _git("merge-base", "--is-ancestor", commit, row_commit, root=root)
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop(f"STOP: {path} was not committed before the test-release row") from exc
    return commit


def _require_row_before(row_id: str, root: Path, test_commit: str) -> None:
    commit = _row_commit(root, row_id)
    if commit == test_commit:
        raise PrerequisiteStop(f"STOP: {row_id} must predate the test-release row")
    try:
        _git("merge-base", "--is-ancestor", commit, test_commit, root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: {row_id} must predate the test-release row") from exc


def _accepted_review(path: str, digest: str, root: Path, expected: dict) -> None:
    r = _release()
    data = r._committed(path, root)
    if _sha(data) != digest:
        raise PrerequisiteStop(f"STOP: independent review {path} differs from its CONFIRM row")
    try:
        C.accepted_review_binding(data, expected)
    except C.ContractError as exc:
        raise PrerequisiteStop(f"STOP: {exc}") from exc
    try:
        if _git("show", f"refs/remotes/origin/main:{path}", root=root) != data:
            raise PrerequisiteStop(f"STOP: independent review {path} is not published")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: independent review {path} is unavailable on published main") from exc


def _unit_status(unit: int, root: Path, tier: str) -> dict:
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    test_row_commit = _row_commit(root, r.ROWS[(tier, "test")])
    if _sha(r._committed(POSTFREEZE_PATH, root)) != POSTFREEZE_SHA256:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed")
    rows = [d for key, d in r.author_rows(plan) if key == UNIT_ROWS[unit]]
    from r1.c3 import a4_freeze
    candidates = a4_freeze._row_candidates(plan, UNIT_ROWS[unit])
    if candidates and len(rows) != 1:
        raise PrerequisiteStop(f"STOP: {UNIT_ROWS[unit]} is malformed or not unique")
    try:
        block = dict(line.split(": ", 1) for line in r._final_block(r._committed(POSTFREEZE_PATH, root).decode("utf-8")))
    except (UnicodeError, ValueError, r.ReleaseStop) as exc:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment cannot be parsed") from exc
    field = {3: "descriptive_rows_sha256", 4: "dispersion_estimate_sha256", 5: "c1_rates_sha256"}[unit]
    declared = block.get(field)
    if declared is None:
        raise PrerequisiteStop(f"STOP: the post-freeze amendment lacks {field}")
    if re.fullmatch(HEX, declared):
        if rows:
            raise PrerequisiteStop(f"STOP: unit {unit} is bound by both A§13 and a CONFIRM row")
        if _sha(r._committed(UNIT_PATHS[unit], root)) != declared:
            raise PrerequisiteStop(f"STOP: unit {unit} differs from its A§13 binding")
        _require_before_row(UNIT_PATHS[unit], root, test_row_commit)
        return {"unit": unit, "status": "bound", "path": UNIT_PATHS[unit], "sha256": declared,
                "binding": "A§13"}
    if declared != f"<pending: unit {unit}>":
        raise PrerequisiteStop(f"STOP: unit {unit}'s A§13 field is malformed")
    if not rows:
        return {"unit": unit, "status": "omitted", "path": UNIT_PATHS[unit],
                "reason": "A§12 item 22 omission; no CONFIRM row"}
    if len(rows) != 1:
        raise PrerequisiteStop(f"STOP: {UNIT_ROWS[unit]} is not unique")
    match = re.fullmatch(_unit_pattern(unit), rows[0])
    if match is None:
        raise PrerequisiteStop(f"STOP: {UNIT_ROWS[unit]} is malformed")
    path = UNIT_PATHS[unit]
    commit, digest = match.group("commit"), match.group("sha256")
    try:
        _git("merge-base", "--is-ancestor", commit, "HEAD", root=root)
        _git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main", root=root)
        declared = _git("show", f"{commit}:{path}", root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: unit {unit}'s code commit is not published") from exc
    if _sha(declared) != digest or _sha(r._committed(path, root)) != digest:
        raise PrerequisiteStop(f"STOP: unit {unit} differs from its CONFIRM row")
    _accepted_review(match.group("review_path"), match.group("review_sha256"), root,
                     {"unit": unit, "code_commit": commit, "code_sha256": digest})
    _require_before_row(path, root, test_row_commit)
    _require_before_row(match.group("review_path"), root, test_row_commit)
    _require_row_before(UNIT_ROWS[unit], root, test_row_commit)
    return {"unit": unit, "status": "bound", "path": path, "code_commit": commit, "sha256": digest,
            "review_path": match.group("review_path"), "review_sha256": match.group("review_sha256"),
            "binding": "CONFIRM"}


def _hash_only_tree(obj) -> bool:
    if isinstance(obj, dict):
        return all(isinstance(key, str) and key and _hash_only_tree(value) for key, value in obj.items())
    if isinstance(obj, list):
        return all(_hash_only_tree(value) for value in obj)
    return isinstance(obj, str) and re.fullmatch(HEX, obj) is not None


def _no_outcome_fields(obj) -> bool:
    if isinstance(obj, dict):
        forbidden = {"delta_label", "delta_true", "delta_evaluation", "metric", "value", "label", "evaluation"}
        return not (forbidden & set(obj)) and all(_no_outcome_fields(v) for v in obj.values())
    if isinstance(obj, list):
        return all(_no_outcome_fields(v) for v in obj)
    return True


def _chain_status(unit5: dict, root: Path, tier: str) -> dict:
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    rows = [d for key, d in r.author_rows(plan) if key == CHAIN_ROW]
    from r1.c3 import a4_freeze
    candidates = a4_freeze._row_candidates(plan, CHAIN_ROW)
    if candidates and len(rows) != 1:
        raise PrerequisiteStop(f"STOP: {CHAIN_ROW} is malformed or not unique")
    if unit5["status"] == "omitted":
        if candidates:
            raise PrerequisiteStop("STOP: a unit-5 chain-check row exists but unit 5 is not bound")
        return {"status": "not_required", "reason": "unit 5 omitted under A§12 item 22"}
    if len(rows) != 1:
        raise PrerequisiteStop(f"STOP: {CHAIN_ROW} is required once and is not unique")
    match = re.fullmatch(_chain_pattern(), rows[0])
    if match is None:
        raise PrerequisiteStop(f"STOP: {CHAIN_ROW} is malformed")
    if match.group("unit5_sha256") != unit5["sha256"]:
        raise PrerequisiteStop("STOP: the chain-check row binds another unit-5 code hash")
    path, digest = match.group("path"), match.group("sha256")
    data = r._committed(path, root)
    if _sha(data) != digest:
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt differs from its author row")
    try:
        if _git("show", f"refs/remotes/origin/main:{path}", root=root) != data:
            raise PrerequisiteStop("STOP: the unit-5 chain-check receipt is not published")
        if _sha(r._committed(POSTFREEZE_PATH, root)) != POSTFREEZE_SHA256:
            raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed")
        for key in ("sums_path", "report_path"):
            cited = r._committed(match.group(key), root)
            if _sha(cited) != match.group(key.replace("_path", "_sha256")) or \
                    _git("show", f"refs/remotes/origin/main:{match.group(key)}", root=root) != cited:
                raise PrerequisiteStop("STOP: a unit-5 chain-check companion is missing, changed or unpublished")
        sums = r._committed(match.group("sums_path"), root).decode("utf-8")
        if not any(line.split()[:1] == [digest] and line.split()[1:2] in ([Path(path).name], ["*" + Path(path).name])
                   for line in sums.splitlines() if line.strip()):
            raise PrerequisiteStop("STOP: SHA256SUMS does not bind the chain-check receipt")
        from r1.c3.a4_freeze import _strict_json
        receipt = _strict_json(data.decode("utf-8"))
    except (OSError, subprocess.CalledProcessError, UnicodeError, ValueError) as exc:
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt or companion is unavailable or invalid") from exc
    chain_keys = {"schema", "pass", "mode", "label_values_read", "evaluation_values_read", "code_sha256",
                  "amendment_sha256", "code_bindings", "input_bindings", "campaigns", "counts"}
    if not isinstance(receipt, dict) or set(receipt) != chain_keys or receipt.get("schema") != CHAIN_SCHEMA or \
            not isinstance(receipt.get("pass"), bool) or \
            receipt.get("code_sha256") != unit5["sha256"] or receipt.get("amendment_sha256") != POSTFREEZE_SHA256 or \
            receipt.get("label_values_read") is not False or receipt.get("evaluation_values_read") is not False or \
            receipt.get("mode") != "exact":
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt is not an exact values-free receipt for the bound code")
    expected_code = {name: _sha(r._committed(f"r1/c3/{name}.py", root)) for name in
                     ("c1_rates", "audit", "dataset", "features", "release", "sweep1_compat", "sweep2_batch",
                      "gate", "arms", "p3_split")}
    if receipt.get("code_bindings") != expected_code:
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt binds stale or different dependency code")
    binding_path = match.group("binding_path")
    binding_data = r._committed(binding_path, root)
    if _sha(binding_data) != match.group("binding_sha256") or \
            receipt.get("input_bindings", {}).get("binding_sha256") != match.group("binding_sha256"):
        raise PrerequisiteStop("STOP: the unit-5 chain-check input binding is missing or differs")
    try:
        if _git("show", f"refs/remotes/origin/main:{binding_path}", root=root) != binding_data:
            raise PrerequisiteStop("STOP: the unit-5 chain-check input binding is not published")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop("STOP: the unit-5 chain-check input binding is unpublished") from exc
    if not _hash_only_tree(receipt.get("input_bindings")):
        raise PrerequisiteStop("STOP: the unit-5 chain-check input bindings are not hash-only")
    if not isinstance(receipt.get("input_bindings"), dict) or not receipt["input_bindings"] or \
            not isinstance(receipt.get("campaigns"), list) or not receipt["campaigns"] or \
            not isinstance(receipt.get("counts"), dict) or not _no_outcome_fields(receipt):
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt lacks bindings/counts or carries outcome fields")
    from r1.c3.a4_freeze import _reject_development
    _reject_development(receipt)
    # The free-text report is bound by SHA-256 and publication only.  It is
    # never decoded or inspected here; the strict JSON receipt above is the
    # values-free machine evidence.
    campaigns = receipt["campaigns"]
    for item in campaigns:
        if not isinstance(item, dict) or set(item) != {"campaign_id", "proposal_count", "kept_count", "status", "failures"} or \
                not isinstance(item.get("campaign_id"), str) or not item["campaign_id"] or \
                any(isinstance(item.get(key), bool) or not isinstance(item.get(key), int) or item[key] < 0
                    for key in ("proposal_count", "kept_count")) or item.get("status") not in {"pass", "fail"} or \
                not isinstance(item.get("failures"), list) or any(not isinstance(code, str) or not code for code in item["failures"]) or \
                len(set(item["failures"])) != len(item["failures"]) or \
                (item["status"] == "pass") != (not item["failures"]):
            raise PrerequisiteStop("STOP: a unit-5 chain-check campaign has an invalid schema/status")
    if len({item["campaign_id"] for item in campaigns}) != len(campaigns):
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt repeats a campaign id")
    counts = receipt["counts"]
    count_keys = {"campaigns", "proposals", "kept_proposals", "kept_duplicates", "kept_noops", "other_decisions",
                  "campaigns_passed", "campaigns_failed", "failures"}
    if set(counts) != count_keys or any(isinstance(value, bool) or not isinstance(value, int) or value < 0
                                        for key, value in counts.items() if key != "failures") or \
            not isinstance(counts.get("failures"), dict) or any(
                isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in counts["failures"].values()):
        raise PrerequisiteStop("STOP: the unit-5 chain-check counts have an invalid schema")
    failed = sum(item["status"] == "fail" for item in campaigns)
    expected_failures = {}
    for item in campaigns:
        for code in item["failures"]:
            expected_failures[code] = expected_failures.get(code, 0) + 1
    if receipt["pass"] is not (failed == 0) or counts["campaigns"] != len(campaigns) or \
            counts["campaigns_passed"] != len(campaigns) - failed or counts["campaigns_failed"] != failed or \
            counts["proposals"] != sum(item["proposal_count"] for item in campaigns) or \
            counts["kept_proposals"] != sum(item["kept_count"] for item in campaigns) or \
            counts["failures"] != expected_failures:
        raise PrerequisiteStop("STOP: the unit-5 chain-check pass/count fields disagree with its campaigns")
    if receipt["pass"] is not True:
        raise PrerequisiteStop("STOP: the bound unit-5 chain check did not pass")
    row_commit = _row_commit(root, r.ROWS[(tier, "test")])
    evidence_commits = {name: _require_before_row(name, root, row_commit) for name in
                        (path, match.group("sums_path"), match.group("report_path"), binding_path)}
    _require_row_before(CHAIN_ROW, root, row_commit)
    return {"status": "committed", "pass": receipt["pass"], "path": path, "sha256": digest,
            "campaigns": len(campaigns), "failed_campaigns": failed,
            "sums_path": match.group("sums_path"), "sums_sha256": match.group("sums_sha256"),
             "report_path": match.group("report_path"), "report_sha256": match.group("report_sha256"),
             "binding_path": binding_path, "binding_sha256": match.group("binding_sha256"),
             "chain_row_commit": _row_commit(root, CHAIN_ROW),
             "evidence_commits": evidence_commits, "test_row_commit": row_commit}


def _proof_file(pin: dict, commit: str, root: Path, what: str) -> bytes:
    r = _release()
    if not isinstance(pin, dict) or set(pin) != {"path", "sha256"} or \
            not isinstance(pin.get("path"), str) or not pin["path"] or \
            not re.fullmatch(HEX, str(pin.get("sha256", ""))):
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof has a malformed {what} pin")
    data = r._committed_at(pin["path"], commit, root)
    if _sha(data) != pin["sha256"]:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof's {what} differs at the release commit")
    return data


def _proof_nested_pins(obj, commit: str, root: Path) -> None:
    if isinstance(obj, dict):
        if set(obj) == {"path", "sha256"}:
            _proof_file(obj, commit, root, "nested evidence")
        for key, value in obj.items():
            if isinstance(key, str) and key.endswith("_path") and key[:-5] + "_sha256" in obj:
                _proof_file({"path": value, "sha256": obj[key[:-5] + "_sha256"]}, commit, root, key[:-5])
            _proof_nested_pins(value, commit, root)
    elif isinstance(obj, list):
        for value in obj:
            _proof_nested_pins(value, commit, root)


def _proof_ancestor(commit: str, ancestor: str, root: Path, what: str) -> None:
    if not re.fullmatch(COMMIT, str(commit)) or not re.fullmatch(COMMIT, str(ancestor)):
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof has a malformed {what} commit")
    try:
        _git("merge-base", "--is-ancestor", commit, ancestor, root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof's {what} has the wrong commit order") from exc


def check_prerequisite_proof(tier: str, row: dict, proof: dict, *, root: Path,
                             release_commit: str) -> dict:
    """Re-check a test receipt's sealed, values-free prerequisite proof at its release commit.

    This never compares against later HEAD code.  The release step produced the proof before writing the receipt;
    readers verify its structure, all cited file hashes and commit order at the receipt's published release commit.
    """
    r = _release()
    if tier not in ("T0", "T1") or row.get("row_id") != r.ROWS[(tier, "test")] or \
            not re.fullmatch(COMMIT, str(release_commit)):
        raise PrerequisiteStop("STOP: the sealed prerequisite proof needs a matching test row and release commit")
    if not isinstance(proof, dict) or set(proof) != {"tier", "gate_sha256", "builder_sha256", "test_row_commit",
                                                     "units", "unit5_chain_check", "a4",
                                                     "g5_code_pin_supersession"} or \
            proof.get("tier") != tier or _no_outcome_fields(proof) is False:
        raise PrerequisiteStop("STOP: the test receipt lacks a valid values-free prerequisite proof")
    authority_commit = proof.get("test_row_commit")
    if not re.fullmatch(COMMIT, str(authority_commit)):
        raise PrerequisiteStop("STOP: the sealed prerequisite proof lacks its test-row commit")
    _proof_ancestor(release_commit, authority_commit, root, "release/test row")
    _proof_ancestor(authority_commit, r._head(root), root, "test row/HEAD")
    _proof_ancestor(authority_commit, r._git("rev-parse", "refs/remotes/origin/main", root=root).decode().strip(),
                    root, "test row/published-main")
    historical_plan = r._committed_at("docs/r1/PLAN.md", authority_commit, root).decode("utf-8")
    historical_author_rows = r.author_rows(historical_plan)
    historical_rows = [d for key, d in historical_author_rows if key == row["row_id"]]
    if len(historical_rows) != 1 or r._sha(historical_rows[0].encode()) != row.get("decision_sha256"):
        raise PrerequisiteStop("STOP: the test receipt's row text differs at its test-row commit")
    if proof.get("gate_sha256") != row.get("gate_sha256") or \
            proof.get("builder_sha256") != row.get("builder_sha256") or \
            r._sha_at(r.GATE_PATH, authority_commit, root) != proof.get("gate_sha256") or \
            r._sha_at(r.BUILDER_PATH, authority_commit, root) != proof.get("builder_sha256"):
        raise PrerequisiteStop("STOP: the sealed prerequisite proof binds different gate/builder code")
    if r._sha_at(POSTFREEZE_PATH, authority_commit, root) != POSTFREEZE_SHA256:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed at the release commit")
    try:
        postfreeze_block = dict(line.split(": ", 1) for line in
                                r._final_block(r._committed_at(POSTFREEZE_PATH, authority_commit, root).decode("utf-8")))
    except (UnicodeError, ValueError, r.ReleaseStop) as exc:
        raise PrerequisiteStop("STOP: the sealed post-freeze amendment cannot be parsed") from exc
    units = proof.get("units")
    if isinstance(units, dict) and set(units) == {"3", "4", "5"}:
        units = {int(key): value for key, value in units.items()}
        proof["units"] = units
    if not isinstance(units, dict) or set(units) != {3, 4, 5}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof does not cover units 3-5")
    for unit, status in units.items():
        if not isinstance(status, dict) or status.get("unit") != unit or status.get("path") != UNIT_PATHS[unit] or \
                status.get("status") not in {"bound", "omitted"}:
            raise PrerequisiteStop(f"STOP: the sealed prerequisite proof has malformed unit {unit}")
        unit_rows = [d for key, d in historical_author_rows if key == UNIT_ROWS[unit]]
        field = {3: "descriptive_rows_sha256", 4: "dispersion_estimate_sha256", 5: "c1_rates_sha256"}[unit]
        if status["status"] == "bound":
            _proof_file({"path": status["path"], "sha256": status.get("sha256")}, authority_commit, root,
                        f"unit {unit}")
            if status.get("binding") == "CONFIRM":
                if len(unit_rows) != 1:
                    raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof lacks its unique CONFIRM row")
                match = re.fullmatch(_unit_pattern(unit), unit_rows[0])
                if match is None or match.group("commit") != status.get("code_commit") or \
                        match.group("sha256") != status.get("sha256") or \
                        match.group("review_path") != status.get("review_path") or \
                        match.group("review_sha256") != status.get("review_sha256"):
                    raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof differs from its CONFIRM row")
                _proof_file({"path": status["path"], "sha256": status["sha256"]}, status["code_commit"], root,
                            f"unit {unit} code")
                _proof_ancestor(status["code_commit"], authority_commit, root, f"unit {unit} code/test row")
            elif status.get("binding") == "A§13":
                if unit_rows or postfreeze_block.get(field) != status.get("sha256"):
                    raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof differs from its A§13 binding")
            else:
                raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof has an unknown binding")
        else:
            if unit_rows or postfreeze_block.get(field) != f"<pending: unit {unit}>":
                raise PrerequisiteStop(f"STOP: the sealed unit {unit} omission differs from its authority rows")
    chain = proof.get("unit5_chain_check")
    if not isinstance(chain, dict) or chain.get("status") not in {"not_required", "committed"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed unit-5 chain status")
    if (units[5]["status"] == "bound") != (chain["status"] == "committed"):
        raise PrerequisiteStop("STOP: the sealed unit-5 chain status disagrees with the unit-5 binding")
    if chain["status"] == "committed":
        if chain.get("pass") is not True or chain.get("unit5_sha256", units[5].get("sha256")) != units[5].get("sha256"):
            raise PrerequisiteStop("STOP: the sealed unit-5 chain check did not pass for the bound code")
        chain_rows = [d for key, d in historical_author_rows if key == CHAIN_ROW]
        if len(chain_rows) != 1:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof lacks its unique authority row")
        match = re.fullmatch(_chain_pattern(), chain_rows[0])
        proof_chain_values = {"path": chain.get("path"), "sha256": chain.get("sha256"),
                              "sums_path": chain.get("sums_path"), "sums_sha256": chain.get("sums_sha256"),
                              "report_path": chain.get("report_path"), "report_sha256": chain.get("report_sha256"),
                              "binding_path": chain.get("binding_path"),
                              "binding_sha256": chain.get("binding_sha256"),
                              "unit5_sha256": units[5]["sha256"]}
        if match is None or any(match.group(key) != value for key, value in proof_chain_values.items()):
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof differs from its authority row")
        data = _proof_file({"path": chain.get("path"), "sha256": chain.get("sha256")}, authority_commit, root,
                           "unit-5 chain receipt")
        from r1.c3.a4_freeze import _strict_json
        try:
            receipt = _strict_json(data.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain receipt is invalid") from exc
        expected_code = {name: r._sha_at(f"r1/c3/{name}.py", authority_commit, root) for name in
                         ("c1_rates", "audit", "dataset", "features", "release", "sweep1_compat", "sweep2_batch",
                          "gate", "arms", "p3_split")}
        if not isinstance(receipt, dict) or receipt.get("schema") != CHAIN_SCHEMA or receipt.get("pass") is not True or \
                receipt.get("mode") != "exact" or receipt.get("label_values_read") is not False or \
                receipt.get("evaluation_values_read") is not False or receipt.get("code_sha256") != units[5]["sha256"] or \
                receipt.get("code_bindings") != expected_code:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain receipt binds stale or different code")
        _proof_ancestor(chain.get("chain_row_commit"), chain.get("test_row_commit"), root, "chain/test row")
        if chain.get("test_row_commit") != authority_commit:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof binds another test-row commit")
        evidence = chain.get("evidence_commits")
        if not isinstance(evidence, dict) or not evidence or any(
                not isinstance(value, str) for value in evidence.values()):
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof lacks evidence commit order")
        for value in evidence.values():
            _proof_ancestor(value, chain["test_row_commit"], root, "chain evidence/test row")
    a4 = proof.get("a4")
    if not isinstance(a4, dict) or a4.get("status") not in {"not_required", "supplementary", "omission"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed A4 status")
    supersession = proof.get("g5_code_pin_supersession")
    if not isinstance(supersession, dict) or supersession.get("status") not in {"not_required", "bound"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed supersession status")
    from r1.c3 import a4_freeze
    row_has_a4 = "a4_disposition_path" in row
    if row_has_a4:
        if a4["status"] not in {"supplementary", "omission"} or a4.get("path") != row.get("a4_disposition_path") or \
                a4.get("sha256") != row.get("a4_disposition_sha256"):
            raise PrerequisiteStop("STOP: the sealed A4 proof disagrees with the test-release row")
        if supersession["status"] != "bound" or \
                supersession.get("path") != row.get("g5_code_pin_supersession_path") or \
                supersession.get("sha256") != row.get("g5_code_pin_supersession_sha256"):
            raise PrerequisiteStop("STOP: the sealed supersession proof disagrees with the test-release row")
        _proof_file({"path": a4["path"], "sha256": a4["sha256"]}, authority_commit, root, "A4 disposition")
        _proof_file({"path": supersession["path"], "sha256": supersession["sha256"]}, authority_commit, root,
                    "G.5 code-pin supersession")
        _proof_file({"path": row.get("a4_amendment_path"), "sha256": row.get("a4_amendment_sha256")},
                    authority_commit, root, "A4 amendment")
        record = a4_freeze.parse_record(r._committed_at(a4["path"], authority_commit, root).decode("utf-8"))
        expected_schema = a4_freeze.SCHEMA if a4["status"] == "supplementary" else a4_freeze.OMISSION_SCHEMA
        if record.get("schema") != expected_schema:
            raise PrerequisiteStop("STOP: the sealed A4 disposition schema disagrees with its proof status")
        confirm_row = a4_freeze.SUPPLEMENTARY_CONFIRM_ROW if a4["status"] == "supplementary" else \
            a4_freeze.OMISSION_CONFIRM_ROW
        required_rows = {a4_freeze.AMENDMENT_ROW, a4_freeze.SUPERSESSION_ROW, confirm_row}
        if not required_rows <= {key for key, _ in historical_author_rows}:
            raise PrerequisiteStop("STOP: the sealed A4 proof lacks its historical authority rows")
    elif a4["status"] != "not_required" or supersession["status"] != "not_required":
        raise PrerequisiteStop("STOP: the sealed A4/supersession proof is present without a test-release binding")
    _proof_nested_pins(proof, authority_commit, root)
    return proof


def check_prerequisites(tier: str, row: dict, *, root=None) -> dict:
    """Verify every pre-test-release condition before any protected input is read."""
    if tier not in ("T0", "T1") or row.get("row_id") != _release().ROWS[(tier, "test")]:
        raise PrerequisiteStop("STOP: release prerequisites need the matching test-release row")
    r = _release()
    root = Path(root or r.REPO)
    from r1.c3 import analysis_guard
    analysis_guard.require_d8_confirmation()
    gate_sha = _sha(r._committed(r.GATE_PATH, root))
    builder_sha = _sha(r._committed(r.BUILDER_PATH, root))
    if row.get("gate_sha256") != gate_sha or row.get("builder_sha256") != builder_sha:
        raise PrerequisiteStop("STOP: the test-release row does not bind the current gate and builder")
    units = {unit: _unit_status(unit, root, tier) for unit in UNIT_PATHS}
    chain = _chain_status(units[5], root, tier)
    a4_status = {"status": "not_required"}
    if "a4_disposition_path" in row:
        from r1.c3 import a4_freeze
        checked = a4_freeze.check_disposition(row["a4_disposition_path"], row["a4_disposition_sha256"],
                                              root=root, verify_artifacts=False, allow_test_release_row=True)
        publication = a4_freeze.check_publication(row["a4_disposition_path"], row["a4_disposition_sha256"],
                                                  checked["kind"], root=root)
        a4_status = {"status": checked["kind"], "path": checked["path"], "sha256": checked["sha256"],
                     "publication": publication, "preselect": checked.get("preselect")}
    elif a4_freeze_staged(root):
        raise PrerequisiteStop("STOP: R1-A4-STAGED-FREEZE requires an A4 supplementary record or signed omission")
    supersession = {"status": "not_required"}
    if a4_freeze_staged(root):
        from r1.c3 import a4_freeze
        checked_supersession = a4_freeze.check_supersession(root)
        supersession = {"status": "bound", "path": checked_supersession["path"],
                        "sha256": checked_supersession["sha256"]}
    from r1.c3 import release_checks
    cited = [row["arms_frozen_path"]]
    cited += [u["path"] for u in units.values() if u["status"] == "bound"]
    cited += [u["review_path"] for u in units.values() if u["status"] == "bound" and "review_path" in u]
    if chain["status"] == "committed":
        cited += [chain["path"], chain["sums_path"], chain["report_path"], chain["binding_path"]]
    if "a4_disposition_path" in row:
        cited += [row["a4_disposition_path"], row["a4_amendment_path"]]
        if a4_status.get("preselect"):
            cited.append(a4_status["preselect"]["path"])
        publication = a4_status.get("publication") or {}
        cited += [publication[key] for key in ("host_check_path", "review_path") if key in publication]
    if supersession["status"] == "bound":
        cited.append(supersession["path"])
    r._published_clean(release_checks, sorted(set(cited)))
    return {"tier": tier, "gate_sha256": gate_sha, "builder_sha256": builder_sha,
            "test_row_commit": _row_commit(root, r.ROWS[(tier, "test")]),
            "units": units, "unit5_chain_check": chain, "a4": a4_status,
            "g5_code_pin_supersession": supersession}


def a4_freeze_staged(root=None) -> bool:
    from r1.c3 import a4_freeze
    return a4_freeze.staged_freeze_required(root)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Check C3 test-release prerequisites without opening partitions")
    ap.add_argument("--tier", required=True, choices=("T0", "T1"))
    ap.add_argument("--stage", required=True, choices=("test",))
    ap.add_argument("--repo-root", default=str(_release().REPO))
    a = ap.parse_args(argv)
    r = _release()
    from r1.c3 import analysis_guard
    old_repo, old_guard_repo = r.REPO, analysis_guard.REPO
    r.REPO = Path(a.repo_root)
    analysis_guard.REPO = r.REPO
    try:
        row = r.release_row(a.tier, a.stage, writing=True, root=r.REPO)
        result = check_prerequisites(a.tier, row, root=r.REPO)
    finally:
        r.REPO, analysis_guard.REPO = old_repo, old_guard_repo
    print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
