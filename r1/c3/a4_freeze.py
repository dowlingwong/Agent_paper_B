"""A4 staged-freeze records and release dispositions (R1-A4-STAGED-FREEZE).

The confirmed A3/A5 record is immutable.  A4 may enter only through one
supplementary record published before the first test/evaluation release, or
through a signed omission record.  This module checks those records and the
signed amendment that authorises the narrowly scoped ``release.py`` pin update.
It reads metadata, feature rows and predictions only; it never opens a label or
evaluation partition.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from datetime import datetime
from pathlib import Path

from r1.c3 import a4_contract as C

SCHEMA = "r1_c3_a4_supplementary_freeze/v1"
OMISSION_SCHEMA = "r1_c3_a4_omission/v1"
INPUTS_SCHEMA = "r1_c3_a4_inputs/v1"
CALIBRATION_SCHEMA = "r1_c3_a4_calibration/v1"
CALIBRATION_TARGET = "soft0_weighted_conditional_positive_v1"
NEAR_ZERO_WEIGHT = 1e-12
MIN_ADMISSION_FREE_MIB = C.MIN_ADMISSION_FREE_MIB
RUNTIME_SCHEMA = C.RUNTIME_SCHEMA
COMPLETION_SCHEMA = "r1_c3_a4_completion/v1"
HOST_CHECK_SCHEMA = "r1_c3_a4_host_check/v1"
PREDICTION_RECEIPT_SCHEMA = "r1_c3_a4_prediction_receipt/v1"
REPLAY_RECEIPT_SCHEMA = "r1_c3_a4_replay_receipt/v1"
STOP_SCHEMA = C.STOP_SCHEMA
PREFLIGHT_SCHEMA = C.PREFLIGHT_SCHEMA
PRESEAL_SCHEMA = C.PRESEAL_SCHEMA
VERIFICATION_SCOPE = ("core source/prediction rederivation, PRE-SELECT schema, signed host admission and measured-peak "
                      "evidence, host-evidence chronology and pinned transitive file hashes; recursive journal semantics "
                      "and call/token accounting are not claimed")
RECORD_HEADER = "# A4 supplementary freeze record (R1-A4-STAGED-FREEZE)"
OMISSION_HEADER = "# A4 omission record (R1-A4-STAGED-FREEZE)"
COMPLETION_KEYS = {"schema", "pass", "run_id", "attempt", "prior_infrastructure_stop", "code_commit",
                   "inputs_manifest_sha256", "primary_record_sha256", "counts", "calibration", "preselect",
                   "preselect_detail", "fallbacks", "raw_answers", "prediction_receipt", "replay_receipt",
                   "call_journal", "prior_stop", "traindev_label_values_read",
                   "test_label_values_read", "evaluation_values_read", "test_release_present",
                   "evaluation_release_present", "sealed_utc"}
PRED_SCHEMA = "r1_c3_arm_predictions/v1"
PRESELECT_SCHEMA = C.PRESELECT_SCHEMA
PRESELECT_PATH_RE = r"docs/r1/arms_frozen/[A-Za-z0-9_./-]+\.json"
AUTHORIZATION_KEYS = {
    "approved", "plan_row", "run_id", "code_commit", "code_review_commit", "inputs_manifest_sha256",
    "a4_amendment_sha256", "primary_arms_record_sha256", "n_predictions", "signed_by",
    "calibration_target", "model_sha256", "server_sha256", "template_path", "template_sha256",
    "admission_min_free_mib", "preflight_measurement_path", "preflight_measurement_sha256",
    "a1_constants_sha256", "fallback_limit_percent", "fallback_reasons",
    "max_attempts", "retry_policy", "signed_utc", "reporting_threshold_held_device_hours",
}
HOST_CHECK_KEYS = {"schema", "pass", "record_sha256", "code_commit", "n_predictions",
                   "artifacts_verified", "host_evidence_verified", "checker_code_sha256",
                   "verification_scope"}
PREFLIGHT_KEYS = {"schema", "pass", "endpoint", "server_pid", "gpu_uuid", "gpu_name", "driver",
                  "free_memory_mib", "model", "model_sha256", "server_sha256", "template_path",
                  "template_sha256", "props", "n_ctx", "total_slots", "admission",
                  "admission_floor_mib", "signed_admission_min_free_mib", "preflight_peak_mib",
                  "listener_pid", "co_tenant_count", "co_tenant_memory_mib", "server_args_sha256",
                  "checked_utc"}
PRESEAL_KEYS = {"schema", "pass", "gpu_uuid", "gpu_name", "driver", "free_memory_mib",
                "admission_floor_mib", "signed_admission_min_free_mib", "preflight_peak_mib",
                "listener_pid", "server_pid", "co_tenant_count", "co_tenant_memory_mib",
                "admission", "checked_utc"}

STAGED_ROW = "R1-A4-STAGED-FREEZE"
AMENDMENT_ROW = "R1-A4-SUPPLEMENTARY-FREEZE"
SUPERSESSION_ROW = "R1-G5-TAILS-CODE-PIN-SUPERSESSION"
AUTH_ROW = "R1-A4-PREDICT-ONLY"
SUPPLEMENTARY_CONFIRM_ROW = "R1-A4-SUPPLEMENTARY-RECORD"
OMISSION_CONFIRM_ROW = "R1-A4-OMISSION"
PRIMARY_RECORD_PATH = "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md"
PRIMARY_RECORD_SHA256 = "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178"
A4_CONTRACT_PATH = "r1/c3/a4_contract.py"
A4_FREEZE_PATH = "r1/c3/a4_freeze.py"
RELEASE_PREREQUISITES_PATH = "r1/c3/release_prerequisites.py"
A4_AMENDMENT_PATH_RE = r"docs/r1/authorizations/[A-Za-z0-9_./-]+\.md"
SUPERSESSION_PATH_RE = r"docs/r1/authorizations/[A-Za-z0-9_./-]+\.md"
A4_RECORD_PATH_RE = r"docs/r1/[A-Za-z0-9_./-]+\.md"
REVIEW_PATH = r"docs/r1/reviews/[A-Za-z0-9_./-]+\.md"
HOST_PATH = r"(?:docs/r1/reports|results/r1/evidence)/[A-Za-z0-9_./-]+\.json"
HEX = r"[0-9a-f]{64}"
COMMIT = r"[0-9a-f]{40}"
UTC = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z"

SUPERSESSION_BASE_KEYS = {"frozen", "base_preregistration_sha256", "original_amendment_sha256",
                          "implementation_commit", "code_review_commit", "a4_supplementary_sha256",
                          "release_prerequisites_sha256", "signed_by", "frozen_utc"}
RECORD_KEYS = {"schema", "primary_record", "amendment", "authorization", "inputs_manifest",
               "completion_receipt", "arm"}
MANIFEST_KEYS = {"schema", "development", "code_commit", "code_review_commit", "primary_record", "split_file",
                 "sweep1_repeat_keys_path", "sweep1_repeat_keys", "a1_constants", "t1_nodes", "n_predictions", "proposal_ids_sha256",
                 "sources", "inert_ids", "inert_ids_sha256", "calibration", "runtime",
                  "dropped_forbidden_fields"}
ARM_KEYS = {"name", "role", "calibration_mode", "code_commit", "checkpoint", "calibration", "predictions",
            "n_predictions", "preselect"}
OMISSION_KEYS = {"schema", "primary_record", "amendment", "reason", "approved", "frozen",
                 "signed_by", "signed_utc"}


class A4FreezeError(ValueError):
    """A fail-closed refusal: no record is accepted or written."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ids_sha(ids) -> str:
    return _sha("".join(f"{pid}\n" for pid in sorted(ids)).encode())


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _utc(value: str) -> datetime:
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%MZ"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    raise A4FreezeError("invalid UTC timestamp")


def _reject_outcome_fields(obj) -> None:
    forbidden = {"delta_label", "delta_true", "delta_evaluation", "metric", "value", "evaluation",
                 "soft", "y_eval", "y_train", "se_label", "label_kind"}
    if isinstance(obj, dict):
        if forbidden & set(obj) or ("label" in obj and obj["label"] != "EVIDENCE"):
            raise A4FreezeError("A4 evidence carries a label/evaluation outcome field")
        for value in obj.values():
            _reject_outcome_fields(value)
    elif isinstance(obj, list):
        for value in obj:
            _reject_outcome_fields(value)


def _reject_development(obj) -> None:
    if isinstance(obj, dict):
        if obj.get("development") is True or obj.get("engineering_only") is True or \
                obj.get("label") == "ENGINEERING_ONLY":
            raise A4FreezeError("development/engineering artifacts cannot enter a production A4 record")
        for value in obj.values():
            _reject_development(value)
    elif isinstance(obj, list):
        for value in obj:
            _reject_development(value)


def _row_candidates(plan: str, row_id: str) -> list[str]:
    """Conservative row-id presence scan, including malformed table candidates.

    Raw fence/HTML markers are handled before per-line comment removal, matching
    ``release.author_rows``.  A4's pre-release guard must still see a
    present-but-invalid candidate that the canonical parser skips.
    """
    fenced = None
    html = None
    comment = False
    out = []
    for raw in plan.splitlines():
        if html:
            if re.search(r"</" + re.escape(html) + r"\s*>", raw, re.I):
                html = None
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", raw)
        if fenced:
            if re.match(r"^ {0,3}" + re.escape(fenced[0]) + r"{" + str(len(fenced)) + r",}\s*$", raw):
                fenced = None
            continue
        if marker:
            fenced = marker.group(1)
            continue
        line, rest = "", raw
        while rest:
            if comment:
                pos = rest.find("-->")
                if pos < 0:
                    rest = ""
                    break
                rest = rest[pos + 3:]
                comment = False
                continue
            pos = rest.find("<!--")
            if pos < 0:
                line += rest
                break
            line += rest[:pos]
            rest = rest[pos + 4:]
            comment = True
        if not line.strip() or line.expandtabs(4).startswith("    "):
            continue
        tag = re.match(r"^ {0,3}<([A-Za-z][\w-]*)\b[^>]*>", line)
        if tag:
            if not re.search(r"</" + re.escape(tag.group(1)) + r"\s*>", line, re.I):
                html = tag.group(1)
            continue
        if "|" not in line:
            continue
        body = line.lstrip()
        if body.startswith("|"):
            body = body[1:]
        first_cell = body.split("|", 1)[0]
        if first_cell.strip().strip("*` ") == row_id:
            out.append(line.strip())
    return out


def test_release_rows(root=None) -> dict:
    """Raw committed test-row candidates by tier; any present row blocks A4 freezing.

    This deliberately does not call ``release.test_released``: that helper maps
    malformed or unpublished authority to ``False`` and is therefore fail-open
    as a freeze guard.  The conservative scan also sees malformed rows that
    ``release.author_rows`` skips.
    """
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    return {tier: _row_candidates(plan, r.ROWS[(tier, "test")]) for tier in ("T0", "T1")}


def _release():
    from r1.c3 import release
    return release


def _git(*args, root=None):
    return subprocess.check_output(["git", "-C", str(root or _release().REPO), *args],
                                   stderr=subprocess.DEVNULL)


def verify_code_review_commits(root, code_commit: str, code_review_commit: str, *, head: str | None = None,
                               before_commit: str | None = None) -> None:
    """Bind execution code to a later, published review-only commit.

    The independent review is written after the code it accepts.  The review
    commit must therefore descend from the execution commit and differ from it
    only by review records under ``docs/r1/reviews/``.  This permits the normal
    code-then-review order without allowing a later execution commit to change
    reviewed code.  When ``head`` is supplied, the running checkout must be the
    exact execution commit.  ``before_commit`` binds both commits before a
    historical authority row.
    """
    root = Path(root or _release().REPO)
    if not re.fullmatch(COMMIT, str(code_commit)) or not re.fullmatch(COMMIT, str(code_review_commit)) or \
            code_commit == code_review_commit or (head is not None and str(head) != code_commit) or \
            (before_commit is not None and not re.fullmatch(COMMIT, str(before_commit))):
        raise A4FreezeError("A4 execution/review commits are malformed or not distinct")
    try:
        if head is not None and _git("rev-parse", "--verify", "HEAD", root=root).decode().strip() != head:
            raise A4FreezeError("running HEAD differs from the signed A4 code_commit")
        for commit in (code_commit, code_review_commit):
            _git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main", root=root)
            if before_commit is not None:
                _git("merge-base", "--is-ancestor", commit, before_commit, root=root)
        _git("merge-base", "--is-ancestor", code_commit, code_review_commit, root=root)
        changed = _git("diff", "--name-only", code_commit, code_review_commit, root=root).decode("utf-8").splitlines()
        if not changed or any(not path.startswith("docs/r1/reviews/") or not path.endswith(".md")
                              for path in changed):
            raise A4FreezeError("A4 review commit must add only review records and no code changes")
        bindings = []
        for path in changed:
            data = _git("show", f"{code_review_commit}:{path}", root=root)
            try:
                binding = C.review_binding(data)
            except C.ContractError:
                continue
            if binding.get("code_commit") == code_commit:
                bindings.append(binding)
        if len(bindings) != 1:
            raise A4FreezeError("A4 review commit lacks one accepted binding to the exact execution code commit")
    except A4FreezeError:
        raise
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise A4FreezeError("A4 execution/review commits cannot be verified as published and ordered") from exc


