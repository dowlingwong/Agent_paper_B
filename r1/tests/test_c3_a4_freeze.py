"""Synthetic A4 staged-freeze, release grammar and prerequisite checks.

No real label, evaluation, prediction or credential is opened. The full roster is
synthetic and generated in pytest's temporary directory.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest

from r1.c3 import a4_freeze as AF
from r1.c3 import analysis_guard, p3_split, release as R, release_checks
try:
    from r1.c3 import release_prerequisites as RP
except ImportError:  # runner split keeps the original release.py and no RP module
    RP = None
from r1.c3.prior_model import typed_to_bins

import test_c3_release as T


def sha(data):
    return hashlib.sha256(data).hexdigest()


def g5_tail_row(p, commit=None):
    digest = sha(p.root.joinpath(R.G5_TAILS_AMENDMENT_PATH).read_bytes())
    return (f"Use the reviewed G.5 tail-law amendment `{R.G5_TAILS_AMENDMENT_PATH}` "
            f"sha256 `{digest}` with implementation commit `{commit or p.code}`.")


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")
    return sha(path.read_bytes())


def runtime_flags(model="synthetic-gemma", port=18999):
    return ["-m", model, "--host", "127.0.0.1", "--port", str(port),
            "-c", "32768", "-ngl", "999", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0",
            "--jinja", "--chat-template-kwargs", '{"enable_thinking":false}', "--no-webui"]


@pytest.fixture
def paper(tmp_path, monkeypatch):
    p = T.Paper(tmp_path / "paper")
    postfreeze = Path(__file__).resolve().parents[2] / "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
    p.write("docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md", postfreeze.read_text())
    tails = Path(__file__).resolve().parents[2] / "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md"
    if not (p.root / "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md").exists():
        p.write("docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md", tails.read_text())
    for code_path in (AF.A4_CONTRACT_PATH, AF.A4_FREEZE_PATH):
        p.write(code_path, (Path(__file__).resolve().parents[2] / code_path).read_text())
    monkeypatch.setattr(R, "REPO", p.root)
    monkeypatch.setattr(analysis_guard, "REPO", p.root)
    monkeypatch.setattr(release_checks, "INTEGRITY_CHECKS", {"sweep2": T._fake_integrity, "sweep1": T._fake_integrity})
    monkeypatch.setattr(release_checks, "__file__", str(p.root / R.CHECKS_PATH))
    return p


def _instance(node, split):
    assignment = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(p3_split.P3_SPLIT_V2_SHA256)))
    seeds = (p3_split.t0_instance_seed(node, k) for k in range(18)) if node in p3_split.T0_NODES else \
        range(5101, 5113)
    for seed in seeds:
        instance = p3_split.instance_id(node, seed)
        if assignment[instance]["split"] == split:
            return instance
    raise AssertionError(f"no {split} instance for {node}")


def _primary(p, tmp_path, monkeypatch):
    root = tmp_path / "a4-artifacts"
    sources, rows_by_source = {}, {}
    for source, node in (("sweep2", "digits_mlp"), ("g5", "mlab_cifar10")):
        train_instance, dev_instance = _instance(node, "train"), _instance(node, "dev")
        rows = []
        for i in range(3329):
            instance = train_instance if i < 1664 else dev_instance
            rows.append({"proposal_id": f"{source}:{instance}:t{i:04d}", "instance": instance,
                         "instance_seed": int(instance.rsplit("__s", 1)[1]),
                         "node": node, "incumbent_hash": f"{node}-r", "candidate_hash": f"{node}-c{i}",
                         "noop": source == "sweep2" and i == 0, "duplicate": False,
                         "metric": "FORBIDDEN_METRIC_SENTINEL", "features": {"budget_frac_left": 1.0}})
        path = root / "inputs" / f"{source}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows).encode()
        path.write_bytes(data)
        ids = [row["proposal_id"] for row in rows]
        sources[source] = {"path": f"inputs/{source}.jsonl", "sha256": sha(data), "n_rows": len(rows),
                           "ids_sha256": sha("".join(f"{pid}\n" for pid in sorted(ids)).encode())}
        rows_by_source[source] = rows
    dev_rows = [row for row in rows_by_source["sweep2"] if row["instance"] == _instance("digits_mlp", "dev")]
    duplicate_row = dev_rows[1]
    dev_rows[2]["duplicate"] = True
    sweep1_train_instance = _instance("digits_mlp", "train")
    wdbc_train_instance = _instance("openml_wdbc", "train")
    sweep1_rows = [{"proposal_id": f"sweep1:{sweep1_train_instance}:t9999", "instance": sweep1_train_instance,
                    "instance_seed": int(sweep1_train_instance.rsplit("__s", 1)[1]),
                    "node": duplicate_row["node"], "incumbent_hash": duplicate_row["incumbent_hash"],
                    "candidate_hash": duplicate_row["candidate_hash"], "metric": "FORBIDDEN_METRIC_SENTINEL", "features": {}},
                   {"proposal_id": f"sweep1:{wdbc_train_instance}:t9999", "instance": wdbc_train_instance,
                    "instance_seed": int(wdbc_train_instance.rsplit("__s", 1)[1]),
                    "node": "openml_wdbc", "incumbent_hash": "wdbc-r", "candidate_hash": "wdbc-c",
                    "metric": "FORBIDDEN_METRIC_SENTINEL", "features": {}}]
    sweep1_path = root / "inputs" / "sweep1.jsonl"
    sweep1_path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in sweep1_rows))
    sweep1_sha = sha(sweep1_path.read_bytes())
    a1 = {"digits_mlp": [0.2] + [0.8 / 11] * 11, "mlab_cifar10": [0.1] + [0.9 / 11] * 11}
    split = {"path": "r1/c3/splits/c3_p3_split_v2.json", "sha256": p3_split.P3_SPLIT_V2_SHA256}
    constants = {"path": "synthetic/a1.json", "sha256": "5" * 64}
    receipts = {}
    for source, tier in (("sweep2", "T0"), ("g5", "T1")):
        rel = f"receipts/{source}.json"
        split_sha = p3_split.P3_SPLIT_SHA256 if source == "sweep2" else p3_split.P3_SPLIT_V2_SHA256
        receipts[source] = {"path": rel, "sha256": write_json(root / rel, {
            "schema": R.RECEIPT_SCHEMA, "source": source, "tier": tier, "stage": "traindev",
            "split_sha256": split_sha, "counts": {"evaluation_rows": 0}})}
    primary = {"schema": "r1_c3_arms_frozen/v1", "secondary_arms": [], "arms": {},
               "decisions": {"ARMS-SECONDARY": AF.STAGED_ROW}, "rule_arms": {"A1": {"constants": constants,
                                                                                 "vectors": a1}},
               "label_tables": {source: {"proposals_sha256": entry["sha256"],
                                          "receipt_sha256": receipts[source]["sha256"]}
                                 for source, entry in sources.items()},
               "feature_tables": {"sweep1": {"arms_proposals_sha256": sweep1_sha}},
               "t0_nodes": ["digits_mlp"], "t1": {"suites": {"mlab_cifar10": "MLAgentBench"}},
               "split_file": split}
    path = "docs/r1/arms_frozen/A4_PRIMARY_SYNTHETIC.md"
    p.write(path, "# synthetic primary\n\n```json\n" + json.dumps(primary, indent=1, sort_keys=True) + "\n```\n")
    primary_commit = p.commit("synthetic primary record")
    p.publish()
    monkeypatch.setattr(AF, "PRIMARY_RECORD_PATH", path)
    monkeypatch.setattr(AF, "PRIMARY_RECORD_SHA256", sha(p.root.joinpath(path).read_bytes()))
    return root, sources, rows_by_source, primary, primary_commit


def _amendment(p):
    path = "docs/r1/authorizations/A4_AMENDMENT_SYNTHETIC.md"
    postfreeze_path = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
    postfreeze_sha = sha(p.root.joinpath(postfreeze_path).read_bytes())
    text = ("# Synthetic signed A4 amendment\n\n**Signed by the synthetic author.**\n\n"
            f"Base preregistration `{R.PREREG_PATH}` sha256 `{p.prereg_sha}`.\n"
            f"Post-freeze amendment `{postfreeze_path}` sha256 `{postfreeze_sha}`.\n"
            f"Primary record `{AF.PRIMARY_RECORD_PATH}` sha256 `{AF.PRIMARY_RECORD_SHA256}`.\n"
            f"Under {AF.STAGED_ROW}; release definition follows R1-A4-DECISIONS and the first "
            "R1-S2-LABELS-TEST-RELEASE or R1-T1-LABELS-TEST-RELEASE row.\n")
    p.write(path, text)
    digest = sha(p.root.joinpath(path).read_bytes())
    p.commit("synthetic signed A4 amendment")
    p.plan([(AF.STAGED_ROW, "synthetic staged freeze"),
            (AF.AMENDMENT_ROW, AF.amendment_row_text(path, digest))])
    return path, digest


def test_signed_amendment_row_allows_accepted_draft_annotation(paper, tmp_path, monkeypatch):
    _primary(paper, tmp_path, monkeypatch)
    amendment = _amendment(paper)
    plain = AF.amendment_row_text(amendment[0], amendment[1])
    annotated = plain.replace(
        f"(sha256 `{amendment[1]}`).",
        f"(sha256 `{amendment[1]}`; accepted draft `13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b` @ `77b028dbe`).",
        1)
    assert annotated != plain
    paper.plan([(AF.STAGED_ROW, "synthetic staged freeze"), (AF.AMENDMENT_ROW, annotated)])
    assert AF.check_amendment(paper.root)["sha256"] == amendment[1]


def test_signed_amendment_header_allows_bold_signature_phrase_only(paper, tmp_path, monkeypatch):
    _primary(paper, tmp_path, monkeypatch)
    path, _ = _amendment(paper)
    text = (paper.root / path).read_text()
    original = "**Signed by the synthetic author.**"
    signed = '**Signed by the author on 10 Dec 2026** ("synthetic author quote") and published under the signed row.'
    assert original in text
    paper.write(path, text.replace(original, signed, 1))
    digest = sha((paper.root / path).read_bytes())
    paper.commit("synthetic actual-shape signed amendment header")
    paper.plan([(AF.STAGED_ROW, "synthetic staged freeze"),
                (AF.AMENDMENT_ROW, AF.amendment_row_text(path, digest))])
    assert AF.check_amendment(paper.root)["sha256"] == digest
    paper.write(path, text.replace(original, "**Unsigned.**", 1))
    unsigned_digest = sha((paper.root / path).read_bytes())
    paper.commit("synthetic unsigned amendment header")
    paper.plan([(AF.STAGED_ROW, "synthetic staged freeze"),
                (AF.AMENDMENT_ROW, AF.amendment_row_text(path, unsigned_digest))])
    with pytest.raises(AF.A4FreezeError, match="not signed"):
        AF.check_amendment(paper.root)


def _supersession(p, amendment, original_release=None):
    p.code = subprocess.check_output(["git", "-C", str(p.root), "rev-parse", "HEAD"],
                                     stderr=subprocess.DEVNULL).decode().strip()
    path = "docs/r1/authorizations/G5_SUPERSESSION_SYNTHETIC.md"
    original_code = p.code
    if original_release is not None:
        current_release = p.root.joinpath(R.RELEASE_PATH).read_bytes()
        old_release = f"# synthetic old release.py pin {original_release}\n".encode()
        p.write(R.RELEASE_PATH, old_release.decode())
        text = p.root.joinpath(R.G5_TAILS_AMENDMENT_PATH).read_text()
        text = re.sub(r"^release_sha256: .+$", f"release_sha256: {sha(old_release)}", text, flags=re.M)
        p.write(R.G5_TAILS_AMENDMENT_PATH, text)
        original_code = p.commit("synthetic original release.py pin")
        p.write(R.RELEASE_PATH, current_release.decode())
        p.code = p.commit("synthetic replacement release.py")
    pin_paths = dict(R.G5_TAILS_CODE_PINS)
    pin_paths.update(a4_contract_sha256=AF.A4_CONTRACT_PATH,
                     a4_supplementary_sha256=AF.A4_FREEZE_PATH,
                     release_prerequisites_sha256=AF.RELEASE_PREREQUISITES_PATH)
    review_path = "docs/r1/reviews/G5_SUPERSESSION_CODE_REVIEW_SYNTHETIC.md"
    review_binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", "code_commit": p.code}
    p.write(review_path, "# Synthetic supersession code review\n\n```json\n" +
            json.dumps(review_binding, indent=1, sort_keys=True) +
            "\n```\n\nFINAL VERDICT: ACCEPTED @ synthetic\n")
    review_commit = p.commit("synthetic G.5 supersession code review")
    p.publish()
    fields = {"frozen": "true", "base_preregistration_sha256": p.prereg_sha,
              "original_amendment_sha256": sha(p.root.joinpath(R.G5_TAILS_AMENDMENT_PATH).read_bytes()),
              "implementation_commit": p.code, "code_review_commit": review_commit,
              **{key: sha(p.root.joinpath(code_path).read_bytes()) if p.root.joinpath(code_path).is_file()
                 else "f" * 64 for key, code_path in pin_paths.items()},
              "signed_by": "synthetic author", "frozen_utc": "2026-12-10T00:00:30Z"}
    p.write(path, "# Synthetic signed G.5 supersession\n\n**Signed by the synthetic author.**\n\n```text\n" +
            "".join(f"{key}: {value}\n" for key, value in fields.items()) + "```\n")
    digest = sha(p.root.joinpath(path).read_bytes())
    p.commit("synthetic signed G.5 code-pin supersession")
    p.plan([(R.G5_TAILS_AMENDMENT_ROW, g5_tail_row(p, original_code)),
            (AF.STAGED_ROW, "synthetic staged freeze"),
            (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
            (AF.SUPERSESSION_ROW, AF.supersession_row_text(path, digest, p.code))])
    return path, digest


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_supersession_resolves_a_changed_release_pin(paper, monkeypatch):
    paper.write(AF.PRIMARY_RECORD_PATH, "# synthetic confirmed primary record\n")
    monkeypatch.setattr(AF, "PRIMARY_RECORD_SHA256", sha(paper.root.joinpath(AF.PRIMARY_RECORD_PATH).read_bytes()))
    amendment = _amendment(paper)
    supersession = _supersession(paper, amendment, original_release="0" * 64)
    result = R.prereg_frozen(paper.root)
    assert result["g5_code_pin_supersession_sha256"] == supersession[1]
    assert result["g5_code_pin_supersession_path"] == supersession[0]


def _ensure_code_review(p):
    if not hasattr(p, "a4_code_commit"):
        dirty = subprocess.check_output(["git", "-C", str(p.root), "status", "--porcelain"],
                                        stderr=subprocess.DEVNULL).strip()
        if dirty:
            p.commit("synthetic A4 review base")
        code = subprocess.check_output(["git", "-C", str(p.root), "rev-parse", "HEAD"],
                                       stderr=subprocess.DEVNULL).decode().strip()
        path = "docs/r1/reviews/A4_CODE_REVIEW_SYNTHETIC.md"
        binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", "code_commit": code}
        p.write(path, "# Synthetic code review\n\n```json\n" + json.dumps(binding, indent=1, sort_keys=True) +
                "\n```\n\nFINAL VERDICT: ACCEPTED @ synthetic\n")
        review = p.commit("synthetic A4 code review")
        p.publish()
        p.a4_code_commit, p.a4_review_commit = code, review
    return p.a4_code_commit, p.a4_review_commit


def test_code_review_commit_must_follow_code_and_change_only_review_records(paper):
    code, review = _ensure_code_review(paper)
    AF.verify_code_review_commits(paper.root, code, review)
    with pytest.raises(AF.A4FreezeError, match="not distinct"):
        AF.verify_code_review_commits(paper.root, code, code)
    paper.write("r1/c3/a4_contract.py", paper.root.joinpath("r1/c3/a4_contract.py").read_text() + "\n# tamper\n")
    changed = paper.commit("synthetic code change after review")
    paper.publish()
    with pytest.raises(AF.A4FreezeError, match="only review records"):
        AF.verify_code_review_commits(paper.root, code, changed)


def test_code_review_commit_must_bind_the_exact_execution_code(paper):
    code, _ = _ensure_code_review(paper)
    path = "docs/r1/reviews/A4_CODE_REVIEW_SYNTHETIC.md"
    binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", "code_commit": "f" * 40}
    paper.write(path, "# Synthetic stale code review\n\n```json\n" + json.dumps(binding, indent=1, sort_keys=True) +
                "\n```\n\nFINAL VERDICT: ACCEPTED @ synthetic\n")
    stale = paper.commit("synthetic stale A4 code review")
    paper.publish()
    with pytest.raises(AF.A4FreezeError, match="exact execution code"):
        AF.verify_code_review_commits(paper.root, code, stale)


def _full_artifacts(p, root, sources, rows_by_source, primary):
    code, review = _ensure_code_review(p)
    ids = [row["proposal_id"] for source in ("sweep2", "g5") for row in rows_by_source[source]]
    inert, fallback = [ids[0]], [ids[1]]
    a1 = primary["rule_arms"]["A1"]["vectors"]
    valid_vector = list(typed_to_bins(0.0, 0.6, "tiny"))
    preds, raw_rows = {}, []
    for source in ("sweep2", "g5"):
        for row in rows_by_source[source]:
            pid = row["proposal_id"]
            if pid in inert:
                preds[pid] = [1.0] + [0.0] * 11
            elif pid in fallback:
                preds[pid] = a1[row["node"]]
                raw_rows.append({"proposal_id": pid, "status": "fallback", "reason": "parse_failed",
                                 "call_charged": True})
            else:
                preds[pid] = valid_vector
                raw_rows.append({"proposal_id": pid, "status": "valid", "call_charged": True,
                                 "answer": {"p_no_effect": 0.2, "p_positive": 0.6, "size": "tiny"}})
    runtime_core = {"model": "synthetic-gemma", "model_sha256": AF.C.DECIDED_MODEL_SHA256,
                    "server_sha256": AF.C.DECIDED_SERVER_SHA256,
                    "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64,
                    "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                    "flags": runtime_flags(),
                    "request": {"cache_prompt": False, "temperature": 0, "seed": 0, "max_tokens": 64,
                                "chat_template_kwargs": {"enable_thinking": False}}}
    runtime = {"schema": AF.RUNTIME_SCHEMA, **runtime_core}
    measurement = {"schema": AF.C.PREFLIGHT_MEASUREMENT_SCHEMA, "pass": True,
                   "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789abc",
                   "peak_mib": 20000.0, "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                   "model_sha256": runtime_core["model_sha256"],
                   "server_sha256": runtime_core["server_sha256"],
                   "template_sha256": runtime_core["template_sha256"],
                   "checked_utc": "2026-12-10T00:01:00Z"}
    measurement_raw = (json.dumps(measurement, indent=1, sort_keys=True) + "\n").encode()
    measurement_path = root / "preflight_measurement.json"
    measurement_path.write_bytes(measurement_raw)
    measurement_pin = {"path": str(measurement_path), "sha256": sha(measurement_raw)}
    sweep1_rows = [AF._strict_json(line) for line in (root / "inputs" / "sweep1.jsonl").read_text().splitlines() if line]
    predup_key = tuple(sweep1_rows[0][key] for key in ("node", "incumbent_hash", "candidate_hash"))
    predup_pid = next(row["proposal_id"] for source in ("sweep2", "g5") for row in rows_by_source[source]
                      if row["instance"] == _instance(row["node"], "dev") and
                      tuple(row[key] for key in ("node", "incumbent_hash", "candidate_hash")) == predup_key)
    unlabelled_duplicate_pid = next(row["proposal_id"] for row in rows_by_source["sweep2"]
                                    if row["instance"] == _instance("digits_mlp", "dev") and row["duplicate"])
    calibration_ids = [row["proposal_id"] for source in ("sweep2", "g5") for row in rows_by_source[source]
                       if row["instance"] == _instance(row["node"], "dev") and
                       row["proposal_id"] not in {predup_pid, unlabelled_duplicate_pid}]
    excluded_ids = [unlabelled_duplicate_pid]
    fit_ids_sha = sha("".join(f"{pid}\n" for pid in sorted(calibration_ids)).encode())
    duplicate_pid = next(row["proposal_id"] for row in rows_by_source["sweep2"]
                         if row["instance"] == _instance("digits_mlp", "train"))
    calibration = {"schema": AF.CALIBRATION_SCHEMA, "target": AF.CALIBRATION_TARGET,
                   "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
                   "near_zero_weight_threshold": AF.NEAR_ZERO_WEIGHT,
                   "n_rows": len(calibration_ids), "positive_n_rows": len(calibration_ids),
                   "near_zero_skipped": 0, "fallback_excluded": 0, "fallback_positive_excluded": 0,
                   "fit_ids_sha256": fit_ids_sha,
                   "positive_fit_ids_sha256": fit_ids_sha,
                   "maps": {"p_no_effect": [[0.0, 1.0], [0.0, 0.0]],
                            "p_positive": [[0.0, 0.5, 1.0], [0.0, 0.6, 1.0]]}}
    predictions = {"schema": AF.PRED_SCHEMA, "arm": "A4", "predictions": preds}
    write_json(root / "runtime.json", runtime)
    write_json(root / "calibration.json", calibration)
    write_json(root / "predictions.json", predictions)
    admission = {"schema": AF.C.ADMISSION_SCHEMA, "pass": True,
                 "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789abc",
                 "gpu_name": "NVIDIA RTX 6000 Ada", "driver": "550.0", "free_memory_mib": 49140,
                 "admission_floor_mib": float(AF.MIN_ADMISSION_FREE_MIB),
                 "signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                 "preflight_peak_mib": 20000.0, "preflight_measurement": measurement_pin,
                 "co_tenant_count": 0, "co_tenant_memory_mib": 0.0,
                 "checked_utc": "2026-12-10T00:01:30Z"}
    props = {"default_generation_settings": {"params": {"temperature": 1.0}, "n_ctx": 32768},
             "total_slots": 1}
    preflight = {"schema": AF.PREFLIGHT_SCHEMA, "pass": True, "endpoint": "http://127.0.0.1:18999",
                 "server_pid": 1234, "gpu_uuid": admission["gpu_uuid"],
                 "gpu_name": admission["gpu_name"], "driver": admission["driver"], "free_memory_mib": 20000,
                 "model": runtime_core["model"], "model_sha256": runtime_core["model_sha256"],
                 "server_sha256": runtime_core["server_sha256"], "template_path": runtime_core["template_path"],
                 "template_sha256": runtime_core["template_sha256"], "props": props, "n_ctx": 32768,
                 "total_slots": 1, "admission": admission,
                 "admission_floor_mib": float(AF.MIN_ADMISSION_FREE_MIB),
                 "signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                 "preflight_peak_mib": 20000.0, "listener_pid": 1234, "co_tenant_count": 0,
                 "co_tenant_memory_mib": 0.0, "server_args_sha256": "3" * 64,
                 "checked_utc": "2026-12-10T00:01:40Z"}
    preseal = {"schema": AF.PRESEAL_SCHEMA, "pass": True, "gpu_uuid": preflight["gpu_uuid"],
               "gpu_name": preflight["gpu_name"], "driver": preflight["driver"],
               "free_memory_mib": 20000, "admission_floor_mib": float(AF.MIN_ADMISSION_FREE_MIB),
               "signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB, "preflight_peak_mib": 20000.0,
               "listener_pid": 1234, "server_pid": 1234, "co_tenant_count": 0,
               "co_tenant_memory_mib": 0.0, "admission": admission,
               "checked_utc": "2026-12-10T00:01:50Z"}
    replay_admission = json.loads(json.dumps(admission))
    replay_admission["checked_utc"] = "2026-12-10T00:01:52Z"
    replay_preflight = {**preflight, "server_pid": 5678, "listener_pid": 5678,
                        "admission": replay_admission, "checked_utc": "2026-12-10T00:01:55Z"}
    replay_preseal = {**preseal, "server_pid": 5678, "listener_pid": 5678,
                      "admission": replay_admission, "checked_utc": "2026-12-10T00:01:59Z"}
    write_json(root / "preflight.json", preflight)
    write_json(root / "prediction_preseal.json", preseal)
    write_json(root / "replay_preflight.json", replay_preflight)
    write_json(root / "replay_preseal.json", replay_preseal)
    receipts = {}
    for source, tier in (("sweep2", "T0"), ("g5", "T1")):
        rel = f"receipts/{source}.json"
        split_sha = p3_split.P3_SPLIT_SHA256 if source == "sweep2" else p3_split.P3_SPLIT_V2_SHA256
        receipts[source] = {"path": rel, "sha256": write_json(root / rel, {
            "schema": R.RECEIPT_SCHEMA, "source": source, "tier": tier, "stage": "traindev",
            "split_sha256": split_sha, "counts": {"evaluation_rows": 0}})}
    dropped_forbidden = {source: {"metric": len(rows_by_source[source])} for source in ("sweep2", "g5")}
    dropped_forbidden["sweep1"] = {"metric": len(sweep1_rows)}
    manifest = {"schema": AF.INPUTS_SCHEMA, "development": False, "code_commit": code,
                "code_review_commit": review,
                "primary_record": {"path": AF.PRIMARY_RECORD_PATH, "sha256": AF.PRIMARY_RECORD_SHA256},
                "split_file": primary["split_file"],
                "sweep1_repeat_keys_path": "inputs/sweep1.jsonl",
                "sweep1_repeat_keys": primary["feature_tables"]["sweep1"]["arms_proposals_sha256"],
                "a1_constants": primary["rule_arms"]["A1"]["constants"],
                "t1_nodes": sorted(primary["t1"]["suites"]), "n_predictions": len(ids),
                "proposal_ids_sha256": sha("".join(f"{pid}\n" for pid in sorted(ids)).encode()),
                "sources": sources, "inert_ids": inert,
                 "dropped_forbidden_fields": dropped_forbidden,
                "inert_ids_sha256": sha("".join(f"{pid}\n" for pid in sorted(inert)).encode()),
                "calibration": {"population": "PRE-DUP primary dev", "ids": calibration_ids,
                                "ids_sha256": fit_ids_sha, "n_rows": len(calibration_ids),
                                "positive_ids": calibration_ids, "positive_ids_sha256": fit_ids_sha,
                                "n_positive_rows": len(calibration_ids), "excluded_ids": excluded_ids,
                                "excluded_ids_sha256": sha("".join(f"{pid}\n" for pid in sorted(excluded_ids)).encode()),
                                "target": AF.CALIBRATION_TARGET,
                                "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
                                "near_zero_weight_threshold": AF.NEAR_ZERO_WEIGHT,
                                "receipts": receipts,
                                "library_versions": {"python": "3.14", "numpy": "2", "scikit-learn": "1"}},
                "runtime": runtime_core}
    manifest_sha = write_json(root / "inputs_manifest.json", manifest)
    raw = root / "raw_answers.jsonl"
    raw.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in raw_rows))
    preselect_obj = {"schema": AF.PRESELECT_SCHEMA, "choice": "A4", "dev_values": {"A4": 0.125},
                     "per_node": {"digits_mlp": 0.125, "mlab_cifar10": 0.125},
                     "left_out": {node: "no labelled dev row" for node in
                                  (set(p3_split.T0_NODES) | set(primary["t1"]["suites"])) -
                                  {"digits_mlp", "mlab_cifar10"}}}
    write_json(root / "preselect.json", preselect_obj)
    preselect_repo = "docs/r1/arms_frozen/A4_PRESELECT_SYNTHETIC.json"
    p.write(preselect_repo, (root / "preselect.json").read_text())
    p.commit("synthetic A4 PRE-SELECT file")
    calls = root / "calls.jsonl"
    calls.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in raw_rows))
    replay_calls = root / "replay_calls.jsonl"
    replay_calls.write_text("")
    replay_raw_replies = root / "replay_raw_replies.jsonl"
    replay_raw_replies.write_text("")
    raw_pin = {"path": "raw_answers.jsonl", "sha256": sha(raw.read_bytes())}
    calls_pin = {"path": "calls.jsonl", "sha256": sha(calls.read_bytes())}
    raw_replies = root / "raw_replies.jsonl"
    raw_replies.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in raw_rows))
    uncalibrated = root / "uncalibrated_predictions.json"
    write_json(uncalibrated, {"schema": AF.PRED_SCHEMA, "arm": "A4", "predictions": preds})
    prediction = {"schema": AF.PREDICTION_RECEIPT_SCHEMA, "pass": True, "run_id": "synthetic-a4",
                  "attempt": 1, "prior_infrastructure_stop": False, "code_commit": code,
                  "inputs_manifest_sha256": manifest_sha, "raw_answers": raw_pin, "calls": calls_pin,
                  "raw_replies": {"path": "raw_replies.jsonl", "sha256": sha(raw_replies.read_bytes())},
                  "predictions": {"path": "uncalibrated_predictions.json",
                                  "sha256": sha(uncalibrated.read_bytes())},
                  "process_id": 111, "server_pid": 1234, "sealed_utc": "2026-12-10T00:01:51Z",
                  "runtime": {"path": "runtime.json", "sha256": sha((root / "runtime.json").read_bytes())},
                  "preflight": {"path": "preflight.json", "sha256": sha((root / "preflight.json").read_bytes())},
                  "preseal": {"path": "prediction_preseal.json",
                              "sha256": sha((root / "prediction_preseal.json").read_bytes())}}
    write_json(root / "prediction_receipt.json", prediction)
    replay = {"schema": AF.REPLAY_RECEIPT_SCHEMA, "pass": True, "run_id": "synthetic-a4",
              "attempt": 1, "prior_infrastructure_stop": False, "inputs_manifest_sha256": manifest_sha,
              "fresh_process": True, "server_restarted": True, "raw_replies_identical": True,
              "n_mismatches": 0, "max_abs_bin_probability_difference": 0.0,
              "process_id": 222, "prediction_process_id": 111, "server_pid": 5678,
              "prediction_server_pid": 1234, "sealed_utc": "2026-12-10T00:01:59Z",
              "prediction_receipt": {"path": "prediction_receipt.json",
                                     "sha256": sha((root / "prediction_receipt.json").read_bytes())},
              "calls": {"path": "replay_calls.jsonl", "sha256": sha(replay_calls.read_bytes())},
              "raw_replies": {"path": "replay_raw_replies.jsonl",
                              "sha256": sha(replay_raw_replies.read_bytes())},
              "preflight": {"path": "replay_preflight.json",
                            "sha256": sha((root / "replay_preflight.json").read_bytes())},
              "preseal": {"path": "replay_preseal.json",
                          "sha256": sha((root / "replay_preseal.json").read_bytes())}}
    write_json(root / "replay_receipt.json", replay)
    preselect = {"choice": "A4", "dev_values": {"A4": 0.125}}
    receipt = {"schema": AF.COMPLETION_SCHEMA, "pass": True, "run_id": "synthetic-a4",
               "attempt": 1, "prior_infrastructure_stop": False,
               "code_commit": code, "inputs_manifest_sha256": manifest_sha,
               "primary_record_sha256": AF.PRIMARY_RECORD_SHA256,
               "counts": {"n_predictions": len(ids), "n_inert": 1, "n_fallback": 1,
                          "n_model_calls": len(ids) - 1, "n_calls": len(ids) - 1,
                          "n_prompt_tokens": 100, "n_completion_tokens": 10},
               "calibration": {"fit_ids_sha256": fit_ids_sha, "positive_fit_ids_sha256": fit_ids_sha,
                               "n_rows": len(calibration_ids), "positive_n_rows": len(calibration_ids),
                               "near_zero_skipped": 0, "fallback_excluded": 0,
                               "fallback_positive_excluded": 0, "target": AF.CALIBRATION_TARGET,
                               "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
                               "near_zero_weight_threshold": AF.NEAR_ZERO_WEIGHT},
               "preselect": preselect,
               "preselect_detail": {"per_node": preselect_obj["per_node"], "left_out": preselect_obj["left_out"]},
               "fallbacks": [{"proposal_id": fallback[0], "reason": "parse_failed", "call_charged": True}],
               "raw_answers": raw_pin,
               "prediction_receipt": {"path": "prediction_receipt.json",
                                      "sha256": sha((root / "prediction_receipt.json").read_bytes())},
               "replay_receipt": {"path": "replay_receipt.json",
                                  "sha256": sha((root / "replay_receipt.json").read_bytes())},
               "call_journal": calls_pin, "prior_stop": None,
               "traindev_label_values_read": True, "test_label_values_read": False,
               "evaluation_values_read": False, "test_release_present": False,
               "evaluation_release_present": False, "sealed_utc": "2026-12-10T00:02:00Z"}
    write_json(root / "completion.json", receipt)
    return manifest_sha, duplicate_pid, fallback, preselect_repo, preselect_obj, measurement_pin


def _authorization(p, amendment, supersession, manifest_sha, primary, runtime=None, measurement=None):
    code, review = _ensure_code_review(p)
    path = "docs/r1/authorizations/A4_AUTH_SYNTHETIC.md"
    runtime = runtime or {"model_sha256": AF.C.DECIDED_MODEL_SHA256,
                          "server_sha256": AF.C.DECIDED_SERVER_SHA256,
                          "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64}
    measurement = measurement or {"path": "/measurement/preflight_measurement.json", "sha256": "4" * 64}
    fields = {"approved": "true", "plan_row": AF.AUTH_ROW, "run_id": "synthetic-a4",
              "code_commit": code, "code_review_commit": review, "inputs_manifest_sha256": manifest_sha,
              "a4_amendment_sha256": amendment[1], "primary_arms_record_sha256": AF.PRIMARY_RECORD_SHA256,
              "n_predictions": "6658", "calibration_target": AF.CALIBRATION_TARGET,
              "model_sha256": runtime["model_sha256"], "server_sha256": runtime["server_sha256"],
              "template_path": runtime["template_path"], "template_sha256": runtime["template_sha256"],
              "admission_min_free_mib": str(AF.MIN_ADMISSION_FREE_MIB),
              "preflight_measurement_path": measurement["path"],
              "preflight_measurement_sha256": measurement["sha256"],
              "a1_constants_sha256": primary["rule_arms"]["A1"]["constants"]["sha256"],
              "fallback_limit_percent": "1", "fallback_reasons": AF.C.SIGNED_FALLBACK_REASONS, "max_attempts": "2",
              "retry_policy": "attempt 2 only after a recorded infrastructure STOP; no third attempt",
              "reporting_threshold_held_device_hours": "8", "signed_by": "synthetic author",
              "signed_utc": "2026-12-10T00:01:30Z"}
    p.write(path, "# synthetic A4 authorization\n\n```text\n" + "".join(f"{k}: {v}\n" for k, v in fields.items()) +
            "```\n")
    digest = sha(p.root.joinpath(path).read_bytes())
    p.commit("synthetic A4 authorization")
    p.plan([(R.G5_TAILS_AMENDMENT_ROW, g5_tail_row(p)),
            (AF.STAGED_ROW, "synthetic staged freeze"),
            (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
            (AF.SUPERSESSION_ROW, AF.supersession_row_text(supersession[0], supersession[1], p.code)),
            (AF.AUTH_ROW, AF.auth_row_text(path, digest))])
    return path, digest


def _accepted_review(p, expected, path="docs/r1/reviews/A4_SYNTHETIC_REVIEW.md"):
    binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", **expected}
    p.write(path, "# Synthetic independent review\n\n```json\n" + json.dumps(binding, indent=1, sort_keys=True) +
            "\n```\n\nFINAL VERDICT: ACCEPTED @ synthetic\n")
    return path, sha(p.root.joinpath(path).read_bytes())


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_row_text_round_trips_both_a4_branches_and_rejects_partial_arguments():
    import re
    for tier in R.TIERS:
        kw = {"prereg": "1" * 64, "split": "2" * 64, "commit": "3" * 40,
              "arms_path": "docs/r1/arms_frozen/PRIMARY.md", "arms": "4" * 64,
              "a4_path": "docs/r1/arms_frozen/A4_RECORD.md", "a4": "5" * 64,
              "a4_amendment_path": "docs/r1/authorizations/A4_AMENDMENT.md", "a4_amendment": "6" * 64,
              "supersession_path": "docs/r1/authorizations/G5_SUPERSESSION.md", "supersession": "7" * 64}
        text = R.row_text(tier, "test", **kw)
        match = re.fullmatch(R.row_pattern(tier, "test"), text)
        assert match and match.group("a4") == "5" * 64 and match.group("a4_amendment") == "6" * 64
        with pytest.raises(R.ReleaseStop, match="all six"):
            R.row_text(tier, "test", **{**kw, "a4": None})
    with pytest.raises(R.ReleaseStop, match="only to a test"):
        R.row_text("T0", "traindev", prereg="1" * 64, split="2" * 64, commit="3" * 40,
                   a4_path="docs/r1/arms_frozen/A4_RECORD.md", a4="5" * 64,
                   a4_amendment_path="docs/r1/authorizations/A4_AMENDMENT.md", a4_amendment="6" * 64)


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_staged_row_requires_a4_disposition(paper):
    paper.plan([(AF.STAGED_ROW, "synthetic staged freeze"),
                (R.ROWS[("T0", "test")], paper.row("T0", "test"))])
    with pytest.raises(R.ReleaseStop, match="R1-A4-STAGED-FREEZE requires"):
        R.release_row("T0", "test")


def test_synthetic_development_dry_run_record_check(paper, tmp_path, monkeypatch):
    root, sources, rows_by_source, primary, _ = _primary(paper, tmp_path, monkeypatch)
    amendment = _amendment(paper)
    supersession = _supersession(paper, amendment)
    manifest_sha, duplicate_pid, fallback, preselect_repo, preselect_obj, measurement_pin = _full_artifacts(
        paper, root, sources, rows_by_source, primary)
    authorization = _authorization(paper, amendment, supersession, manifest_sha, primary,
                                   measurement=measurement_pin)
    authority_rows = [(R.G5_TAILS_AMENDMENT_ROW, g5_tail_row(paper)),
                      (AF.STAGED_ROW, "synthetic staged freeze"),
                      (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
                      (AF.SUPERSESSION_ROW, AF.supersession_row_text(supersession[0], supersession[1], paper.code)),
                      (AF.AUTH_ROW, AF.auth_row_text(authorization[0], authorization[1]))]
    record = AF.assemble_record(amendment_path=amendment[0], authorization_path=authorization[0],
                                inputs_manifest="inputs_manifest.json", completion_receipt="completion.json",
                                checkpoint="runtime.json", calibration="calibration.json",
                                predictions="predictions.json", preselect=preselect_repo, code_commit=paper.a4_code_commit,
                                root=paper.root, artefact_root=root)
    assert AF.check_record(record, root=paper.root, artefact_root=root)["artifacts_verified"] is True
    inert_tamper = json.loads((root / "inputs_manifest.json").read_text())
    inert_tamper["inert_ids"] = []
    inert_tamper["inert_ids_sha256"] = sha(b"")
    with pytest.raises(AF.A4FreezeError, match="inert IDs differ"):
        AF._check_sources(inert_tamper, root, primary, {
            "root": paper.root, "code_commit": paper.a4_code_commit, "code_review_commit": paper.a4_review_commit,
            "calibration_target": AF.CALIBRATION_TARGET, "model_sha256": AF.C.DECIDED_MODEL_SHA256, "server_sha256": AF.C.DECIDED_SERVER_SHA256,
            "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64,
            "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB})
    attempt_tamper = json.loads((root / "completion.json").read_text())
    attempt_tamper["attempt"] = 2
    with pytest.raises(AF.A4FreezeError, match="attempt violates"):
        AF._check_completion(json.dumps(attempt_tamper).encode(), record,
                             json.loads((root / "inputs_manifest.json").read_text()), root, {
                                 "root": paper.root, "code_commit": paper.a4_code_commit, "code_review_commit": paper.a4_review_commit,
                                 "calibration_target": AF.CALIBRATION_TARGET, "model_sha256": AF.C.DECIDED_MODEL_SHA256,
                                 "server_sha256": AF.C.DECIDED_SERVER_SHA256, "run_id": "synthetic-a4",
                                 "signed_utc": "2026-12-10T00:01:30Z", "fallback_limit_percent": 1.0,
                                 "fallback_reasons": frozenset(AF.C.FALLBACK_REASONS), "max_attempts": 2}, json.loads((root / "calibration.json").read_text()), set(fallback),
                                 {"choice": "A4", "dev_values": preselect_obj["dev_values"]},
                                 {"per_node": preselect_obj["per_node"], "left_out": preselect_obj["left_out"]})
    expected = {"root": paper.root, "code_commit": paper.a4_code_commit, "code_review_commit": paper.a4_review_commit,
                "calibration_target": AF.CALIBRATION_TARGET, "model_sha256": AF.C.DECIDED_MODEL_SHA256, "server_sha256": AF.C.DECIDED_SERVER_SHA256,
                "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64,
                "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                "run_id": "synthetic-a4", "signed_utc": "2026-12-10T00:01:30Z",
                "fallback_limit_percent": 1.0, "fallback_reasons": frozenset(AF.C.FALLBACK_REASONS),
                "max_attempts": 2}
    manifest = json.loads((root / "inputs_manifest.json").read_text())
    _, _, _, checked_rows = AF._check_sources(manifest, root, primary, expected)
    assert all("metric" not in row for row in checked_rows.values())
    drop_tamper = json.loads((root / "inputs_manifest.json").read_text())
    drop_tamper["dropped_forbidden_fields"]["sweep2"]["metric"] += 1
    with pytest.raises(AF.A4FreezeError, match="dropped-forbidden-field accounting differs"):
        AF._check_sources(drop_tamper, root, primary, expected)
    completion = json.loads((root / "completion.json").read_text())
    completion["calibration"]["unexpected"] = "forbidden"
    with pytest.raises(AF.A4FreezeError, match="calibration population"):
        AF._check_completion(json.dumps(completion).encode(), record, manifest, root, expected,
                             json.loads((root / "calibration.json").read_text()), set(fallback),
                             {"choice": "A4", "dev_values": preselect_obj["dev_values"]},
                             {"per_node": preselect_obj["per_node"], "left_out": preselect_obj["left_out"]})
    bad_receipt_manifest = json.loads((root / "inputs_manifest.json").read_text())
    receipt_file = root / bad_receipt_manifest["calibration"]["receipts"]["sweep2"]["path"]
    original_receipt_bytes = receipt_file.read_bytes()
    bad_receipt = json.loads(original_receipt_bytes)
    bad_receipt["counts"]["evaluation_rows"] = False
    receipt_file.write_text(json.dumps(bad_receipt))
    bad_receipt_manifest["calibration"]["receipts"]["sweep2"]["sha256"] = sha(receipt_file.read_bytes())
    with pytest.raises(AF.A4FreezeError, match="receipt differs from the confirmed primary record"):
        AF._check_sources(bad_receipt_manifest, root, primary, expected)
    primary["label_tables"]["sweep2"]["receipt_sha256"] = sha(receipt_file.read_bytes())
    with pytest.raises(AF.A4FreezeError, match="values-free train/dev receipt"):
        AF._check_sources(bad_receipt_manifest, root, primary, expected)
    primary["label_tables"]["sweep2"]["receipt_sha256"] = sha(original_receipt_bytes)
    receipt_file.write_bytes(original_receipt_bytes)
    tampered_manifest = json.loads((root / "inputs_manifest.json").read_text())
    tampered_manifest["calibration"]["ids"] = [duplicate_pid] + tampered_manifest["calibration"]["ids"][1:]
    tampered_manifest["calibration"]["positive_ids"] = [duplicate_pid] + tampered_manifest["calibration"]["positive_ids"][1:]
    tampered_manifest["calibration"]["ids_sha256"] = sha("".join(
        f"{pid}\n" for pid in sorted(tampered_manifest["calibration"]["ids"])).encode())
    tampered_manifest["calibration"]["positive_ids_sha256"] = sha("".join(
        f"{pid}\n" for pid in sorted(tampered_manifest["calibration"]["positive_ids"])).encode())
    with pytest.raises(AF.A4FreezeError, match="PRE-DUP"):
        AF._check_sources(tampered_manifest, root, primary, expected)
    duplicate_source = json.loads((root / "inputs_manifest.json").read_text())
    source_path = root / duplicate_source["sources"]["sweep2"]["path"]
    original_source_bytes = source_path.read_bytes()
    source_lines = original_source_bytes.decode().splitlines()
    source_lines.append(source_lines[0])
    source_path.write_text("\n".join(source_lines) + "\n")
    entry = duplicate_source["sources"]["sweep2"]
    entry["n_rows"] += 1
    entry["sha256"] = sha(source_path.read_bytes())
    entry["ids_sha256"] = sha("".join(f"{pid}\n" for pid in sorted(
        json.loads(line)["proposal_id"] for line in source_lines)).encode())
    with pytest.raises(AF.A4FreezeError, match="duplicate IDs"):
        AF._check_sources(duplicate_source, root, primary, expected)
    source_path.write_bytes(original_source_bytes)
    duplicate_lists = json.loads((root / "inputs_manifest.json").read_text())
    duplicate_lists["inert_ids"] = [duplicate_lists["inert_ids"][0]] * 2
    duplicate_lists["inert_ids_sha256"] = sha("".join(f"{pid}\n" for pid in sorted(duplicate_lists["inert_ids"])).encode())
    with pytest.raises(AF.A4FreezeError, match="duplicate entries"):
        AF._check_sources(duplicate_lists, root, primary, expected)
    record_path = "docs/r1/arms_frozen/A4_SUPPLEMENTARY_SYNTHETIC.md"
    paper.write(record_path, AF.render_record(record))
    record_sha = sha(paper.root.joinpath(record_path).read_bytes())
    paper.commit("synthetic A4 supplementary record")
    host_path = "docs/r1/reports/a4_synthetic/HOST_CHECK.json"
    checker_sha = sha(paper.root.joinpath(AF.A4_FREEZE_PATH).read_bytes())
    host_sha = write_json(paper.root / host_path, {"schema": AF.HOST_CHECK_SCHEMA, "pass": True,
                                                   "record_sha256": record_sha, "code_commit": paper.a4_code_commit,
                                                   "n_predictions": 6658, "artifacts_verified": True,
                                                   "host_evidence_verified": True, "checker_code_sha256": checker_sha,
                                                   "verification_scope": AF.VERIFICATION_SCOPE})
    paper.commit("synthetic A4 host check")
    review = _accepted_review(paper, {"record_sha256": record_sha, "code_commit": paper.a4_code_commit,
                                      "checker_code_sha256": checker_sha, "host_check_sha256": host_sha})
    paper.commit("synthetic A4 independent review")
    paper.publish()
    if RP is None:
        return  # runner split: release lifecycle is covered on the release branch
    confirm = AF.supplementary_confirm_row_text(record_path=record_path, record_sha256=record_sha,
                                                host_check_path=host_path, host_check_sha256=host_sha,
                                                review_path=review[0], review_sha256=review[1],
                                                implementation_commit=paper.a4_code_commit)
    row_text = paper.row("T0", "test", arms_path=AF.PRIMARY_RECORD_PATH, arms=AF.PRIMARY_RECORD_SHA256,
                         tail_amendment=sha(paper.root.joinpath(R.G5_TAILS_AMENDMENT_PATH).read_bytes()),
                         a4_path=record_path, a4=record_sha, a4_amendment_path=amendment[0],
                         a4_amendment=amendment[1], supersession_path=supersession[0],
                         supersession=supersession[1])
    protected = {str(root / name) for name in ("predictions.json", "inputs_manifest.json", "runtime.json",
                                               "calibration.json", "completion.json")}
    paper.plan(authority_rows + [(R.ROWS[("T0", "test")], row_text)])
    with T.recording() as opened:
        with pytest.raises(AF.A4FreezeError):
            AF.secondary_predictions("T0", root=paper.root, artefact_root=root)
    assert protected.isdisjoint(opened)
    paper.plan(authority_rows + [(AF.SUPPLEMENTARY_CONFIRM_ROW, confirm)])
    assert AF.check_publication(record_path, record_sha, "supplementary", root=paper.root)["status"] == "confirmed"
    paper.plan(authority_rows + [(AF.SUPPLEMENTARY_CONFIRM_ROW, confirm), (R.ROWS[("T0", "test")], row_text)])
    row = R.release_row("T0", "test")
    assert row["a4_disposition"] == "supplementary"
    assert len(AF.secondary_predictions("T0", row, root=paper.root, artefact_root=root)) == 6658
    forged = dict(row, a4_disposition_sha256="0" * 64)
    with pytest.raises(AF.A4FreezeError, match="caller-supplied"):
        AF.secondary_predictions("T0", forged, root=paper.root, artefact_root=root)
    result = RP.check_prerequisites("T0", row, root=paper.root)
    assert result["a4"]["status"] == "supplementary" and result["units"][5]["status"] == "omitted"
    unit3_path = RP.UNIT_PATHS[3]
    paper.write(unit3_path, "# synthetic late unit 3\n")
    unit3_commit = paper.commit("synthetic late unit 3 code")
    unit3_sha = sha(paper.root.joinpath(unit3_path).read_bytes())
    unit3_review = _accepted_review(paper, {"unit": 3, "code_commit": unit3_commit, "code_sha256": unit3_sha},
                                    "docs/r1/reviews/UNIT3_LATE_SYNTHETIC_REVIEW.md")
    paper.commit("synthetic late unit 3 review")
    paper.publish()
    unit3_row = RP.unit_confirm_row_text(3, path=unit3_path, commit=unit3_commit, sha256=unit3_sha,
                                         review_path=unit3_review[0], review_sha256=unit3_review[1])
    plan_path = paper.root / "docs/r1/PLAN.md"
    paper.write("docs/r1/PLAN.md", plan_path.read_text() + f"| {RP.UNIT_ROWS[3]} | {unit3_row} |\n")
    paper.commit("synthetic late unit 3 authority row")
    paper.publish()
    with T.recording() as opened:
        with pytest.raises(RP.PrerequisiteStop):
            AF.secondary_predictions("T0", root=paper.root, artefact_root=root)
    assert protected.isdisjoint(opened)
    late_record_path = "docs/r1/arms_frozen/A4_LATE_SYNTHETIC.md"
    paper.write(late_record_path, AF.render_record(record))
    paper.commit("synthetic late A4 attachment")
    paper.publish()
    with pytest.raises(AF.A4FreezeError, match="exactly one published"):
        AF.secondary_predictions("T0", root=paper.root, artefact_root=root)
    late_path = "docs/r1/reports/a4_synthetic/LATE.json"
    paper.write(late_path, "{}\n")
    paper.commit("synthetic late A4 evidence")
    with pytest.raises(AF.A4FreezeError, match="before the test-release row"):
        AF._enforce_pre_release(paper.root, [late_path], [AF.SUPPLEMENTARY_CONFIRM_ROW])
    late_row = "R1-A4-LATE-SYNTHETIC"
    paper.plan(authority_rows + [(AF.SUPPLEMENTARY_CONFIRM_ROW, confirm), (R.ROWS[("T0", "test")], row_text),
                                 (late_row, "synthetic late authority row")])
    with pytest.raises(AF.A4FreezeError, match="predate the test-release row"):
        AF._enforce_pre_release(paper.root, [], [late_row])


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_signed_omission_and_cross_tier_mismatch(paper, tmp_path, monkeypatch):
    _primary(paper, tmp_path, monkeypatch)
    amendment = _amendment(paper)
    supersession = _supersession(paper, amendment)
    omission_path = "docs/r1/authorizations/A4_OMISSION_SYNTHETIC.md"
    omission = {"schema": AF.OMISSION_SCHEMA,
                "primary_record": {"path": AF.PRIMARY_RECORD_PATH, "sha256": AF.PRIMARY_RECORD_SHA256},
                "amendment": {"path": amendment[0], "sha256": amendment[1]},
                "reason": "synthetic A4 was not frozen before release", "approved": True, "frozen": True,
                "signed_by": "synthetic author", "signed_utc": "2026-12-10T00:03:00Z"}
    paper.write(omission_path, AF.OMISSION_HEADER + "\n\n```json\n" + json.dumps(omission, indent=1, sort_keys=True) +
                "\n```\n")
    omission_sha = sha(paper.root.joinpath(omission_path).read_bytes())
    paper.commit("synthetic A4 omission")
    review = _accepted_review(paper, {"record_sha256": omission_sha, "amendment_sha256": amendment[1]})
    confirm = AF.omission_confirm_row_text(record_path=omission_path, record_sha256=omission_sha,
                                           review_path=review[0], review_sha256=review[1])
    base_rows = [(R.G5_TAILS_AMENDMENT_ROW, g5_tail_row(paper)),
                 (AF.STAGED_ROW, "synthetic staged freeze"),
                 (AF.AMENDMENT_ROW, AF.amendment_row_text(amendment[0], amendment[1])),
                 (AF.SUPERSESSION_ROW, AF.supersession_row_text(supersession[0], supersession[1], paper.code)),
                 (AF.OMISSION_CONFIRM_ROW, confirm)]
    tail_sha = sha(paper.root.joinpath(R.G5_TAILS_AMENDMENT_PATH).read_bytes())
    t0 = paper.row("T0", "test", arms_path=AF.PRIMARY_RECORD_PATH, arms=AF.PRIMARY_RECORD_SHA256,
                   tail_amendment=tail_sha,
                   a4_path=omission_path, a4=omission_sha, a4_amendment_path=amendment[0],
                   a4_amendment=amendment[1], supersession_path=supersession[0], supersession=supersession[1])
    t1 = paper.row("T1", "test", arms_path=AF.PRIMARY_RECORD_PATH, arms=AF.PRIMARY_RECORD_SHA256,
                   tail_amendment=tail_sha,
                   a4_path=omission_path, a4="f" * 64, a4_amendment_path=amendment[0],
                   a4_amendment=amendment[1], supersession_path=supersession[0], supersession=supersession[1])
    paper.plan(base_rows + [(R.ROWS[("T0", "test")], t0), (R.ROWS[("T1", "test")], t1)])
    with pytest.raises(R.ReleaseStop, match="different primary/A4 dispositions"):
        R.release_row("T0", "test")
    paper.plan(base_rows)
    with pytest.raises(AF.A4FreezeError, match="omission"):
        AF.check_record({}, root=paper.root)
    paper.plan(base_rows + [(R.ROWS[("T0", "test")], t0)])
    row = R.release_row("T0", "test")
    assert row["a4_disposition"] == "omission"
    with pytest.raises(AF.A4FreezeError, match="omitted"):
        AF.secondary_predictions("T0", row, root=paper.root)
    assert RP.check_prerequisites("T0", row, root=paper.root)["a4"]["status"] == "omission"


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_bound_unit5_requires_a_committed_values_free_chain_check(paper):
    unit_path = RP.UNIT_PATHS[5]
    paper.write(unit_path, "# synthetic unit 5\n")
    unit_commit = paper.commit("synthetic unit 5")
    unit_sha = sha(paper.root.joinpath(unit_path).read_bytes())
    review = _accepted_review(paper, {"unit": 5, "code_commit": unit_commit, "code_sha256": unit_sha},
                              "docs/r1/reviews/C1_UNIT5_SYNTHETIC_REVIEW.md")
    receipt_path = "docs/r1/reports/c1_synthetic/chain_check.json"
    binding_path = "docs/r1/reports/c1_synthetic/BINDING.json"
    binding_sha = write_json(paper.root / binding_path, {"schema": "r1_c3_c1_binding/v1"})
    code_bindings = {name: sha(paper.root.joinpath(f"r1/c3/{name}.py").read_bytes()) for name in
                     ("c1_rates", "audit", "dataset", "features", "release", "sweep1_compat", "sweep2_batch",
                      "gate", "arms", "p3_split")}
    receipt = {"schema": RP.CHAIN_SCHEMA, "pass": True, "mode": "exact", "label_values_read": False,
               "evaluation_values_read": False, "code_sha256": unit_sha,
               "amendment_sha256": RP.POSTFREEZE_SHA256, "code_bindings": code_bindings,
               "input_bindings": {"binding_sha256": binding_sha,
                                  "sweep1": {"ledgers": {"sweep1:digits_mlp__s100:none": "b" * 64}},
                                  "sweep2": {"ledgers": {"sweep2:digits_mlp__s100:none": "c" * 64}}},
               "campaigns": [{"campaign_id": "sweep2:digits_mlp__s100:append_only_summary",
                              "proposal_count": 2, "kept_count": 1, "status": "pass", "failures": []}],
               "counts": {"campaigns": 1, "proposals": 2, "kept_proposals": 1, "kept_duplicates": 0,
                          "kept_noops": 0, "other_decisions": 0, "campaigns_passed": 1,
                          "campaigns_failed": 0, "failures": {}}}
    receipt_sha = write_json(paper.root / receipt_path, receipt)
    sums_path = "docs/r1/reports/c1_synthetic/SHA256SUMS"
    paper.write(sums_path, f"{receipt_sha}  {Path(receipt_path).name}\n")
    sums_sha = sha(paper.root.joinpath(sums_path).read_bytes())
    report_path = "docs/r1/reports/c1_synthetic/REPORT.md"
    report_file = paper.root / report_path
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_bytes(b"\xff\xfe synthetic opaque report; the checker must bind bytes without decoding\n")
    report_sha = sha(report_file.read_bytes())
    paper.commit("synthetic chain evidence")
    unit_row = RP.unit_confirm_row_text(5, path=unit_path, commit=unit_commit, sha256=unit_sha,
                                        review_path=review[0], review_sha256=review[1])
    chain_row = RP.chain_check_row_text(path=receipt_path, sha256=receipt_sha, sums_path=sums_path,
                                        sums_sha256=sums_sha, report_path=report_path,
                                        report_sha256=report_sha, binding_path=binding_path,
                                        binding_sha256=binding_sha, unit5_sha256=unit_sha)
    rows = [(RP.UNIT_ROWS[5], unit_row), (RP.CHAIN_ROW, chain_row),
            (R.ROWS[("T0", "test")], paper.row("T0", "test"))]
    paper.plan(rows[:-1])
    paper.plan(rows)
    row = R.release_row("T0", "test")
    result = RP.check_prerequisites("T0", row, root=paper.root)
    assert result["units"][5]["status"] == "bound" and result["unit5_chain_check"]["status"] == "committed"
    unit3_path = RP.UNIT_PATHS[3]
    paper.write(unit3_path, "# synthetic unit 3\n")
    unit3_commit = paper.commit("synthetic unit 3")
    unit3_sha = sha(paper.root.joinpath(unit3_path).read_bytes())
    unit3_review = _accepted_review(paper, {"unit": 3, "code_commit": unit3_commit, "code_sha256": unit3_sha},
                                    "docs/r1/reviews/UNIT3_SYNTHETIC_REVIEW.md")
    paper.commit("synthetic unit 3 review")
    paper.publish()
    unit3_row = RP.unit_confirm_row_text(3, path=unit3_path, commit=unit3_commit, sha256=unit3_sha,
                                         review_path=unit3_review[0], review_sha256=unit3_review[1])
    paper.plan(rows + [(RP.UNIT_ROWS[3], unit3_row)])
    with pytest.raises(RP.PrerequisiteStop, match="test-release row"):
        RP.check_prerequisites("T0", R.release_row("T0", "test"), root=paper.root)
    paper.plan([(RP.UNIT_ROWS[5], unit_row), (R.ROWS[("T0", "test")], paper.row("T0", "test"))])
    with pytest.raises(RP.PrerequisiteStop, match="required once"):
        RP.check_prerequisites("T0", R.release_row("T0", "test"), root=paper.root)
    plan_path = paper.root / "docs/r1/PLAN.md"
    paper.write("docs/r1/PLAN.md", plan_path.read_text() + f"| {RP.CHAIN_ROW} | {chain_row} |\n")
    paper.commit("synthetic late chain authority row")
    paper.publish()
    with pytest.raises(RP.PrerequisiteStop, match=f"{RP.CHAIN_ROW} must predate"):
        RP.check_prerequisites("T0", R.release_row("T0", "test"), root=paper.root)


def test_strict_json_rejects_duplicate_keys_and_nonfinite_constants():
    with pytest.raises(AF.A4FreezeError):
        AF.parse_record('```json\n{"schema":"x","schema":"y"}\n```\n')
    with pytest.raises(AF.A4FreezeError):
        AF.parse_record('```json\n{"schema":"x","n":NaN}\n```\n')
    with pytest.raises(AF.A4FreezeError, match="at the end"):
        AF.parse_record('```json\n{"schema":"x"}\n```\n\n```text\nlater fence\n```\n')


def test_values_free_recursion_and_mixed_precision_utc_ordering():
    with pytest.raises(AF.A4FreezeError, match="outcome field"):
        AF._reject_outcome_fields({"counts": {"nested": {"delta_label": 0.1}}})
    AF._reject_outcome_fields({"label": "EVIDENCE", "counts": {"evaluation_rows": 0}})
    assert AF._utc("2026-12-10T00:01:30Z") > AF._utc("2026-12-10T00:01Z")


def test_published_record_enumeration_ignores_quotes_and_accepts_minified_json(paper):
    review_path = "docs/r1/reviews/A4_SCHEMA_QUOTE.md"
    paper.write(review_path, f"# Review quote\n\n`{AF.RECORD_HEADER}`\n\n\"schema\": \"{AF.SCHEMA}\"\n")
    record_path = "docs/r1/arms_frozen/A4_MINIFIED_SYNTHETIC.md"
    paper.write(record_path, AF.RECORD_HEADER + "\n\n```json\n" +
                json.dumps({"schema": AF.SCHEMA}, separators=(",", ":")) + "\n```\n")
    paper.commit("synthetic minified A4 record and review quote")
    paper.publish()
    assert AF._published_supplementary_records(paper.root) == [record_path]


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_conditional_review_verdict_is_not_final_acceptance(paper):
    path = "docs/r1/reviews/CONDITIONAL_SYNTHETIC_REVIEW.md"
    expected = {"record_sha256": "a" * 64}
    binding = {"schema": AF.C.REVIEW_SCHEMA, "verdict": "ACCEPTED", **expected}
    paper.write(path, "# Synthetic review\n\n```json\n" + json.dumps(binding) +
                "\n```\n\nFINAL VERDICT: ACCEPTED WITH CONDITIONS\n")
    paper.commit("synthetic conditional review")
    paper.publish()
    digest = sha(paper.root.joinpath(path).read_bytes())
    with pytest.raises(AF.A4FreezeError, match="no final accepted verdict"):
        AF._review_accepted(path, digest, paper.root, expected)
    with pytest.raises(RP.PrerequisiteStop, match="no final accepted verdict"):
        RP._accepted_review(path, digest, paper.root, expected)
    binding["verdict"] = "ACCEPTED WITH MINORS"
    paper.write(path, "# Synthetic review\n\n```json\n" + json.dumps(binding) +
                "\n```\n\nFINAL VERDICT: ACCEPTED WITH MINORS @ synthetic\n")
    paper.commit("synthetic accepted review")
    paper.publish()
    digest = sha(paper.root.joinpath(path).read_bytes())
    AF._review_accepted(path, digest, paper.root, expected)
    RP._accepted_review(path, digest, paper.root, expected)


@pytest.mark.skipif(RP is None, reason="release split branch")
def test_review_binding_refuses_stale_record_code_or_host(paper):
    expected = {"record_sha256": "a" * 64, "code_commit": "b" * 40,
                "checker_code_sha256": "c" * 64, "host_check_sha256": "d" * 64}
    path, digest = _accepted_review(paper, expected)
    paper.commit("synthetic bound independent review")
    paper.publish()
    for key in expected:
        with pytest.raises(AF.A4FreezeError, match="stale|binds another"):
            AF._review_accepted(path, digest, paper.root, {**expected, key: "0" * len(expected[key])})
        with pytest.raises(RP.PrerequisiteStop, match="stale|binds another"):
            RP._accepted_review(path, digest, paper.root, {**expected, key: "0" * len(expected[key])})


def test_key_value_block_allows_trailing_draft_prose_but_not_an_unclosed_block():
    text = "```text\napproved: true\n```\n\nProposed PLAN row follows this signed block.\n"
    assert AF._key_value_block(text, "synthetic amendment") == {"approved": "true"}
    with pytest.raises(AF.A4FreezeError, match="closed fenced block"):
        AF._key_value_block("```text\napproved: true\n", "synthetic amendment")


@pytest.mark.parametrize("row", [
    "R1-S2-LABELS-TEST-RELEASE | synthetic malformed row |",
    "| R1-S2-LABELS-TEST-RELEASE | synthetic malformed row | extra |",
    "| <!-- note -->R1-S2-LABELS-TEST-RELEASE | synthetic malformed row |",
    "| R1-S2-LABELS-TEST-RELEASE<!-- note --> | synthetic malformed row |",
])
def test_test_release_rows_detect_malformed_and_comment_wrapped_candidates(paper, row):
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 10 December 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n" + row + "\n").encode()
    paper.write("docs/r1/PLAN.md", plan.decode())
    paper.commit("synthetic malformed A4 test-release candidate")
    paper.publish()
    assert AF.test_release_rows(paper.root)["T0"] == [R._strip_comments(row).strip()]


@pytest.mark.parametrize("row", [
    "R1-S2-LABELS-TEST-RELEASE | synthetic malformed row |",
    "| R1-S2-LABELS-TEST-RELEASE | synthetic malformed row | extra |",
])
def test_pre_release_order_refuses_malformed_test_row_candidates(paper, row):
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 10 December 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n" + row + "\n")
    paper.write("docs/r1/PLAN.md", plan)
    paper.commit("synthetic malformed A4 test-release row")
    paper.publish()
    with pytest.raises(AF.A4FreezeError, match="present-but-invalid"):
        AF._enforce_pre_release(paper.root, [], [])


def test_test_release_rows_accept_comment_prefixed_fence_before_valid_row(paper):
    row_id = R.ROWS[("T0", "test")]
    row = f"| {row_id} | synthetic valid row |"
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 10 December 2026 — synthetic (author)\n\n"
            "<!-- -->```text\n| ID | Decision |\n|---|---|\n" + row + "\n")
    paper.write("docs/r1/PLAN.md", plan)
    paper.commit("synthetic comment-prefixed fence before A4 test row")
    paper.publish()
    assert AF.test_release_rows(paper.root)["T0"] == [row]


def test_authority_row_refuses_valid_plus_malformed_duplicate(paper):
    plan = ("# PLAN\n\n## 10. Open decisions\n\n### 10 December 2026 — synthetic (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {AF.STAGED_ROW} | synthetic valid staged row |\n"
            f"{AF.STAGED_ROW} | synthetic malformed duplicate |\n")
    paper.write("docs/r1/PLAN.md", plan)
    paper.commit("synthetic malformed A4 authority duplicate")
    paper.publish()
    with pytest.raises(AF.A4FreezeError, match="malformed|duplicated"):
        AF._authority_row(paper.root, AF.STAGED_ROW)


def test_completion_rejects_fallbacks_above_one_percent(tmp_path):
    raw = tmp_path / "raw.jsonl"
    raw.write_text("{}\n")
    calls = tmp_path / "calls.jsonl"
    calls.write_text("")
    prediction = {"schema": AF.PREDICTION_RECEIPT_SCHEMA, "pass": True, "run_id": "synthetic-a4",
                  "attempt": 1, "prior_infrastructure_stop": False, "code_commit": "a" * 40,
                  "inputs_manifest_sha256": "b" * 64,
                  "raw_answers": {"path": "raw.jsonl", "sha256": sha(raw.read_bytes())},
                  "calls": {"path": "calls.jsonl", "sha256": sha(calls.read_bytes())}}
    write_json(tmp_path / "prediction.json", prediction)
    replay = {"schema": AF.REPLAY_RECEIPT_SCHEMA, "pass": True, "run_id": "synthetic-a4",
              "attempt": 1, "prior_infrastructure_stop": False, "inputs_manifest_sha256": "b" * 64,
              "fresh_process": True, "server_restarted": True, "raw_replies_identical": True,
              "n_mismatches": 0, "max_abs_bin_probability_difference": 0.0}
    write_json(tmp_path / "replay.json", replay)
    cal = {"target": AF.CALIBRATION_TARGET, "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
           "near_zero_weight_threshold": AF.NEAR_ZERO_WEIGHT, "n_rows": 2, "positive_n_rows": 2,
           "near_zero_skipped": 0, "fallback_excluded": 0, "fallback_positive_excluded": 0,
           "fit_ids_sha256": "1" * 64, "positive_fit_ids_sha256": "2" * 64}
    fallback = {"p0", "p1", "p2"}
    preselect = {"choice": "A4", "dev_values": {"A4": 0.0}}
    record = {"arm": {"code_commit": "a" * 40, "n_predictions": 200, "preselect": preselect},
              "inputs_manifest": {"sha256": "b" * 64}}
    receipt = {"schema": AF.COMPLETION_SCHEMA, "pass": True, "run_id": "synthetic-a4", "attempt": 1,
               "prior_infrastructure_stop": False, "code_commit": "a" * 40,
               "inputs_manifest_sha256": "b" * 64, "primary_record_sha256": AF.PRIMARY_RECORD_SHA256,
               "counts": {"n_predictions": 200, "n_inert": 0, "n_fallback": 3, "n_model_calls": 200,
                          "n_calls": 200, "n_prompt_tokens": 0, "n_completion_tokens": 0},
               "calibration": cal, "preselect": preselect,
               "preselect_detail": {"per_node": {}, "left_out": {}},
               "fallbacks": [{"proposal_id": pid, "reason": "parse_failed", "call_charged": True}
                             for pid in sorted(fallback)],
               "raw_answers": {"path": "raw.jsonl", "sha256": sha(raw.read_bytes())},
               "prediction_receipt": {"path": "prediction.json", "sha256": sha((tmp_path / "prediction.json").read_bytes())},
               "replay_receipt": {"path": "replay.json", "sha256": sha((tmp_path / "replay.json").read_bytes())},
               "call_journal": {"path": "calls.jsonl", "sha256": sha(calls.read_bytes())}, "prior_stop": None,
               "traindev_label_values_read": True, "test_label_values_read": False,
               "evaluation_values_read": False, "test_release_present": False,
               "evaluation_release_present": False, "sealed_utc": "2026-12-10T00:02:00Z"}
    with pytest.raises(AF.A4FreezeError, match="fallback or call accounting"):
        AF._check_completion(json.dumps(receipt).encode(), record, {"inert_ids": []}, tmp_path,
                             {"run_id": "synthetic-a4", "signed_utc": "2026-12-10T00:01:30Z",
                              "fallback_limit_percent": 1.0, "fallback_reasons": frozenset(AF.C.FALLBACK_REASONS),
                "max_attempts": 2}, cal, fallback,
                             preselect, {"per_node": {}, "left_out": {}})


def test_authorization_draft_has_exact_checker_keys():
    draft = Path(__file__).resolve().parents[2] / "docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md"
    fields = AF._key_value_block(draft.read_text(), "A4 authorization draft")
    assert set(fields) == AF.AUTHORIZATION_KEYS
    assert fields["fallback_reasons"] == AF.C.SIGNED_FALLBACK_REASONS
    assert fields["calibration_target"] == AF.CALIBRATION_TARGET


def test_host_evidence_checker_enforces_admission_props_and_cotenant_memory():
    runtime = {"model": "synthetic-gemma", "model_sha256": AF.C.DECIDED_MODEL_SHA256,
               "server_sha256": AF.C.DECIDED_SERVER_SHA256,
               "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64,
               "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
               "flags": runtime_flags(),

               "request": {"cache_prompt": False, "temperature": 0, "seed": 0, "max_tokens": 64,
                           "chat_template_kwargs": {"enable_thinking": False}}}
    measurement = {"schema": AF.C.PREFLIGHT_MEASUREMENT_SCHEMA, "pass": True,
                   "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789abc",
                   "peak_mib": 20000.0, "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                   "model_sha256": runtime["model_sha256"], "server_sha256": runtime["server_sha256"],
                   "template_sha256": runtime["template_sha256"], "checked_utc": "2026-12-10T00:01:00Z"}
    measurement_raw = (json.dumps(measurement, indent=1, sort_keys=True) + "\n").encode()
    measurement_pin = {"path": "/measurement/preflight_measurement.json", "sha256": sha(measurement_raw)}
    admission = {"schema": AF.C.ADMISSION_SCHEMA, "pass": True,
                 "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789abc",
                 "gpu_name": "NVIDIA RTX 6000 Ada", "driver": "550.0", "free_memory_mib": 49140,
                 "admission_floor_mib": float(AF.MIN_ADMISSION_FREE_MIB),
                 "signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
                 "preflight_peak_mib": 20000.0,
                 "preflight_measurement": measurement_pin,
                 "co_tenant_count": 0, "co_tenant_memory_mib": 0.0,
                 "checked_utc": "2026-12-10T00:01:30Z"}
    props = {"default_generation_settings": {"params": {"temperature": 1.0}, "n_ctx": 32768},
             "total_slots": 1}
    obs = {"schema": AF.PREFLIGHT_SCHEMA, "pass": True, "endpoint": "http://127.0.0.1:18999",
           "server_pid": 1234, "gpu_uuid": admission["gpu_uuid"], "gpu_name": admission["gpu_name"],
           "driver": admission["driver"], "free_memory_mib": 20000,
           "model": runtime["model"], "model_sha256": runtime["model_sha256"],
           "server_sha256": runtime["server_sha256"], "template_path": runtime["template_path"],
           "template_sha256": runtime["template_sha256"], "props": props, "n_ctx": 32768,
           "total_slots": 1, "admission": admission,
           "admission_floor_mib": float(AF.MIN_ADMISSION_FREE_MIB),
           "signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB, "preflight_peak_mib": 20000.0,
           "listener_pid": 1234, "co_tenant_count": 0, "co_tenant_memory_mib": 0.0,
           "server_args_sha256": "3" * 64, "checked_utc": "2026-12-10T00:01:40Z"}
    expected = {"signed_utc": "2026-12-10T00:01:30Z",
                "preflight_measurement_path": "/measurement/preflight_measurement.json",
                "preflight_measurement_sha256": measurement_pin["sha256"]}
    loader = lambda path: measurement_raw
    AF._host_observation(json.dumps(obs).encode(), runtime, expected, kind="preflight", server_pid=1234,
                         measurement_loader=loader)
    bad_admission = {**admission, "free_memory_mib": 1000}
    for change in ({"signed_admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB - 1},
                   {"admission": bad_admission},
                   {"preflight_peak_mib": 0.0,
                    "admission": {**admission, "preflight_peak_mib": 0.0}},
                   {"props": {"default_generation_settings": {"n_ctx": 4096}, "total_slots": 1}},
                   {"co_tenant_count": True}, {"co_tenant_memory_mib": -1}):
        with pytest.raises(AF.A4FreezeError, match="evidence"):
            AF._host_observation(json.dumps({**obs, **change}).encode(), runtime, expected,
                                 kind="preflight", server_pid=1234, measurement_loader=loader)


def test_replay_max_difference_rejects_boolean_negative_and_nonfinite_values():
    replay = {"schema": AF.REPLAY_RECEIPT_SCHEMA, "pass": True, "run_id": "synthetic-a4", "attempt": 1,
              "prior_infrastructure_stop": False, "inputs_manifest_sha256": "b" * 64,
              "fresh_process": True, "server_restarted": True, "raw_replies_identical": True,
              "n_mismatches": 0, "max_abs_bin_probability_difference": 0.0, "tolerance": 1e-4}
    AF._check_replay_receipt(replay, expected={"run_id": "synthetic-a4"}, attempt=1, prior=False,
                             inputs_sha256="b" * 64)
    for bad in (True, -0.0001, float("inf"), float("nan"), 0.00011):
        with pytest.raises(AF.A4FreezeError, match="replay receipt"):
            AF._check_replay_receipt({**replay, "max_abs_bin_probability_difference": bad},
                                     expected={"run_id": "synthetic-a4"}, attempt=1, prior=False,
                                     inputs_sha256="b" * 64)


def test_preselect_detail_schema_rejects_malformed_nodes_values_and_reasons():
    valid = {"schema": AF.PRESELECT_SCHEMA, "choice": "A4", "dev_values": {"A4": 0.25},
             "per_node": {"digits_mlp": 0.25, "mlab_cifar10": 0.25}, "left_out": {}}
    assert AF.C.validate_preselect(valid, expected_nodes={"digits_mlp", "mlab_cifar10"}) == valid
    bad_values = [
        {**valid, "per_node": {"BAD NODE": 0.25}},
        {**valid, "per_node": {"digits_mlp": True, "mlab_cifar10": 0.25}},
        {**valid, "per_node": {"digits_mlp": float("nan"), "mlab_cifar10": 0.25}},
        {**valid, "left_out": {"digits_mlp": "unreviewed reason"}},
        {**valid, "left_out": {"digits_mlp": "no train base rate"}},
        {**valid, "dev_values": {"A4": 0.5}},
    ]
    for bad in bad_values:
        with pytest.raises(AF.C.ContractError):
            AF.C.validate_preselect(bad, expected_nodes={"digits_mlp", "mlab_cifar10"})


def test_shared_runtime_validator_accepts_manifest_and_wire_forms():
    core = {"model": "synthetic-gemma", "model_sha256": AF.C.DECIDED_MODEL_SHA256,
            "server_sha256": AF.C.DECIDED_SERVER_SHA256,
            "template_path": "/models/synthetic-template.json", "template_sha256": "a" * 64,
            "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB,
            "flags": runtime_flags(),

            "request": {"cache_prompt": False, "temperature": 0, "seed": 0, "max_tokens": 64,
                        "chat_template_kwargs": {"enable_thinking": False}}}
    assert AF.C.validate_runtime(core) == core
    assert AF.C.validate_runtime(AF.C.runtime_wire(core), wire=True) == core
    long_flags = [flag for flag in core["flags"]]
    long_flags[long_flags.index("-ctk")] = "--cache-type-k"
    long_flags[long_flags.index("-ctv")] = "--cache-type-v"
    assert AF.C.validate_runtime({**core, "flags": long_flags})["flags"] == long_flags
    for flags in (core["flags"] + ["-ctk", "f16", "-ctv", "f16"],
                  core["flags"] + ["--chat-template-kwargs", '{"enable_thinking":false}'],
                  core["flags"][2:],
                  ["0" if flag == "18999" else flag for flag in core["flags"]],
                  [("0.0.0.0" if flag == "127.0.0.1" else flag) for flag in core["flags"]]):
        with pytest.raises(AF.C.ContractError):
            AF.C.validate_runtime({**core, "flags": flags})
    with pytest.raises(AF.C.ContractError):
        AF.C.validate_runtime({**core, "admission_min_free_mib": AF.MIN_ADMISSION_FREE_MIB - 1})


def test_measured_floor_rounds_up_and_allows_a_higher_signed_floor():
    runtime = {"admission_min_free_mib": 45000, "model_sha256": "1" * 64,
               "server_sha256": "2" * 64, "template_sha256": "3" * 64}
    measurement = {"schema": AF.C.PREFLIGHT_MEASUREMENT_SCHEMA, "pass": True,
                   "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789abc",
                   "peak_mib": 40000.25, "admission_min_free_mib": 44097,
                   "model_sha256": "1" * 64, "server_sha256": "2" * 64,
                   "template_sha256": "3" * 64, "checked_utc": "2026-12-10T00:00:00Z"}
    assert AF.C.validate_measurement(measurement, gpu_uuid=measurement["gpu_uuid"], runtime=runtime,
                                     preflight_peak_mib=40000.25) == 40000.25
    with pytest.raises(AF.C.ContractError):
        AF.C.validate_measurement(measurement, gpu_uuid=measurement["gpu_uuid"],
                                  runtime={"admission_min_free_mib": 44096}, preflight_peak_mib=40000.25)


def test_development_watermark_is_rejected():
    with pytest.raises(AF.A4FreezeError, match="development"):
        AF._reject_development({"development": True})
