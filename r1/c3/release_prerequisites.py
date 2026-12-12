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

from r1.c3 import a4_contract as C, p3_split

UNIT_PATHS = {3: "r1/c3/descriptive_rows.py", 4: "r1/c3/dispersion_estimate.py", 5: "r1/c3/c1_rates.py"}
UNIT_ROWS = {3: "R1-POSTFREEZE-UNIT3-CONFIRM", 4: "R1-POSTFREEZE-UNIT4-CONFIRM",
             5: "R1-POSTFREEZE-C1-UNIT5-CONFIRM"}
CHAIN_ROW = "R1-POSTFREEZE-C1-UNIT5-CONFIRM"
CHAIN_SCHEMA = "r1_c3_c1_chain_check/v1"
POSTFREEZE_PATH = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
POSTFREEZE_SHA256 = "ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51"
HEX = r"[0-9a-f]{64}"
COMMIT = r"[0-9a-f]{40}"
REVIEW_PATH = r"docs/r1/reviews/[A-Za-z0-9_./-]+\.md"
RECEIPT_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+\.json"
REPORT_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+\.(?:md|json)"
SUMS_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+/SHA256SUMS"
CHAIN_CODE_NAMES = ("c1_rates", "audit", "dataset", "features", "release", "sweep1_compat", "sweep2_batch",
                    "gate", "arms", "p3_split")
CHAIN_RECEIPT_KEYS = {"schema", "pass", "mode", "label_values_read", "evaluation_values_read", "code_sha256",
                      "amendment_sha256", "code_bindings", "input_bindings", "campaigns", "counts"}
CHAIN_CAMPAIGN_KEYS = {"campaign_id", "proposal_count", "kept_count", "status", "failures"}
CHAIN_COUNT_KEYS = {"campaigns", "proposals", "kept_proposals", "kept_duplicates", "kept_noops", "other_decisions",
                    "campaigns_passed", "campaigns_failed", "failures"}
C1_FAILURE_CODES = ("missing_incumbent_hash", "pre_keep_incumbent_mismatch",
                    "first_keep_incumbent_mismatch", "kept_incumbent_hash_mismatch",
                    "kept_current_best_mismatch", "kept_delta_identity_mismatch", "kept_outside_audited")
UNIT_OMITTED_KEYS = {"unit", "status", "path", "reason"}
UNIT_CONFIRM_KEYS = {"unit", "status", "path", "code_commit", "sha256", "review_path", "review_sha256", "binding"}
UNIT_A13_KEYS = {"unit", "status", "path", "sha256", "binding"}
CHAIN_NOT_REQUIRED_KEYS = {"status", "reason"}
CHAIN_COMMITTED_KEYS = {"status", "pass", "path", "sha256", "unit5_sha256", "campaigns", "failed_campaigns",
                        "sums_path", "sums_sha256", "report_path", "report_sha256", "binding_path",
                        "binding_sha256", "chain_row_commit", "evidence_commits", "test_row_commit"}
A4_NOT_REQUIRED_KEYS = {"status"}
A4_OMISSION_KEYS = {"status", "path", "sha256", "publication"}
A4_SUPPLEMENTARY_KEYS = {"status", "path", "sha256", "publication", "preselect"}
A4_PUBLICATION_OMISSION_KEYS = {"status", "review_path"}
A4_PUBLICATION_SUPPLEMENTARY_KEYS = {"status", "host_check_path", "review_path", "implementation_commit"}
SUPERSESSION_NOT_REQUIRED_KEYS = {"status"}
SUPERSESSION_BOUND_KEYS = {"status", "path", "sha256"}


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


def c1_unit5_row_text(*, sha256: str, unit_commit: str, chain_commit: str, review_path: str,
                      index_review_path: str, dataset_sha256: str,
                      sweep2_release_commit: str, release_sha256: str, receipt_path: str,
                      receipt_sha256: str, campaigns: int = 576) -> str:
    """The signed C1 unit-5 CONFIRM row, including its embedded chain-check binding."""
    return (f"Post-freeze amendment unit 5 `{UNIT_PATHS[5]}`, sha256 `{sha256}` "
            f"(unit branch `local-20261210-02-c1-unit5` @ `{unit_commit}`; "
            f"chain checkout `c1-chain-checkout-20261210` @ `{chain_commit}`), "
            f"is bound under A§12 item 22 of `{POSTFREEZE_PATH.removeprefix('docs/r1/')}` "
            f"(sha256 `{POSTFREEZE_SHA256}`) as the code of C1 (A§7, A§8 unit 5), reviewed `{review_path}` "
            f"(addendum 2, accepted with conditions) and `{Path(index_review_path).name}` (accepted). "
            f"Its label-free chain check (exact equality) ran before signing as A§7.4 (3) requires, "
            f"from that checkout, whose `r1/c3/dataset.py` (sha256 `{dataset_sha256}`) and "
            f"`r1/c3/features.py` are byte-identical to the sweep-2 "
            f"release-code commit `{sweep2_release_commit}` (A§7.4 (4)) and whose `r1/c3/release.py` "
            f"has sha256 `{release_sha256}`, through `r1/scripts/c1_chain_check_run.py`, which checks "
            f"the A§7.1 table and receipt sha256s first: PASS, {campaigns}/{campaigns} campaigns, "
            f"receipt `{receipt_path}` (sha256 `{receipt_sha256}`; campaign ids, counts and hashes only). "
            f"The full C1 is computed once after the T0 test release row from the same code bytes and "
            f"the same sweep-1 index/classification paths; the partial mode runs only if the submission "
            f"version is assembled without that row (R1-STEP-ORDER (2)(d)). Units 3 and 4 are not bound "
            f"and are listed as omissions under A§12 item 22.")


def _c1_row_pattern():
    path = re.escape(UNIT_PATHS[5])
    review = r"(?:docs/r1/reviews/)?[A-Za-z0-9_./-]+\.md"
    postfreeze = re.escape(POSTFREEZE_PATH.removeprefix("docs/r1/"))
    return (rf"Post-freeze amendment unit 5 `{path}`, sha256 `(?P<sha256>{HEX})` "
            rf"\(unit branch `[^`]+` @ `(?P<unit_commit>{COMMIT})`; "
            rf"chain checkout `[^`]+` @ `(?P<chain_commit>{COMMIT})`\), "
            rf"is bound under A§12 item 22 of `(?:docs/r1/)?{postfreeze}` "
            rf"\(sha256 `{POSTFREEZE_SHA256}`\) as the code of C1 \(A§7, A§8 unit 5\), "
            rf"reviewed `(?P<review_path>{review})` \(addendum 2, accepted with conditions\) and "
            rf"`(?P<index_review_path>{review})` \(accepted\)\. "
            rf"Its label-free chain check \(exact equality\) ran before signing as A§7\.4 \(3\) requires, "
            rf"from that checkout, whose `r1/c3/dataset\.py` \(sha256 `(?P<dataset_sha256>{HEX})`\) and "
            rf"`r1/c3/features\.py` are byte-identical to the "
            rf"sweep-2 release-code commit `(?P<sweep2_release_commit>{COMMIT})` \(A§7\.4 \(4\)\) and "
            rf"whose `r1/c3/release\.py` has sha256 `(?P<release_sha256>{HEX})`, through "
            rf"`r1/scripts/c1_chain_check_run\.py`, which checks the A§7\.1 table and receipt sha256s "
            rf"first: PASS, (?P<campaigns>\d+)/(?P=campaigns) campaigns, receipt "
            rf"`(?P<receipt_path>{RECEIPT_PATH})` \(sha256 `(?P<receipt_sha256>{HEX})`; "
            rf"campaign ids, counts and hashes only\)\..+")


def _c1_row_match(decision: str):
    match = re.fullmatch(_c1_row_pattern(), decision)
    if match is None:
        raise PrerequisiteStop("STOP: R1-POSTFREEZE-C1-UNIT5-CONFIRM is malformed")
    return match


def _full_review_path(path: str) -> str:
    return path if path.startswith("docs/r1/reviews/") else f"docs/r1/reviews/{path}"


def _release():
    from r1.c3 import release
    return release


def _sha(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


def _git(*args, root):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)