def _authority_row(root, row_id: str) -> str:
    """Return one canonical author row only when conservative presence agrees."""
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    candidates = _row_candidates(plan, row_id)
    canonical = [decision for key, decision in r.author_rows(plan) if key == row_id]
    if len(candidates) != 1 or len(canonical) != 1:
        raise A4FreezeError(f"{row_id}: absent, malformed, duplicated or not uniquely canonical")
    return canonical[0]


def _rows(root=None):
    r = _release()
    return r.author_rows(r._committed("docs/r1/PLAN.md", root).decode("utf-8"))


def staged_freeze_required(root=None) -> bool:
    """Whether the signed staged-freeze row is present (duplicates fail closed later)."""
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    return bool(_row_candidates(plan, STAGED_ROW))


def amendment_row_text(path: str, sha256: str, commit: str | None = None) -> str:
    return (f"Under {STAGED_ROW}, use the signed A4 preregistration amendment `{path}` (sha256 `{sha256}`). "
            "The confirmed A3/A5 record governs D.3b. A4 enters only the descriptive per-node secondary read, "
            "with a separate independently accepted supplementary record published before either tier releases any "
            "test label or evaluation value. Each applicable test-release row binds both record paths and SHA-256s. "
            "If A4 is absent at the first such release, record and disclose the omission and keep A4 out thereafter. "
            "A4 prediction and test release require separate authorization.")


def _amendment_pattern():
    return (rf"Under {STAGED_ROW}, use the signed A4 preregistration amendment "
            rf"`(?P<path>{A4_AMENDMENT_PATH_RE})` \(sha256 `(?P<sha256>{HEX})`"
            rf"(?:; [^)\r\n]+)?\)\..+")


def supersession_row_text(path: str, sha256: str, commit: str) -> str:
    return (f"Use the reviewed and signed G.5 release-code pin supersession `{path}` (sha256 `{sha256}`) "
            f"with implementation commit `{commit}` under {STAGED_ROW}. Apply its effective code pins to all "
            "prospective partition access and release execution, including both the A4 inclusion and omission "
            "routes. Continue to bind the original G.5 tail-law amendment for the scientific specification and "
            "historical receipts. Test and evaluation release require their own signed rows.")


def _supersession_pattern():
    return (rf"Use the reviewed and signed G\.5 release-code pin supersession "
            rf"`(?P<path>{SUPERSESSION_PATH_RE})` \(sha256 `(?P<sha256>{HEX})`\) "
            rf"with implementation commit `(?P<commit>{COMMIT})` under {STAGED_ROW}\..+")


def maybe_check_amendment(root=None, *, expected_g5_release_sha256: str | None = None) -> dict | None:
    """No author row means no amendment yet; a present but invalid row is a STOP."""
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    if not _row_candidates(plan, AMENDMENT_ROW):
        return None
    return check_amendment(root, expected_g5_release_sha256=expected_g5_release_sha256)


def release_pin_allowed(root=None) -> dict | None:
    """Allow replacement release.py bytes only through the signed supersession."""
    r = _release()
    root = Path(root or r.REPO)
    raw = r._committed(r.G5_TAILS_AMENDMENT_PATH, root)
    fields = _key_value_block(raw.decode("utf-8"), "G.5 tail-law amendment")
    original = fields.get("release_sha256")
    if not re.fullmatch(HEX, str(original)):
        raise A4FreezeError("the original G.5 tail-law amendment lacks its release.py pin")
    if _sha(r._committed(r.RELEASE_PATH, root)) == original:
        return None
    return check_supersession(root)


def maybe_check_supersession(root=None) -> dict | None:
    """No author row means no signed supersession yet; any present invalid row is a STOP."""
    r = _release()
    plan = r._committed("docs/r1/PLAN.md", root).decode("utf-8")
    if not _row_candidates(plan, SUPERSESSION_ROW):
        return None
    return check_supersession(root)


def check_supersession(root=None) -> dict:
    """Verify the separately signed G.5 code-pin supersession and every effective pin."""
    r = _release()
    root = Path(root or r.REPO)
    rows = _rows(root)
    decision = _authority_row(root, SUPERSESSION_ROW)
    match = re.fullmatch(_supersession_pattern(), decision)
    if match is None:
        raise A4FreezeError(f"{SUPERSESSION_ROW}: malformed decision text")
    path, digest, implementation = match.group("path"), match.group("sha256"), match.group("commit")
    data = r._committed(path, root)
    if _sha(data) != digest:
        raise A4FreezeError("G.5 code-pin supersession SHA-256 differs from its author row")
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise A4FreezeError("G.5 code-pin supersession is not UTF-8") from exc
    if "**Unsigned.**" in text or "approved: false" in text:
        raise A4FreezeError("G.5 code-pin supersession is not signed")
    fields = _key_value_block(text, "G.5 code-pin supersession")
    pin_paths = dict(r.G5_TAILS_CODE_PINS)
    pin_paths.update(a4_contract_sha256=A4_CONTRACT_PATH,
                     a4_supplementary_sha256=A4_FREEZE_PATH,
                     release_prerequisites_sha256=RELEASE_PREREQUISITES_PATH)
    if set(fields) != SUPERSESSION_BASE_KEYS | set(pin_paths):
        raise A4FreezeError("G.5 code-pin supersession keys differ from the signed effective pin set")
    original_raw = r._committed(r.G5_TAILS_AMENDMENT_PATH, root)
    original_fields = _key_value_block(original_raw.decode("utf-8"), "G.5 tail-law amendment")
    original_release = original_fields.get("release_sha256")
    if not re.fullmatch(HEX, str(original_release)):
        raise A4FreezeError("the original G.5 tail-law amendment lacks its release.py pin")
    if fields["frozen"] != "true" or fields["base_preregistration_sha256"] != _sha(r._committed(r.PREREG_PATH, root)) or \
            fields["original_amendment_sha256"] != _sha(original_raw) or \
            fields["implementation_commit"] != implementation or \
            not fields["signed_by"] or fields["signed_by"].startswith("<") or \
            not re.fullmatch(UTC, fields["frozen_utc"]):
        raise A4FreezeError("G.5 code-pin supersession lacks ordered signed bindings")
    _authority_row(root, r.G5_TAILS_AMENDMENT_ROW)
    verify_code_review_commits(root, implementation, fields["code_review_commit"])
    for key, code_path in pin_paths.items():
        try:
            declared = _git("show", f"{implementation}:{code_path}", root=root)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise A4FreezeError(f"G.5 code-pin implementation lacks {code_path}") from exc
        if not re.fullmatch(HEX, fields[key]) or _sha(declared) != fields[key] or \
                _sha(r._committed(code_path, root)) != fields[key]:
            raise A4FreezeError(f"G.5 code-pin supersession does not bind {code_path}")
    _published(root, path, data, rows, (SUPERSESSION_ROW,))
    return {"path": path, "sha256": digest, "implementation_commit": implementation,
            "code_review_commit": fields["code_review_commit"],
            "original_amendment_sha256": fields["original_amendment_sha256"],
            "original_release_sha256": original_release,
            "code_pins": {key: fields[key] for key in pin_paths}}


def auth_row_text(path: str, sha256: str) -> str:
    return f"Use the signed A4 predict-only and dev-calibration authorization `{path}` sha256 `{sha256}`."


def _auth_pattern():
    return (rf"Use the signed A4 predict-only and dev-calibration authorization "
            rf"`(?P<path>{A4_AMENDMENT_PATH_RE})` sha256 `(?P<sha256>{HEX})`\.")


def supplementary_confirm_row_text(*, record_path: str, record_sha256: str, host_check_path: str,
                                   host_check_sha256: str, review_path: str, review_sha256: str,
                                   implementation_commit: str) -> str:
    return (f"A4 supplementary record `{record_path}` sha256 `{record_sha256}` is confirmed; host check "
            f"`{host_check_path}` sha256 `{host_check_sha256}` and independent review `{review_path}` "
            f"sha256 `{review_sha256}` accepted it; implementation commit `{implementation_commit}`.")


def omission_confirm_row_text(*, record_path: str, record_sha256: str, review_path: str,
                              review_sha256: str) -> str:
    return (f"A4 omission record `{record_path}` sha256 `{record_sha256}` is confirmed before the first "
            f"test-label or evaluation-value release; independent review `{review_path}` sha256 "
            f"`{review_sha256}` accepted the omission.")


def _key_value_block(text: str, what: str) -> dict:
    lines = [line for line in text.splitlines() if line.strip()]
    blocks = []
    start = None
    fence = None
    for i, line in enumerate(lines):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence is None:
            if m:
                start, fence = i + 1, m.group(1)
        elif re.fullmatch(r" {0,3}(`{3,}|~{3,})\s*", line) and line.strip()[0] == fence[0] and \
                len(line.strip()) >= len(fence):
            blocks.append(lines[start:i])
            fence = None
    if fence is not None or not blocks:
        raise A4FreezeError(f"{what}: needs a closed fenced block")
    out = {}
    for line in blocks[-1]:
        m = re.fullmatch(r"([a-z_0-9]+): (.*)", line)
        if not m or m.group(1) in out:
            raise A4FreezeError(f"{what}: malformed or duplicate key")
        out[m.group(1)] = m.group(2).strip()
    return out


def _pin(obj, what: str, *, path_re: str | None = None) -> None:
    if not isinstance(obj, dict) or set(obj) != {"path", "sha256"} or \
            not isinstance(obj.get("path"), str) or not re.fullmatch(HEX, str(obj.get("sha256", ""))):
        raise A4FreezeError(f"{what}: needs {{path, sha256}}")
    if path_re is not None and not re.fullmatch(path_re, obj["path"]):
        raise A4FreezeError(f"{what}: invalid repository-relative path")
    if "draft" in obj["path"].lower():
        raise A4FreezeError(f"{what}: a draft cannot bind a published record")


def _relative(path: str, what: str) -> None:
    if not path or path.startswith("/") or "\\" in path or ".." in path.split("/"):
        raise A4FreezeError(f"{what}: path must be relative without '..'")


def _safe_artifact(root: Path, path: str, what: str) -> Path:
    from r1.c3.analysis_guard import refuse_sealed
    _relative(path, what)
    candidate = root / path
    refuse_sealed(candidate)
    if candidate.is_symlink() or not candidate.is_file() or not candidate.resolve().is_relative_to(root.resolve()):
        raise A4FreezeError(f"{what}: artifact is absent, redirected or outside its root")
    return candidate


def _artifact(root: Path, pin: dict, what: str) -> bytes:
    path = _safe_artifact(root, pin["path"], what)
    data = path.read_bytes()
    if _sha(data) != pin["sha256"]:
        raise A4FreezeError(f"{what}: artifact SHA-256 differs")
    return data


def _read_measurement(path: str, sha256: str, loader=None) -> bytes:
    from r1.c3.analysis_guard import refuse_sealed
    if not isinstance(path, str) or not Path(path).is_absolute() or "\x00" in path or \
            not re.fullmatch(HEX, str(sha256)):
        raise A4FreezeError("signed preflight measurement path/SHA-256 is malformed")
    if loader is None:
        candidate = Path(path)
        refuse_sealed(candidate)
        if candidate.is_symlink() or not candidate.is_file():
            raise A4FreezeError("signed preflight measurement is absent or redirected")
        try:
            data = candidate.read_bytes()
        except OSError as exc:
            raise A4FreezeError("signed preflight measurement cannot be read") from exc
    else:
        data = loader(path)
    if not isinstance(data, bytes) or _sha(data) != sha256:
        raise A4FreezeError("signed preflight measurement SHA-256 differs")
    return data


def _strict_json(text: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate JSON key {key}")
            out[key] = value
        return out
    def constant(value):
        raise ValueError(f"non-finite JSON constant {value}")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def _json(data: bytes, what: str):
    try:
        return _strict_json(data.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise A4FreezeError(f"{what}: invalid JSON") from exc


def _published(root: Path, path: str, data: bytes, rows: list[tuple[str, str]], ids: tuple[str, ...]) -> None:
    try:
        if _git("show", f"refs/remotes/origin/main:{path}", root=root) != data:
            raise A4FreezeError(f"{path}: differs from published main")
        plan = _git("show", "refs/remotes/origin/main:docs/r1/PLAN.md", root=root).decode("utf-8")
        published_rows = [d for key, d in _release().author_rows(plan) if key in ids]
        if published_rows != [d for key, d in rows if key in ids]:
            raise A4FreezeError(f"{path}: author rows differ from published main")
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise A4FreezeError(f"{path}: published authority is unavailable") from exc


def _row_commit(root: Path, row_id: str) -> str:
    _authority_row(root, row_id)
    plan = _release()._committed("docs/r1/PLAN.md", root).decode("utf-8")
    line_no = next((number for number, line in enumerate(plan.splitlines(), 1)
                    if len(cells := line.strip().split("|")) >= 3 and
                    cells[1].strip().strip("*` ") == row_id), None)
    if line_no is None:
        raise A4FreezeError(f"cannot locate {row_id} in committed PLAN")
    try:
        blame = _git("blame", "--porcelain", "-L", f"{line_no},{line_no}", "--", "docs/r1/PLAN.md",
                     root=root).decode("utf-8")
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise A4FreezeError(f"cannot establish the commit order of {row_id}") from exc
    match = re.match(r"([0-9a-f]{40}) \d+ \d+(?: \d+)?\n", blame)
    if match is None:
        raise A4FreezeError(f"malformed git blame for {row_id}")
    return match.group(1)


def _require_before_row(path: str, root: Path, row_commit: str) -> None:
    try:
        commit = _git("log", "-1", "--format=%H", "--", path, root=root).decode().strip()
        if not re.fullmatch(COMMIT, commit) or commit == row_commit:
            raise A4FreezeError(f"{path} was not committed before the test-release row")
        _git("merge-base", "--is-ancestor", commit, row_commit, root=root)
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise A4FreezeError(f"{path} was not committed before the test-release row") from exc


def _require_row_before(row_id: str, root: Path, test_commit: str) -> None:
    commit = _row_commit(root, row_id)
    if commit == test_commit:
        raise A4FreezeError(f"{row_id} must predate the test-release row")
    try:
        _git("merge-base", "--is-ancestor", commit, test_commit, root=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise A4FreezeError(f"{row_id} must predate the test-release row") from exc


def _enforce_pre_release(root: Path, paths: list[str], row_ids: list[str]) -> None:
    rows = _rows(root)
    releases = test_release_rows(root)
    for tier in ("T0", "T1"):
        test_id = _release().ROWS[(tier, "test")]
        candidates = releases[tier]
        if not candidates:
            continue
        canonical = [d for key, d in rows if key == test_id]
        if len(candidates) != 1 or len(canonical) != 1:
            raise A4FreezeError(f"{test_id} is present-but-invalid or not unique")
        test_commit = _row_commit(root, test_id)
        for path in paths:
            _require_before_row(path, root, test_commit)
        for row_id in row_ids:
            _require_row_before(row_id, root, test_commit)


def check_amendment(root=None, *, expected_g5_release_sha256: str | None = None) -> dict:
    """Verify the separately signed A4 Markdown amendment and its published row."""
    r = _release()
    root = Path(root or r.REPO)
    rows = _rows(root)
    staged = _authority_row(root, STAGED_ROW)
    decision = _authority_row(root, AMENDMENT_ROW)
    if not staged:
        raise A4FreezeError(f"{STAGED_ROW}: empty")
    match = re.fullmatch(_amendment_pattern(), decision)
    if match is None:
        raise A4FreezeError(f"{AMENDMENT_ROW}: malformed decision text")
    path, digest = match.group("path"), match.group("sha256")
    data = r._committed(path, root)
    if _sha(data) != digest:
        raise A4FreezeError("A4 amendment SHA-256 differs from its author row")
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise A4FreezeError("A4 amendment is not UTF-8") from exc
    headers = [line.strip() for line in text.splitlines() if line.strip()][:5]
    if "Unsigned" in text or not any(re.search(r"\*\*.*(?:Signed|Approved).*\*\*", line, re.I) for line in headers):
        raise A4FreezeError("A4 amendment is not signed")
    prereg_sha = _sha(r._committed(r.PREREG_PATH, root))
    postfreeze_sha = _sha(r._committed("docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md", root))
    required_text = (r.PREREG_PATH, prereg_sha, PRIMARY_RECORD_PATH, PRIMARY_RECORD_SHA256, STAGED_ROW,
                     "R1-A4-DECISIONS", "R1-S2-LABELS-TEST-RELEASE", "R1-T1-LABELS-TEST-RELEASE")
    if any(token not in text for token in required_text) or postfreeze_sha not in text:
        raise A4FreezeError("A4 amendment lacks the signed scope, release definition or base bindings")
    if _sha(r._committed(PRIMARY_RECORD_PATH, root)) != PRIMARY_RECORD_SHA256:
        raise A4FreezeError("the confirmed primary arms record is missing or changed")
    _published(root, path, data, rows, (STAGED_ROW, AMENDMENT_ROW))
    return {"path": path, "sha256": digest, "primary_record": {"path": PRIMARY_RECORD_PATH,
            "sha256": PRIMARY_RECORD_SHA256}}


def render_record(record: dict) -> str:
    body = json.dumps(record, indent=1, sort_keys=True, allow_nan=False)
    return (RECORD_HEADER + "\n\n"
            "Written by `r1.c3.a4_freeze`. Immutable after publication; the test-release row binds its SHA-256.\n\n"
            "```json\n" + body + "\n```\n")


def parse_record(text: str) -> dict:
    stripped = text.rstrip()
    matches = list(re.finditer(r"^```json\n(.*?)\n```\s*$", stripped, flags=re.S | re.M))
    if len(matches) != 1 or matches[0].end() != len(stripped):
        raise A4FreezeError("the record needs exactly one fenced JSON block at the end")
    try:
        return _strict_json(matches[0].group(1))
    except ValueError as exc:
        raise A4FreezeError("the record JSON does not parse") from exc


def _primary_record(root: Path) -> dict:
    text = _release()._committed(PRIMARY_RECORD_PATH, root).decode("utf-8")
    record = parse_record(text)
    if not isinstance(record, dict) or record.get("schema") != "r1_c3_arms_frozen/v1" or \
            not isinstance(record.get("rule_arms"), dict):
        raise A4FreezeError("the primary record lacks its frozen schema or rule_arms")
    if "A4" in record.get("secondary_arms", []) or "A4" in record.get("arms", {}) or \
            record.get("decisions", {}).get("ARMS-SECONDARY") != STAGED_ROW:
        raise A4FreezeError("the primary record is not the confirmed A3/A5-only staged-freeze record")
    return record


def _check_runtime(data: bytes, manifest: dict) -> None:
    runtime = _json(data, "A4 runtime manifest")
    _reject_development(runtime)
    try:
        if not isinstance(runtime, dict) or set(runtime) != C.RUNTIME_KEYS:
            raise C.ContractError("A4 checkpoint is not an exact runtime manifest")
        core = C.validate_runtime(runtime, wire=True)
    except C.ContractError as exc:
        raise A4FreezeError(str(exc)) from exc
    if core != manifest.get("runtime"):
        raise A4FreezeError("A4 runtime manifest differs from the signed input manifest")
    if core["model_sha256"] != C.DECIDED_MODEL_SHA256 or core["server_sha256"] != C.DECIDED_SERVER_SHA256:
        raise A4FreezeError("A4 runtime model/server digest differs from the decided pins")


def _check_calibration(data: bytes, manifest: dict) -> dict:
    cal = _json(data, "A4 calibration")
    _reject_development(cal)
    keys = {"schema", "target", "weights", "near_zero_weight_threshold", "n_rows", "positive_n_rows",
            "near_zero_skipped", "fallback_excluded", "fallback_positive_excluded", "fit_ids_sha256",
            "positive_fit_ids_sha256", "maps"}
    if not isinstance(cal, dict) or set(cal) != keys or cal.get("schema") != CALIBRATION_SCHEMA or \
            cal.get("target") != CALIBRATION_TARGET or \
            cal.get("weights") != {"p_no_effect": "1", "p_positive": "1-soft[0]"} or \
            cal.get("near_zero_weight_threshold") != NEAR_ZERO_WEIGHT or \
            not isinstance(cal.get("maps"), dict) or set(cal["maps"]) != {"p_no_effect", "p_positive"}:
        raise A4FreezeError("A4 calibration lacks the signed targets, weights or two isotonic maps")
    if any(not _is_int(cal.get(key)) or cal[key] < 0 for key in
           ("n_rows", "positive_n_rows", "near_zero_skipped", "fallback_excluded", "fallback_positive_excluded")) or \
            cal["n_rows"] < 2 or cal["positive_n_rows"] < 2 or \
            cal["fallback_positive_excluded"] > cal["fallback_excluded"] or \
            any(not re.fullmatch(HEX, str(cal.get(key, ""))) for key in ("fit_ids_sha256", "positive_fit_ids_sha256")):
        raise A4FreezeError("A4 calibration counts or fit digests are invalid")
    for values in cal["maps"].values():
        if not isinstance(values, list) or len(values) != 2 or any(
                not isinstance(v, list) or not v or any(not isinstance(x, (int, float)) or
                isinstance(x, bool) or not math.isfinite(x) for x in v) for v in values):
            raise A4FreezeError("A4 isotonic map is malformed")
        xs, ys = values
        if len(xs) != len(ys) or any(a >= b for a, b in zip(xs, xs[1:])) or \
                any(a > b for a, b in zip(ys, ys[1:])) or any(not 0 <= y <= 1 for y in ys):
            raise A4FreezeError("A4 isotonic map is not finite, monotone and bounded")
    return cal


def _check_sources(manifest: dict, artefact_root: Path, primary: dict, expected: dict) -> tuple[set, dict, list, dict]:
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_KEYS or manifest.get("schema") != INPUTS_SCHEMA or \
            manifest.get("development") is not False or \
            manifest.get("primary_record") != {"path": PRIMARY_RECORD_PATH, "sha256": PRIMARY_RECORD_SHA256}:
        raise A4FreezeError("A4 input manifest has the wrong schema, keys, development status or primary record")
    if manifest.get("code_commit") != expected["code_commit"] or \
            manifest.get("code_review_commit") != expected["code_review_commit"] or \
            not re.fullmatch(COMMIT, str(manifest.get("code_review_commit", ""))) or \
            manifest.get("split_file") != primary.get("split_file") or \
            manifest.get("sweep1_repeat_keys") != primary.get("feature_tables", {}).get("sweep1", {}).get(
                "arms_proposals_sha256"):
        raise A4FreezeError("A4 input manifest code, split or repeat-key binding differs")
    if manifest.get("a1_constants") != primary.get("rule_arms", {}).get("A1", {}).get("constants") or \
            manifest.get("t1_nodes") != sorted(primary.get("t1", {}).get("suites", {})):
        raise A4FreezeError("A4 input manifest A1 constants or T1 node set differs")
    try:
        _git("merge-base", "--is-ancestor", manifest["code_review_commit"], "HEAD", root=expected["root"])
        _git("merge-base", "--is-ancestor", manifest["code_review_commit"], "refs/remotes/origin/main",
             root=expected["root"])
    except (OSError, subprocess.CalledProcessError) as exc:
        raise A4FreezeError("A4 code-review commit is not published") from exc
    cal = manifest.get("calibration")
    cal_keys = {"population", "ids", "ids_sha256", "n_rows", "positive_ids", "positive_ids_sha256",
                "n_positive_rows", "excluded_ids", "excluded_ids_sha256", "target", "weights",
                "near_zero_weight_threshold", "library_versions", "receipts"}
    if not isinstance(cal, dict) or set(cal) != cal_keys or \
            cal["population"] != "PRE-DUP primary dev" or cal["target"] != CALIBRATION_TARGET or \
            expected["calibration_target"] != CALIBRATION_TARGET or \
            cal["weights"] != {"p_no_effect": "1", "p_positive": "1-soft[0]"} or \
            cal["near_zero_weight_threshold"] != NEAR_ZERO_WEIGHT or \
            not isinstance(cal["ids"], list) or any(not isinstance(pid, str) for pid in cal["ids"]) or \
            len(set(cal["ids"])) != len(cal["ids"]) or not _is_int(cal["n_rows"]) or cal["n_rows"] != len(cal["ids"]) or \
            cal["ids_sha256"] != _ids_sha(cal["ids"]) or \
            not isinstance(cal["positive_ids"], list) or any(not isinstance(pid, str) for pid in cal["positive_ids"]) or \
            len(set(cal["positive_ids"])) != len(cal["positive_ids"]) or \
            not _is_int(cal["n_positive_rows"]) or cal["n_positive_rows"] != len(cal["positive_ids"]) or \
            cal["positive_ids_sha256"] != _ids_sha(cal["positive_ids"]) or \
            not isinstance(cal["excluded_ids"], list) or any(not isinstance(pid, str) for pid in cal["excluded_ids"]) or \
            len(set(cal["excluded_ids"])) != len(cal["excluded_ids"]) or \
            cal["excluded_ids_sha256"] != _ids_sha(cal["excluded_ids"]) or \
            cal["n_rows"] < 2 or cal["n_positive_rows"] < 2 or cal["n_positive_rows"] > cal["n_rows"] or \
            not isinstance(cal["library_versions"], dict) or not cal["library_versions"] or \
            not isinstance(cal["receipts"], dict) or set(cal["receipts"]) != {"sweep2", "g5"}:
        raise A4FreezeError("A4 calibration manifest differs from the signed target/population/support")
    runtime = manifest.get("runtime")
    try:
        core = C.validate_runtime(runtime)
    except C.ContractError as exc:
        raise A4FreezeError(str(exc)) from exc
    if core.get("model_sha256") != expected["model_sha256"] or \
            core.get("server_sha256") != expected["server_sha256"] or \
            core.get("template_path") != expected["template_path"] or \
            core.get("template_sha256") != expected["template_sha256"] or \
            core.get("admission_min_free_mib") != expected["admission_min_free_mib"]:
        raise A4FreezeError("A4 runtime pins differ from the signed authorization")
    _reject_development(manifest)
    sources = manifest.get("sources")
    if not isinstance(sources, dict) or set(sources) != {"sweep2", "g5"}:
        raise A4FreezeError("A4 input manifest must bind exactly sweep2 and g5")
    from r1.c3.a4_run import _feature_table_jsonl, _project_table_rows, _validate_dropped_field_counts
    nodes, all_ids, inert = {}, set(), set()
    rows_by_source, row_by_pid, dropped_by_source = {}, {}, {}
    refused = {"delta_true", "delta_audit", "delta_label", "se_label", "delta_evaluation", "soft",
               "y_eval", "y_train", "label_kind", "evaluation", "metric", "value"}
    for source, entry in sources.items():
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256", "n_rows", "ids_sha256"}:
            raise A4FreezeError(f"A4 manifest source {source} is malformed")
        data = _artifact(artefact_root, {"path": entry["path"], "sha256": entry["sha256"]},
                         f"A4 {source} feature table")
        try:
            rows = _feature_table_jsonl(data, f"A4 {source} feature table", source=source)
            rows, dropped_by_source[source] = _project_table_rows(rows, source=source)
        except Exception as exc:  # noqa: BLE001 - converted to a fail-closed refusal
            raise A4FreezeError(f"A4 {source} feature table is not valid source-schema JSON lines: {exc}") from exc
        if any(not isinstance(row, dict) for row in rows):
            raise A4FreezeError(f"A4 {source} feature table has a non-object row")
        for row in rows:
            _reject_development(row)
        ids = [row.get("proposal_id") for row in rows]
        if not _is_int(entry["n_rows"]) or len(ids) != entry["n_rows"] or _ids_sha(ids) != entry["ids_sha256"] or \
                any(not isinstance(pid, str) or not pid for pid in ids) or len(set(ids)) != len(ids) or \
                any(pid in all_ids for pid in ids):
            raise A4FreezeError(f"A4 {source} roster count, digest or uniqueness differs (duplicate IDs refused)")
        if any(refused & set(row) for row in rows):
            raise A4FreezeError(f"A4 {source} feature table carries a label/evaluation field")
        from r1.c3 import p3_split
        if any(row.get("node") in p3_split.T1_EXTRA_TASKS for row in rows):
            raise A4FreezeError(f"A4 {source} roster contains a 1GC extra task")
        expected_tier = "T0" if source == "sweep2" else "T1"
        expected_nodes = set(p3_split.T0_NODES) if source == "sweep2" else \
            set(primary["t1"]["suites"])
        for row in rows:
            node = row.get("node")
            if node not in expected_nodes or (node in p3_split.T0_NODES) != (expected_tier == "T0"):
                raise A4FreezeError(f"A4 {source} proposal node is outside the signed node/tier set")
            if any(row.get(key) in (None, "") for key in ("incumbent_hash", "candidate_hash")):
                raise A4FreezeError(f"A4 {source} proposal lacks PRE-DUP repeat-key fields")
            if any(key in row and not isinstance(row[key], bool) for key in ("noop", "duplicate")):
                raise A4FreezeError(f"A4 {source} rule flags must be booleans when present")
        expected_table_sha = primary.get("label_tables", {}).get(source, {}).get("proposals_sha256")
        if entry["sha256"] != expected_table_sha:
            raise A4FreezeError(f"A4 {source} table differs from the primary record")
        for row in rows:
            nodes[row["proposal_id"]] = row.get("node")
            row_by_pid[row["proposal_id"]] = row
        rows_by_source[source] = rows
        all_ids.update(ids)
    assignments = {}
    for source, pin in cal["receipts"].items():
        _pin(pin, f"A4 {source} traindev receipt")
        expected_receipt = primary.get("label_tables", {}).get(source, {}).get("receipt_sha256")
        if pin["sha256"] != expected_receipt:
            raise A4FreezeError(f"A4 {source} receipt differs from the confirmed primary record")
        receipt = _json(_artifact(artefact_root, pin, f"A4 {source} traindev receipt"), f"A4 {source} receipt")
        if not isinstance(receipt, dict) or receipt.get("source") != source or receipt.get("stage") != "traindev" or \
                receipt.get("tier") != ("T0" if source == "sweep2" else "T1") or \
                not isinstance(receipt.get("counts"), dict) or \
                not _is_int(receipt["counts"].get("evaluation_rows")) or receipt["counts"]["evaluation_rows"] != 0 or \
                receipt.get("split_sha256") != primary.get("split_file", {}).get("sha256"):
            raise A4FreezeError(f"A4 {source} receipt is not a values-free train/dev receipt for the primary split")
        _reject_outcome_fields(receipt)
        _reject_development(receipt)
        try:
            assignments[source] = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(receipt["split_sha256"])))
        except p3_split.SplitError as exc:
            raise A4FreezeError(f"A4 {source} receipt split cannot be loaded") from exc
    sweep1_path = manifest.get("sweep1_repeat_keys_path")
    if not isinstance(sweep1_path, str) or not sweep1_path:
        raise A4FreezeError("A4 input manifest lacks the Sweep 1 repeat-key table path")
    sweep1_data = _artifact(artefact_root, {"path": sweep1_path, "sha256": manifest["sweep1_repeat_keys"]},
                            "A4 Sweep 1 repeat-key table")
    try:
        sweep1_rows = _feature_table_jsonl(sweep1_data, "A4 Sweep 1 repeat-key table", source="sweep1")
        sweep1_rows, dropped_by_source["sweep1"] = _project_table_rows(sweep1_rows, source="sweep1")
    except Exception as exc:  # noqa: BLE001 - converted to a fail-closed refusal
        raise A4FreezeError(f"A4 Sweep 1 repeat-key table is not valid source-schema JSON lines: {exc}") from exc
    if any(not isinstance(row, dict) for row in sweep1_rows):
        raise A4FreezeError("A4 Sweep 1 repeat-key table has a non-object row")
    for row in sweep1_rows:
        _reject_development(row)
    try:
        sweep1_assignment = p3_split.assignment(p3_split.load_pinned(primary["split_file"]))
    except p3_split.SplitError as exc:
        raise A4FreezeError("A4 Sweep 1 repeat-key split cannot be loaded") from exc
    sweep1_ids, sweep1_nodes = set(), set(p3_split.T0_NODES)
    for row in sweep1_rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in sweep1_ids or row.get("node") not in sweep1_nodes or \
                any(not isinstance(row.get(key), str) or not row[key]
                    for key in ("incumbent_hash", "candidate_hash")) or refused & set(row):
            raise A4FreezeError("A4 Sweep 1 repeat-key table has a malformed, duplicate or out-of-scope row")
        sweep1_ids.add(pid)
    try:
        accounted = _validate_dropped_field_counts(manifest.get("dropped_forbidden_fields"))
    except Exception as exc:  # noqa: BLE001 - converted to a fail-closed refusal
        raise A4FreezeError("A4 dropped-forbidden-field accounting is malformed") from exc
    if accounted != dropped_by_source:
        raise A4FreezeError("A4 dropped-forbidden-field accounting differs from the signed tables")
    train_keys, dev_ids = set(), set()
    for row in sweep1_rows:
        parts = row["proposal_id"].split(":")
        instance = row.get("instance") or (parts[1] if len(parts) == 3 else None)
        if instance not in sweep1_assignment:
            raise A4FreezeError("A4 Sweep 1 repeat-key proposal is outside the primary split")
        if sweep1_assignment[instance]["split"] == "train":
            train_keys.add((row["node"], row["incumbent_hash"], row["candidate_hash"]))
    for source, rows in rows_by_source.items():
        for row in rows:
            pid = row["proposal_id"]
            parts = pid.split(":")
            instance = row.get("instance") or (parts[1] if len(parts) == 3 else None)
            if instance not in assignments[source]:
                raise A4FreezeError(f"A4 {source} proposal {pid} is outside the receipt split")
            if assignments[source][instance]["split"] == "train":
                train_keys.add((row.get("node"), row.get("incumbent_hash"), row.get("candidate_hash")))
    from r1.c3 import gate_input_builder as B
    split_sha = primary["split_file"]["sha256"]
    try:
        dev_ids = B.primary_dev_population([
            B.Source("sweep2", list(rows_by_source["sweep2"])),
            B.Source("g5", list(rows_by_source["g5"]), split_sha256=split_sha),
            B.Source("sweep1", list(sweep1_rows)),
        ])
    except (B.BuilderError, KeyError, TypeError, ValueError) as exc:
        raise A4FreezeError(f"A4 PRE-DUP primary-dev population cannot be derived: {exc}") from exc
    calibration_ids = set(cal["ids"])
    positive_ids = set(cal["positive_ids"])
    excluded_ids = set(cal["excluded_ids"])
    if not positive_ids <= calibration_ids:
        raise A4FreezeError("A4 positive-fit IDs are outside the signed calibration population")
    for pid in calibration_ids:
        row = row_by_pid[pid]
        if any(row.get(key) in (None, "") for key in ("node", "incumbent_hash", "candidate_hash")):
            raise A4FreezeError("A4 calibration row lacks the PRE-DUP repeat-key fields")
        if (row.get("node"), row.get("incumbent_hash"), row.get("candidate_hash")) in train_keys:
            raise A4FreezeError("A4 calibration IDs are not the PRE-DUP primary-dev population")
    if not _is_int(manifest.get("n_predictions")) or manifest["n_predictions"] != 6658 or \
            len(all_ids) != manifest["n_predictions"] or _ids_sha(all_ids) != manifest.get("proposal_ids_sha256"):
        raise A4FreezeError("A4 full-roster digest differs from the signed manifest")
    if not isinstance(manifest.get("inert_ids"), list) or \
            any(not isinstance(pid, str) for pid in manifest["inert_ids"]):
        raise A4FreezeError("A4 inert IDs must be a string list")
    if len(set(manifest["inert_ids"])) != len(manifest["inert_ids"]):
        raise A4FreezeError("A4 inert ID list contains duplicate entries")
    inert = set(manifest["inert_ids"])
    if not inert <= all_ids:
        raise A4FreezeError("A4 inert IDs are outside the roster")
    if manifest.get("inert_ids_sha256") != _ids_sha(inert):
        raise A4FreezeError("A4 inert ID digest differs")
    from r1.c3.arms import is_noop
    derived_inert = {pid for pid, row in row_by_pid.items() if is_noop(row)}
    if inert != derived_inert:
        raise A4FreezeError("A4 inert IDs differ from the signed rule layer")
    if calibration_ids & excluded_ids or calibration_ids | excluded_ids != dev_ids - inert:
        raise A4FreezeError("A4 calibration/excluded IDs do not partition the non-inert primary-dev population")
    return all_ids, nodes, sorted(inert), row_by_pid


def _check_predictions(data: bytes, manifest: dict, artefact_root: Path, primary: dict, expected: dict,
                       calibration: dict, raw_answers: bytes) -> set:
    ids, nodes, inert, row_by_pid = _check_sources(manifest, artefact_root, primary, expected)
    obj = _json(data, "A4 predictions")
    _reject_development(obj)
    if not isinstance(obj, dict) or set(obj) != {"schema", "arm", "predictions"} or \
            obj.get("schema") != PRED_SCHEMA or obj.get("arm") != "A4" or \
            not isinstance(obj.get("predictions"), dict):
        raise A4FreezeError("A4 predictions have the wrong schema or arm")
    preds = obj["predictions"]
    if set(preds) != ids:
        raise A4FreezeError("A4 predictions do not cover the exact signed roster")
    for pid, vector in preds.items():
        if not isinstance(vector, list) or len(vector) != 12 or any(
                not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) or x < 0
                for x in vector) or not math.isclose(sum(vector), 1.0, abs_tol=1e-12):
            raise A4FreezeError(f"A4 prediction {pid} is not a finite 12-bin probability vector")
    for pid in inert:
        if preds[pid] != [1.0] + [0.0] * 11:
            raise A4FreezeError(f"A4 inert prediction {pid} is not the inert point mass")
    try:
        raw_rows = [_strict_json(line) for line in raw_answers.decode("utf-8").splitlines() if line.strip()]
    except (UnicodeError, ValueError) as exc:
        raise A4FreezeError("A4 raw-answer journal is not strict JSON lines") from exc
    if any(not isinstance(row, dict) for row in raw_rows):
        raise A4FreezeError("A4 raw-answer journal has a non-object row")
    for row in raw_rows:
        _reject_development(row)
    raw_by_pid = {}
    for row in raw_rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in raw_by_pid or pid not in ids or pid in inert:
            raise A4FreezeError("A4 raw-answer journal has a duplicate, inert or out-of-roster id")
        raw_by_pid[pid] = row
    if set(raw_by_pid) != ids - set(inert):
        raise A4FreezeError("A4 raw-answer journal does not cover exactly the non-inert roster")
    fallback = {pid for pid, row in raw_by_pid.items() if row.get("status") == "fallback"}
    a1 = primary["rule_arms"]["A1"]["vectors"]
    for pid in fallback:
        if nodes.get(pid) not in a1 or preds[pid] != a1[nodes[pid]]:
            raise A4FreezeError(f"A4 fallback prediction {pid} differs from the frozen A1 vector")
    from r1.c3.prior_model import SIZE_BUCKETS, typed_to_bins
    def apply_map(key, value):
        xs, ys = calibration["maps"][key]
        if value <= xs[0]:
            return float(ys[0])
        if value >= xs[-1]:
            return float(ys[-1])
        for i in range(1, len(xs)):
            if value <= xs[i]:
                fraction = (value - xs[i - 1]) / (xs[i] - xs[i - 1])
                return float(ys[i - 1] + fraction * (ys[i] - ys[i - 1]))
        return float(ys[-1])
    valid_ids = set()
    for pid, row in raw_by_pid.items():
        if row.get("status") == "fallback":
            if set(row) != {"proposal_id", "status", "reason", "call_charged"} or row.get("call_charged") is not True:
                raise A4FreezeError("A4 fallback journal row lacks a charged reason")
            try:
                C.validate_fallback_reason(row.get("reason"), expected["fallback_reasons"])
            except C.ContractError as exc:
                raise A4FreezeError(str(exc)) from exc
            continue
        if row.get("status") != "valid" or set(row) != {"proposal_id", "status", "answer", "call_charged"} or \
                row.get("call_charged") is not True or not isinstance(row.get("answer"), dict) or \
                set(row["answer"]) != {"p_no_effect", "p_positive", "size"}:
            raise A4FreezeError("A4 valid-answer journal row is malformed")
        answer = row["answer"]
        if any(isinstance(answer[key], bool) or not isinstance(answer[key], (int, float)) or
               not math.isfinite(answer[key]) or not 0 <= answer[key] <= 1
               for key in ("p_no_effect", "p_positive")) or answer["size"] not in SIZE_BUCKETS:
            raise A4FreezeError("A4 valid-answer journal row has an invalid typed answer")
        p0 = apply_map("p_no_effect", float(answer["p_no_effect"]))
        pp = apply_map("p_positive", float(answer["p_positive"]))
        derived = typed_to_bins(p0, pp, answer["size"])
        if any(not math.isclose(float(got), want, rel_tol=0.0, abs_tol=1e-12)
               for got, want in zip(derived, preds[pid])):
            raise A4FreezeError(f"A4 prediction {pid} is not derived from its raw answer and frozen maps")
        valid_ids.add(pid)
    signed = manifest["calibration"]
    potential = set(signed["ids"])
    potential_positive = set(signed["positive_ids"])
    calibration_fallback = fallback & potential
    positive_fallback = calibration_fallback & potential_positive
    actual_fit = potential - calibration_fallback
    actual_positive = potential_positive - positive_fallback
    if calibration.get("n_rows") != len(actual_fit) or \
            calibration.get("positive_n_rows") != len(actual_positive) or \
            calibration.get("near_zero_skipped") != len(potential) - len(potential_positive) or \
            calibration.get("fallback_excluded") != len(calibration_fallback) or \
            calibration.get("fallback_positive_excluded") != len(positive_fallback) or \
            calibration.get("fit_ids_sha256") != _ids_sha(actual_fit) or \
            calibration.get("positive_fit_ids_sha256") != _ids_sha(actual_positive) or \
            not actual_fit <= valid_ids:
        raise A4FreezeError("A4 calibration support does not match the valid non-fallback development answers")
    return fallback