def _row_commit(root: Path, row_id: str) -> str:
    plan = _release()._committed("docs/r1/PLAN.md", root).decode("utf-8")
    rows = [decision for key, decision in _release().author_rows(plan) if key == row_id]
    if len(rows) != 1:
        raise PrerequisiteStop(f"STOP: cannot locate one canonical {row_id} row in committed PLAN")
    try:
        commits = _git("rev-list", "HEAD", "--", "docs/r1/PLAN.md", root=root).decode().splitlines()
        candidate = None
        for commit in commits:
            historical = _git("show", f"{commit}:docs/r1/PLAN.md", root=root).decode("utf-8")
            present = [decision for key, decision in _release().author_rows(historical) if key == row_id] == rows
            if present:
                candidate = commit
            elif candidate is not None:
                break
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop("STOP: cannot establish the canonical authority-row commit") from exc
    if candidate is None:
        raise PrerequisiteStop(f"STOP: cannot establish the canonical {row_id} commit")
    return candidate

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


def _accepted_review_file(path: str, root: Path) -> bytes:
    r = _release()
    data = r._committed(path, root)
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise PrerequisiteStop(f"STOP: independent review {path} is not UTF-8") from exc
    verdicts = [line.strip() for line in text.splitlines() if line.strip().startswith("FINAL VERDICT:")]
    if not verdicts or not verdicts[-1].startswith("FINAL VERDICT: ACCEPTED"):
        raise PrerequisiteStop(f"STOP: independent review {path} is not finally accepted")
    try:
        if _git("show", f"refs/remotes/origin/main:{path}", root=root) != data:
            raise PrerequisiteStop(f"STOP: independent review {path} is not published")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: independent review {path} is unpublished") from exc
    return data


def _published_chain_commit(chain_commit: str, root: Path) -> None:
    ref = "refs/remotes/origin/c1-chain-checkout-20261210"
    try:
        published = _git("rev-parse", ref, root=root).decode().strip()
        _git("cat-file", "-e", f"{chain_commit}^{{commit}}", root=root)
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop("STOP: the signed C1 chain checkout is not published") from exc
    if published != chain_commit:
        raise PrerequisiteStop("STOP: the signed C1 chain checkout differs from its published branch")


def _c1_unit5_status(root: Path, tier: str) -> dict:
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    rows = [decision for key, decision in r.author_rows(plan) if key == UNIT_ROWS[5]]
    if _sha(r._committed(POSTFREEZE_PATH, root)) != POSTFREEZE_SHA256:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed")
    try:
        block = dict(line.split(": ", 1) for line in r._final_block(r._committed(POSTFREEZE_PATH, root).decode("utf-8")))
    except (UnicodeError, ValueError, r.ReleaseStop) as exc:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment cannot be parsed") from exc
    if not rows:
        if block.get("c1_rates_sha256") == "<pending: unit 5>":
            return {"unit": 5, "status": "omitted", "path": UNIT_PATHS[5],
                    "reason": "A§12 item 22 omission; no C1 CONFIRM row"}
        raise PrerequisiteStop("STOP: unit 5 has an A§13 binding but no C1 CONFIRM row")
    if len(rows) != 1 or block.get("c1_rates_sha256") != "<pending: unit 5>":
        raise PrerequisiteStop(f"STOP: {UNIT_ROWS[5]} is ambiguous with the A§13 unit-5 field")
    match = _c1_row_match(rows[0])
    test_row_commit = _row_commit(root, r.ROWS[(tier, "test")])
    unit_commit = match.group("unit_commit")
    chain_commit = match.group("chain_commit")
    sweep2_commit = match.group("sweep2_release_commit")
    for commit, label in ((unit_commit, "unit-5 code"), (sweep2_commit, "sweep-2 release code")):
        try:
            _git("merge-base", "--is-ancestor", commit, "HEAD", root=root)
            _git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main", root=root)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise PrerequisiteStop(f"STOP: {label} commit is not published") from exc
    _published_chain_commit(chain_commit, root)
    path, digest = UNIT_PATHS[5], match.group("sha256")
    try:
        if _sha(r._committed_at(path, unit_commit, root)) != digest or _sha(r._committed(path, root)) != digest:
            raise PrerequisiteStop("STOP: unit 5 differs from its signed CONFIRM row")
        for code_path, expected in (("r1/c3/dataset.py", match.group("dataset_sha256")),
                                    ("r1/c3/release.py", match.group("release_sha256"))):
            if _sha(r._committed_at(code_path, chain_commit, root)) != expected:
                raise PrerequisiteStop(f"STOP: the C1 chain checkout does not bind {code_path}")
        if _sha(r._committed_at("r1/c3/dataset.py", sweep2_commit, root)) != match.group("dataset_sha256") or \
                _sha(r._committed_at("r1/c3/features.py", chain_commit, root)) != \
                _sha(r._committed_at("r1/c3/features.py", sweep2_commit, root)):
            raise PrerequisiteStop("STOP: the C1 chain checkout does not bind the sweep-2 dataset/features bytes")
    except (OSError, subprocess.CalledProcessError, r.ReleaseStop) as exc:
        raise PrerequisiteStop(f"STOP: the C1 CONFIRM code bindings are unavailable: {exc}") from exc
    reviews = {}
    for key in ("review_path", "index_review_path"):
        review_path = _full_review_path(match.group(key))
        data = _accepted_review_file(review_path, root)
        reviews[key] = {"path": review_path, "sha256": _sha(data)}
        _require_before_row(review_path, root, test_row_commit)
    receipt_path, receipt_sha = match.group("receipt_path"), match.group("receipt_sha256")
    receipt = r._committed(receipt_path, root)
    if _sha(receipt) != receipt_sha:
        raise PrerequisiteStop("STOP: the C1 chain-check receipt differs from its CONFIRM row")
    try:
        if _git("show", f"refs/remotes/origin/main:{receipt_path}", root=root) != receipt:
            raise PrerequisiteStop("STOP: the C1 chain-check receipt is not published")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop("STOP: the C1 chain-check receipt is unpublished") from exc
    _require_before_row(path, root, test_row_commit)
    _require_before_row(receipt_path, root, test_row_commit)
    _require_row_before(UNIT_ROWS[5], root, test_row_commit)
    return {"unit": 5, "status": "bound", "path": path, "code_commit": unit_commit,
            "sha256": digest, "review_path": reviews["index_review_path"]["path"],
            "review_sha256": reviews["index_review_path"]["sha256"], "binding": "C1_CONFIRM"}


def _unit_status(unit: int, root: Path, tier: str) -> dict:
    if unit == 5:
        return _c1_unit5_status(root, tier)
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


def _valid_chain_input_bindings(obj) -> bool:
    if not isinstance(obj, dict) or set(obj) != {"binding_sha256", "sweep1", "sweep2"} or \
            not re.fullmatch(HEX, str(obj.get("binding_sha256", ""))):
        return False
    sweep1_keys = {"classification_paths", "classification_sha256", "ledger_git_bindings", "ledgers",
                   "sweep_index_paths", "sweep_index_sha256", "table_build_sha256",
                   "table_configs_sha256", "table_proposals_sha256"}
    sweep2_keys = {"ledgers", "sweep_index_sha256", "table_build_sha256", "table_configs_sha256",
                   "table_proposals_sha256", "traindev_receipt_sha256"}
    for source, keys in (("sweep1", sweep1_keys), ("sweep2", sweep2_keys)):
        row = obj.get(source)
        if not isinstance(row, dict) or set(row) != keys:
            return False
        for key, value in row.items():
            if key in {"ledgers", "ledger_git_bindings"}:
                if not isinstance(value, dict) or len(value) != 288 or \
                        any(not isinstance(name, str) or not name for name in value):
                    return False
            elif key in {"classification_paths", "sweep_index_paths"}:
                if not isinstance(value, dict) or set(value) != {"pinned", "supplied"} or \
                        any(not isinstance(item, str) or not item for item in value.values()):
                    return False
            elif not re.fullmatch(HEX, str(value)):
                return False
        if any(not re.fullmatch(HEX, str(value)) for value in row["ledgers"].values()):
            return False
        if source == "sweep1":
            git = row["ledger_git_bindings"]
            if set(git) != set(row["ledgers"]):
                return False
            for pin in git.values():
                if not isinstance(pin, dict) or set(pin) != {"blob_sha1", "commit", "sha256"} or \
                        not re.fullmatch(r"[0-9a-f]{40}", str(pin.get("blob_sha1", ""))) or \
                        not re.fullmatch(COMMIT, str(pin.get("commit", ""))) or \
                        not re.fullmatch(HEX, str(pin.get("sha256", ""))):
                    return False
    return True