def _check_replay_receipt(replay: dict, *, expected: dict, attempt: int, prior: bool, inputs_sha256: str) -> None:
    max_diff = replay.get("max_abs_bin_probability_difference") if isinstance(replay, dict) else None
    if not isinstance(replay, dict) or replay.get("schema") != REPLAY_RECEIPT_SCHEMA or \
            replay.get("pass") is not True or replay.get("run_id") != expected["run_id"] or \
            not _is_int(replay.get("attempt")) or replay.get("attempt") != attempt or \
            replay.get("prior_infrastructure_stop") is not prior or \
            replay.get("inputs_manifest_sha256") != inputs_sha256 or \
            replay.get("fresh_process") is not True or replay.get("server_restarted") is not True or \
            replay.get("raw_replies_identical") is not True or not _is_int(replay.get("n_mismatches")) or \
            replay["n_mismatches"] != 0 or not isinstance(max_diff, (int, float)) or isinstance(max_diff, bool) or \
            not math.isfinite(max_diff) or not 0 <= max_diff <= 1e-4 or \
            ("tolerance" in replay and replay["tolerance"] != 1e-4):
        raise A4FreezeError("A4 replay receipt is missing, changed or not a passing fresh-process replay")


def _host_observation(data: bytes, runtime: dict, expected: dict, *, kind: str, server_pid: int,
                      measurement_loader=None) -> dict:
    obs = _json(data, f"A4 {kind} host evidence")
    keys = PREFLIGHT_KEYS if kind == "preflight" else PRESEAL_KEYS
    schema = PREFLIGHT_SCHEMA if kind == "preflight" else PRESEAL_SCHEMA
    if not isinstance(obs, dict) or set(obs) != keys or obs.get("schema") != schema or obs.get("pass") is not True:
        raise A4FreezeError(f"A4 {kind} host evidence has the wrong schema")
    if obs.get("signed_admission_min_free_mib") != runtime["admission_min_free_mib"] or \
            not _is_int(obs.get("server_pid")) or obs["server_pid"] != server_pid or \
            not _is_int(obs.get("listener_pid")) or obs["listener_pid"] != server_pid:
        raise A4FreezeError(f"A4 {kind} host evidence does not bind the signed floor and server PID")
    peak, floor, free = obs.get("preflight_peak_mib"), obs.get("admission_floor_mib"), obs.get("free_memory_mib")
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)
           for value in (peak, floor, free)) or peak < 0 or free < 0 or \
            floor != max(float(runtime["admission_min_free_mib"]), float(C._measured_floor(peak))):
        raise A4FreezeError(f"A4 {kind} host evidence has invalid admission metadata")
    try:
        measurement_data = _read_measurement(expected.get("preflight_measurement_path"),
                                            expected.get("preflight_measurement_sha256"),
                                            loader=measurement_loader)
        measurement = _json(measurement_data, "signed preflight measurement")
        measured_peak = C.validate_measurement(measurement, gpu_uuid=obs.get("gpu_uuid"), runtime=runtime,
                                               preflight_peak_mib=peak)
        if measured_peak != peak:
            raise A4FreezeError(f"A4 {kind} host evidence differs from the measured peak")
        admission = C.validate_admission(obs.get("admission"), gpu_uuid=obs.get("gpu_uuid"), runtime=runtime,
                                         preflight_peak_mib=peak,
                                         measurement_pin=(obs.get("admission") or {}).get("preflight_measurement"))
    except (C.ContractError, AttributeError, TypeError) as exc:
        raise A4FreezeError(f"A4 {kind} host evidence lacks valid pre-load admission: {exc}") from exc
    if admission["admission_floor_mib"] != floor or \
            admission["signed_admission_min_free_mib"] != runtime["admission_min_free_mib"] or \
            admission["preflight_peak_mib"] != peak:
        raise A4FreezeError(f"A4 {kind} host evidence differs from its pre-load admission")
    signed_measurement = {"path": expected.get("preflight_measurement_path"),
                          "sha256": expected.get("preflight_measurement_sha256")}
    if admission["preflight_measurement"] != signed_measurement:
        raise A4FreezeError(f"A4 {kind} host evidence differs from the signed preflight measurement")
    try:
        if C.utc_datetime(admission["checked_utc"]) > C.utc_datetime(obs.get("checked_utc")):
            raise A4FreezeError(f"A4 {kind} host evidence predates its pre-load admission")
    except C.ContractError as exc:
        raise A4FreezeError(f"A4 {kind} host evidence has an invalid admission timestamp") from exc
    if not _is_int(obs.get("co_tenant_count")) or obs["co_tenant_count"] < 0 or \
            not isinstance(obs.get("co_tenant_memory_mib"), (int, float)) or \
            isinstance(obs["co_tenant_memory_mib"], bool) or not math.isfinite(obs["co_tenant_memory_mib"]) or \
            obs["co_tenant_memory_mib"] < 0:
        raise A4FreezeError(f"A4 {kind} host evidence lacks valid co-tenant count/memory")
    try:
        if C.utc_datetime(obs.get("checked_utc")) < C.utc_datetime(expected["signed_utc"]):
            raise A4FreezeError(f"A4 {kind} host evidence predates the signed authorization")
    except C.ContractError as exc:
        raise A4FreezeError(f"A4 {kind} host evidence has an invalid timestamp") from exc
    if kind == "preflight":
        props = obs.get("props")
        generation = props.get("default_generation_settings") if isinstance(props, dict) else None
        if obs.get("model") != runtime["model"] or obs.get("model_sha256") != runtime["model_sha256"] or \
                obs.get("server_sha256") != runtime["server_sha256"] or \
                obs.get("template_path") != runtime["template_path"] or \
                obs.get("template_sha256") != runtime["template_sha256"] or \
                not isinstance(props, dict) or not isinstance(generation, dict) or \
                generation.get("n_ctx") != 32768 or props.get("total_slots") != 1 or \
                obs.get("n_ctx") != 32768 or obs.get("total_slots") != 1 or \
                not re.fullmatch(HEX, str(obs.get("server_args_sha256", ""))) or \
                not isinstance(obs.get("endpoint"), str) or \
                not re.fullmatch(r"https?://(?:127\.0\.0\.1|localhost|\[::1\]):\d+", obs["endpoint"]):
            raise A4FreezeError("A4 preflight evidence does not verify the pinned runtime and /props route")
    return obs