def _no_outcome_fields(obj) -> bool:
    if isinstance(obj, dict):
        forbidden = {"delta_label", "delta_true", "delta_evaluation", "metric", "value", "label", "evaluation"}
        return not (forbidden & set(obj)) and all(_no_outcome_fields(v) for v in obj.values())
    if isinstance(obj, list):
        return all(_no_outcome_fields(v) for v in obj)
    return True


def _chain_code_at(commit: str, root: Path) -> dict:
    r = _release()
    return {name: r._sha_at(f"r1/c3/{name}.py", commit, root) for name in CHAIN_CODE_NAMES}


def _chain_code_bindings(receipt: dict, *, execution_commit: str, authority_commit: str,
                         chain_commit: str, unit5_sha256: str, root: Path) -> dict:
    """Bind the receipt to its signed side branch and freeze dependencies after the test row.

    The signed C1 row deliberately uses a separate chain checkout.  Its dataset,
    audit and release bytes may predate unrelated main-line changes, so the
    receipt is compared with that checkout rather than with execution-head
    bytes.  The ten dependency files must still be unchanged between the test
    row and execution, and execution must carry the signed unit-5 bytes.
    """
    expected = _chain_code_at(execution_commit, root)
    historical = _chain_code_at(authority_commit, root)
    signed_chain = _chain_code_at(chain_commit, root)
    bindings = receipt.get("code_bindings") if isinstance(receipt, dict) else None
    if not isinstance(bindings, dict):
        raise PrerequisiteStop("STOP: the unit-5 chain receipt has malformed dependency bindings")
    if bindings != signed_chain:
        raise PrerequisiteStop("STOP: the unit-5 chain receipt does not bind the signed chain checkout code map")
    for name in CHAIN_CODE_NAMES:
        if expected[name] != historical[name]:
            raise PrerequisiteStop(f"STOP: unit-5 chain dependency {name} changed after the test row")
    if expected["c1_rates"] != unit5_sha256:
        raise PrerequisiteStop("STOP: unit-5 execution head differs from the signed C1 code hash")
    return bindings


def _validate_chain_receipt(receipt, *, unit5_sha256: str, expected_code: dict,
                            binding_sha256: str) -> int:
    """Validate the values-free machine receipt; failed campaigns are evidence, not a STOP."""
    from r1.c3 import a4_freeze
    if not isinstance(receipt, dict) or set(receipt) != CHAIN_RECEIPT_KEYS or \
            receipt.get("schema") != CHAIN_SCHEMA or not isinstance(receipt.get("pass"), bool) or \
            receipt.get("mode") != "exact" or receipt.get("label_values_read") is not False or \
            receipt.get("evaluation_values_read") is not False or receipt.get("code_sha256") != unit5_sha256 or \
            receipt.get("amendment_sha256") != POSTFREEZE_SHA256 or \
            receipt.get("code_bindings") != expected_code or _no_outcome_fields(receipt) is False:
        raise PrerequisiteStop("STOP: the unit-5 chain receipt is not an exact values-free receipt for the bound code")
    try:
        a4_freeze._reject_development(receipt)
    except a4_freeze.A4FreezeError as exc:
        raise PrerequisiteStop(f"STOP: the unit-5 chain receipt is invalid: {exc}") from exc
    inputs = receipt.get("input_bindings")
    if not _valid_chain_input_bindings(inputs) or inputs.get("binding_sha256") != binding_sha256:
        raise PrerequisiteStop("STOP: the unit-5 chain input binding is malformed or differs")
    campaigns = receipt.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise PrerequisiteStop("STOP: the unit-5 chain receipt has no campaigns")
    for item in campaigns:
        if not isinstance(item, dict) or set(item) != CHAIN_CAMPAIGN_KEYS or \
                not isinstance(item.get("campaign_id"), str) or not item["campaign_id"] or \
                any(isinstance(item.get(key), bool) or not isinstance(item.get(key), int) or item[key] < 0
                    for key in ("proposal_count", "kept_count")) or item["kept_count"] > item["proposal_count"] or \
                item.get("status") not in {"pass", "fail"} or not isinstance(item.get("failures"), list) or \
                any(not isinstance(code, str) or not code for code in item["failures"]) or \
                len(set(item["failures"])) != len(item["failures"]) or \
                (item["status"] == "pass") != (not item["failures"]):
            raise PrerequisiteStop("STOP: a unit-5 chain-check campaign has an invalid schema/status")
    if len({item["campaign_id"] for item in campaigns}) != len(campaigns):
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt repeats a campaign id")
    counts = receipt.get("counts")
    if not isinstance(counts, dict) or set(counts) != CHAIN_COUNT_KEYS or \
            any(isinstance(value, bool) or not isinstance(value, int) or value < 0
                for key, value in counts.items() if key != "failures") or \
            not isinstance(counts.get("failures"), dict) or any(
                not isinstance(code, str) or not code or isinstance(value, bool) or
                not isinstance(value, int) or value < 0 for code, value in counts["failures"].items()):
        raise PrerequisiteStop("STOP: the unit-5 chain-check counts have an invalid schema")
    failed = sum(item["status"] == "fail" for item in campaigns)
    expected_failures = {code: 0 for code in C1_FAILURE_CODES}
    for item in campaigns:
        for code in item["failures"]:
            if code not in expected_failures:
                raise PrerequisiteStop("STOP: a unit-5 chain-check campaign names an unknown failure code")
            expected_failures[code] += 1
    if receipt["pass"] is not (failed == 0) or counts["campaigns"] != len(campaigns) or \
            counts["campaigns_passed"] != len(campaigns) - failed or counts["campaigns_failed"] != failed or \
            counts["proposals"] != sum(item["proposal_count"] for item in campaigns) or \
            counts["kept_proposals"] != sum(item["kept_count"] for item in campaigns) or \
            counts["failures"] != expected_failures:
        raise PrerequisiteStop("STOP: the unit-5 chain-check pass/count fields disagree with its campaigns")
    return failed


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
    match = _c1_row_match(rows[0])
    if match.group("sha256") != unit5["sha256"]:
        raise PrerequisiteStop("STOP: the C1 CONFIRM row binds another unit-5 code hash")
    path, digest = match.group("receipt_path"), match.group("receipt_sha256")
    sums_path = str(Path(path).parent / "SHA256SUMS")
    report_path = str(Path(path).parent.parent / "RUN_RECORD.md")
    binding_path = str(Path(path).parent.parent / "binding-r9.json")
    data = r._committed(path, root)
    if _sha(data) != digest:
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt differs from its CONFIRM row")
    try:
        if _git("show", f"refs/remotes/origin/main:{path}", root=root) != data:
            raise PrerequisiteStop("STOP: the unit-5 chain-check receipt is not published")
        if _sha(r._committed(POSTFREEZE_PATH, root)) != POSTFREEZE_SHA256:
            raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed")
        companion_hashes = {}
        for companion in (sums_path, report_path, binding_path):
            cited = r._committed(companion, root)
            companion_hashes[companion] = _sha(cited)
            if _git("show", f"refs/remotes/origin/main:{companion}", root=root) != cited:
                raise PrerequisiteStop("STOP: a unit-5 chain-check companion is missing, changed or unpublished")
        sums = r._committed(sums_path, root).decode("utf-8")
        if not any(line.split()[:1] == [digest] and line.split()[1:2] in ([Path(path).name], ["*" + Path(path).name])
                   for line in sums.splitlines() if line.strip()):
            raise PrerequisiteStop("STOP: SHA256SUMS does not bind the chain-check receipt")
        from r1.c3.a4_freeze import _strict_json
        receipt = _strict_json(data.decode("utf-8"))
    except (OSError, subprocess.CalledProcessError, UnicodeError, ValueError) as exc:
        raise PrerequisiteStop("STOP: the unit-5 chain-check receipt or companion is unavailable or invalid") from exc
    binding_data = r._committed(binding_path, root)
    binding_sha256 = _sha(binding_data)
    if not isinstance(receipt, dict) or receipt.get("input_bindings", {}).get("binding_sha256") != binding_sha256:
        raise PrerequisiteStop("STOP: the unit-5 chain-check input binding is missing or differs")
    if receipt.get("code_bindings") != _chain_code_at(match.group("chain_commit"), root):
        raise PrerequisiteStop("STOP: the unit-5 chain receipt does not bind the signed chain checkout code map")
    row_commit = _row_commit(root, r.ROWS[(tier, "test")])
    expected_code = _chain_code_bindings(receipt, execution_commit=r._head(root), authority_commit=row_commit,
                                         chain_commit=match.group("chain_commit"),
                                         unit5_sha256=unit5["sha256"], root=root)
    failed = _validate_chain_receipt(receipt, unit5_sha256=unit5["sha256"], expected_code=expected_code,
                                     binding_sha256=binding_sha256)
    campaigns = receipt["campaigns"]
    if len(campaigns) != int(match.group("campaigns")):
        raise PrerequisiteStop("STOP: the C1 CONFIRM row and chain receipt disagree on campaign count")
    evidence_commits = {name: _require_before_row(name, root, row_commit) for name in
                        (path, sums_path, report_path, binding_path)}
    _require_row_before(CHAIN_ROW, root, row_commit)
    return {"status": "committed", "pass": receipt["pass"], "path": path, "sha256": digest,
            "unit5_sha256": unit5["sha256"],
            "campaigns": len(campaigns), "failed_campaigns": failed,
            "sums_path": sums_path, "sums_sha256": companion_hashes[sums_path],
            "report_path": report_path, "report_sha256": companion_hashes[report_path],
            "binding_path": binding_path, "binding_sha256": binding_sha256,
            "chain_row_commit": _row_commit(root, CHAIN_ROW),
            "evidence_commits": evidence_commits, "test_row_commit": row_commit}


def _proof_file(pin: dict, commit: str, root: Path, what: str) -> bytes:
    r = _release()
    if not isinstance(pin, dict) or set(pin) != {"path", "sha256"} or \
            not isinstance(pin.get("path"), str) or not pin["path"] or \
            not re.fullmatch(HEX, str(pin.get("sha256", ""))):
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof has a malformed {what} pin")
    try:
        data = r._committed_at(pin["path"], commit, root)
    except r.ReleaseStop as exc:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof's {what} is unavailable: {exc}") from exc
    if _sha(data) != pin["sha256"]:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof's {what} differs at the historical commit")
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


def _proof_decision(rows: list[tuple[str, str]], row_id: str) -> str:
    values = [decision for key, decision in rows if key == row_id]
    if len(values) != 1:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof lacks a unique {row_id} row")
    return values[0]


def _proof_file_before_row(path: str, row_commit: str, root: Path, what: str) -> str:
    try:
        commit = _git("log", "-1", "--format=%H", row_commit, "--", path, root=root).decode().strip()
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop(f"STOP: the sealed {what} has no committed history") from exc
    _proof_ancestor(commit, row_commit, root, f"{what}/test row", strict=True)
    return commit


def _proof_ancestor(commit: str, ancestor: str, root: Path, what: str, *, strict: bool = False) -> None:
    if not re.fullmatch(COMMIT, str(commit)) or not re.fullmatch(COMMIT, str(ancestor)) or \
            (strict and commit == ancestor):
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof has a malformed {what} commit")
    try:
        _git("merge-base", "--is-ancestor", commit, ancestor, root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop(f"STOP: the sealed prerequisite proof's {what} has the wrong commit order") from exc


def _proof_row_commit(plan: str, rows: list[tuple[str, str]], row_id: str, authority_commit: str,
                      root: Path) -> str:
    """Find the introduction of the current contiguous canonical authority-row run."""
    decision = _proof_decision(rows, row_id)
    try:
        commits = _git("rev-list", authority_commit, "--", "docs/r1/PLAN.md", root=root).decode().splitlines()
        candidate = None
        for commit in commits:
            historical = _git("show", f"{commit}:docs/r1/PLAN.md", root=root).decode("utf-8")
            present = [value for key, value in _release().author_rows(historical) if key == row_id] == [decision]
            if present:
                candidate = commit
            elif candidate is not None:
                break
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop("STOP: cannot establish the historical {row_id} commit order") from exc
    if candidate is None:
        raise PrerequisiteStop(f"STOP: cannot establish the historical {row_id} commit")
    _proof_ancestor(candidate, authority_commit, root, f"{row_id}/test row", strict=True)
    return candidate

def _proof_supersession(row: dict, proof: dict, plan: str, rows: list[tuple[str, str]], authority_commit: str,
                        root: Path, published_commit: str) -> dict:
    """Validate the signed supersession entirely at the historical authority commit."""
    from r1.c3 import a4_freeze as af
    r = _release()
    info = proof.get("g5_code_pin_supersession")
    if not isinstance(info, dict) or info.get("status") != "bound" or \
            info.get("path") != row.get("g5_code_pin_supersession_path") or \
            info.get("sha256") != row.get("g5_code_pin_supersession_sha256"):
        raise PrerequisiteStop("STOP: the sealed supersession proof disagrees with the test-release row")
    decision = _proof_decision(rows, af.SUPERSESSION_ROW)
    if decision != af.supersession_row_text(info["path"], info["sha256"], row["release_commit"]):
        raise PrerequisiteStop("STOP: the sealed A4 supersession authority row differs from the test row")
    match = re.fullmatch(af._supersession_pattern(), decision)
    if match is None or match.group("path") != info["path"] or match.group("sha256") != info["sha256"] or \
            match.group("commit") != row.get("release_commit"):
        raise PrerequisiteStop("STOP: the sealed A4 supersession authority row differs from the test row")
    supersession_row_commit = _proof_row_commit(plan, rows, af.SUPERSESSION_ROW, authority_commit, root)
    data = _proof_file({"path": info["path"], "sha256": info["sha256"]}, authority_commit, root,
                       "G.5 code-pin supersession")
    try:
        text = data.decode("utf-8")
        if "**Unsigned.**" in text or "approved: false" in text:
            raise af.A4FreezeError("G.5 code-pin supersession is not signed")
        fields = af._key_value_block(text, "G.5 code-pin supersession")
        pin_paths = dict(r.G5_TAILS_CODE_PINS)
        pin_paths.update(a4_contract_sha256=af.A4_CONTRACT_PATH,
                         a4_supplementary_sha256=af.A4_FREEZE_PATH,
                         release_prerequisites_sha256=af.RELEASE_PREREQUISITES_PATH)
        if set(fields) != af.SUPERSESSION_BASE_KEYS | set(pin_paths):
            raise af.A4FreezeError("G.5 code-pin supersession keys differ from the signed effective pin set")
        original_raw = r._committed_at(r.G5_TAILS_AMENDMENT_PATH, authority_commit, root)
        original_fields = af._key_value_block(original_raw.decode("utf-8"), "G.5 tail-law amendment")
        original_release = original_fields.get("release_sha256")
        if not re.fullmatch(HEX, str(original_release)):
            raise af.A4FreezeError("the original G.5 tail-law amendment lacks its release.py pin")
        if fields["frozen"] != "true" or fields["base_preregistration_sha256"] != row.get("prereg_sha256") or \
                fields["base_preregistration_sha256"] != r._sha_at(r.PREREG_PATH, authority_commit, root) or \
                fields["original_amendment_sha256"] != _sha(original_raw) or \
                fields["implementation_commit"] != row["release_commit"] or \
                not isinstance(fields["signed_by"], str) or not fields["signed_by"] or \
                fields["signed_by"].startswith("<") or not re.fullmatch(af.UTC, fields["frozen_utc"]):
            raise af.A4FreezeError("G.5 code-pin supersession lacks ordered signed bindings")
        af._utc(fields["frozen_utc"])
    except (af.A4FreezeError, UnicodeError, ValueError, KeyError, TypeError, r.ReleaseStop) as exc:
        raise PrerequisiteStop(f"STOP: the historical G.5 code-pin supersession is invalid: {exc}") from exc
    _proof_row_commit(plan, rows, r.G5_TAILS_AMENDMENT_ROW, authority_commit, root)
    supersession_file_commit = _proof_file_before_row(info["path"], authority_commit, root,
                                                       "G.5 code-pin supersession")
    implementation = fields["implementation_commit"]
    review = fields["code_review_commit"]
    _proof_ancestor(implementation, supersession_row_commit, root, "supersession implementation/row")
    try:
        af.verify_code_review_commits(root, implementation, review, before_commit=authority_commit)
    except af.A4FreezeError as exc:
        raise PrerequisiteStop(f"STOP: the historical supersession review commit is invalid: {exc}") from exc
    _proof_ancestor(implementation, published_commit, root, "supersession implementation/published-main")
    _proof_ancestor(review, published_commit, root, "supersession review/published-main")
    for key, code_path in pin_paths.items():
        try:
            declared = r._committed_at(code_path, implementation, root)
            effective = r._committed_at(code_path, authority_commit, root)
        except r.ReleaseStop as exc:
            raise PrerequisiteStop(f"STOP: the historical supersession lacks {code_path}") from exc
        if not re.fullmatch(HEX, fields[key]) or _sha(declared) != fields[key] or _sha(effective) != fields[key]:
            raise PrerequisiteStop(f"STOP: the historical supersession does not bind {code_path}")
    return {**fields, "original_release_sha256": original_release,
            "_file_commit": supersession_file_commit, "_row_commit": supersession_row_commit}


def check_prerequisite_proof(tier: str, row: dict, proof: dict, *, root: Path,
                             release_commit: str) -> dict:
    """Re-check a test receipt's sealed, values-free proof at its actual execution head.

    Scientific authority and evidence order come from the historical test-row
    commit; dependency code is also bound to the receipt's published execution
    head.  No later HEAD bytes are used.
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
    try:
        published_commit = _git("rev-parse", "refs/remotes/origin/main", root=root).decode().strip()
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof cannot read published main") from exc
    _proof_ancestor(authority_commit, release_commit, root, "test row/release")
    _proof_ancestor(release_commit, published_commit, root, "release/published-main")
    _proof_ancestor(authority_commit, r._head(root), root, "test row/HEAD")
    _proof_ancestor(authority_commit, published_commit, root, "test row/published-main")
    _proof_ancestor(row.get("release_commit"), authority_commit, root, "signed release code/test row")
    _proof_ancestor(row.get("release_commit"), published_commit, root, "signed release code/published-main")
    try:
        historical_plan = r._committed_at("docs/r1/PLAN.md", authority_commit, root).decode("utf-8")
    except (UnicodeError, r.ReleaseStop) as exc:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof lacks its historical PLAN") from exc
    historical_author_rows = r.author_rows(historical_plan)
    historical_rows = [d for key, d in historical_author_rows if key == row["row_id"]]
    if len(historical_rows) != 1 or r._sha(historical_rows[0].encode()) != row.get("decision_sha256"):
        raise PrerequisiteStop("STOP: the test receipt's row text differs at its test-row commit")
    if proof.get("gate_sha256") != row.get("gate_sha256") or \
            proof.get("builder_sha256") != row.get("builder_sha256") or \
            r._sha_at(r.GATE_PATH, authority_commit, root) != proof.get("gate_sha256") or \
            r._sha_at(r.BUILDER_PATH, authority_commit, root) != proof.get("builder_sha256") or \
            r._sha_at(r.GATE_PATH, release_commit, root) != proof.get("gate_sha256") or \
            r._sha_at(r.BUILDER_PATH, release_commit, root) != proof.get("builder_sha256") or \
            r._sha_at(r.GATE_PATH, row["release_commit"], root) != row.get("gate_sha256") or \
            r._sha_at(r.BUILDER_PATH, row["release_commit"], root) != row.get("builder_sha256") or \
            r._sha_at(r.RELEASE_PATH, row["release_commit"], root) != \
            r._sha_at(r.RELEASE_PATH, authority_commit, root):
        raise PrerequisiteStop("STOP: the sealed prerequisite proof binds different gate/builder/release code")
    from r1.c3 import a4_freeze as af
    effective_pins = set(r.G5_TAILS_CODE_PINS.values()) | {
        af.A4_CONTRACT_PATH, af.A4_FREEZE_PATH, af.RELEASE_PREREQUISITES_PATH,
    }
    for path in sorted(effective_pins):
        try:
            if r._sha_at(path, release_commit, root) != r._sha_at(path, authority_commit, root):
                raise PrerequisiteStop(f"STOP: effective code pin {path} changed after the test row")
        except r.ReleaseStop as exc:
            raise PrerequisiteStop(f"STOP: effective code pin {path} is unavailable at the execution head") from exc
    a4 = proof.get("a4")
    if not isinstance(a4, dict) or a4.get("status") not in {"not_required", "supplementary", "omission"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed A4 status")
    row_has_a4 = "a4_disposition_path" in row
    a4_keys = {"not_required": A4_NOT_REQUIRED_KEYS, "omission": A4_OMISSION_KEYS,
               "supplementary": A4_SUPPLEMENTARY_KEYS}[a4["status"]]
    if set(a4) != a4_keys:
        raise PrerequisiteStop("STOP: the sealed A4 proof has extra or missing fields")
    if a4["status"] != "not_required":
        publication = a4.get("publication")
        publication_keys = A4_PUBLICATION_SUPPLEMENTARY_KEYS if a4["status"] == "supplementary" else \
            A4_PUBLICATION_OMISSION_KEYS
        if not isinstance(publication, dict) or set(publication) != publication_keys or \
                publication.get("status") != "confirmed":
            raise PrerequisiteStop("STOP: the sealed A4 publication proof has extra or missing fields")
    supersession = proof.get("g5_code_pin_supersession")
    if not isinstance(supersession, dict) or supersession.get("status") not in {"not_required", "bound"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed supersession status")
    if set(supersession) != (SUPERSESSION_BOUND_KEYS if supersession["status"] == "bound" else
                             SUPERSESSION_NOT_REQUIRED_KEYS):
        raise PrerequisiteStop("STOP: the sealed supersession proof has extra or missing fields")
    staged_at_authority = bool(af._row_candidates(historical_plan, af.STAGED_ROW))
    if staged_at_authority != row_has_a4:
        raise PrerequisiteStop("STOP: the sealed test row disagrees with the historical A4 staged-freeze state")
    supersession_info = None
    if row_has_a4:
        try:
            r._a4_cross_tier(historical_plan, tier,
                             re.fullmatch(r.row_pattern(tier, "test"), historical_rows[0]))
        except r.ReleaseStop as exc:
            raise PrerequisiteStop(f"STOP: the historical cross-tier A4 disposition is invalid: {exc}") from exc
        if a4["status"] not in {"supplementary", "omission"} or a4.get("path") != row.get("a4_disposition_path") or \
                a4.get("sha256") != row.get("a4_disposition_sha256"):
            raise PrerequisiteStop("STOP: the sealed A4 proof disagrees with the test-release row")
        supersession_info = _proof_supersession(row, proof, historical_plan, historical_author_rows,
                                                authority_commit, root, published_commit)
    elif a4["status"] != "not_required" or supersession["status"] != "not_required":
        raise PrerequisiteStop("STOP: the sealed A4/supersession proof is present without a test-release binding")
    if r._sha_at(POSTFREEZE_PATH, authority_commit, root) != POSTFREEZE_SHA256:
        raise PrerequisiteStop("STOP: the frozen post-freeze amendment changed at the test-row commit")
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
        if status["status"] == "omitted":
            unit_keys = UNIT_OMITTED_KEYS
            if not isinstance(status.get("reason"), str) or not status["reason"].strip():
                raise PrerequisiteStop(f"STOP: the sealed unit {unit} omission reason is malformed")
        elif status.get("binding") in {"CONFIRM", "C1_CONFIRM"}:
            unit_keys = UNIT_CONFIRM_KEYS
        elif status.get("binding") == "A§13":
            unit_keys = UNIT_A13_KEYS
        else:
            raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof has an unknown binding")
        if set(status) != unit_keys:
            raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof has extra or missing fields")
        unit_rows = [d for key, d in historical_author_rows if key == UNIT_ROWS[unit]]
        field = {3: "descriptive_rows_sha256", 4: "dispersion_estimate_sha256", 5: "c1_rates_sha256"}[unit]
        if status["status"] == "bound":
            _proof_file({"path": status["path"], "sha256": status.get("sha256")}, authority_commit, root,
                        f"unit {unit}")
            _proof_file({"path": status["path"], "sha256": status.get("sha256")}, release_commit, root,
                        f"unit {unit} execution code")
            if status.get("binding") == "C1_CONFIRM":
                if len(unit_rows) != 1:
                    raise PrerequisiteStop("STOP: the sealed unit-5 proof lacks its unique C1 CONFIRM row")
                match = _c1_row_match(unit_rows[0])
                if match.group("sha256") != status.get("sha256") or \
                        match.group("unit_commit") != status.get("code_commit") or \
                        _full_review_path(match.group("index_review_path")) != status.get("review_path"):
                    raise PrerequisiteStop("STOP: the sealed unit-5 proof differs from its C1 CONFIRM row")
                _proof_file({"path": status["path"], "sha256": status["sha256"]}, status["code_commit"], root,
                            "unit 5 code")
                _proof_ancestor(status["code_commit"], authority_commit, root, "unit 5 code/test row", strict=True)
                _published_chain_commit(match.group("chain_commit"), root)
                _proof_ancestor(match.group("sweep2_release_commit"), authority_commit,
                                root, "C1 sweep-2 release code/test row", strict=True)
                for code_path, expected in (("r1/c3/dataset.py", match.group("dataset_sha256")),
                                            ("r1/c3/release.py", match.group("release_sha256"))):
                    if r._sha_at(code_path, match.group("chain_commit"), root) != expected:
                        raise PrerequisiteStop(f"STOP: the sealed C1 chain checkout does not bind {code_path}")
                if r._sha_at("r1/c3/dataset.py", match.group("sweep2_release_commit"), root) != \
                        match.group("dataset_sha256") or \
                        r._sha_at("r1/c3/features.py", match.group("chain_commit"), root) != \
                        r._sha_at("r1/c3/features.py", match.group("sweep2_release_commit"), root):
                    raise PrerequisiteStop("STOP: the sealed C1 chain checkout does not bind the sweep-2 dataset/features bytes")
                for review_path in (_full_review_path(match.group("review_path")),
                                    _full_review_path(match.group("index_review_path"))):
                    review_data = _proof_file({"path": review_path,
                                               "sha256": _sha(r._committed_at(review_path, authority_commit, root))},
                                              authority_commit, root, "unit 5 review")
                    try:
                        text = review_data.decode("utf-8")
                    except UnicodeError as exc:
                        raise PrerequisiteStop("STOP: the sealed unit-5 review is not UTF-8") from exc
                    verdicts = [line.strip() for line in text.splitlines()
                                if line.strip().startswith("FINAL VERDICT:")]
                    if not verdicts or not verdicts[-1].startswith("FINAL VERDICT: ACCEPTED"):
                        raise PrerequisiteStop("STOP: the sealed unit-5 review is not finally accepted")
                    _proof_file_before_row(review_path, authority_commit, root, "unit 5 review")
                if _sha(r._committed_at(status["review_path"], authority_commit, root)) != \
                        status.get("review_sha256"):
                    raise PrerequisiteStop("STOP: the sealed unit-5 index review hash differs")
                _proof_row_commit(historical_plan, historical_author_rows, UNIT_ROWS[5], authority_commit, root)
                _proof_file_before_row(status["path"], authority_commit, root, "unit 5 code")
            elif status.get("binding") == "CONFIRM":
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
                _proof_ancestor(status["code_commit"], authority_commit, root, f"unit {unit} code/test row",
                                strict=True)
                _proof_row_commit(historical_plan, historical_author_rows, UNIT_ROWS[unit], authority_commit, root)
                review_data = _proof_file({"path": status["review_path"], "sha256": status["review_sha256"]},
                                          authority_commit, root, f"unit {unit} review")
                try:
                    C.accepted_review_binding(review_data, {"unit": unit, "code_commit": status["code_commit"],
                                                            "code_sha256": status["sha256"]})
                except C.ContractError as exc:
                    raise PrerequisiteStop(f"STOP: the sealed unit {unit} review is not accepted: {exc}") from exc
                _proof_file_before_row(status["path"], authority_commit, root, f"unit {unit} code")
                _proof_file_before_row(status["review_path"], authority_commit, root, f"unit {unit} review")
            elif status.get("binding") == "A§13":
                if unit_rows or postfreeze_block.get(field) != status.get("sha256"):
                    raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof differs from its A§13 binding")
                _proof_file_before_row(status["path"], authority_commit, root, f"unit {unit} A§13 code")
            else:
                raise PrerequisiteStop(f"STOP: the sealed unit {unit} proof has an unknown binding")
        else:
            if unit_rows or postfreeze_block.get(field) != f"<pending: unit {unit}>":
                raise PrerequisiteStop(f"STOP: the sealed unit {unit} omission differs from its authority rows")
    chain = proof.get("unit5_chain_check")
    if not isinstance(chain, dict) or chain.get("status") not in {"not_required", "committed"}:
        raise PrerequisiteStop("STOP: the sealed prerequisite proof has a malformed unit-5 chain status")
    if set(chain) != (CHAIN_COMMITTED_KEYS if chain["status"] == "committed" else CHAIN_NOT_REQUIRED_KEYS):
        raise PrerequisiteStop("STOP: the sealed unit-5 chain proof has extra or missing fields")
    if chain["status"] == "not_required" and (not isinstance(chain.get("reason"), str) or
                                               not chain["reason"].strip()):
        raise PrerequisiteStop("STOP: the sealed unit-5 chain omission reason is malformed")
    if (units[5]["status"] == "bound") != (chain["status"] == "committed"):
        raise PrerequisiteStop("STOP: the sealed unit-5 chain status disagrees with the unit-5 binding")
    if chain["status"] == "committed":
        if chain.get("unit5_sha256") != units[5].get("sha256"):
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof binds another unit-5 code hash")
        chain_rows = [d for key, d in historical_author_rows if key == CHAIN_ROW]
        if len(chain_rows) != 1:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof lacks its unique authority row")
        match = _c1_row_match(chain_rows[0])
        sums_path = str(Path(match.group("receipt_path")).parent / "SHA256SUMS")
        report_path = str(Path(match.group("receipt_path")).parent.parent / "RUN_RECORD.md")
        binding_path = str(Path(match.group("receipt_path")).parent.parent / "binding-r9.json")
        proof_chain_values = {"path": chain.get("path"), "sha256": chain.get("sha256"),
                              "sums_path": chain.get("sums_path"), "report_path": chain.get("report_path"),
                              "binding_path": chain.get("binding_path"), "unit5_sha256": units[5]["sha256"]}
        row_values = {"path": match.group("receipt_path"), "sha256": match.group("receipt_sha256"),
                      "sums_path": sums_path, "report_path": report_path, "binding_path": binding_path,
                      "unit5_sha256": match.group("sha256")}
        if proof_chain_values != row_values:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof differs from its C1 CONFIRM row")
        chain_row_commit = _proof_row_commit(historical_plan, historical_author_rows, CHAIN_ROW,
                                             authority_commit, root)
        if chain.get("chain_row_commit") != chain_row_commit:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain row commit differs from historical PLAN")
        if chain.get("test_row_commit") != authority_commit:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain proof binds another test-row commit")
        data = _proof_file({"path": chain.get("path"), "sha256": chain.get("sha256")}, authority_commit, root,
                           "unit-5 chain receipt")
        from r1.c3.a4_freeze import _strict_json
        try:
            receipt = _strict_json(data.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise PrerequisiteStop("STOP: the sealed unit-5 chain receipt is invalid") from exc
        if not isinstance(chain.get("pass"), bool) or chain["pass"] is not receipt.get("pass"):
            raise PrerequisiteStop("STOP: the sealed unit-5 proof pass differs from its chain receipt")
        if receipt.get("code_bindings") != _chain_code_at(match.group("chain_commit"), root):
            raise PrerequisiteStop("STOP: the sealed unit-5 receipt does not bind the signed chain checkout code map")
        expected_code = _chain_code_bindings(receipt, execution_commit=release_commit,
                                             authority_commit=authority_commit,
                                             chain_commit=match.group("chain_commit"),
                                             unit5_sha256=units[5]["sha256"], root=root)
        _validate_chain_receipt(receipt, unit5_sha256=units[5]["sha256"], expected_code=expected_code,
                                binding_sha256=chain["binding_sha256"])
        evidence_pins = {
            "path": {"path": chain["path"], "sha256": chain["sha256"]},
            "sums_path": {"path": chain["sums_path"], "sha256": chain["sums_sha256"]},
            "report_path": {"path": chain["report_path"], "sha256": chain["report_sha256"]},
            "binding_path": {"path": chain["binding_path"], "sha256": chain["binding_sha256"]},
        }
        for key, pin in evidence_pins.items():
            _proof_file(pin, authority_commit, root, f"unit-5 chain {key}")
        try:
            sums = r._committed_at(chain["sums_path"], authority_commit, root).decode("utf-8")
        except (UnicodeError, r.ReleaseStop) as exc:
            raise PrerequisiteStop("STOP: the sealed unit-5 SHA256SUMS is unavailable or invalid") from exc
        if not any(line.split()[:1] == [chain["sha256"]] and
                   line.split()[1:2] in ([Path(chain["path"]).name], ["*" + Path(chain["path"]).name])
                   for line in sums.splitlines() if line.strip()):
            raise PrerequisiteStop("STOP: the sealed unit-5 SHA256SUMS does not bind the chain receipt")
        expected_evidence = {pin["path"]: _proof_file_before_row(pin["path"], authority_commit, root,
                                                                f"unit-5 chain {key}")
                             for key, pin in evidence_pins.items()}
        evidence = chain.get("evidence_commits")
        if not isinstance(evidence, dict) or evidence != expected_evidence:
            raise PrerequisiteStop("STOP: the sealed unit-5 evidence commit map differs from historical file order")
    if row_has_a4:
        from r1.c3 import a4_freeze as af
        primary_pin = {"path": af.PRIMARY_RECORD_PATH, "sha256": af.PRIMARY_RECORD_SHA256}
        amendment_pin = {"path": row.get("a4_amendment_path"), "sha256": row.get("a4_amendment_sha256")}
        if row.get("arms_frozen_path") != primary_pin["path"] or \
                row.get("arms_frozen_sha256") != primary_pin["sha256"]:
            raise PrerequisiteStop("STOP: the sealed A4 test row does not bind the confirmed primary record")
        record_data = _proof_file({"path": a4["path"], "sha256": a4["sha256"]}, authority_commit, root,
                                  "A4 disposition")
        _proof_file(amendment_pin, authority_commit, root, "A4 amendment")
        try:
            record = af.parse_record(record_data.decode("utf-8"))
        except (UnicodeError, af.A4FreezeError) as exc:
            raise PrerequisiteStop(f"STOP: the sealed A4 disposition is invalid: {exc}") from exc
        expected_schema = af.SCHEMA if a4["status"] == "supplementary" else af.OMISSION_SCHEMA
        if not isinstance(record, dict) or record.get("schema") != expected_schema:
            raise PrerequisiteStop("STOP: the sealed A4 disposition schema disagrees with its proof status")
        confirm_row = af.SUPPLEMENTARY_CONFIRM_ROW if a4["status"] == "supplementary" else af.OMISSION_CONFIRM_ROW
        required_rows = {af.STAGED_ROW, af.AMENDMENT_ROW, af.SUPERSESSION_ROW, confirm_row}
        if a4["status"] == "supplementary":
            required_rows.add(af.AUTH_ROW)
        for row_id in sorted(required_rows):
            _proof_row_commit(historical_plan, historical_author_rows, row_id, authority_commit, root)
        amendment_decision = _proof_decision(historical_author_rows, af.AMENDMENT_ROW)
        amendment_row = re.fullmatch(af._amendment_pattern(), amendment_decision)
        if amendment_row is None or amendment_row.group("path") != amendment_pin["path"] or \
                amendment_row.group("sha256") != amendment_pin["sha256"]:
            raise PrerequisiteStop("STOP: the sealed A4 amendment authority row differs from the test row")
        confirm_decision = _proof_decision(historical_author_rows, confirm_row)
        if a4["status"] == "supplementary":
            try:
                arm = af._validate_record_bindings(record, primary_path=primary_pin["path"],
                                                   primary_sha256=primary_pin["sha256"],
                                                   amendment={"path": amendment_pin["path"],
                                                              "sha256": amendment_pin["sha256"]})
                af._pin(a4["preselect"], "A4 proof PRE-SELECT", path_re=af.PRESELECT_PATH_RE)
                if a4["preselect"] != arm["preselect"]:
                    raise af.A4FreezeError("A4 proof PRE-SELECT differs from the supplementary record")
            except (af.A4FreezeError, KeyError, TypeError, ValueError) as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 supplementary record is malformed: {exc}") from exc
            pattern = (rf"A4 supplementary record `{re.escape(a4['path'])}` sha256 `{re.escape(a4['sha256'])}` is confirmed; "
                       rf"host check `(?P<host_path>{af.HOST_PATH})` sha256 `(?P<host_sha256>{HEX})` and "
                       rf"independent review `(?P<review_path>{af.REVIEW_PATH})` sha256 `(?P<review_sha256>{HEX})` "
                       rf"accepted it; implementation commit `(?P<commit>{COMMIT})`\.")
            match = re.fullmatch(pattern, confirm_decision)
            if match is None or arm["code_commit"] != match.group("commit"):
                raise PrerequisiteStop("STOP: the sealed A4 confirmation row is malformed or binds another implementation")
            publication = a4["publication"]
            if publication.get("host_check_path") != match.group("host_path") or \
                    publication.get("review_path") != match.group("review_path") or \
                    publication.get("implementation_commit") != match.group("commit"):
                raise PrerequisiteStop("STOP: the sealed A4 publication proof differs from its confirmation row")
            auth_decision = _proof_decision(historical_author_rows, af.AUTH_ROW)
            if auth_decision != af.auth_row_text(record["authorization"]["path"],
                                                 record["authorization"]["sha256"]):
                raise PrerequisiteStop("STOP: the sealed A4 authorization row differs from the record")
            auth_row = re.fullmatch(af._auth_pattern(), auth_decision)
            if auth_row is None or auth_row.group("path") != record["authorization"]["path"] or \
                    auth_row.group("sha256") != record["authorization"]["sha256"]:
                raise PrerequisiteStop("STOP: the sealed A4 authorization row differs from the record")
            auth_data = _proof_file(record["authorization"], authority_commit, root, "A4 authorization")
            try:
                auth = af._parse_authorization(auth_data)
                af._validate_authorization_fields(auth, amendment_sha256=amendment_pin["sha256"],
                                                  inputs_sha256=record["inputs_manifest"]["sha256"],
                                                  n_predictions=arm["n_predictions"])
                if arm["code_commit"] != auth["code_commit"]:
                    raise af.A4FreezeError("A4 authorization and record bind different code commits")
                af.verify_code_review_commits(root, auth["code_commit"], auth["code_review_commit"],
                                              before_commit=authority_commit)
            except (af.A4FreezeError, KeyError, TypeError, ValueError) as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 authorization is invalid: {exc}") from exc
            primary_data = _proof_file(primary_pin, authority_commit, root, "A4 primary record")
            try:
                primary = af.parse_record(primary_data.decode("utf-8"))
                if not isinstance(primary, dict) or primary.get("schema") != "r1_c3_arms_frozen/v1" or \
                        not isinstance(primary.get("rule_arms"), dict) or \
                        not isinstance(primary.get("decisions"), dict) or \
                        "A4" in primary.get("secondary_arms", []) or "A4" in primary.get("arms", {}) or \
                        primary["decisions"].get("ARMS-SECONDARY") != af.STAGED_ROW:
                    raise af.A4FreezeError("the historical primary record is not the confirmed A3/A5-only record")
                t0_nodes, t1 = primary.get("t0_nodes"), primary.get("t1")
                suites = t1.get("suites") if isinstance(t1, dict) else None
                if not isinstance(t0_nodes, list) or any(not isinstance(node, str) or not node for node in t0_nodes) or \
                        not isinstance(suites, dict) or any(not isinstance(node, str) or not node for node in suites):
                    raise af.A4FreezeError("the historical primary record has a malformed node set")
                # Mirror a4_freeze.check_record: PRE-SELECT covers the full
                # eight-node P3 T0 design, including the WDBC sensitivity row,
                # not only the primary record's seven measured t0_nodes.
                expected_nodes = set(p3_split.T0_NODES) | set(suites)
            except (UnicodeError, af.A4FreezeError, KeyError, TypeError, ValueError) as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 primary record is invalid: {exc}") from exc
            preselect_data = _proof_file(arm["preselect"], authority_commit, root, "A4 PRE-SELECT")
            try:
                preselect = af._json(preselect_data, "A4 PRE-SELECT file")
                C.validate_preselect(preselect, expected_nodes=expected_nodes)
            except (af.A4FreezeError, C.ContractError, KeyError, TypeError, ValueError) as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 PRE-SELECT is invalid: {exc}") from exc
            host_data = _proof_file({"path": match.group("host_path"), "sha256": match.group("host_sha256")},
                                    authority_commit, root, "A4 host check")
            try:
                host = af._json(host_data, "A4 host check")
            except af.A4FreezeError as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 host check is invalid: {exc}") from exc
            checker_sha = r._sha_at(af.A4_FREEZE_PATH, authority_commit, root)
            if not isinstance(host, dict) or set(host) != af.HOST_CHECK_KEYS or \
                    host.get("schema") != af.HOST_CHECK_SCHEMA or host.get("pass") is not True or \
                    host.get("record_sha256") != a4["sha256"] or host.get("code_commit") != match.group("commit") or \
                    not af._is_int(host.get("n_predictions")) or host["n_predictions"] != 6658 or \
                    host.get("artifacts_verified") is not True or \
                    host.get("host_evidence_verified") is not True or \
                    host.get("verification_scope") != af.VERIFICATION_SCOPE or \
                    host.get("checker_code_sha256") != checker_sha:
                raise PrerequisiteStop("STOP: the sealed A4 host check is malformed, stale or not passing")
            review_data = _proof_file({"path": match.group("review_path"), "sha256": match.group("review_sha256")},
                                      authority_commit, root, "A4 independent review")
            try:
                C.accepted_review_binding(review_data, {"record_sha256": a4["sha256"],
                                                        "code_commit": match.group("commit"),
                                                        "checker_code_sha256": checker_sha,
                                                        "host_check_sha256": match.group("host_sha256")})
            except C.ContractError as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 independent review is not accepted: {exc}") from exc
            for pin, label in ((primary_pin, "A4 primary record"), (amendment_pin, "A4 record amendment"),
                               (record["authorization"], "A4 authorization"),
                               (arm["preselect"], "A4 PRE-SELECT")):
                _proof_file(pin, authority_commit, root, label)
            for path in (a4["path"], match.group("host_path"), match.group("review_path"),
                         record["primary_record"]["path"], record["amendment"]["path"],
                         record["authorization"]["path"], arm["preselect"]["path"],
                         row["a4_amendment_path"], row["g5_code_pin_supersession_path"]):
                _proof_file_before_row(path, authority_commit, root, "A4 evidence")
        else:
            try:
                af._validate_omission_bindings(record, primary_path=primary_pin["path"],
                                               primary_sha256=primary_pin["sha256"],
                                               amendment={"path": amendment_pin["path"],
                                                          "sha256": amendment_pin["sha256"]})
                af._utc(record["signed_utc"])
            except (af.A4FreezeError, KeyError, TypeError, ValueError) as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 omission record is malformed or unsigned: {exc}") from exc
            pattern = (rf"A4 omission record `{re.escape(a4['path'])}` sha256 `{re.escape(a4['sha256'])}` is confirmed "
                       rf"before the first test-label or evaluation-value release; independent review "
                       rf"`(?P<review_path>{af.REVIEW_PATH})` sha256 `(?P<review_sha256>{HEX})` accepted the omission\.")
            match = re.fullmatch(pattern, confirm_decision)
            if match is None:
                raise PrerequisiteStop("STOP: the sealed A4 omission confirmation is malformed")
            if a4["publication"].get("review_path") != match.group("review_path"):
                raise PrerequisiteStop("STOP: the sealed A4 omission publication proof differs from its confirmation row")
            review_data = _proof_file({"path": match.group("review_path"), "sha256": match.group("review_sha256")},
                                      authority_commit, root, "A4 omission review")
            try:
                C.accepted_review_binding(review_data, {"record_sha256": a4["sha256"],
                                                        "amendment_sha256": record["amendment"]["sha256"]})
            except C.ContractError as exc:
                raise PrerequisiteStop(f"STOP: the sealed A4 omission review is not accepted: {exc}") from exc
            for pin, label in ((primary_pin, "A4 primary record"), (amendment_pin, "A4 record amendment")):
                _proof_file(pin, authority_commit, root, label)
            for path in (a4["path"], match.group("review_path"), primary_pin["path"], row["a4_amendment_path"],
                         row["g5_code_pin_supersession_path"]):
                _proof_file_before_row(path, authority_commit, root, "A4 omission evidence")
    _proof_nested_pins(proof, authority_commit, root)
    return proof


def check_prerequisites(tier: str, row: dict, *, root=None) -> dict:
    """Verify every pre-test-release condition before any protected input is read."""
    if tier not in ("T0", "T1") or row.get("row_id") != _release().ROWS[(tier, "test")]:
        raise PrerequisiteStop("STOP: release prerequisites need the matching test-release row")
    r = _release()
    root = Path(root or r.REPO)
    try:
        _git("merge-base", "--is-ancestor", "HEAD", "refs/remotes/origin/main", root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PrerequisiteStop("STOP: the release checkout HEAD is not published on main") from exc
    test_row_commit = _row_commit(root, r.ROWS[(tier, "test")])
    from r1.c3 import a4_freeze
    try:
        a4_freeze.release_pin_allowed(root)
    except a4_freeze.A4FreezeError as exc:
        raise PrerequisiteStop(f"STOP: the current release.py pin is not allowed: {exc}") from exc
    from r1.c3 import analysis_guard
    try:
        analysis_guard.require_d8_confirmation()
    except RuntimeError as exc:
        raise PrerequisiteStop(f"STOP: the D8 confirmation is unavailable: {exc}") from exc
    gate_sha = _sha(r._committed(r.GATE_PATH, root))
    builder_sha = _sha(r._committed(r.BUILDER_PATH, root))
    if row.get("gate_sha256") != gate_sha or row.get("builder_sha256") != builder_sha:
        raise PrerequisiteStop("STOP: the test-release row does not bind the current gate and builder")
    units = {unit: _unit_status(unit, root, tier) for unit in UNIT_PATHS}
    chain = _chain_status(units[5], root, tier)
    a4_status = {"status": "not_required"}
    if "a4_disposition_path" in row:
        from r1.c3 import a4_freeze
        try:
            checked = a4_freeze.check_disposition(row["a4_disposition_path"], row["a4_disposition_sha256"],
                                                  root=root, verify_artifacts=False, allow_test_release_row=True)
            publication = a4_freeze.check_publication(row["a4_disposition_path"], row["a4_disposition_sha256"],
                                                      checked["kind"], root=root)
        except a4_freeze.A4FreezeError as exc:
            raise PrerequisiteStop(f"STOP: the A4 disposition is not accepted: {exc}") from exc
        _require_before_row(a4_freeze.PRIMARY_RECORD_PATH, root, test_row_commit)
        _require_row_before(a4_freeze.STAGED_ROW, root, test_row_commit)
        _require_row_before(a4_freeze.AMENDMENT_ROW, root, test_row_commit)
        _require_row_before(a4_freeze.SUPERSESSION_ROW, root, test_row_commit)
        confirm_row = a4_freeze.SUPPLEMENTARY_CONFIRM_ROW if checked["kind"] == "supplementary" \
            else a4_freeze.OMISSION_CONFIRM_ROW
        _require_row_before(confirm_row, root, test_row_commit)
        if checked["kind"] == "supplementary":
            _require_row_before(a4_freeze.AUTH_ROW, root, test_row_commit)
        a4_status = {"status": checked["kind"], "path": checked["path"], "sha256": checked["sha256"],
                     "publication": publication}
        if checked.get("preselect") is not None:
            a4_status["preselect"] = checked["preselect"]
    elif a4_freeze_staged(root):
        raise PrerequisiteStop("STOP: R1-A4-STAGED-FREEZE requires an A4 supplementary record or signed omission")
    supersession = {"status": "not_required"}
    if a4_freeze_staged(root):
        from r1.c3 import a4_freeze
        try:
            checked_supersession = a4_freeze.check_supersession(root)
        except a4_freeze.A4FreezeError as exc:
            raise PrerequisiteStop(f"STOP: the signed supersession is not accepted: {exc}") from exc
        if checked_supersession["implementation_commit"] != row.get("release_commit"):
            raise PrerequisiteStop("STOP: the signed supersession implementation is not the test-row release commit")
        plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
        decisions = [decision for key, decision in r.author_rows(plan) if key == a4_freeze.SUPERSESSION_ROW]
        expected = a4_freeze.supersession_row_text(checked_supersession["path"],
                                                   checked_supersession["sha256"], row.get("release_commit"))
        if decisions != [expected]:
            raise PrerequisiteStop("STOP: the live supersession authority row differs from the exact signed text")
        try:
            supersession_text = r._committed(checked_supersession["path"], root).decode("utf-8")
            fields = a4_freeze._key_value_block(supersession_text, "G.5 code-pin supersession")
            a4_freeze._utc(fields["frozen_utc"])
        except (UnicodeError, ValueError, KeyError, a4_freeze.A4FreezeError) as exc:
            raise PrerequisiteStop(f"STOP: the signed supersession timestamp is invalid: {exc}") from exc
        _require_row_before(a4_freeze.SUPERSESSION_ROW, root, test_row_commit)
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
            "test_row_commit": test_row_commit,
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