def _check_host_evidence(prediction: dict, replay: dict, manifest: dict, artefact_root: Path, expected: dict,
                         measurement_loader=None) -> tuple[dict, dict, dict]:
    for key in ("runtime", "preflight", "preseal"):
        _pin(prediction.get(key), f"A4 prediction {key}")
    for key in ("preflight", "preseal"):
        _pin(replay.get(key), f"A4 replay {key}")
    runtime = manifest["runtime"]
    _check_runtime(_artifact(artefact_root, prediction["runtime"], "A4 prediction runtime"), manifest)
    prediction_pid, replay_pid = prediction.get("server_pid"), replay.get("server_pid")
    prediction_process, replay_process = prediction.get("process_id"), replay.get("process_id")
    if any(not _is_int(value) or value <= 0 for value in (prediction_pid, replay_pid, prediction_process, replay_process)) or \
            prediction_pid == replay_pid or prediction_process == replay_process or \
            replay.get("prediction_server_pid") != prediction_pid or \
            replay.get("prediction_process_id") != prediction_process:
        raise A4FreezeError("A4 replay host evidence does not bind fresh processes and a restarted server")
    preflight = _host_observation(_artifact(artefact_root, prediction["preflight"], "A4 prediction preflight"),
                                  runtime, expected, kind="preflight", server_pid=prediction_pid,
                                  measurement_loader=measurement_loader)
    preseal = _host_observation(_artifact(artefact_root, prediction["preseal"], "A4 prediction preseal"),
                                runtime, expected, kind="preseal", server_pid=prediction_pid,
                                measurement_loader=measurement_loader)
    replay_preflight = _host_observation(_artifact(artefact_root, replay["preflight"], "A4 replay preflight"),
                                         runtime, expected, kind="preflight", server_pid=replay_pid,
                                         measurement_loader=measurement_loader)
    replay_preseal = _host_observation(_artifact(artefact_root, replay["preseal"], "A4 replay preseal"),
                                       runtime, expected, kind="preseal", server_pid=replay_pid,
                                       measurement_loader=measurement_loader)
    if preflight["gpu_uuid"] != preseal["gpu_uuid"] or preflight["gpu_uuid"] != replay_preflight["gpu_uuid"] or \
            preflight["gpu_uuid"] != replay_preseal["gpu_uuid"] or \
            preflight["preflight_peak_mib"] != replay_preflight["preflight_peak_mib"] or \
            preflight["admission_floor_mib"] != replay_preflight["admission_floor_mib"]:
        raise A4FreezeError("A4 host evidence changes the leased card or signed admission basis")
    if preflight["admission"] == replay_preflight["admission"]:
        raise A4FreezeError("A4 replay reuses the prediction pre-load admission receipt")
    try:
        for first, last in ((preflight, preseal), (replay_preflight, replay_preseal)):
            if first["admission"] != last["admission"]:
                raise A4FreezeError("A4 pre-seal evidence changes its pre-load admission receipt")
            if C.utc_datetime(first["checked_utc"]) > C.utc_datetime(last["checked_utc"]):
                raise A4FreezeError("A4 pre-seal evidence predates its post-load preflight")
        if C.utc_datetime(replay_preflight["admission"]["checked_utc"]) < C.utc_datetime(preseal["checked_utc"]):
            raise A4FreezeError("A4 replay admission predates the prediction pre-seal check")
    except C.ContractError as exc:
        raise A4FreezeError("A4 host-evidence timestamp is invalid") from exc
    return preseal, replay_preflight, replay_preseal


def _check_completion(data: bytes, record: dict, manifest: dict, artefact_root: Path, expected: dict,
                      calibration: dict, fallback: set, preselect_summary: dict, preselect_detail: dict,
                      measurement_loader=None) -> None:
    receipt = _json(data, "A4 completion receipt")
    if not isinstance(receipt, dict) or set(receipt) != COMPLETION_KEYS or \
            receipt.get("schema") != COMPLETION_SCHEMA or receipt.get("pass") is not True:
        raise A4FreezeError("A4 completion receipt is not a passing record with the exact schema")
    _reject_development(receipt)
    arm = record["arm"]
    if receipt.get("code_commit") != arm["code_commit"] or receipt.get("run_id") != expected["run_id"] or \
            receipt.get("inputs_manifest_sha256") != record["inputs_manifest"]["sha256"] or \
            receipt.get("primary_record_sha256") != PRIMARY_RECORD_SHA256:
        raise A4FreezeError("A4 completion receipt binds different code or inputs")
    attempt = receipt.get("attempt")
    prior = receipt.get("prior_infrastructure_stop")
    if not _is_int(attempt) or not 1 <= attempt <= expected["max_attempts"] or \
            not isinstance(prior, bool) or prior is not (attempt == 2):
        raise A4FreezeError("A4 completion attempt violates the signed two-attempt infrastructure retry rule")
    if receipt.get("preselect") != preselect_summary or receipt.get("preselect_detail") != preselect_detail:
        raise A4FreezeError("A4 completion PRE-SELECT detail differs from the committed PRE-SELECT file")
    _reject_outcome_fields(receipt)
    counts = receipt.get("counts")
    count_keys = {"n_predictions", "n_inert", "n_fallback", "n_model_calls", "n_calls", "n_prompt_tokens",
                  "n_completion_tokens"}
    inert_n = len(manifest.get("inert_ids") or [])
    fallback_n = len(fallback)
    if not isinstance(counts, dict) or set(counts) != count_keys or \
            any(not _is_int(v) or v < 0 for v in counts.values()) or \
            counts["n_predictions"] != arm["n_predictions"] or counts["n_inert"] != inert_n or \
            counts["n_fallback"] != fallback_n or \
            fallback_n * 100 > counts["n_model_calls"] * expected["fallback_limit_percent"] or \
            counts["n_model_calls"] != arm["n_predictions"] - inert_n or \
            counts["n_calls"] != counts["n_model_calls"]:
        raise A4FreezeError("A4 completion counts violate the signed fallback or call accounting")
    fallbacks = receipt.get("fallbacks")
    if not isinstance(fallbacks, list) or len(fallbacks) != fallback_n or \
            {row.get("proposal_id") for row in fallbacks if isinstance(row, dict)} != fallback or \
            any(not isinstance(row, dict) or set(row) != {"proposal_id", "reason", "call_charged"} or
                row["call_charged"] is not True for row in fallbacks):
        raise A4FreezeError("A4 fallback receipt lacks a charged reason for every fallback")
    try:
        for row in fallbacks:
            C.validate_fallback_reason(row["reason"], expected["fallback_reasons"])
    except C.ContractError as exc:
        raise A4FreezeError(str(exc)) from exc
    _pin(receipt["raw_answers"], "A4 raw answers")
    raw_pin = receipt["raw_answers"]
    _artifact(artefact_root, raw_pin, "A4 raw answers")
    for key in ("prediction_receipt", "replay_receipt", "call_journal"):
        _pin(receipt[key], f"A4 {key}")
        _artifact(artefact_root, receipt[key], f"A4 {key}")
    prediction = _json(_artifact(artefact_root, receipt["prediction_receipt"], "A4 prediction receipt"),
                       "A4 prediction receipt")
    replay = _json(_artifact(artefact_root, receipt["replay_receipt"], "A4 replay receipt"), "A4 replay receipt")
    if not isinstance(prediction, dict) or prediction.get("schema") != PREDICTION_RECEIPT_SCHEMA or \
            prediction.get("pass") is not True or prediction.get("run_id") != expected["run_id"] or \
            prediction.get("attempt") != attempt or prediction.get("prior_infrastructure_stop") is not prior or \
            prediction.get("code_commit") != arm["code_commit"] or \
            prediction.get("inputs_manifest_sha256") != record["inputs_manifest"]["sha256"] or \
            prediction.get("raw_answers") != raw_pin or prediction.get("calls") != receipt["call_journal"]:
        raise A4FreezeError("A4 prediction receipt is missing, changed or not bound to this attempt")
    _check_replay_receipt(replay, expected=expected, attempt=attempt, prior=prior,
                          inputs_sha256=record["inputs_manifest"]["sha256"])
    for source_receipt, keys in ((prediction, ("raw_answers", "raw_replies", "calls", "predictions", "runtime",
                                               "preflight", "preseal")),
                                 (replay, ("calls", "raw_replies", "preflight", "preseal"))):
        for key in keys:
            _pin(source_receipt.get(key), f"A4 {source_receipt.get('schema')} {key}")
            _artifact(artefact_root, source_receipt[key], f"A4 {source_receipt.get('schema')} {key}")
    _pin(replay.get("prediction_receipt"), "A4 replay prediction receipt")
    if replay["prediction_receipt"] != receipt["prediction_receipt"]:
        raise A4FreezeError("A4 replay binds another prediction receipt")
    _artifact(artefact_root, replay["prediction_receipt"], "A4 replay prediction receipt")
    if attempt == 1:
        if receipt.get("prior_stop") is not None:
            raise A4FreezeError("A4 attempt 1 cannot cite a prior STOP")
    else:
        _pin(receipt.get("prior_stop"), "A4 prior STOP")
        stop = _json(_artifact(artefact_root, receipt["prior_stop"], "A4 prior STOP"), "A4 prior STOP")
        try:
            C.validate_prior_stop(stop, expected["run_id"])
        except C.ContractError as exc:
            raise A4FreezeError(str(exc)) from exc
    cal = receipt.get("calibration")
    cal_keys = {"target", "weights", "near_zero_weight_threshold", "n_rows", "positive_n_rows",
                "near_zero_skipped", "fallback_excluded", "fallback_positive_excluded", "fit_ids_sha256",
                "positive_fit_ids_sha256"}
    if not isinstance(cal, dict) or set(cal) != cal_keys or \
            any(cal.get(key) != calibration.get(key) for key in cal_keys):
        raise A4FreezeError("A4 completion calibration population differs from the calibration artifact")
    if receipt.get("traindev_label_values_read") is not True or \
            receipt.get("test_label_values_read") is not False or \
            receipt.get("evaluation_values_read") is not False or \
            receipt.get("test_release_present") is not False or receipt.get("evaluation_release_present") is not False:
        raise A4FreezeError("A4 completion attestation is not train/dev-only and pre-release")
    if not isinstance(receipt.get("run_id"), str) or not receipt["run_id"] or \
            not re.fullmatch(UTC, str(receipt.get("sealed_utc", ""))) or \
            _utc(receipt["sealed_utc"]) < _utc(expected["signed_utc"]):
        raise A4FreezeError("A4 completion lacks a run id or predates the signed authorization")
    prediction_preseal, replay_preflight, replay_preseal = _check_host_evidence(
        prediction, replay, manifest, artefact_root, expected, measurement_loader=measurement_loader)
    try:
        for host_receipt, host_preseal in ((prediction, prediction_preseal), (replay, replay_preseal)):
            if not re.fullmatch(UTC, str(host_receipt.get("sealed_utc", ""))) or \
                    _utc(host_receipt["sealed_utc"]) < _utc(host_preseal["checked_utc"]):
                raise A4FreezeError("A4 host receipt seal predates its pre-seal evidence")
        if _utc(prediction["sealed_utc"]) > _utc(replay_preflight["admission"]["checked_utc"]):
            raise A4FreezeError("A4 replay admission predates the prediction receipt seal")
        if _utc(receipt["sealed_utc"]) < _utc(replay["sealed_utc"]):
            raise A4FreezeError("A4 completion seal predates the replay receipt seal")
    except (A4FreezeError, KeyError, TypeError) as exc:
        raise A4FreezeError(f"A4 host-evidence chronology is invalid: {exc}") from exc


def secondary_predictions(tier: str, row: dict | None = None, *, root=None, artefact_root=None) -> dict:
    """Derive committed release authority for an explicit tier, then load A4.

    A caller may supply ``row`` only as a consistency assertion; it is never
    trusted as authority.  Publication, host/review confirmation and every
    release prerequisite must pass before the bound prediction file is opened.
    """
    if tier not in ("T0", "T1"):
        raise A4FreezeError("the A4 secondary reader needs an explicit T0 or T1 tier")
    r = _release()
    try:
        committed = r.release_row(tier, "test", root=root)
    except r.ReleaseStop as exc:
        raise A4FreezeError(f"no valid committed {tier} test-release row: {exc}") from exc
    if row is not None and row != committed:
        raise A4FreezeError("caller-supplied release row is not the committed authority for this tier")
    checked = check_disposition(committed["a4_disposition_path"], committed["a4_disposition_sha256"], root=root,
                                verify_artifacts=False, allow_test_release_row=True)
    if checked["kind"] == "omission":
        raise A4FreezeError("A4 is omitted by the signed disposition; the secondary reader must refuse A4")
    check_publication(committed["a4_disposition_path"], committed["a4_disposition_sha256"], checked["kind"], root=root)
    from r1.c3 import release_prerequisites
    release_prerequisites.check_prerequisites(tier, committed, root=root)
    if artefact_root is None:
        raise A4FreezeError("the A4 secondary reader requires the protected artifact root")
    checked = check_disposition(committed["a4_disposition_path"], committed["a4_disposition_sha256"], root=root,
                                artefact_root=artefact_root, verify_artifacts=True, allow_test_release_row=True)
    record = parse_record(r._committed(checked["path"], root).decode("utf-8"))
    data = _artifact(Path(artefact_root), record["arm"]["predictions"], "A4 secondary predictions")
    obj = _json(data, "A4 secondary predictions")
    if not isinstance(obj, dict) or set(obj) != {"schema", "arm", "predictions"} or \
            obj.get("schema") != PRED_SCHEMA or obj.get("arm") != "A4" or \
            not isinstance(obj.get("predictions"), dict) or len(obj["predictions"]) != 6658:
        raise A4FreezeError("A4 secondary predictions do not match the bound record")
    return obj["predictions"]


def _parse_authorization(data: bytes) -> dict:
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise A4FreezeError("A4 authorization is not UTF-8") from exc
    if "**Unsigned.**" in text or "approved: false" in text:
        raise A4FreezeError("A4 authorization is not signed")
    return _key_value_block(text, "A4 authorization")


def _validate_authorization_fields(auth: dict, *, amendment_sha256: str, inputs_sha256: str | None = None,
                                   n_predictions: int | None = None) -> None:
    if set(auth) != AUTHORIZATION_KEYS or auth["approved"] != "true" or auth["plan_row"] != AUTH_ROW or \
            not isinstance(auth["run_id"], str) or not auth["run_id"] or auth["run_id"].startswith("<") or \
            not re.fullmatch(COMMIT, auth["code_commit"]) or not re.fullmatch(COMMIT, auth["code_review_commit"]) or \
            not re.fullmatch(HEX, auth["inputs_manifest_sha256"]) or \
            not re.fullmatch(HEX, auth["a4_amendment_sha256"]) or \
            auth["primary_arms_record_sha256"] != PRIMARY_RECORD_SHA256 or auth["n_predictions"] != "6658" or \
            not auth["signed_by"] or auth["signed_by"].startswith("<") or \
            auth["calibration_target"] != CALIBRATION_TARGET or \
            not re.fullmatch(r"(?:\d+(?:\.\d+)?|\.\d+)", auth["fallback_limit_percent"]) or \
            float(auth["fallback_limit_percent"]) != 1 or auth["fallback_reasons"] != C.SIGNED_FALLBACK_REASONS or \
            auth["max_attempts"] != "2" or not auth["retry_policy"] or auth["retry_policy"].startswith("<") or \
            not auth["template_path"] or auth["template_path"].startswith("<") or \
            not Path(auth["template_path"]).is_absolute() or "\x00" in auth["template_path"] or \
            not auth["preflight_measurement_path"] or auth["preflight_measurement_path"].startswith("<") or \
            not Path(auth["preflight_measurement_path"]).is_absolute() or \
            "\x00" in auth["preflight_measurement_path"] or \
            not re.fullmatch(UTC, auth["signed_utc"]) or \
            not re.fullmatch(r"(?:\d+(?:\.\d+)?|\.\d+)", auth["reporting_threshold_held_device_hours"]) or \
            float(auth["reporting_threshold_held_device_hours"]) != 8 or \
            not re.fullmatch(r"\d+", auth["admission_min_free_mib"]) or \
            int(auth["admission_min_free_mib"]) < MIN_ADMISSION_FREE_MIB or \
            any(not re.fullmatch(HEX, auth[key]) for key in
                ("model_sha256", "server_sha256", "template_sha256", "a1_constants_sha256",
                 "preflight_measurement_sha256")):
        raise A4FreezeError("A4 authorization is unsigned or malformed")
    if auth["model_sha256"] != C.DECIDED_MODEL_SHA256 or auth["server_sha256"] != C.DECIDED_SERVER_SHA256:
        raise A4FreezeError("A4 authorization model/server digest differs from the decided pins")
    if auth["a4_amendment_sha256"] != amendment_sha256:
        raise A4FreezeError("A4 authorization binds another preregistration amendment")
    if inputs_sha256 is not None and auth["inputs_manifest_sha256"] != inputs_sha256:
        raise A4FreezeError("A4 authorization binds another inputs manifest")
    if n_predictions is not None and auth["n_predictions"] != str(n_predictions):
        raise A4FreezeError("A4 authorization binds another prediction roster size")


def _validate_record_bindings(record: dict, *, primary_path: str, primary_sha256: str,
                              amendment: dict) -> dict:
    """Pure structural and cross-pin checks shared by live and sealed readers."""
    if not isinstance(record, dict) or set(record) != RECORD_KEYS or record.get("schema") != SCHEMA:
        raise A4FreezeError("A4 supplementary record has the wrong schema or keys")
    _pin(record["primary_record"], "A4 primary_record", path_re=A4_RECORD_PATH_RE)
    if record["primary_record"] != {"path": primary_path, "sha256": primary_sha256}:
        raise A4FreezeError("A4 record does not bind the confirmed primary record")
    _pin(record["amendment"], "A4 amendment", path_re=A4_AMENDMENT_PATH_RE)
    if record["amendment"] != {"path": amendment["path"], "sha256": amendment["sha256"]}:
        raise A4FreezeError("A4 record binds another amendment")
    _pin(record["authorization"], "A4 authorization", path_re=A4_AMENDMENT_PATH_RE)
    _pin(record["inputs_manifest"], "A4 inputs_manifest")
    _pin(record["completion_receipt"], "A4 completion_receipt")
    arm = record["arm"]
    if not isinstance(arm, dict) or set(arm) != ARM_KEYS or arm.get("name") != "A4" or \
            arm.get("role") != "secondary" or arm.get("calibration_mode") != "isotonic" or \
            not re.fullmatch(COMMIT, str(arm.get("code_commit", ""))) or \
            not _is_int(arm.get("n_predictions")) or arm["n_predictions"] != 6658:
        raise A4FreezeError("A4 record arm has the wrong identity, role, commit or roster size")
    for key in ("checkpoint", "calibration", "predictions"):
        _pin(arm[key], f"A4 arm.{key}")
    _pin(arm["preselect"], "A4 arm.preselect", path_re=PRESELECT_PATH_RE)
    for key in ("inputs_manifest", "completion_receipt"):
        _relative(record[key]["path"], f"A4 {key}")
    for key in ("checkpoint", "calibration", "predictions"):
        _relative(arm[key]["path"], f"A4 arm.{key}")
    return arm


def _validate_omission_bindings(record: dict, *, primary_path: str, primary_sha256: str,
                                amendment: dict) -> None:
    """Pure omission checks shared by live and sealed historical readers."""
    if not isinstance(record, dict) or set(record) != OMISSION_KEYS or record.get("schema") != OMISSION_SCHEMA:
        raise A4FreezeError("A4 omission record has the wrong schema or keys")
    _pin(record["primary_record"], "A4 omission primary_record", path_re=A4_RECORD_PATH_RE)
    if record["primary_record"] != {"path": primary_path, "sha256": primary_sha256}:
        raise A4FreezeError("A4 omission binds another primary record")
    _pin(record["amendment"], "A4 omission amendment", path_re=A4_AMENDMENT_PATH_RE)
    if record["amendment"] != {"path": amendment["path"], "sha256": amendment["sha256"]}:
        raise A4FreezeError("A4 omission binds another amendment")
    if record.get("approved") is not True or record.get("frozen") is not True or \
            not isinstance(record.get("reason"), str) or not record["reason"].strip() or \
            not isinstance(record.get("signed_by"), str) or not record["signed_by"] or \
            record["signed_by"].startswith("<") or not re.fullmatch(UTC, str(record.get("signed_utc", ""))):
        raise A4FreezeError("A4 omission is not signed, frozen and reasoned")


def check_run_authorization(path: str, sha256: str | None = None, *, root=None, amendment: dict | None = None,
                            inputs_sha256: str | None = None, n_predictions: int | None = None) -> dict:
    """Verify the signed run authorization before any feature or label access."""
    r = _release()
    root = Path(root or r.REPO)
    if not re.fullmatch(A4_AMENDMENT_PATH_RE, path):
        raise A4FreezeError("A4 authorization path is invalid")
    data = r._committed(path, root)
    digest = _sha(data)
    if sha256 is not None and digest != sha256:
        raise A4FreezeError("A4 authorization SHA-256 differs from its pin")
    rows = _rows(root)
    _published(root, path, data, rows, (AUTH_ROW,))
    decision = _authority_row(root, AUTH_ROW)
    match = re.fullmatch(_auth_pattern(), decision)
    if match is None or match.group("path") != path or match.group("sha256") != digest:
        raise A4FreezeError("R1-A4-PREDICT-ONLY is malformed or binds another authorization")
    amendment = amendment or check_amendment(root)
    auth = _parse_authorization(data)
    _validate_authorization_fields(auth, amendment_sha256=amendment["sha256"],
                                   inputs_sha256=inputs_sha256, n_predictions=n_predictions)
    verify_code_review_commits(root, auth["code_commit"], auth["code_review_commit"])
    return {"path": path, "sha256": digest, "fields": auth}


def check_record(record: dict, *, root=None, artefact_root=None, amendment: dict | None = None,
                 verify_artifacts: bool = True, allow_test_release_row: bool = False,
                 measurement_loader=None) -> dict:
    """Check one A4 supplementary record; full checking requires its artifact root."""
    r = _release()
    root = Path(root or r.REPO)
    _reject_published_omission(root)
    amendment = amendment or check_amendment(root)
    arm = _validate_record_bindings(record, primary_path=PRIMARY_RECORD_PATH,
                                    primary_sha256=PRIMARY_RECORD_SHA256, amendment=amendment)
    auth_info = check_run_authorization(record["authorization"]["path"], record["authorization"]["sha256"],
                                        root=root, amendment=amendment,
                                        inputs_sha256=record["inputs_manifest"]["sha256"],
                                        n_predictions=arm["n_predictions"])
    auth = auth_info["fields"]
    if arm["code_commit"] != auth["code_commit"]:
        raise A4FreezeError("A4 authorization and record bind different code commits")
    preselect_data = r._committed(arm["preselect"]["path"], root)
    if _sha(preselect_data) != arm["preselect"]["sha256"]:
        raise A4FreezeError("A4 PRE-SELECT file differs from its committed pin")
    preselect_obj = _json(preselect_data, "A4 PRE-SELECT file")
    try:
        preselect_obj = C.validate_preselect(preselect_obj)
    except C.ContractError as exc:
        raise A4FreezeError(str(exc)) from exc
    preselect_summary = {"choice": "A4", "dev_values": preselect_obj["dev_values"]}
    preselect_detail = {"per_node": preselect_obj["per_node"], "left_out": preselect_obj["left_out"]}
    releases = test_release_rows(root)
    if any(releases.values()) and not allow_test_release_row:
        raise A4FreezeError("A4 supplementary record cannot be accepted after any test-release row is present")
    if verify_artifacts:
        if artefact_root is None:
            raise A4FreezeError("A4 artifact root is required for a full record check")
        artefact_root = Path(artefact_root)
        primary = _primary_record(root)
        from r1.c3.p3_split import T0_NODES
        try:
            C.validate_preselect(preselect_obj, expected_nodes=set(T0_NODES) |
                                 set(primary.get("t1", {}).get("suites", {})))
        except C.ContractError as exc:
            raise A4FreezeError(str(exc)) from exc
        if auth["a1_constants_sha256"] != primary["rule_arms"]["A1"]["constants"]["sha256"]:
            raise A4FreezeError("A4 authorization binds different A1 constants")
        expected = {"root": root, "code_commit": arm["code_commit"],
                    "code_review_commit": auth["code_review_commit"], "run_id": auth["run_id"],
                    "signed_utc": auth["signed_utc"], "fallback_limit_percent": float(auth["fallback_limit_percent"]),
                    "max_attempts": int(auth["max_attempts"]), "calibration_target": auth["calibration_target"],
                    "model_sha256": auth["model_sha256"], "server_sha256": auth["server_sha256"],
                    "template_path": auth["template_path"], "template_sha256": auth["template_sha256"],
                    "admission_min_free_mib": int(auth["admission_min_free_mib"]),
                    "preflight_measurement_path": auth["preflight_measurement_path"],
                    "preflight_measurement_sha256": auth["preflight_measurement_sha256"],
                    "fallback_reasons": frozenset(auth["fallback_reasons"].split(","))}
        manifest = _json(_artifact(artefact_root, record["inputs_manifest"], "A4 inputs manifest"),
                         "A4 inputs manifest")
        _check_runtime(_artifact(artefact_root, arm["checkpoint"], "A4 checkpoint"), manifest)
        calibration = _check_calibration(_artifact(artefact_root, arm["calibration"], "A4 calibration"), manifest)
        completion_data = _artifact(artefact_root, record["completion_receipt"], "A4 completion receipt")
        completion = _json(completion_data, "A4 completion receipt")
        if not isinstance(completion, dict) or set(completion) != COMPLETION_KEYS:
            raise A4FreezeError("A4 completion receipt has the wrong keys")
        _reject_development(completion)
        _pin(completion.get("raw_answers"), "A4 raw answers")
        raw_answers = _artifact(artefact_root, completion["raw_answers"], "A4 raw answers")
        fallback = _check_predictions(_artifact(artefact_root, arm["predictions"], "A4 predictions"), manifest,
                                      artefact_root, primary, expected, calibration, raw_answers)
        _check_completion(completion_data, record, manifest, artefact_root, expected, calibration, fallback,
                          preselect_summary, preselect_detail, measurement_loader=measurement_loader)
    return {"schema": SCHEMA, "n_predictions": arm["n_predictions"],
            "artifacts_verified": bool(verify_artifacts),
            "host_evidence_verified": bool(verify_artifacts), "verification_scope": VERIFICATION_SCOPE}


def _published_supplementary_records(root: Path) -> list[str]:
    try:
        matches = _git("grep", "-l", "-F", RECORD_HEADER, "refs/remotes/origin/main", "--",
                       "docs/r1", root=root).decode().splitlines()
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:
            return []
        raise A4FreezeError("cannot enumerate published A4 records") from exc
    except (OSError, UnicodeError) as exc:
        raise A4FreezeError("cannot enumerate published A4 records") from exc
    out = []
    for match in matches:
        prefix = "refs/remotes/origin/main:"
        if not match.startswith(prefix):
            raise A4FreezeError("unexpected published A4 record path")
        name = match[len(prefix):]
        try:
            text = _git("show", f"refs/remotes/origin/main:{name}", root=root).decode("utf-8")
            if not text.startswith(RECORD_HEADER):
                continue
            record = parse_record(text)
        except (A4FreezeError, UnicodeError, ValueError, subprocess.CalledProcessError) as exc:
            raise A4FreezeError(f"published A4 record {name} is malformed") from exc
        if record.get("schema") == SCHEMA:
            out.append(name)
    return sorted(out)


def _published_omission_records(root: Path) -> list[str]:
    try:
        matches = _git("grep", "-l", "-F", OMISSION_HEADER, "refs/remotes/origin/main", "--",
                       "docs/r1", root=root).decode().splitlines()
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:
            return []
        raise A4FreezeError("cannot enumerate published A4 omission records") from exc
    except (OSError, UnicodeError) as exc:
        raise A4FreezeError("cannot enumerate published A4 omission records") from exc
    out = []
    for match in matches:
        prefix = "refs/remotes/origin/main:"
        if not match.startswith(prefix):
            raise A4FreezeError("unexpected published A4 omission path")
        name = match[len(prefix):]
        try:
            text = _git("show", f"refs/remotes/origin/main:{name}", root=root).decode("utf-8")
            if not text.startswith(OMISSION_HEADER):
                continue
            record = parse_record(text)
        except (A4FreezeError, UnicodeError, ValueError, subprocess.CalledProcessError) as exc:
            raise A4FreezeError(f"published A4 omission {name} is malformed") from exc
        if record.get("schema") == OMISSION_SCHEMA:
            out.append(name)
    return sorted(out)


def _reject_published_omission(root: Path) -> None:
    if _published_omission_records(root) or any(key == OMISSION_CONFIRM_ROW for key, _ in _rows(root)):
        raise A4FreezeError("A4 cannot be included after a signed omission was published")


def check_omission(record: dict, *, root=None, amendment: dict | None = None) -> dict:
    r = _release()
    root = Path(root or r.REPO)
    amendment = amendment or check_amendment(root)
    _validate_omission_bindings(record, primary_path=PRIMARY_RECORD_PATH,
                                primary_sha256=PRIMARY_RECORD_SHA256, amendment=amendment)
    if _published_supplementary_records(root):
        raise A4FreezeError("A4 omission is invalid after a supplementary record was published")
    return {"schema": OMISSION_SCHEMA, "reason": record["reason"], "artifacts_verified": True}


def check_disposition(path: str, sha256: str, *, root=None, artefact_root=None,
                      verify_artifacts: bool = True, allow_test_release_row: bool = False) -> dict:
    """Check a committed supplementary record or signed omission bound by a release row."""
    r = _release()
    root = Path(root or r.REPO)
    if not re.fullmatch(A4_RECORD_PATH_RE, path) or not re.fullmatch(HEX, str(sha256)) or \
            "draft" in path.lower():
        raise A4FreezeError("A4 disposition path or SHA-256 is malformed or names a draft")
    data = r._committed(path, root)
    if _sha(data) != sha256:
        raise A4FreezeError("A4 disposition record differs from its release-row pin")
    _published(root, path, data, _rows(root), ())
    record = parse_record(data.decode("utf-8"))
    if not isinstance(record, dict):
        raise A4FreezeError("A4 disposition is not an object")
    if record.get("schema") == SCHEMA:
        if _published_supplementary_records(root) != [path]:
            raise A4FreezeError("exactly one published A4 supplementary record is allowed")
        result = check_record(record, root=root, artefact_root=artefact_root, verify_artifacts=verify_artifacts,
                              allow_test_release_row=allow_test_release_row)
        return {**result, "kind": "supplementary", "path": path, "sha256": sha256,
                "preselect": record["arm"]["preselect"]}
    if record.get("schema") == OMISSION_SCHEMA:
        result = check_omission(record, root=root)
        return {**result, "kind": "omission", "path": path, "sha256": sha256}
    raise A4FreezeError("A4 disposition schema is neither supplementary freeze nor signed omission")


def _review_accepted(path: str, digest: str, root: Path, expected: dict) -> None:
    data = _release()._committed(path, root)
    if _sha(data) != digest:
        raise A4FreezeError("A4 independent review differs from its confirm row")
    try:
        C.accepted_review_binding(data, expected)
    except C.ContractError as exc:
        raise A4FreezeError(str(exc)) from exc


def check_publication(path: str, sha256: str, kind: str, *, root=None) -> dict:
    """Verify the non-circular author confirm row for a published A4 disposition."""
    r = _release()
    root = Path(root or r.REPO)
    rows = _rows(root)
    if kind == "supplementary":
        row_id = SUPPLEMENTARY_CONFIRM_ROW
        decisions = _authority_row(root, row_id)
        pattern = (rf"A4 supplementary record `{re.escape(path)}` sha256 `{re.escape(sha256)}` is confirmed; "
                   rf"host check `(?P<host_path>{HOST_PATH})` "
                   rf"sha256 `(?P<host_sha256>{HEX})` and independent review `(?P<review_path>{REVIEW_PATH})` "
                   rf"sha256 `(?P<review_sha256>{HEX})` accepted it; implementation commit `(?P<commit>{COMMIT})`\.")
        match = re.fullmatch(pattern, decisions)
        if match is None:
            raise A4FreezeError(f"{row_id} is malformed")
        record = parse_record(r._committed(path, root).decode("utf-8"))
        if match.group("commit") != record["arm"]["code_commit"]:
            raise A4FreezeError("A4 confirm row binds another implementation commit")
        supersession = check_supersession(root)
        _enforce_pre_release(root, [path, match.group("host_path"), match.group("review_path"),
                                    record["amendment"]["path"], record["authorization"]["path"],
                                    record["arm"]["preselect"]["path"], supersession["path"]],
                             [row_id, AUTH_ROW, AMENDMENT_ROW, SUPERSESSION_ROW])
        _published(root, path, r._committed(path, root), rows, (row_id,))
        host = _json(r._committed(match.group("host_path"), root), "A4 host check")
        _reject_development(host)
        checker_sha = _sha(r._committed(A4_FREEZE_PATH, root))
        if not isinstance(host, dict) or set(host) != HOST_CHECK_KEYS or \
                host.get("schema") != HOST_CHECK_SCHEMA or host.get("pass") is not True or \
                host.get("record_sha256") != sha256 or host.get("code_commit") != match.group("commit") or \
                not _is_int(host.get("n_predictions")) or host["n_predictions"] != 6658 or \
                host.get("artifacts_verified") is not True or host.get("host_evidence_verified") is not True or \
                host.get("verification_scope") != VERIFICATION_SCOPE or \
                host.get("checker_code_sha256") != checker_sha or \
                _sha(r._committed(match.group("host_path"), root)) != match.group("host_sha256"):
            raise A4FreezeError("A4 host check is missing, changed, stale or not passing")
        _review_accepted(match.group("review_path"), match.group("review_sha256"), root,
                         {"record_sha256": sha256, "code_commit": match.group("commit"),
                          "checker_code_sha256": checker_sha, "host_check_sha256": match.group("host_sha256")})
        _published(root, match.group("review_path"), r._committed(match.group("review_path"), root), rows, (row_id,))
        _published(root, match.group("host_path"), r._committed(match.group("host_path"), root), rows, (row_id,))
        _published(root, record["arm"]["preselect"]["path"],
                   r._committed(record["arm"]["preselect"]["path"], root), rows, (row_id,))
        return {"status": "confirmed", "host_check_path": match.group("host_path"),
                "review_path": match.group("review_path"), "implementation_commit": match.group("commit")}
    if kind == "omission":
        row_id = OMISSION_CONFIRM_ROW
        decisions = _authority_row(root, row_id)
        pattern = (rf"A4 omission record `{re.escape(path)}` sha256 `{re.escape(sha256)}` is confirmed before the first "
                   rf"test-label or evaluation-value release; independent review `(?P<review_path>{REVIEW_PATH})` "
                   rf"sha256 `(?P<review_sha256>{HEX})` accepted the omission\.")
        match = re.fullmatch(pattern, decisions)
        if match is None:
            raise A4FreezeError(f"{row_id} is malformed")
        record = parse_record(r._committed(path, root).decode("utf-8"))
        supersession = check_supersession(root)
        _enforce_pre_release(root, [path, match.group("review_path"), record["amendment"]["path"],
                                    supersession["path"]],
                             [row_id, AMENDMENT_ROW, SUPERSESSION_ROW])
        _review_accepted(match.group("review_path"), match.group("review_sha256"), root,
                         {"record_sha256": sha256, "amendment_sha256": record["amendment"]["sha256"]})
        _published(root, path, r._committed(path, root), rows, (row_id,))
        _published(root, match.group("review_path"), r._committed(match.group("review_path"), root), rows, (row_id,))
        return {"status": "confirmed", "review_path": match.group("review_path")}
    raise A4FreezeError("unknown A4 disposition kind")


def assemble_record(*, primary_record: str | None = None, amendment_path: str, authorization_path: str,
                    inputs_manifest: str, completion_receipt: str, checkpoint: str, calibration: str,
                    predictions: str, preselect: str, code_commit: str, root=None, artefact_root=None) -> dict:
    """Assemble a supplementary record from sealed artifacts, then fully check it."""
    if artefact_root is None:
        raise A4FreezeError("artefact_root is required to assemble an A4 record")
    artefact_root = Path(artefact_root)
    root = Path(root or _release().REPO)
    primary_record = primary_record or PRIMARY_RECORD_PATH
    def pin(path):
        file = _safe_artifact(artefact_root, path, "A4 artifact")
        return {"path": path, "sha256": _sha(file.read_bytes())}
    _json(_safe_artifact(artefact_root, inputs_manifest, "A4 inputs manifest").read_bytes(),
          "A4 inputs manifest")
    preselect_data = _release()._committed(preselect, root)
    record = {"schema": SCHEMA,
              "primary_record": {"path": primary_record, "sha256": PRIMARY_RECORD_SHA256},
              "amendment": {"path": amendment_path, "sha256": _sha(_release()._committed(amendment_path, root))},
              "authorization": {"path": authorization_path,
                                "sha256": _sha(_release()._committed(authorization_path, root))},
              "inputs_manifest": pin(inputs_manifest), "completion_receipt": pin(completion_receipt),
              "arm": {"name": "A4", "role": "secondary", "calibration_mode": "isotonic",
                      "code_commit": code_commit, "checkpoint": pin(checkpoint), "calibration": pin(calibration),
                      "predictions": pin(predictions), "n_predictions": 6658,
                      "preselect": {"path": preselect, "sha256": _sha(preselect_data)}}}
    check_record(record, root=root, artefact_root=artefact_root)
    return record


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="A4 supplementary freeze assembler/checker")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("render", "dry-run"):
        p = sub.add_parser(name)
        p.add_argument("--amendment", required=True)
        p.add_argument("--authorization", required=True)
        p.add_argument("--inputs-manifest", required=True)
        p.add_argument("--completion-receipt", required=True)
        p.add_argument("--checkpoint", required=True)
        p.add_argument("--calibration", required=True)
        p.add_argument("--predictions", required=True)
        p.add_argument("--preselect", required=True)
        p.add_argument("--code-commit", required=True)
        p.add_argument("--artefact-root", required=True)
        p.add_argument("--repo-root", default=str(_release().REPO))
        if name == "render":
            p.add_argument("--out", required=True)
    p = sub.add_parser("check")
    p.add_argument("--record", required=True)
    p.add_argument("--artefact-root", required=True)
    p.add_argument("--repo-root", default=str(_release().REPO))
    p.add_argument("--published", action="store_true")
    p.add_argument("--host-check-out")
    a = ap.parse_args(argv)
    root = Path(a.repo_root)
    if a.cmd in ("render", "dry-run"):
        record = assemble_record(amendment_path=a.amendment, authorization_path=a.authorization,
                                 inputs_manifest=a.inputs_manifest, completion_receipt=a.completion_receipt,
                                 checkpoint=a.checkpoint, calibration=a.calibration, predictions=a.predictions,
                                 preselect=a.preselect, code_commit=a.code_commit, root=root, artefact_root=a.artefact_root)
        if a.cmd == "dry-run":
            print(json.dumps(record, indent=1, sort_keys=True))
        else:
            out = Path(a.out)
            if out.exists():
                raise A4FreezeError(f"refusing to overwrite {out}")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_record(record))
            check_record(parse_record(out.read_text()), root=root, artefact_root=a.artefact_root)
            print(json.dumps({"record": str(out), "sha256": _sha(out.read_bytes())}, indent=1))
    else:
        if a.published:
            data = _release()._committed(a.record, root)
        else:
            from r1.c3.analysis_guard import refuse_sealed
            record_path = Path(a.record)
            if not record_path.is_absolute():
                record_path = root / record_path
            refuse_sealed(record_path)
            if record_path.is_symlink() or not record_path.is_file() or \
                    not record_path.resolve().is_relative_to(root.resolve()):
                raise A4FreezeError("A4 record is absent, redirected or outside the repository root")
            data = record_path.read_bytes()
        record = parse_record(data.decode("utf-8"))
        if record.get("schema") == SCHEMA:
            result = check_record(record, root=root, artefact_root=a.artefact_root)
            if a.host_check_out:
                out = Path(a.host_check_out)
                if out.exists():
                    raise A4FreezeError(f"refusing to overwrite {out}")
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps({"schema": HOST_CHECK_SCHEMA, "pass": True,
                                           "record_sha256": _sha(data),
                                           "code_commit": record["arm"]["code_commit"],
                                           "n_predictions": record["arm"]["n_predictions"],
                                           "artifacts_verified": True, "host_evidence_verified": True,
                                           "checker_code_sha256": _sha(Path(__file__).read_bytes()),
                                           "verification_scope": VERIFICATION_SCOPE},
                                          indent=1, sort_keys=True) + "\n")
        elif record.get("schema") == OMISSION_SCHEMA:
            result = check_omission(record, root=root)
        else:
            raise A4FreezeError("unknown A4 record schema")
        print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
