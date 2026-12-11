"""Synthetic A4 runner/scorer tests: no server, real table, label block or evaluation data.

Transports, host command probes, release guards and train/dev label loaders are
fake.  The proc-reader regressions use real subprocesses and NUL-separated bytes.
The 6,658-row roster, receipts, split assignments and soft labels are generated
here.  LightGBM is neither needed nor imported.
"""
import copy
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import test_c3_a4_freeze as CHECK
from r1.c3 import a4_freeze as F
from r1.c3 import a4_run as A
from r1.c3 import p3_split
from r1.c3 import release as R
try:
    from r1.c3 import release_prerequisites as RP
except ImportError:  # runner split keeps the original release.py and no RP module
    RP = None
from r1.c3.features import FEATURES, NODE_CODES

CODE = "a" * 40
REVIEW = "b" * 40
UUID = "GPU-12345678-1234-1234-1234-123456789abc"
ENDPOINT = "http://127.0.0.1:18999"
NOW = "2026-12-10T12:00:00Z"
EMPTY_RELEASE = {"T0": [], "T1": []}
VALID_TEXT = '{"p_no_effect": 0.2, "p_positive": 0.7, "size": "small"}'
AUTH = "docs/r1/authorizations/A4_SYNTHETIC.md"
REPO = "synthetic-repo"
REAL_PROPS = json.loads((Path(__file__).resolve().parents[2] /
                         "docs/r1/reports/d3a_driverfix_20261129/captures/success/props.json").read_text())


def runtime_flags(model, port=ENDPOINT.rsplit(":", 1)[1]):
    return ["-m", model, "--host", "127.0.0.1", "--port", str(port),
            "-c", "32768", "-ngl", "999", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0",
            "--jinja", "--chat-template-kwargs", '{"enable_thinking":false}', "--no-webui"]


def auth_ok(path, sha256=None, *, root=None, inputs_sha256=None, n_predictions=None):
    assert path == AUTH and root == REPO and n_predictions == 6658
    return {"path": path, "sha256": sha256, "fields": {
        "model_sha256": F.C.DECIDED_MODEL_SHA256, "server_sha256": F.C.DECIDED_SERVER_SHA256,
        "template_path": "/models/chat_template.json", "template_sha256": "1" * 64,
        "admission_min_free_mib": str(F.MIN_ADMISSION_FREE_MIB),
        "code_commit": CODE, "code_review_commit": REVIEW, "run_id": "synthetic-a4",
        "a1_constants_sha256": "d" * 64,
        "preflight_measurement_path": "/measurement/preflight_measurement.json",
        "preflight_measurement_sha256": "0" * 64}}


def _auth_for_lease(lease):
    def check(*args, **kwargs):
        result = auth_ok(*args, **kwargs)
        result["fields"]["preflight_measurement_path"] = lease["preflight_measurement"]["path"]
        result["fields"]["preflight_measurement_sha256"] = lease["preflight_measurement"]["sha256"]
        return result
    return check


def amendment_ok(root):
    return {"path": "docs/r1/authorizations/A4_SYNTHETIC_AMENDMENT.md", "sha256": "a" * 64}


class MemoryStorage:
    def __init__(self):
        self.files = {}
        self.dirs = set()

    def exists(self, path):
        return path in self.files or path in self.dirs or any(p.startswith(path + "/") for p in self.files)

    def mkdir(self, path=""):
        self.dirs.add(path)

    def read_bytes(self, path):
        if path not in self.files:
            raise A.ProtocolStop(f"missing {path}")
        return self.files[path]

    def write_once(self, path, data):
        if self.exists(path):
            raise A.ProtocolStop(f"refusing to overwrite {path}")
        self.files[path] = data

    def create_journal(self, path):
        if self.exists(path):
            raise A.ProtocolStop(f"refusing to overwrite {path}")
        self.files[path] = b""
        storage = self

        class Journal:
            def append(self, row):
                storage.files[path] += (json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode()

            def close(self):
                pass

        return Journal()


def _features(node, key_code=0, *, noop=False, duplicate=False):
    features = {name: 0.0 for name in FEATURES}
    features.update(node_code=NODE_CODES.get(node, 99), key_code=key_code, model_type_code=0, new_cat_code=0,
                    active_key=1.0, cfg_equals_incumbent=0.0, active_equals_incumbent=float(noop),
                    active_seen_before=float(duplicate), budget_frac_left=0.5)
    return features


def _row(source, node, seed, trial, *, noop=False, duplicate=False, key=None, divergent=False):
    pid = f"{source}:{node}__s{seed}:t{trial:03d}"
    return {"proposal_id": pid, "instance": f"{node}__s{seed}", "instance_seed": seed, "node": node,
            "source": source, "memory_mode": "history", "budget_index": trial, "sigma_node": 0.01,
            "sigma_cmp": 0.01, "delta_hat": 0.0, "noop": noop, "duplicate": duplicate,
            "features": _features(node, trial, noop=noop, duplicate=duplicate),
            "incumbent_hash": (key or pid) + ":i", "candidate_hash": (key or pid) + ":c"}


def _label(row, *, divergent=False):
    if row["noop"]:
        return {"proposal_id": row["proposal_id"], "node": row["node"], "label_kind": "rule_noop",
                "delta_label": 0.0, "se_label": 0.0, "soft_parameters": {"inert": True}}
    if divergent:
        return {"proposal_id": row["proposal_id"], "node": row["node"], "label_kind": "divergent",
                "seeds": [7001, 7002, 7003, 7004, 7005]}
    delta = 0.0 if row["budget_index"] == 21 else 0.01 * (1 + row["budget_index"] % 5)
    return {"proposal_id": row["proposal_id"], "node": row["node"], "label_kind": "audit",
            "seeds": [7001, 7002, 7003, 7004, 7005], "delta_label": delta, "se_label": 0.004,
            "soft_parameters": {"inert": False, "sigma_node": 0.01, "k_label": 5,
                                "delta_label": delta, "se_label": 0.004}}


def _synthetic_primary_dev(rows_by_source, sweep1_rows, primary):
    """Unit-fixture equivalent of the builder's PRE-DUP population (no node filter)."""
    train_keys = {(row["node"], row["incumbent_hash"], row["candidate_hash"])
                  for row in list(sweep1_rows) + [row for rows in rows_by_source.values() for row in rows]
                  if row["instance_seed"] == 1}
    return {row["proposal_id"] for rows in rows_by_source.values() for row in rows
            if row["instance_seed"] == 2 and
            (row["node"], row["incumbent_hash"], row["candidate_hash"]) not in train_keys}


def _world():
    assignments = {}
    for node in ("digits_mlp", "mlab_cifar10"):
        for seed, split in ((1, "train"), (2, "dev"), (3, "test")):
            assignments[f"{node}__s{seed}"] = {"node": node, "tier": "T0" if node == "digits_mlp" else "T1",
                                                "split": split}
    tables = {"sweep2": [], "g5": []}
    labels = {"sweep2": [], "g5": []}
    for source, node in (("sweep2", "digits_mlp"), ("g5", "mlab_cifar10")):
        for seed, split in ((1, "train"), (2, "dev"), (3, "test")):
            for index in range(20):
                trial = index + {"train": 0, "dev": 20, "test": 40}[split]
                kind = {}
                if source == "sweep2" and split == "dev":
                    if trial == 20:
                        kind["divergent"] = True
                    elif trial == 23:
                        kind["noop"] = True
                    elif trial == 24:
                        kind["duplicate"] = True
                key = None
                if source == "sweep2" and split == "dev" and trial == 22:
                    key = "sweep2:digits_mlp__s1:t000"
                row = _row(source, node, seed, trial, key=key, **kind)
                tables[source].append(row)
                if split != "test" and not row["duplicate"]:
                    labels[source].append(_label(row, divergent=kind.get("divergent", False)))
    # Pad with 280 non-inert and the remaining inert test rows: the full signed
    # union remains exactly 6,658 and the 1% boundary is exercisable.
    pad = 6658 - sum(len(rows) for rows in tables.values())
    for index in range(pad):
        node = "digits_mlp" if index % 2 == 0 else "mlab_cifar10"
        source = "sweep2" if node == "digits_mlp" else "g5"
        tables[source].append(_row(source, node, 3, 1000 + index, noop=index >= 280))
    table_bytes = {source: A._jsonl_bytes(rows) for source, rows in tables.items()}
    sweep1 = [_row("sweep1", "digits_mlp", 1, 500)]
    receipts = {}
    for source, tier in (("sweep2", "T0"), ("g5", "T1")):
        split_sha = p3_split.P3_SPLIT_SHA256 if source == "sweep2" else p3_split.P3_SPLIT_V2_SHA256
        receipt = {"schema": "r1_c3_release_receipt/v2", "source": source, "tier": tier, "stage": "traindev",
                   "split_sha256": split_sha, "counts": {"evaluation_rows": 0, "released_label_rows": len(labels[source])}}
        raw = A._json_bytes(receipt)
        receipts[source] = {"receipt": receipt, "raw": raw, "labels": labels[source]}
    a1 = [0.0] + [1.0 / 11.0] * 11
    primary = {"schema": "r1_c3_arms_frozen/v1",
               "split_file": {"path": "r1/c3/splits/c3_p3_split_v2.json", "sha256": p3_split.P3_SPLIT_V2_SHA256},
               "t0_nodes": ["digits_mlp"], "t1": {"suites": {"mlab_cifar10": "MLAgentBench"},
                                                   "modes": ["history"], "d3_k6": False},
               "feature_tables": {"sweep1": {"arms_proposals_sha256": A._sha(A._jsonl_bytes(sweep1))},
                                  "sweep2": {"proposals_sha256": A._sha(table_bytes["sweep2"])},
                                  "g5": {"proposals_sha256": A._sha(table_bytes["g5"])}},
               "label_tables": {source: {"receipt_sha256": A._sha(receipts[source]["raw"])}
                                for source in ("sweep2", "g5")},
               "rule_arms": {"A1": {"constants": {"path": "synthetic/a1.json", "sha256": "d" * 64},
                                      "vectors": {"digits_mlp": a1, "mlab_cifar10": a1}}}}
    runtime = {"model": "google_gemma-4-31B-it-Q4_K_M.gguf",
               "model_sha256": F.C.DECIDED_MODEL_SHA256,
               "server_sha256": F.C.DECIDED_SERVER_SHA256,
               "template_path": "/models/chat_template.json",
               "template_sha256": "1" * 64, "admission_min_free_mib": F.MIN_ADMISSION_FREE_MIB,
               "flags": runtime_flags("google_gemma-4-31B-it-Q4_K_M.gguf"),
               "request": {"cache_prompt": False, "temperature": 0.0, "seed": 0, "max_tokens": 256,
                           "chat_template_kwargs": {"enable_thinking": False}}}
    return {"assignments": assignments, "tables": tables, "table_bytes": table_bytes, "sweep1": sweep1,
            "receipts": receipts, "labels": labels, "primary": primary, "runtime": runtime,
            "roster_sha": A._ids_sha(row["proposal_id"] for rows in tables.values() for row in rows)}


def _install_synthetic_proc(root, runtime, pids):
    root.mkdir(parents=True, exist_ok=True)
    argv = ["/usr/bin/llama-server", *runtime["flags"]]
    for pid in pids:
        process = root / str(pid)
        process.mkdir(parents=True, exist_ok=True)
        (process / "cmdline").write_bytes(b"\0".join(os.fsencode(arg) for arg in argv) + b"\0")
        (process / "environ").write_bytes(f"CUDA_VISIBLE_DEVICES={UUID}\0".encode())
    return root


@pytest.fixture
def world(tmp_path, monkeypatch):
    result = _world()
    result["proc_root"] = _install_synthetic_proc(
        tmp_path / "proc", result["runtime"], (1234, 2222, 5678, 7777))
    monkeypatch.setattr(A, "PROC_ROOT", result["proc_root"])
    return result


def test_receipt_v1_is_admissible_against_v2_primary(world):
    receipt = world["receipts"]["sweep2"]["receipt"]
    assert receipt["split_sha256"] == p3_split.P3_SPLIT_SHA256
    assert world["primary"]["split_file"]["sha256"] == p3_split.P3_SPLIT_V2_SHA256
    A._validate_receipt(receipt, "sweep2", world["primary"])
    assignment = A._receipt_split_assignment(receipt, "sweep2", world["primary"])
    primary_assignment = p3_split.assignment(p3_split.load_pinned(world["primary"]["split_file"]))
    assert {inst: row for inst, row in assignment.items() if row["node"] in p3_split.T0_NODES} == \
        {inst: row for inst, row in primary_assignment.items() if row["node"] in p3_split.T0_NODES}


@pytest.mark.parametrize("bad_split", ["c" * 64, []])
def test_receipt_refuses_an_unpinned_split(world, bad_split):
    receipt = dict(world["receipts"]["sweep2"]["receipt"], split_sha256=bad_split)
    with pytest.raises(A.ProtocolStop, match="not an admissible P3 split"):
        A._validate_receipt(receipt, "sweep2", world["primary"])


def test_receipt_split_must_cover_the_primary_source_nodes(world):
    receipt = dict(world["receipts"]["g5"]["receipt"], split_sha256=p3_split.P3_SPLIT_SHA256)
    primary = copy.deepcopy(world["primary"])
    primary["t1"]["suites"]["mlgym_titanic"] = "MLGym"
    with pytest.raises(A.ProtocolStop, match="assignments differ"):
        A._validate_receipt(receipt, "g5", primary)


def test_primary_dev_sources_carry_each_signed_split_digest(world):
    rows = world["tables"]
    sweep1 = world["sweep1"] + [_row("sweep1", "openml_wdbc", 1, 501)]
    sources = A._primary_dev_sources(rows, sweep1, world["primary"])
    assert [source.name for source in sources] == ["sweep2", "g5", "sweep1"]
    assert [source.split_sha256 for source in sources] == [
        p3_split.P3_SPLIT_SHA256, p3_split.P3_SPLIT_V2_SHA256, p3_split.P3_SPLIT_SHA256]
    assert any(row["node"] == "openml_wdbc" for row in sources[2].rows)


@pytest.fixture
def checker_paper(tmp_path, monkeypatch):
    """Share the freeze test's synthetic Git authority setup with the E2E."""
    p = CHECK.T.Paper(tmp_path / "paper")
    postfreeze = Path(__file__).resolve().parents[2] / "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
    p.write("docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md", postfreeze.read_text())
    tails = Path(__file__).resolve().parents[2] / "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md"
    if not (p.root / "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md").exists():
        p.write("docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md", tails.read_text())
    for code_path in (F.A4_CONTRACT_PATH, F.A4_FREEZE_PATH, "r1/c3/a4_run.py"):
        p.write(code_path, (Path(__file__).resolve().parents[2] / code_path).read_text())
    monkeypatch.setattr(R, "REPO", p.root)
    monkeypatch.setattr(CHECK.analysis_guard, "REPO", p.root)
    monkeypatch.setattr(CHECK.release_checks, "INTEGRITY_CHECKS",
                        {"sweep2": CHECK.T._fake_integrity, "sweep1": CHECK.T._fake_integrity})
    monkeypatch.setattr(CHECK.release_checks, "__file__", str(p.root / R.CHECKS_PATH))
    return p


def _build(world, storage=None, **kwargs):
    storage = storage or MemoryStorage()
    sweep1_rows = kwargs.pop("sweep1_rows", world["sweep1"])
    result = A.build_inputs(artifact_root="synthetic", storage=storage, primary=world["primary"],
                            runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                            tables=world["table_bytes"], sweep1_rows=sweep1_rows, receipts=world["receipts"],
                            assignment_loader=lambda primary: world["assignments"],
                            population_loader=_synthetic_primary_dev,
                             expected_roster_sha256=world["roster_sha"],
                            library_versions={"python": "3.11.5", "numpy": "1.24.3", "sklearn": "1.3.0"},
                            amendment_checker=amendment_ok, release_guard=lambda: EMPTY_RELEASE, **kwargs)
    loaded = A.load_signed_manifest(storage=storage, expected_sha256=result["sha256"], primary=world["primary"],
                                    assignment_loader=lambda primary: world["assignments"],
                                    population_loader=_synthetic_primary_dev)
    return storage, result, loaded


def test_build_inputs_keeps_execution_root_head_check(world, monkeypatch):
    calls = []

    def verify(root, code_commit, code_review_commit, *, execution_root=None):
        calls.append((root, execution_root))
        raise A.ProtocolStop("execution head check reached")

    monkeypatch.setattr(A, "_verify_code_commits", verify)
    monkeypatch.setattr(A, "_load_primary", lambda root: world["primary"])
    with pytest.raises(A.ProtocolStop, match="execution head check reached"):
        A.build_inputs(artifact_root="synthetic", storage=MemoryStorage(), root="execution-root",
                       primary=None, runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                       tables={}, sweep1_rows=[], receipts={}, amendment_checker=amendment_ok,
                       release_guard=lambda: EMPTY_RELEASE)
    assert calls == [("execution-root", "execution-root")]


class FakeTransport:
    def __init__(self, world, overrides=None):
        self.world = world
        self.overrides = dict(overrides or {})
        self.calls = []
        self.metadata_calls = []
        prior = A.PM.ManagerQuestionPrior(llm=None, fallback=None, model_id=world["runtime"]["model"])
        self.by_prompt = {prior.prompt(row): row["proposal_id"] for rows in world["tables"].values() for row in rows}

    def get_json(self, path):
        self.metadata_calls.append(path)
        if path == "/health":
            return {"status": "ok"}
        if path == "/props":
            props = copy.deepcopy(REAL_PROPS)
            props["model_path"] = "/models/" + self.world["runtime"]["model"]
            props["model_alias"] = props["model_path"]
            return props
        if path == "/v1/models":
            return {"data": [{"id": self.world["runtime"]["model"]}]}
        raise AssertionError(path)

    def complete(self, prompt, request, model):
        pid = self.by_prompt[prompt]
        self.calls.append((pid, dict(request)))
        value = self.overrides.get(pid, VALID_TEXT)
        if isinstance(value, Exception):
            raise value
        if isinstance(value, A.ModelReply):
            return value
        return A.ModelReply(value, "stop", 11, 7, "")


class FakeCommands:
    def __init__(self, world, pid=1234, wrong_card=False, free_mib=49140, co_tenants="", gpu_memory_mib=1000):
        self.world, self.pid, self.wrong_card = world, pid, wrong_card
        self.free_mib, self.co_tenants = free_mib, co_tenants
        self.gpu_memory_mib = gpu_memory_mib

    def __call__(self, args):
        if args[0] == "ps":
            return SimpleNamespace(returncode=0, stdout=f"{self.rss_kib}\n")
        if args[:2] == ["nvidia-smi", "--query-gpu=uuid,name,driver_version,memory.free"]:
            return SimpleNamespace(returncode=0, stdout=f"{UUID},NVIDIA RTX 6000 Ada,550.0,{self.free_mib}\n")
        if args[0] == "nvidia-smi" and args[1].startswith("--query-compute-apps="):
            card = "GPU-99999999-9999-9999-9999-999999999999" if self.wrong_card else UUID
            rows = "" if self.pid is None else f"{card},{self.pid},llama-server,{self.gpu_memory_mib}\n"
            return SimpleNamespace(returncode=0, stdout=rows + self.co_tenants)
        if args[0] == "sha256sum" and args[1] == self.world["runtime"]["template_path"]:
            return SimpleNamespace(returncode=0, stdout=self.world["runtime"]["template_sha256"] + "  " + args[1] + "\n")
        if args[0] == "sha256sum" and Path(args[1]).name == self.world["runtime"]["model"]:
            return SimpleNamespace(returncode=0, stdout=self.world["runtime"]["model_sha256"] + "  " + args[1] + "\n")
        if args[0] == "sha256sum" and args[1].endswith("/exe"):
            return SimpleNamespace(returncode=0, stdout=self.world["runtime"]["server_sha256"] + "  " + args[1] + "\n")
        if args[0] == "ss":
            return SimpleNamespace(returncode=0, stdout=f'LISTEN 0 128 127.0.0.1:18999 0.0.0.0:* users:(("llama-server",pid={self.pid},fd=7))\n')
        if args[0] == "tr":
            raise AssertionError("proc fields must be read directly in Python")
        raise AssertionError(args)


def _lease_bundle(world, *, peak=20000, free_mib=49140, co_tenants="", checked_utc=NOW):
    measured_floor = F.C._measured_floor(peak)
    floor = max(float(world["runtime"]["admission_min_free_mib"]), float(measured_floor))
    measurement = {"schema": F.C.PREFLIGHT_MEASUREMENT_SCHEMA, "pass": True, "gpu_uuid": UUID,
                   "peak_mib": peak, "admission_min_free_mib": measured_floor,
                   "model_sha256": world["runtime"]["model_sha256"],
                   "server_sha256": world["runtime"]["server_sha256"],
                   "template_sha256": world["runtime"]["template_sha256"], "checked_utc": NOW}
    measurement_raw = A._json_bytes(measurement)
    measurement_pin = {"path": "/measurement/preflight_measurement.json", "sha256": A._sha(measurement_raw)}
    admission = {"schema": F.C.ADMISSION_SCHEMA, "pass": True, "gpu_uuid": UUID,
                 "gpu_name": "NVIDIA RTX 6000 Ada", "driver": "550.0", "free_memory_mib": free_mib,
                 "admission_floor_mib": floor, "signed_admission_min_free_mib": F.MIN_ADMISSION_FREE_MIB,
                 "preflight_peak_mib": peak, "preflight_measurement": measurement_pin,
                 "co_tenant_count": 1 if co_tenants else 0, "co_tenant_memory_mib": 2048.0 if co_tenants else 0.0,
                 "checked_utc": checked_utc}
    admission_raw = A._json_bytes(admission)
    lease = {"gpu_uuid": UUID, "preflight_measurement": measurement_pin,
             "admission": {"path": "admission.json", "sha256": A._sha(admission_raw)}}
    return lease, measurement_raw, admission_raw, admission


def _admission_kwargs(world, transport, pid=1234, **lease_kwargs):
    lease, measurement_raw, admission_raw, admission = _lease_bundle(world, **lease_kwargs)
    return {"runtime": world["runtime"], "lease": lease, "admission": admission,
            "endpoint": ENDPOINT, "server_pid": pid,
            "transport": transport, "command_runner": FakeCommands(world, pid=pid),
            "environ": {"CUDA_VISIBLE_DEVICES": UUID}, "now": lambda: NOW}


def _predict(world, storage, loaded, transport=None, **kwargs):
    transport = transport or FakeTransport(world)
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world)
    return A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=kwargs.pop("attempt", 1),
                     lease=lease, endpoint=ENDPOINT, server_pid=kwargs.pop("server_pid", 1234),
                     authorization=AUTH, repo_root=REPO, authorization_checker=_auth_for_lease(lease),
                     transport=transport, command_runner=FakeCommands(world, pid=kwargs.pop("command_pid", 1234)),
                     environ={"CUDA_VISIBLE_DEVICES": UUID}, release_guard=lambda: EMPTY_RELEASE,
                     preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                     admission_loader=lambda path: admission_raw,
                     now=lambda: NOW, process_id=kwargs.pop("process_id", 111), **kwargs)


def _replay(world, storage, loaded, transport=None, **kwargs):
    transport = transport or FakeTransport(world)
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world, checked_utc="2026-12-10T12:00:01Z")
    return A.replay(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=kwargs.pop("attempt", 1),
                    lease=lease, endpoint=ENDPOINT, server_pid=kwargs.pop("server_pid", 5678),
                    authorization=AUTH, repo_root=REPO, authorization_checker=_auth_for_lease(lease),
                    transport=transport, command_runner=FakeCommands(world, pid=kwargs.pop("command_pid", 5678)),
                    environ={"CUDA_VISIBLE_DEVICES": UUID}, release_guard=lambda: EMPTY_RELEASE,
                    preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                    admission_loader=lambda path: admission_raw,
                    now=lambda: "2026-12-10T12:00:02Z", process_id=kwargs.pop("process_id", 222), **kwargs)


def _label_loader(world):
    def load(release_root, source, receipt_sha256):
        assert receipt_sha256 == world["primary"]["label_tables"][source]["receipt_sha256"]
        return world["labels"][source], world["receipts"][source]["receipt"]
    return load


def _score(world, storage, loaded, **kwargs):
    kwargs.setdefault("label_loader", _label_loader(world))
    kwargs.setdefault("release_guard", lambda: EMPTY_RELEASE)
    attempt = kwargs.pop("attempt", 1)
    def checker(*args, **check_kwargs):
        result = auth_ok(*args, **check_kwargs)
        host = json.loads(storage.read_bytes(f"attempt-{attempt:02d}/preflight.json"))
        pin = host["admission"]["preflight_measurement"]
        result["fields"]["preflight_measurement_path"] = pin["path"]
        result["fields"]["preflight_measurement_sha256"] = pin["sha256"]
        return result
    return A.score(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=attempt,
                   release_root="synthetic-release", authorization=AUTH, repo_root=REPO,
                   authorization_checker=checker, now=lambda: "2026-12-10T12:00:03Z", **kwargs)


def _journal(storage, path):
    return [json.loads(line) for line in storage.read_bytes(path).decode().splitlines() if line.strip()]


def _potential_fallback_ids(world, loaded, count):
    return sorted(loaded.potential_ids - {pid for pid in loaded.potential_ids
                                          if next(row for row in world["tables"]["sweep2"] + world["tables"]["g5"]
                                                  if row["proposal_id"] == pid)["budget_index"] == 21})[:count]


def test_build_inputs_exact_manifest_and_inert_rederivation(world):
    storage, result, loaded = _build(world)
    manifest = result["manifest"]
    assert set(manifest) == A.MANIFEST_KEYS
    assert set(manifest["calibration"]) == A.MANIFEST_CAL_KEYS
    assert manifest["schema"] == F.INPUTS_SCHEMA and manifest["development"] is False
    assert manifest["n_predictions"] == 6658 and manifest["proposal_ids_sha256"] == world["roster_sha"]
    assert "fallback_ids" not in manifest and "fallback_ids_sha256" not in manifest
    assert len(loaded.inert_ids) == 6259 and len(loaded.row_by_pid) == 6658
    assert loaded.inert_ids == {pid for pid, row in loaded.row_by_pid.items() if A.is_noop(row)}
    duplicate_pid = "sweep2:digits_mlp__s2:t024"
    assert duplicate_pid in loaded.primary_dev and duplicate_pid not in loaded.inert_ids
    assert duplicate_pid in loaded.primary_dev_non_inert and duplicate_pid in loaded.excluded_ids
    assert duplicate_pid not in loaded.potential_ids  # signed training rows carry no duplicate audit label
    assert loaded.potential_ids.isdisjoint(loaded.excluded_ids)
    assert loaded.potential_ids | loaded.excluded_ids == loaded.primary_dev_non_inert
    assert len(loaded.excluded_ids) == 2  # synthetic divergent row and unlabelled within-campaign duplicate
    # Gaussian non-inert soft labels have soft[0] == 0; the dedicated
    # near-zero test below injects a synthetic soft[0] == 1 row.
    assert loaded.positive_ids == loaded.potential_ids
    assert manifest["calibration"]["near_zero_weight_threshold"] == F.NEAR_ZERO_WEIGHT
    assert manifest["runtime"] == world["runtime"]
    assert json.loads(storage.read_bytes("runtime.json")) == {"schema": F.RUNTIME_SCHEMA, **world["runtime"]}
    assert manifest["sources"]["sweep2"]["sha256"] == world["primary"]["feature_tables"]["sweep2"]["proposals_sha256"]
    assert manifest["calibration"]["receipts"]["g5"]["sha256"] == \
        world["primary"]["label_tables"]["g5"]["receipt_sha256"]
    assert storage.read_bytes("inputs/sweep1/repeat_keys.jsonl") == A._jsonl_bytes(world["sweep1"])


def _raw_table_bytes(rows):
    """The table format used by A3/A5: Python's NaN token is preserved verbatim."""
    return b"".join((json.dumps(row, sort_keys=True, allow_nan=True) + "\n").encode() for row in rows)


def test_sweep1_nan_rows_and_wdbc_sensitivity_node_are_accepted(world, tmp_path):
    primary_row = copy.deepcopy(world["sweep1"][0])
    primary_row["features"]["last_key_delta_z"] = math.nan
    sensitivity = _row("sweep1", "openml_wdbc", 1, 501)
    sensitivity["features"]["recorded_gain_z"] = math.nan
    raw = _raw_table_bytes([primary_row, sensitivity])
    path = tmp_path / "sweep1.jsonl"
    path.write_bytes(raw)
    world["primary"]["feature_tables"]["sweep1"]["arms_proposals_sha256"] = A._sha(raw)
    storage, result, loaded = _build(world, sweep1_rows=None, sweep1_path=path)
    assert storage.read_bytes("inputs/sweep1/repeat_keys.jsonl") == raw
    assert "sweep1_excluded_nodes" not in result["manifest"]
    assert [row["proposal_id"] for row in loaded.sweep1_rows] == [primary_row["proposal_id"], sensitivity["proposal_id"]]
    assert math.isnan(loaded.sweep1_rows[0]["features"]["last_key_delta_z"])


@pytest.mark.parametrize("field", ["proposal_id", "node", "incumbent_hash", "candidate_hash"])
def test_sweep1_primary_rows_keep_identity_fields_strict(world, tmp_path, field):
    row = copy.deepcopy(world["sweep1"][0])
    row[field] = math.nan
    raw = _raw_table_bytes([row])
    path = tmp_path / "sweep1.jsonl"
    path.write_bytes(raw)
    world["primary"]["feature_tables"]["sweep1"]["arms_proposals_sha256"] = A._sha(raw)
    with pytest.raises(A.ProtocolStop, match="non-finite value outside numeric features"):
        _build(world, sweep1_rows=None, sweep1_path=path)


def test_sweep1_unknown_node_is_refused(world, tmp_path):
    row = _row("sweep1", "not_a_t0_node", 1, 501)
    raw = _raw_table_bytes([row])
    path = tmp_path / "sweep1.jsonl"
    path.write_bytes(raw)
    world["primary"]["feature_tables"]["sweep1"]["arms_proposals_sha256"] = A._sha(raw)
    with pytest.raises(A.ProtocolStop, match="out of scope"):
        _build(world, sweep1_rows=None, sweep1_path=path)


def test_sweep2_wdbc_is_in_the_arm_population_not_just_evaluation(world):
    from r1.c3.p3_split import T0_NODES
    assert "openml_wdbc" in T0_NODES
    assert "openml_wdbc" not in world["primary"]["t0_nodes"]
    A._validate_table_rows("sweep2", [_row("sweep2", "openml_wdbc", 1, 500)], world["primary"])


def test_feature_table_digest_precedes_parsing(world, monkeypatch):
    world["table_bytes"]["sweep2"] = b"not json\n"

    def must_not_parse(*args, **kwargs):
        raise AssertionError("parser ran before the raw-byte digest check")

    monkeypatch.setattr(A, "_feature_table_jsonl", must_not_parse)
    with pytest.raises(A.ProtocolStop, match="digest differs"):
        A.build_inputs(artifact_root="synthetic", storage=MemoryStorage(), primary=world["primary"],
                       runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                       tables=world["table_bytes"], sweep1_rows=world["sweep1"], receipts=world["receipts"],
                       assignment_loader=lambda primary: world["assignments"],
                       population_loader=_synthetic_primary_dev,
                       expected_roster_sha256=world["roster_sha"],
                       library_versions={"python": "3.11.5", "numpy": "1.24.3", "sklearn": "1.3.0"},
                       amendment_checker=amendment_ok, release_guard=lambda: EMPTY_RELEASE)


def _replace_table_bytes(world, source):
    raw = _raw_table_bytes(world["tables"][source])
    world["table_bytes"][source] = raw
    world["primary"]["feature_tables"][source]["proposals_sha256"] = A._sha(raw)
    return raw


def test_forbidden_fields_are_projected_accounted_and_never_reach_a4_consumers(world, tmp_path):
    _, baseline_result, baseline_loaded = _build(world)
    metric_sentinel = "FORBIDDEN_METRIC_SENTINEL"
    value_sentinel = "FORBIDDEN_VALUE_SENTINEL"
    for source in ("sweep2", "g5"):
        for row in world["tables"][source]:
            row["metric"] = metric_sentinel
    world["tables"]["g5"][0]["value"] = value_sentinel
    world["tables"]["g5"][1]["delta_hat"] = "-Infinity"  # signed T1 sentinel; not an A4 input
    raw_sweep2 = _replace_table_bytes(world, "sweep2")
    raw_g5 = _replace_table_bytes(world, "g5")
    for row in world["sweep1"]:
        row["metric"] = metric_sentinel
    raw_sweep1 = _raw_table_bytes(world["sweep1"])
    sweep1_path = tmp_path / "sweep1.jsonl"
    sweep1_path.write_bytes(raw_sweep1)
    world["primary"]["feature_tables"]["sweep1"]["arms_proposals_sha256"] = A._sha(raw_sweep1)

    storage, result, loaded = _build(world, sweep1_rows=None, sweep1_path=sweep1_path)
    expected_drops = {
        "sweep1": {"metric": len(world["sweep1"])},
        "sweep2": {"metric": len(world["tables"]["sweep2"])},
        "g5": {"metric": len(world["tables"]["g5"]), "value": 1},
    }
    assert result["manifest"]["dropped_forbidden_fields"] == expected_drops
    assert loaded.manifest["dropped_forbidden_fields"] == expected_drops
    assert storage.read_bytes("inputs/sweep2/proposals.jsonl") == raw_sweep2
    assert storage.read_bytes("inputs/g5/proposals.jsonl") == raw_g5
    assert storage.read_bytes("inputs/sweep1/repeat_keys.jsonl") == raw_sweep1
    assert result["manifest"]["sources"]["sweep2"]["sha256"] == A._sha(raw_sweep2)
    assert result["manifest"]["sources"]["g5"]["sha256"] == A._sha(raw_g5)
    assert all(not (A.FORBIDDEN_TABLE_FIELDS & set(row)) for row in loaded.row_by_pid.values())
    assert all(not (A.FORBIDDEN_TABLE_FIELDS & set(row)) for row in loaded.sweep1_rows)
    assert loaded.row_by_pid[world["tables"]["g5"][1]["proposal_id"]]["delta_hat"] == "-Infinity"
    assert loaded.manifest["calibration"] == baseline_result["manifest"]["calibration"]
    assert loaded.primary_dev == baseline_loaded.primary_dev
    assert loaded.inert_ids == baseline_loaded.inert_ids
    prior = A.PM.ManagerQuestionPrior(llm=None, fallback=None, model_id=world["runtime"]["model"])
    for pid, row in loaded.row_by_pid.items():
        assert prior.prompt(row) == prior.prompt(baseline_loaded.row_by_pid[pid])

    _predict(world, storage, loaded)
    _replay(world, storage, loaded)

    def scorer(predict, rows, bases):
        assert all("metric" not in row and "value" not in row for row in rows)
        assert all(not (A.FORBIDDEN_TABLE_FIELDS & set(row["features"])) for row in rows)
        return {"score": 0.25, "per_node": {"digits_mlp": 0.25, "mlab_cifar10": 0.25}, "left_out": {}}

    _score(world, storage, loaded, preselect_scorer=scorer)
    for path in ("attempt-01/calls.jsonl", "attempt-01/replay_calls.jsonl", "attempt-01/preselect.json",
                 "attempt-01/calibration.json", "attempt-01/predictions.json"):
        text = storage.read_bytes(path).decode()
        assert metric_sentinel not in text and value_sentinel not in text


def test_load_signed_manifest_rederives_forbidden_field_drop_accounting(world):
    for row in world["tables"]["sweep2"]:
        row["metric"] = "FORBIDDEN_METRIC_SENTINEL"
    _replace_table_bytes(world, "sweep2")
    storage, _, _ = _build(world)
    tampered = json.loads(storage.read_bytes("inputs_manifest.json"))
    tampered["dropped_forbidden_fields"]["sweep2"]["metric"] += 1
    raw = A._json_bytes(tampered)
    storage.files["inputs_manifest.json"] = raw
    with pytest.raises(A.ProtocolStop, match="dropped-forbidden-field accounting differs"):
        A.load_signed_manifest(storage=storage, expected_sha256=A._sha(raw), primary=world["primary"],
                               assignment_loader=lambda primary: world["assignments"],
                               population_loader=_synthetic_primary_dev)


@pytest.mark.parametrize(("source", "field"), [
    ("sweep2", "last_key_delta_z"),
    ("g5", "rows_log"),
])
def test_build_inputs_preserves_signed_nan_feature_bytes(world, source, field):
    row = world["tables"][source][0]
    row["features"][field] = math.nan
    raw = _replace_table_bytes(world, source)
    storage, result, loaded = _build(world)
    assert storage.read_bytes(f"inputs/{source}/proposals.jsonl") == raw
    assert result["manifest"]["sources"][source]["sha256"] == A._sha(raw)
    assert math.isnan(loaded.row_by_pid[row["proposal_id"]]["features"][field])


@pytest.mark.parametrize("field", ["proposal_id", "incumbent_hash", "soft"])
def test_build_inputs_refuses_nan_outside_numeric_features(world, field):
    world["tables"]["sweep2"][0][field] = math.nan
    _replace_table_bytes(world, "sweep2")
    with pytest.raises(A.ProtocolStop, match="non-finite value outside numeric features"):
        _build(world)


@pytest.mark.parametrize(("source", "field"), [
    ("sweep2", "rows_log"),
    ("g5", "recorded_gain_z"),
    ("g5", "cfg_equals_incumbent"),
    ("g5", "active_equals_incumbent"),
    ("g5", "active_seen_before"),
    ("g5", "full_seen_before"),
])
def test_build_inputs_refuses_nan_outside_source_nullable_schema(world, source, field):
    world["tables"][source][0]["features"][field] = math.nan
    _replace_table_bytes(world, source)
    with pytest.raises(A.ProtocolStop, match="non-finite value outside a numeric feature field"):
        _build(world)


@pytest.mark.parametrize("raw", [
    b'{"features":{"last_key_delta_z":Infinity}}',
    b'{"features":{"last_key_delta_z":-Infinity}}',
    b'{"features":{"last_key_delta_z":1e999}}',
    b'{"features":{"node_code":NaN}}',
    b'{"features":{"unknown_numeric_field":NaN}}',
    b'{"features":NaN}',
    b'{"edit":{"nested":NaN}}',
    b'{"features":{"last_key_delta_z":NaN},"proposal_id":"x","proposal_id":"y"}',
])
def test_feature_table_reader_refuses_nonfinite_or_duplicate_fields(raw):
    with pytest.raises(A.ProtocolStop):
        A._feature_table_jsonl(raw, "synthetic feature table", source="sweep2")


def test_non_table_json_readers_remain_strict():
    with pytest.raises(A.ProtocolStop, match="invalid strict JSON"):
        A._strict_json(b'{"value":NaN}', "synthetic JSON")
    with pytest.raises(A.ProtocolStop, match="invalid strict JSON"):
        A._strict_jsonl(b'{"value":NaN}\n', "synthetic JSONL")


def test_roster_and_digest_mismatch_fail_closed(world):
    with pytest.raises(A.ProtocolStop, match="union digest"):
        A.build_inputs(artifact_root="synthetic", storage=MemoryStorage(), primary=world["primary"],
                       runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                       tables=world["table_bytes"], sweep1_rows=world["sweep1"], receipts=world["receipts"],
                       assignment_loader=lambda primary: world["assignments"],
                       population_loader=_synthetic_primary_dev, expected_roster_sha256="0" * 64,
                       amendment_checker=amendment_ok, release_guard=lambda: EMPTY_RELEASE)
    storage, result, loaded = _build(world)
    storage.files["inputs/sweep2/proposals.jsonl"] += b" "
    with pytest.raises(A.ProtocolStop, match="feature-table digest"):
        A.load_signed_manifest(storage=storage, expected_sha256=result["sha256"], primary=world["primary"],
                               assignment_loader=lambda primary: world["assignments"],
                               population_loader=_synthetic_primary_dev)


def test_malformed_test_release_guard_refuses_before_labels(world):
    called = []
    with pytest.raises(A.ProtocolStop, match="release row"):
        A.build_inputs(artifact_root="synthetic", storage=MemoryStorage(), primary=world["primary"],
                       runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                       tables=world["table_bytes"], sweep1_rows=world["sweep1"], receipts=world["receipts"],
                       assignment_loader=lambda primary: world["assignments"],
                       population_loader=_synthetic_primary_dev,
                       label_loader=lambda *args: called.append(args), amendment_checker=amendment_ok,
                       release_guard=lambda: {"T0": ["malformed"], "T1": []})
    assert called == []


class MeasurementTransport(FakeTransport):
    def __init__(self, world):
        super().__init__(world)
        self.health_calls = 0

    def get_json(self, path):
        if path == "/health":
            self.health_calls += 1
            if self.health_calls == 1:
                raise A.InfrastructureStop("server still loading")
        return super().get_json(path)

    def complete(self, prompt, request, model):
        self.calls.append((prompt, dict(request), model))
        return A.ModelReply('{"p_no_effect":0.2,"p_positive":0.7,"size":"tiny"}', "stop", 11, 7, "")


def test_measure_tracks_load_and_fixed_capped_prompts(world):
    transport = MeasurementTransport(world)
    receipt = A.measure(runtime=world["runtime"], lease={"gpu_uuid": UUID}, endpoint=ENDPOINT,
                        server_pid=1234, transport=transport,
                        command_runner=FakeCommands(world, gpu_memory_mib=21000),
                        environ={"CUDA_VISIBLE_DEVICES": UUID}, now=lambda: NOW)
    assert receipt["schema"] == F.C.PREFLIGHT_MEASUREMENT_SCHEMA and receipt["pass"] is True
    assert receipt["gpu_uuid"] == UUID and receipt["peak_mib"] == 21000.0
    assert receipt["admission_min_free_mib"] == F.C._measured_floor(21000.0)
    assert receipt["model_sha256"] == world["runtime"]["model_sha256"]
    assert receipt["server_sha256"] == world["runtime"]["server_sha256"]
    assert receipt["template_sha256"] == world["runtime"]["template_sha256"]
    assert len(transport.calls) == len(A.MEASUREMENT_PROMPTS)
    assert [prompt for prompt, _, _ in transport.calls] == list(A.MEASUREMENT_PROMPTS)
    assert all(request == world["runtime"]["request"] and model == world["runtime"]["model"]
               for _, request, model in transport.calls)
    assert transport.health_calls == 2
    with pytest.raises(A.InfrastructureStop, match="not isolated"):
        A.measure(runtime=world["runtime"], lease={"gpu_uuid": UUID}, endpoint=ENDPOINT,
                  server_pid=1234, transport=MeasurementTransport(world),
                  command_runner=FakeCommands(world, wrong_card=True),
                  environ={"CUDA_VISIBLE_DEVICES": UUID}, now=lambda: NOW)
    with pytest.raises(A.InfrastructureStop, match="not isolated"):
        A.measure(runtime=world["runtime"], lease={"gpu_uuid": UUID}, endpoint=ENDPOINT,
                  server_pid=1234, transport=MeasurementTransport(world),
                  command_runner=FakeCommands(world, co_tenants="GPU-99999999-9999-9999-9999-999999999999,1234,llama-server,1\n"),
                  environ={"CUDA_VISIBLE_DEVICES": UUID}, now=lambda: NOW)


def test_preflight_checks_lease_pid_and_settings_without_model_call(world):
    transport = FakeTransport(world)
    result = A.preflight(**_admission_kwargs(world, transport))
    assert result["pass"] is True and result["gpu_uuid"] == UUID
    assert result["props"]["default_generation_settings"]["n_ctx"] == 32768
    assert result["props"]["total_slots"] == 1 and result["n_ctx"] == 32768
    assert result["admission"]["free_memory_mib"] == 49140
    assert result["free_memory_mib"] == 49140
    expected_args_text = "\n".join(["/usr/bin/llama-server", *world["runtime"]["flags"]]) + "\n"
    assert result["server_args_sha256"] == A._sha(expected_args_text.encode())
    assert transport.calls == [] and transport.metadata_calls == ["/health", "/props", "/v1/models"]
    kwargs = _admission_kwargs(world, transport)
    kwargs["environ"] = {"CUDA_VISIBLE_DEVICES": UUID + ",GPU-99999999-9999-9999-9999-999999999999"}
    with pytest.raises(A.InfrastructureStop, match="exactly the leased"):
        A.preflight(**kwargs)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = FakeCommands(world, wrong_card=True)
    with pytest.raises(A.InfrastructureStop, match="not isolated"):
        A.preflight(**kwargs)
    bad = copy.deepcopy(world["runtime"])
    bad["request"]["cache_prompt"] = True
    with pytest.raises(A.ProtocolStop, match="runtime request differs"):
        A.preflight(**{**_admission_kwargs(world, transport), "runtime": bad})


def test_admission_or_preflight_refusal_leaves_attempt_unused(world):
    storage, _, loaded = _build(world)
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world)
    with pytest.raises(A.InfrastructureStop, match="not isolated"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=_auth_for_lease(lease), transport=FakeTransport(world),
                  command_runner=FakeCommands(world, wrong_card=True),
                  environ={"CUDA_VISIBLE_DEVICES": UUID}, preflight_peak_mib=20000,
                  measurement_loader=lambda path: measurement_raw, admission_loader=lambda path: admission_raw,
                  release_guard=lambda: EMPTY_RELEASE)
    assert not storage.exists("attempt-01") and not storage.exists("attempt-01/STOP.json")


def test_authorization_runtime_and_measured_peak_mismatches_refuse_before_attempt(world):
    storage, _, loaded = _build(world)
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world)
    wrong_auth = lambda *args, **kwargs: {"fields": {**auth_ok(*args, **kwargs)["fields"],
                                                      "model_sha256": "0" * 64}}
    with pytest.raises(A.ProtocolStop, match="authorization model_sha256"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=wrong_auth, transport=FakeTransport(world),
                  command_runner=FakeCommands(world), environ={"CUDA_VISIBLE_DEVICES": UUID},
                  preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                  admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE)
    wrong_code = lambda *args, **kwargs: {"fields": {**auth_ok(*args, **kwargs)["fields"],
                                                      "code_commit": "0" * 40}}
    with pytest.raises(A.ProtocolStop, match="authorization code_commit"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=wrong_code, transport=FakeTransport(world),
                  command_runner=FakeCommands(world), environ={"CUDA_VISIBLE_DEVICES": UUID},
                  preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                  admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE)
    wrong_measurement = lambda *args, **kwargs: {"fields": {
        **auth_ok(*args, **kwargs)["fields"], "preflight_measurement_sha256": "0" * 64}}
    with pytest.raises(A.ProtocolStop, match="lease preflight measurement differs"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=wrong_measurement, transport=FakeTransport(world),
                  command_runner=FakeCommands(world), environ={"CUDA_VISIBLE_DEVICES": UUID},
                  preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                  admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE)
    with pytest.raises(A.ProtocolStop, match="preflight-peak-mib differs"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=_auth_for_lease(lease), transport=FakeTransport(world),
                  command_runner=FakeCommands(world), environ={"CUDA_VISIBLE_DEVICES": UUID},
                  preflight_peak_mib=19999, measurement_loader=lambda path: measurement_raw,
                  admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE)
    assert not storage.exists("attempt-01")


def test_predict_parse_truncation_reasoning_fallback_and_per_call_journal(world):
    storage, _, loaded = _build(world)
    ids = _potential_fallback_ids(world, loaded, 3)
    transport = FakeTransport(world, {ids[0]: "not json", ids[1]: A.ModelReply('{"p_no_effect":0.2}', "length", 4, 9),
                                      ids[2]: A.ModelReply(VALID_TEXT, "stop", 5, 8, "private reasoning")})
    receipt = _predict(world, storage, loaded, transport)
    calls = _journal(storage, "attempt-01/calls.jsonl")
    raw = {row["proposal_id"]: row for row in _journal(storage, "attempt-01/raw_answers.jsonl")}
    predictions = json.loads(storage.read_bytes("attempt-01/uncalibrated_predictions.json"))["predictions"]
    assert receipt["counts"]["n_model_calls"] == 399 and receipt["counts"]["n_inert"] == 6259
    assert receipt["counts"]["n_fallback"] == 3 and receipt["counts"]["n_calls"] == 399
    assert len(calls) == 399 and not (set(call["proposal_id"] for call in calls) & loaded.inert_ids)
    assert "sweep2:digits_mlp__s2:t024" in {call["proposal_id"] for call in calls}
    assert all(call["call_charged"] is True and call["finish_reason"] is not None and
               isinstance(call["prompt_tokens"], int) and isinstance(call["completion_tokens"], int) for call in calls)
    assert raw[ids[0]]["status"] == "fallback" and raw[ids[0]]["reason"].startswith("parse_failed")
    assert raw[ids[1]]["reason"] == "truncated" and raw[ids[2]]["reason"] == "reasoning"
    assert predictions[ids[0]] == world["primary"]["rule_arms"]["A1"]["vectors"][loaded.nodes[ids[0]]]
    assert predictions[next(iter(loaded.inert_ids))] == [1.0] + [0.0] * 11
    assert all(set(row) == ({"proposal_id", "status", "reason", "call_charged"} if row["status"] == "fallback"
                            else {"proposal_id", "status", "answer", "call_charged"}) for row in raw.values())


def test_transport_stop_is_infrastructure_and_attempt_two_requires_it(world):
    storage, _, loaded = _build(world)
    failing = FakeTransport(world)
    def broken(*args, **kwargs):
        raise A.InfrastructureStop("synthetic transport loss")
    failing.complete = broken
    with pytest.raises(A.InfrastructureStop, match="transport loss"):
        _predict(world, storage, loaded, failing)
    stop = json.loads(storage.read_bytes("attempt-01/STOP.json"))
    assert stop["kind"] == "infrastructure" and stop["retry_allowed"] is True
    assert not storage.exists("attempt-01/raw_answers.jsonl")
    assert _journal(storage, "attempt-01/calls.jsonl")[0]["status"] == "infrastructure"
    receipt = _predict(world, storage, loaded, attempt=2, server_pid=2222, command_pid=2222)
    assert receipt["attempt"] == 2 and receipt["prior_infrastructure_stop"] is True


def test_protocol_stop_does_not_allow_attempt_two(world):
    storage, _, loaded = _build(world)
    storage.write_once("attempt-01/STOP.json", A._json_bytes({"schema": A.STOP_SCHEMA, "pass": False,
        "run_id": "synthetic-a4", "attempt": 1, "prior_infrastructure_stop": False, "kind": "protocol",
        "retry_allowed": False, "reason": "synthetic protocol STOP", "sealed_utc": NOW}))
    with pytest.raises(A.ProtocolStop, match="infrastructure STOP"):
        _predict(world, storage, loaded, attempt=2)
    with pytest.raises(A.ProtocolStop, match="attempt must be 1 or 2"):
        _predict(world, storage, loaded, attempt=3)


def test_one_percent_fallback_boundary_and_replay_excluded(world):
    A.enforce_fallback_limit(1, 100)
    with pytest.raises(A.ProtocolStop, match="exceed 1%"):
        A.enforce_fallback_limit(2, 100)
    storage, _, loaded = _build(world)
    pid = _potential_fallback_ids(world, loaded, 1)[0]
    _predict(world, storage, loaded, FakeTransport(world, {pid: "bad json"}))
    replay = _replay(world, storage, loaded, FakeTransport(world, {pid: "bad json"}))
    assert replay["n_calls"] == len(loaded.primary_dev_non_inert)
    completion = _score(world, storage, loaded)
    assert completion["counts"]["n_model_calls"] == 399 and completion["counts"]["n_fallback"] == 1
    assert completion["counts"]["n_calls"] == 399  # replay calls are journaled separately


def test_replay_requires_fresh_process_and_restarted_server(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    with pytest.raises(A.ProtocolStop, match="fresh process"):
        _replay(world, storage, loaded, process_id=111)
    assert not storage.exists("attempt-01/STOP.json") and not storage.exists("attempt-01/replay_preflight.json")
    storage2, _, loaded2 = _build(world)
    _predict(world, storage2, loaded2)
    with pytest.raises(A.ProtocolStop, match="restarted llama-server"):
        _replay(world, storage2, loaded2, server_pid=1234, command_pid=1234)
    assert not storage2.exists("attempt-01/STOP.json") and not storage2.exists("attempt-01/replay_preflight.json")


def test_replay_requires_distinct_preload_admission_without_stop(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world)
    with pytest.raises(A.ProtocolStop, match="distinct pre-load admission"):
        A.replay(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                 endpoint=ENDPOINT, server_pid=5678, authorization=AUTH, repo_root=REPO,
                 authorization_checker=_auth_for_lease(lease), transport=FakeTransport(world),
                 command_runner=FakeCommands(world, pid=5678), environ={"CUDA_VISIBLE_DEVICES": UUID},
                 preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                 admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE,
                 now=lambda: "2026-12-10T12:00:02Z", process_id=222)
    assert not storage.exists("attempt-01/STOP.json") and not storage.exists("attempt-01/replay_preflight.json")


def test_replay_malformed_completed_reply_is_no_retry_stop(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    pid = sorted(loaded.primary_dev_non_inert)[0]
    with pytest.raises(A.ProtocolStop, match="malformed HTTP completion envelope"):
        _replay(world, storage, loaded, FakeTransport(world, {pid: A.ProtocolStop("malformed HTTP completion envelope")}))
    stop = json.loads(storage.read_bytes("attempt-01/STOP.json"))
    assert stop["kind"] == "protocol" and stop["retry_allowed"] is False


def test_release_guard_rechecked_before_score_sealing(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    calls = []
    def labels(*args):
        calls.append(args)
        return _label_loader(world)(*args)
    guards = iter([EMPTY_RELEASE, {"T0": ["late release"], "T1": []}])
    with pytest.raises(A.ProtocolStop, match="release row"):
        _score(world, storage, loaded, label_loader=labels, release_guard=lambda: next(guards))
    assert len(calls) == 2  # both receipted train/dev loaders ran before the sealing recheck
    assert storage.exists("attempt-01/preselect.json")
    assert not storage.exists("attempt-01/completion_receipt.json")
    assert json.loads(storage.read_bytes("attempt-01/STOP.json"))["retry_allowed"] is False


def test_replay_raw_mismatch_is_no_retry_stop(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    pid = sorted(loaded.primary_dev_non_inert)[0]
    changed = '{"p_no_effect": 0.9, "p_positive": 0.1, "size": "large"}'
    with pytest.raises(A.ProtocolStop, match="replay mismatch"):
        _replay(world, storage, loaded, FakeTransport(world, {pid: changed}))
    stop = json.loads(storage.read_bytes("attempt-01/STOP.json"))
    assert stop["kind"] == "protocol" and stop["retry_allowed"] is False
    assert not storage.exists("attempt-01/replay_receipt.json")


def test_replay_tolerance_boundary(world):
    def refresh_prediction_pin(storage):
        receipt = json.loads(storage.read_bytes("attempt-01/prediction_receipt.json"))
        receipt["predictions"]["sha256"] = A._sha(storage.read_bytes(path))
        storage.files["attempt-01/prediction_receipt.json"] = A._json_bytes(receipt)

    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    path = "attempt-01/uncalibrated_predictions.json"
    original = json.loads(storage.read_bytes(path))
    pid = sorted(loaded.primary_dev_non_inert)[0]
    tampered = copy.deepcopy(original)
    tampered["predictions"][pid][0] += A.REPLAY_TOLERANCE
    storage.files[path] = A._json_bytes(tampered)
    refresh_prediction_pin(storage)
    receipt = _replay(world, storage, loaded)
    assert receipt["max_abs_bin_probability_difference"] == pytest.approx(A.REPLAY_TOLERANCE)
    storage2, _, loaded2 = _build(world)
    _predict(world, storage2, loaded2)
    tampered = copy.deepcopy(original)
    tampered["predictions"][pid][0] += A.REPLAY_TOLERANCE + 1e-9
    storage2.files[path] = A._json_bytes(tampered)
    refresh_prediction_pin(storage2)
    with pytest.raises(A.ProtocolStop, match="replay mismatch"):
        _replay(world, storage2, loaded2)


class RecordingIsotonic:
    def __init__(self, events, captured):
        self.events, self.captured = events, captured
        self.maps = {"p_no_effect": ([0.0, 1.0], [0.0, 1.0]), "p_positive": ([0.0, 1.0], [0.0, 1.0])}

    def fit(self, raw, target, weights):
        self.events.append("fit")
        self.captured.update(raw=copy.deepcopy(raw), target=copy.deepcopy(target), weights=copy.deepcopy(weights))

    def __call__(self, key, value):
        return float(value)


def test_score_preselect_before_weighted_isotonic_and_near_zero_skip(world, monkeypatch):
    from r1.c3 import arms_freeze as AF
    near_zero_pid = "sweep2:digits_mlp__s2:t021"
    real_training_rows = AF.training_rows
    def with_near_zero(*args, **kwargs):
        rows = real_training_rows(*args, **kwargs)
        for row in rows:
            if row["proposal_id"] == near_zero_pid:
                row["soft"] = np.asarray([1.0] + [0.0] * 11)
        return rows
    monkeypatch.setattr(AF, "training_rows", with_near_zero)
    storage, _, loaded = _build(world)
    assert near_zero_pid in loaded.potential_ids and near_zero_pid not in loaded.positive_ids
    _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    events, captured = [], {}
    def scorer(predict, rows, bases):
        events.append("preselect")
        assert not storage.exists("attempt-01/preselect.json")
        row_ids = {row["proposal_id"] for row in rows}
        assert "sweep2:digits_mlp__s2:t023" in row_ids  # labelled inert no-op is scored
        assert "sweep2:digits_mlp__s2:t024" not in row_ids  # duplicate has no signed audit label
        values = predict(rows)
        assert values.shape == (len(rows), 12)
        return {"score": 0.25, "per_node": {"digits_mlp": 0.25, "mlab_cifar10": 0.25}, "left_out": {}}
    isotonic = RecordingIsotonic(events, captured)
    class FactoryMap:
        maps = isotonic.maps
        def fit(self, raw, target, weights):
            assert storage.exists("attempt-01/preselect.json")
            return isotonic.fit(raw, target, weights)
        def __call__(self, key, value):
            return isotonic(key, value)
    def factory():
        return FactoryMap()
    completion = _score(world, storage, loaded, preselect_scorer=scorer, isotonic_factory=factory)
    assert events == ["preselect", "fit"]
    assert captured["weights"]["p_no_effect"] == [1.0] * len(loaded.potential_ids)
    assert len(captured["raw"]["p_positive"]) == len(loaded.positive_ids)
    assert len(captured["raw"]["p_no_effect"]) == len(captured["raw"]["p_positive"]) + 1
    labels = {row["proposal_id"]: row for source in ("sweep2", "g5") for row in world["labels"][source]}
    assert labels[near_zero_pid]["delta_label"] == 0.0
    # Check the conditional target and sample weight on every positive-fit row.
    training = {}
    from r1.c3 import arms_freeze as AF
    for source in ("sweep2", "g5"):
        training[source] = AF.training_rows(source, world["tables"][source], world["labels"][source],
                                            assign=world["assignments"])
    soft = {row["proposal_id"]: np.asarray(row["soft"]) for rows in training.values() for row in rows}
    positive_order = sorted(loaded.positive_ids)
    for pid, target_value, weight in zip(positive_order, captured["target"]["p_positive"], captured["weights"]["p_positive"]):
        p = soft[pid]
        assert weight == pytest.approx(1.0 - p[0])
        assert target_value == pytest.approx((p[7:12].sum() + 0.5 * p[6]) / (1.0 - p[0]))
    assert set(completion) == F.COMPLETION_KEYS
    assert set(completion["calibration"]) == A.COMPLETION_CAL_KEYS
    assert completion["preselect"] == {"choice": "A4", "dev_values": {"A4": 0.25}}
    assert completion["calibration"]["near_zero_skipped"] == 1


def test_score_actual_calibration_excludes_fallbacks_and_preserves_vectors(world):
    storage, _, loaded = _build(world)
    fallback_ids = set(_potential_fallback_ids(world, loaded, 3))
    transport = FakeTransport(world, {pid: "bad json" for pid in fallback_ids})
    _predict(world, storage, loaded, transport)
    _replay(world, storage, loaded, FakeTransport(world, {pid: "bad json" for pid in fallback_ids}))
    completion = _score(world, storage, loaded)
    cal = completion["calibration"]
    assert cal["n_rows"] == len(loaded.potential_ids) - 3
    assert cal["positive_n_rows"] == len(loaded.positive_ids) - 3
    assert cal["fallback_excluded"] == 3 and cal["fallback_positive_excluded"] == 3
    assert cal["near_zero_skipped"] == 0
    assert cal["fit_ids_sha256"] == A._ids_sha(loaded.potential_ids - fallback_ids)
    artifact = json.loads(storage.read_bytes("attempt-01/calibration.json"))
    assert set(artifact) == A.CALIBRATION_KEYS and artifact["maps"].keys() == {"p_no_effect", "p_positive"}
    final = json.loads(storage.read_bytes("attempt-01/predictions.json"))["predictions"]
    assert set(final) == set(loaded.row_by_pid)
    for pid in fallback_ids:
        assert final[pid] == world["primary"]["rule_arms"]["A1"]["vectors"][loaded.nodes[pid]]
    for pid in loaded.inert_ids:
        assert final[pid] == [1.0] + [0.0] * 11
    assert completion["counts"]["n_fallback"] == 3
    assert {row["proposal_id"] for row in completion["fallbacks"]} == fallback_ids


def test_write_once_and_existing_attempt_refusal(world):
    storage, _, loaded = _build(world)
    storage.write_once("once.json", b"{}")
    with pytest.raises(A.ProtocolStop, match="overwrite"):
        storage.write_once("once.json", b"{}")
    _predict(world, storage, loaded)
    with pytest.raises(A.ProtocolStop, match="already exists"):
        _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    storage.write_once("attempt-01/preselect.json", b"{}")
    with pytest.raises(A.ProtocolStop, match="already exist"):
        _score(world, storage, loaded)
    assert not storage.exists("attempt-01/calibration.json")


def test_proc_reader_uses_process_generated_nul_fixture_and_rejects_legacy_tr_operand(tmp_path, monkeypatch):
    process = tmp_path / "4242"
    process.mkdir()
    cmdline, environ = process / "cmdline", process / "environ"
    script = (
        "import os, pathlib, sys\n"
        "cmdline, environ = sys.argv[1:3]\n"
        "pathlib.Path(cmdline).write_bytes(b'\\0'.join(os.fsencode(value) for value in sys.argv[3:]) + b'\\0')\n"
        "pathlib.Path(environ).write_bytes(b'\\0'.join(os.fsencode(key) + b'=' + os.fsencode(value) "
        "for key, value in os.environ.items()) + b'\\0')\n"
    )
    argv = ["/usr/bin/llama-server", "--port", "18999", "flag with spaces"]
    subprocess.run([sys.executable, "-c", script, str(cmdline), str(environ), *argv],
                   check=True, env={**os.environ, "CUDA_VISIBLE_DEVICES": UUID})
    monkeypatch.setattr(A, "PROC_ROOT", tmp_path)
    assert A._read_proc_text(4242, "cmdline", "server command line") == "\n".join(argv) + "\n"
    env_text = A._read_proc_text(4242, "environ", "server environment")
    assert [line for line in env_text.splitlines() if line.startswith("CUDA_VISIBLE_DEVICES=")] == [
        f"CUDA_VISIBLE_DEVICES={UUID}"]
    legacy = A._default_command(["tr", "\\0", "\\n", str(cmdline)])
    assert legacy.returncode != 0


@pytest.mark.skipif(not Path("/proc/self/cmdline").exists(), reason="requires Linux /proc")
def test_proc_reader_reads_live_linux_process():
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"],
                               env={**os.environ, "CUDA_VISIBLE_DEVICES": UUID})
    try:
        args_text = A._read_proc_text(process.pid, "cmdline", "server command line")
        assert args_text.splitlines()[0] == sys.executable
        env_text = A._read_proc_text(process.pid, "environ", "server environment")
        assert [line for line in env_text.splitlines() if line.startswith("CUDA_VISIBLE_DEVICES=")] == [
            f"CUDA_VISIBLE_DEVICES={UUID}"]
    finally:
        process.terminate()
        process.wait(timeout=5)


def test_proc_reader_refuses_missing_or_invalid_fields(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "PROC_ROOT", tmp_path)
    with pytest.raises(A.InfrastructureStop, match="cannot read /proc/4242/cmdline"):
        A._read_proc_text(4242, "cmdline", "server command line")
    with pytest.raises(A.ProtocolStop, match="invalid /proc field request"):
        A._read_proc_text(0, "cmdline", "server command line")
    with pytest.raises(A.ProtocolStop, match="invalid /proc field request"):
        A._read_proc_text(4242, "exe", "server executable")


def test_host_policy_peak_listener_loopback_and_full_argv(world):
    transport = FakeTransport(world)
    lease, measurement_raw, _, _ = _lease_bundle(world)
    with pytest.raises(A.ProtocolStop, match="preflight_measurement pin"):
        A.admit(runtime=world["runtime"], lease={"gpu_uuid": UUID}, preflight_peak_mib=20000,
                command_runner=FakeCommands(world, pid=None), environ={"CUDA_VISIBLE_DEVICES": UUID},
                measurement_loader=lambda path: measurement_raw)
    with pytest.raises(A.InfrastructureStop, match="below the signed admission floor"):
        A.admit(runtime=world["runtime"], lease=lease, preflight_peak_mib=20000,
                command_runner=FakeCommands(world, pid=None, free_mib=30000),
                environ={"CUDA_VISIBLE_DEVICES": UUID}, measurement_loader=lambda path: measurement_raw)
    with pytest.raises(A.InfrastructureStop, match="no llama-server already loaded"):
        A.admit(runtime=world["runtime"], lease=lease, preflight_peak_mib=20000,
                command_runner=FakeCommands(world, pid=1234), environ={"CUDA_VISIBLE_DEVICES": UUID},
                measurement_loader=lambda path: measurement_raw)
    kwargs = _admission_kwargs(world, transport)
    kwargs["endpoint"] = "http://192.0.2.1:18999"
    with pytest.raises(A.ProtocolStop, match="loopback"):
        A.preflight(**kwargs)
    class WrongListener(FakeCommands):
        def __call__(self, args):
            if args[0] == "ss":
                return SimpleNamespace(returncode=0, stdout='LISTEN 0 128 127.0.0.1:18999 0.0.0.0:* users:(("llama-server",pid=9999,fd=7))\n')
            return super().__call__(args)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = WrongListener(world)
    with pytest.raises(A.InfrastructureStop, match="listener PID"):
        A.preflight(**kwargs)
    process = world["proc_root"] / "1234"
    (process / "cmdline").write_bytes(b"/usr/bin/llama-server\0-c\032768\0")
    kwargs = _admission_kwargs(world, transport)
    with pytest.raises(A.ProtocolStop, match="full server argv"):
        A.preflight(**kwargs)
    _install_synthetic_proc(world["proc_root"], world["runtime"], (1234,))
    (process / "environ").write_bytes(
        b"CUDA_VISIBLE_DEVICES=GPU-99999999-9999-9999-9999-999999999999\0")
    kwargs = _admission_kwargs(world, transport)
    with pytest.raises(A.InfrastructureStop, match="server CUDA_VISIBLE_DEVICES"):
        A.preflight(**kwargs)
    _install_synthetic_proc(world["proc_root"], world["runtime"], (1234,))
    class MultiCardPid(FakeCommands):
        def __call__(self, args):
            if args[:2] == ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory"]:
                return SimpleNamespace(returncode=0, stdout=f"{UUID},{self.pid},llama-server,1000\n"
                                                             "GPU-99999999-9999-9999-9999-999999999999,"
                                                             f"{self.pid},llama-server,1000\n")
            return super().__call__(args)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = MultiCardPid(world)
    with pytest.raises(A.InfrastructureStop, match="duplicated or not isolated"):
        A.preflight(**kwargs)
    class WildcardListener(FakeCommands):
        def __call__(self, args):
            if args[0] == "ss":
                return SimpleNamespace(returncode=0, stdout='LISTEN 0 128 0.0.0.0:18999 0.0.0.0:* users:(("llama-server",pid=1234,fd=7))\n'
                                                             'LISTEN 0 128 127.0.0.1:18999 0.0.0.0:*\n')
            return super().__call__(args)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = WildcardListener(world)
    with pytest.raises(A.InfrastructureStop, match="loopback address"):
        A.preflight(**kwargs)


def test_authorization_refusals_happen_before_feature_reads(world):
    storage, result, _ = _build(world)
    reads = []
    original = storage.read_bytes
    def tracked(path):
        reads.append(path)
        return original(path)
    storage.read_bytes = tracked
    with pytest.raises(A.ProtocolStop, match="--authorization"):
        A.load_authorized_inputs(storage=storage, repo_root=REPO, authorization=None,
                                 expected_sha256=result["sha256"], authorization_checker=auth_ok)
    assert reads == ["inputs_manifest.json"]
    def wrong(path, sha256=None, *, root=None, inputs_sha256=None, n_predictions=None):
        raise F.A4FreezeError("authorization binds another inputs manifest")
    with pytest.raises(A.ProtocolStop, match="another inputs manifest"):
        A.load_authorized_inputs(storage=storage, repo_root=REPO, authorization=AUTH,
                                 expected_sha256=result["sha256"], authorization_checker=wrong)
    def unsigned(*args, **kwargs):
        raise F.A4FreezeError("A4 authorization is not signed")
    with pytest.raises(A.ProtocolStop, match="not signed"):
        A.load_authorized_inputs(storage=storage, repo_root=REPO, authorization=AUTH,
                                 expected_sha256=result["sha256"], authorization_checker=unsigned)
    assert reads == ["inputs_manifest.json"] * 3


def test_score_refuses_positive_population_tamper(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    omitted = sorted(loaded.positive_ids)[0]
    loaded.positive_ids.remove(omitted)
    loaded.manifest["calibration"]["positive_ids"] = sorted(loaded.positive_ids)
    loaded.manifest["calibration"]["positive_ids_sha256"] = A._ids_sha(loaded.positive_ids)
    loaded.manifest["calibration"]["n_positive_rows"] = len(loaded.positive_ids)
    with pytest.raises(A.ProtocolStop, match="rederive"):
        _score(world, storage, loaded)


def test_score_refuses_omitted_receipted_label(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    victim = sorted(loaded.potential_ids)[0]
    def omitted_loader(release_root, source, receipt_sha256):
        labels, receipt = _label_loader(world)(release_root, source, receipt_sha256)
        return [row for row in labels if row["proposal_id"] != victim], receipt
    with pytest.raises(A.ProtocolStop, match="without its label row"):
        _score(world, storage, loaded, label_loader=omitted_loader)


def test_completion_evidence_pins_and_attempt_two_prior_stop(world):
    storage, _, loaded = _build(world)
    _predict(world, storage, loaded)
    _replay(world, storage, loaded)
    completion = _score(world, storage, loaded)
    assert completion["prior_stop"] is None
    assert completion["traindev_label_values_read"] is True
    assert completion["test_label_values_read"] is False
    for key in ("prediction_receipt", "replay_receipt", "call_journal"):
        pin = completion[key]
        assert A._sha(storage.read_bytes(pin["path"])) == pin["sha256"]
    storage2, _, loaded2 = _build(world)
    failing = FakeTransport(world)
    def broken(*args, **kwargs):
        raise A.InfrastructureStop("synthetic loss")
    failing.complete = broken
    with pytest.raises(A.InfrastructureStop):
        _predict(world, storage2, loaded2, failing)
    _predict(world, storage2, loaded2, attempt=2, server_pid=2222, command_pid=2222)
    _replay(world, storage2, loaded2, attempt=2, server_pid=7777, command_pid=7777)
    completion2 = _score(world, storage2, loaded2, attempt=2)
    assert completion2["prior_stop"]["path"] == "attempt-01/STOP.json"
    assert A._sha(storage2.read_bytes(completion2["prior_stop"]["path"])) == completion2["prior_stop"]["sha256"]


def test_g5_tail_laws_real_receipt_shape():
    storage = MemoryStorage()
    build = {"source": "g5", "schema": "g5_t1_table/2", "proposals_sha256": "a" * 64,
             "nodes": {"mlgym_titanic": {"tails": "student_t", "nu": 5, "t_scale": "sd_matched"}}}
    raw = A._json_bytes(build)
    storage.write_once("inputs/g5/build.json", raw)
    receipt = {"inputs": {"proposals_sha256": "a" * 64},
               "integrity": {"completion": {"build_sha256": A._sha(raw)}}}
    assert A._g5_tail_laws(storage, receipt) == {"mlgym_titanic": ("student_t", 5)}


def test_end_to_end_artifacts_pass_assemble_and_check_record(checker_paper, tmp_path, monkeypatch):
    """Real synthetic git authority + real checker; only transport/commands/labels are fake."""
    p = checker_paper
    CHECK._primary(p, tmp_path, monkeypatch)
    root = tmp_path / "a4-run-artifacts"
    root.mkdir()
    from r1.c3 import p3_split
    assign = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(p3_split.P3_SPLIT_V2_SHA256)))
    tables = {"sweep2": [], "g5": []}
    labels = {"sweep2": [], "g5": []}
    for source, node in (("sweep2", "digits_mlp"), ("g5", "mlab_cifar10")):
        train_instance, dev_instance = CHECK._instance(node, "train"), CHECK._instance(node, "dev")
        for i in range(3329):
            instance = train_instance if i < 1664 else dev_instance
            seed = int(instance.rsplit("__s", 1)[1])
            row = _row(source, node, seed, i, noop=source == "sweep2" and i == 0)
            row["proposal_id"] = f"{source}:{instance}:t{i:04d}"
            row["instance"] = instance
            tables[source].append(row)
            labels[source].append(_label(row, divergent=source == "sweep2" and i == 1665))
    tables["sweep2"][1]["features"]["last_key_delta_z"] = math.nan
    table_bytes = {source: _raw_table_bytes(rows) for source, rows in tables.items()}
    train_instance = CHECK._instance("digits_mlp", "train")
    wdbc_instance = next(inst for inst, meta in assign.items()
                         if meta["node"] == "openml_wdbc" and meta["split"] == "train")
    wdbc_seed = int(wdbc_instance.rsplit("__s", 1)[1])
    sweep1 = [{"proposal_id": f"sweep1:{train_instance}:t9999", "instance": train_instance,
               "instance_seed": int(train_instance.rsplit("__s", 1)[1]),
               "node": "digits_mlp", "incumbent_hash": "s1-i", "candidate_hash": "s1-c",
               "features": {}},
              {"proposal_id": f"sweep1:{wdbc_instance}:t9999", "instance": wdbc_instance,
               "instance_seed": wdbc_seed, "node": "openml_wdbc", "incumbent_hash": "s2-i",
               "candidate_hash": "s2-c", "features": {}}]
    sweep1_path = tmp_path / "sweep1.jsonl"
    sweep1_path.write_bytes(_raw_table_bytes(sweep1))
    receipts = {}
    for source, tier in (("sweep2", "T0"), ("g5", "T1")):
        receipt = {"schema": "r1_c3_release_receipt/v2", "source": source, "tier": tier, "stage": "traindev",
                   "split_sha256": p3_split.P3_SPLIT_V2_SHA256,
                   "counts": {"evaluation_rows": 0, "released_label_rows": len(labels[source])}}
        raw = A._json_bytes(receipt)
        receipts[source] = {"receipt": receipt, "raw": raw, "labels": labels[source]}
    a1 = [0.0] + [1.0 / 11.0] * 11
    primary = {"schema": "r1_c3_arms_frozen/v1", "secondary_arms": [], "arms": {},
               "decisions": {"ARMS-SECONDARY": F.STAGED_ROW},
               "rule_arms": {"A1": {"constants": {"path": "synthetic/a1.json", "sha256": "d" * 64},
                                      "vectors": {"digits_mlp": a1, "mlab_cifar10": a1}}},
               "label_tables": {source: {"proposals_sha256": A._sha(table_bytes[source]),
                                          "receipt_sha256": A._sha(receipts[source]["raw"])}
                                for source in ("sweep2", "g5")},
               "feature_tables": {"sweep1": {"arms_proposals_sha256": A._sha(A._jsonl_bytes(sweep1))},
                                  **{source: {"proposals_sha256": A._sha(table_bytes[source])}
                                     for source in ("sweep2", "g5")}},
               "t0_nodes": ["digits_mlp"], "t1": {"suites": {"mlab_cifar10": "MLAgentBench"},
                                                   "modes": ["history"], "d3_k6": False},
               "split_file": {"path": "r1/c3/splits/c3_p3_split_v2.json", "sha256": p3_split.P3_SPLIT_V2_SHA256}}
    sweep1[0]["features"]["last_key_delta_z"] = math.nan
    sweep1_path.write_bytes(_raw_table_bytes(sweep1))
    primary["feature_tables"]["sweep1"]["arms_proposals_sha256"] = A._sha(sweep1_path.read_bytes())
    p.write(F.PRIMARY_RECORD_PATH, "```json\n" + json.dumps(primary, indent=1, sort_keys=True) + "\n```\n")
    p.commit("synthetic A4 runner primary")
    p.publish()
    p.plan([])
    monkeypatch.setattr(F, "PRIMARY_RECORD_SHA256", A._sha((p.root / F.PRIMARY_RECORD_PATH).read_bytes()))
    runtime = _world()["runtime"]
    monkeypatch.setattr(A, "PROC_ROOT", _install_synthetic_proc(
        tmp_path / "proc", runtime, (1234, 5678)))
    amendment = CHECK._amendment(p)
    supersession = CHECK._supersession(p, amendment)
    CHECK._ensure_code_review(p)
    execution_root = tmp_path / "a4-execution"
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(p.root), str(execution_root)], check=True)
    subprocess.run(["git", "-C", str(execution_root), "checkout", "-q", "--detach", p.a4_code_commit], check=True)
    storage = A.LocalStorage(root)
    built = A.build_inputs(artifact_root=root, storage=storage, root=p.root, primary=primary, runtime=runtime,
                           code_commit=p.a4_code_commit, code_review_commit=p.a4_review_commit, tables=table_bytes,
                           sweep1_rows=None, sweep1_path=sweep1_path, receipts=receipts, assignment_loader=lambda primary: assign,
                           expected_roster_sha256=A._ids_sha(row["proposal_id"] for rows in tables.values() for row in rows),
                           release_guard=lambda: F.test_release_rows(p.root))
    fake_world = {"runtime": runtime, "tables": tables}
    lease, measurement_raw, admission_raw, _ = _lease_bundle(fake_world)
    def measurement_loader(path, sha256, loader=None):
        if sha256 != A._sha(measurement_raw):
            raise F.A4FreezeError("synthetic measurement digest differs")
        return measurement_raw
    monkeypatch.setattr(F, "_read_measurement", measurement_loader)
    authorization = CHECK._authorization(p, amendment, supersession, built["sha256"], primary, runtime=runtime,
                                         measurement=lease["preflight_measurement"])
    auth_fields = F._key_value_block((p.root / authorization[0]).read_text(), "synthetic E2E authorization")
    assert auth_fields["model_sha256"] == runtime["model_sha256"]
    assert auth_fields["server_sha256"] == runtime["server_sha256"]
    assert auth_fields["template_path"] == runtime["template_path"]
    assert auth_fields["template_sha256"] == runtime["template_sha256"]
    assert not (execution_root / authorization[0]).exists()
    authority_head = subprocess.check_output(["git", "-C", str(p.root), "rev-parse", "HEAD"],
                                             stderr=subprocess.DEVNULL).decode().strip()
    assert authority_head != p.a4_code_commit
    monkeypatch.setattr(A, "_execution_root", lambda: execution_root)
    loaded = A.load_authorized_inputs(storage=storage, repo_root=p.root, authorization=authorization[0],
                                      expected_sha256=built["sha256"], assignment_loader=lambda primary: assign)
    assert loaded.manifest["code_commit"] == p.a4_code_commit
    with pytest.raises(A.ProtocolStop, match="running HEAD differs"):
        A._verify_code_commits(p.root, p.a4_code_commit, p.a4_review_commit, execution_root=p.root)
    replay_lease, replay_measurement_raw, replay_admission_raw, _ = _lease_bundle(
        fake_world, checked_utc="2026-12-10T12:00:01Z")
    common = dict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1,
                  authorization=authorization[0], repo_root=p.root, endpoint=ENDPOINT,
                  release_guard=lambda: F.test_release_rows(p.root))
    A.predict(**common, lease=lease, preflight_peak_mib=20000,
              measurement_loader=lambda path: measurement_raw, admission_loader=lambda path: admission_raw,
              server_pid=1234, process_id=111, transport=FakeTransport(fake_world),
              command_runner=FakeCommands(fake_world, pid=1234), environ={"CUDA_VISIBLE_DEVICES": UUID},
              now=lambda: NOW)
    uncalibrated_path = root / "attempt-01" / "uncalibrated_predictions.json"
    original_uncalibrated = uncalibrated_path.read_bytes()
    tampered = json.loads(original_uncalibrated)
    first_pid = sorted(tampered["predictions"])[0]
    tampered["predictions"][first_pid] = [1.0] + [0.0] * 11
    uncalibrated_path.write_text(json.dumps(tampered, sort_keys=True))
    with pytest.raises(A.ProtocolStop, match="differs from its receipt pin"):
        A.replay(**common, lease=replay_lease, preflight_peak_mib=20000,
                 measurement_loader=lambda path: replay_measurement_raw,
                 admission_loader=lambda path: replay_admission_raw,
                 server_pid=5678, process_id=222, transport=FakeTransport(fake_world),
                 command_runner=FakeCommands(fake_world, pid=5678), environ={"CUDA_VISIBLE_DEVICES": UUID},
                 now=lambda: "2026-12-10T12:00:02Z")
    uncalibrated_path.write_bytes(original_uncalibrated)
    A.replay(**common, lease=replay_lease, preflight_peak_mib=20000,
             measurement_loader=lambda path: replay_measurement_raw,
             admission_loader=lambda path: replay_admission_raw,
             server_pid=5678, process_id=222, transport=FakeTransport(fake_world),
             command_runner=FakeCommands(fake_world, pid=5678), environ={"CUDA_VISIBLE_DEVICES": UUID},
             now=lambda: "2026-12-10T12:00:02Z")
    def label_loader(release_root, source, receipt_sha256):
        assert receipt_sha256 == primary["label_tables"][source]["receipt_sha256"]
        return labels[source], receipts[source]["receipt"]
    completion = A.score(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1,
                         authorization=authorization[0], repo_root=p.root, release_root="synthetic-release",
                         label_loader=label_loader, release_guard=lambda: F.test_release_rows(p.root),
                         now=lambda: "2026-12-10T12:00:03Z")
    assert set(completion) == F.COMPLETION_KEYS
    preselect_repo = "docs/r1/arms_frozen/A4_PRESELECT_E2E.json"
    p.write(preselect_repo, storage.read_bytes("attempt-01/preselect.json").decode())
    p.commit("synthetic A4 runner PRE-SELECT")
    p.publish()
    record = F.assemble_record(amendment_path=amendment[0], authorization_path=authorization[0],
                               inputs_manifest="inputs_manifest.json",
                               completion_receipt="attempt-01/completion_receipt.json",
                               checkpoint="attempt-01/runtime.json", calibration="attempt-01/calibration.json",
                               predictions="attempt-01/predictions.json", preselect=preselect_repo,
                               code_commit=loaded.manifest["code_commit"], root=p.root, artefact_root=root)
    assert F.check_record(record, root=p.root, artefact_root=root)["artifacts_verified"] is True
    if RP is None:
        return  # runner split: release lifecycle is covered on the release branch
    record_path = "docs/r1/arms_frozen/A4_SUPPLEMENTARY_E2E.md"
    p.write(record_path, F.render_record(record))
    record_sha = A._sha((p.root / record_path).read_bytes())
    p.commit("synthetic final A4 supplementary record")
    p.publish()
    checker_sha = A._sha((p.root / F.A4_FREEZE_PATH).read_bytes())
    host_path = "docs/r1/reports/a4_e2e/HOST_CHECK.json"
    host_sha = CHECK.write_json(p.root / host_path, {
        "schema": F.HOST_CHECK_SCHEMA, "pass": True, "record_sha256": record_sha,
        "code_commit": loaded.manifest["code_commit"], "n_predictions": 6658, "artifacts_verified": True,
        "host_evidence_verified": True, "checker_code_sha256": checker_sha,
        "verification_scope": F.VERIFICATION_SCOPE})
    p.commit("synthetic final A4 host check")
    p.publish()
    review = CHECK._accepted_review(p, {"record_sha256": record_sha,
                                        "code_commit": loaded.manifest["code_commit"],
                                        "checker_code_sha256": checker_sha, "host_check_sha256": host_sha},
                                    "docs/r1/reviews/A4_E2E_REVIEW.md")
    p.commit("synthetic final A4 independent review")
    p.publish()
    confirm = F.supplementary_confirm_row_text(record_path=record_path, record_sha256=record_sha,
                                               host_check_path=host_path, host_check_sha256=host_sha,
                                               review_path=review[0], review_sha256=review[1],
                                               implementation_commit=loaded.manifest["code_commit"])
    authority_ids = {R.G5_TAILS_AMENDMENT_ROW, F.STAGED_ROW, F.AMENDMENT_ROW, F.SUPERSESSION_ROW, F.AUTH_ROW}
    authority_rows = [(key, decision) for key, decision in R.author_rows((p.root / "docs/r1/PLAN.md").read_text())
                      if key in authority_ids]
    tail_sha = A._sha((p.root / R.G5_TAILS_AMENDMENT_PATH).read_bytes())
    test_row = p.row("T0", "test", arms_path=F.PRIMARY_RECORD_PATH, arms=F.PRIMARY_RECORD_SHA256,
                     tail_amendment=tail_sha, a4_path=record_path, a4=record_sha,
                     a4_amendment_path=amendment[0], a4_amendment=amendment[1],
                     supersession_path=supersession[0], supersession=supersession[1])
    p.plan(authority_rows + [(F.SUPPLEMENTARY_CONFIRM_ROW, confirm)])
    p.plan(authority_rows + [(F.SUPPLEMENTARY_CONFIRM_ROW, confirm), (R.ROWS[("T0", "test")], test_row)])
    released = R.release_row("T0", "test", root=p.root)
    assert released["a4_disposition"] == "supplementary"
    assert len(F.secondary_predictions("T0", released, root=p.root, artefact_root=root)) == 6658
    assert RP.check_prerequisites("T0", released, root=p.root)["a4"]["status"] == "supplementary"


@pytest.mark.parametrize("message", ["A4 amendment is absent", "A4 amendment is not signed",
                                     "A4 amendment SHA-256 differs"])
def test_build_inputs_requires_signed_amendment_before_table_or_label_reads(world, message):
    accessed, labels = [], []
    class TrapTables(dict):
        def __getitem__(self, key):
            accessed.append(key)
            raise AssertionError("table access happened before the amendment gate")
    def refuse(root):
        raise F.A4FreezeError(message)
    def load_labels(*args):
        labels.append(args)
        raise AssertionError("label access happened before the amendment gate")
    with pytest.raises(A.ProtocolStop, match="signed A4 amendment refused"):
        A.build_inputs(artifact_root="synthetic", storage=MemoryStorage(), primary=world["primary"],
                       runtime=world["runtime"], code_commit=CODE, code_review_commit=REVIEW,
                       tables=TrapTables(world["table_bytes"]), sweep1_rows=world["sweep1"], receipts=None,
                       assignment_loader=lambda primary: world["assignments"],
                       population_loader=_synthetic_primary_dev, label_loader=load_labels,
                       amendment_checker=refuse, release_guard=lambda: EMPTY_RELEASE)
    assert accessed == [] and labels == []


@pytest.mark.parametrize("payload", [
    b"not json",
    b'{"choices":[{"message":{"content":"x"},"finish_reason":"stop"}]}',
    b'{"choices":[{"message":{"content":"x"},"finish_reason":"stop"}],"usage":{"prompt_tokens":true,"completion_tokens":1}}',
    b'{"choices":[{"message":{"content":"x","reasoning_content":{}},"finish_reason":"stop"}],"usage":{"prompt_tokens":1,"completion_tokens":1}}',
    b'{"choices":[],"usage":{"prompt_tokens":1,"completion_tokens":1}}',
])
def test_http_transport_malformed_envelopes_are_protocol_stops(monkeypatch, payload):
    class Response:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return payload
    monkeypatch.setattr(A.urllib.request, "urlopen", lambda request: Response())
    with pytest.raises(A.ProtocolStop, match="HTTP completion envelope"):
        A.HttpTransport(ENDPOINT).complete("synthetic", {"cache_prompt": False}, "synthetic-model")


def test_http_metadata_rejects_nonfinite_json(monkeypatch):
    class Response:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return b'{"value": NaN}'
    monkeypatch.setattr(A.urllib.request, "urlopen", lambda request: Response())
    with pytest.raises(A.InfrastructureStop, match="invalid strict JSON"):
        A.HttpTransport(ENDPOINT).get_json("/props")


def test_preflight_refuses_malformed_models_data_before_attempt(world):
    storage, _, loaded = _build(world)
    class BadModels(FakeTransport):
        def get_json(self, path):
            value = super().get_json(path)
            return {**value, "data": None} if path == "/v1/models" else value
    lease, measurement_raw, admission_raw, _ = _lease_bundle(world)
    with pytest.raises(A.InfrastructureStop, match="/v1/models data is malformed"):
        A.predict(storage=storage, loaded=loaded, run_id="synthetic-a4", attempt=1, lease=lease,
                  endpoint=ENDPOINT, server_pid=1234, authorization=AUTH, repo_root=REPO,
                  authorization_checker=_auth_for_lease(lease), transport=BadModels(world),
                  command_runner=FakeCommands(world), environ={"CUDA_VISIBLE_DEVICES": UUID},
                  preflight_peak_mib=20000, measurement_loader=lambda path: measurement_raw,
                  admission_loader=lambda path: admission_raw, release_guard=lambda: EMPTY_RELEASE)
    assert not storage.exists("attempt-01")


def test_prediction_malformed_http_envelope_is_protocol_stop_not_fallback(world):
    storage, _, loaded = _build(world)
    pid = sorted(set(loaded.row_by_pid) - loaded.inert_ids)[0]
    transport = FakeTransport(world, {pid: A.ProtocolStop("malformed HTTP completion envelope: bad JSON")})
    with pytest.raises(A.ProtocolStop, match="malformed HTTP completion envelope"):
        _predict(world, storage, loaded, transport)
    stop = json.loads(storage.read_bytes("attempt-01/STOP.json"))
    assert stop["kind"] == "protocol" and stop["retry_allowed"] is False
    assert not storage.exists("attempt-01/raw_answers.jsonl")
    assert _journal(storage, "attempt-01/calls.jsonl")[0]["status"] == "protocol"


def _prior_stop():
    return {"schema": A.STOP_SCHEMA, "pass": False, "run_id": "synthetic-a4", "attempt": 1,
            "prior_infrastructure_stop": False, "kind": "infrastructure", "retry_allowed": True,
            "reason": "synthetic transport loss", "sealed_utc": NOW}


@pytest.mark.parametrize("change", [
    {"schema": "wrong"}, {"run_id": "foreign"}, {"pass": True}, {"attempt": True}, {"attempt": 2},
    {"prior_infrastructure_stop": True}, {"kind": "protocol"}, {"retry_allowed": False},
    {"sealed_utc": "not-a-time"}, {"unexpected": "forbidden"},
])
def test_prior_stop_contract_rejects_malformed_or_foreign_stop(change):
    storage = MemoryStorage()
    storage.write_once("attempt-01/STOP.json", A._json_bytes({**_prior_stop(), **change}))
    with pytest.raises(A.ProtocolStop, match="preserved attempt-1 infrastructure STOP"):
        A._prior_infrastructure_stop(storage, 2, "synthetic-a4")


@pytest.mark.parametrize("operation", ["predict", "replay", "score"])
@pytest.mark.parametrize("missing", [False, True])
def test_attempt_two_admission_checks_full_prior_stop_in_every_operation(world, operation, missing):
    storage, _, loaded = _build(world)
    if not missing:
        storage.write_once("attempt-01/STOP.json", A._json_bytes({**_prior_stop(), "run_id": "foreign"}))
    transport = FakeTransport(world)
    with pytest.raises(A.ProtocolStop, match="missing|preserved attempt-1 infrastructure STOP"):
        if operation == "predict":
            _predict(world, storage, loaded, transport, attempt=2)
        elif operation == "replay":
            _replay(world, storage, loaded, transport, attempt=2)
        else:
            _score(world, storage, loaded, attempt=2, label_loader=lambda *args: pytest.fail("labels opened"))
    assert transport.calls == [] and transport.metadata_calls == []


def test_preflight_binds_real_props_template_admission_and_cotenants(world):
    transport = FakeTransport(world)
    result = A.preflight(**_admission_kwargs(world, transport))
    assert result["template_path"] == world["runtime"]["template_path"]
    assert result["template_sha256"] == world["runtime"]["template_sha256"]
    assert result["signed_admission_min_free_mib"] == F.MIN_ADMISSION_FREE_MIB
    assert result["props"]["default_generation_settings"]["params"]["temperature"] == 1.0
    assert result["props"]["default_generation_settings"]["n_ctx"] == 32768
    assert result["co_tenant_count"] == 0 and result["co_tenant_memory_mib"] == 0
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = FakeCommands(world, free_mib=20000)
    assert A.preflight(**kwargs)["free_memory_mib"] == 20000  # no post-load floor recheck
    class CoTenantCommands(FakeCommands):
        def __call__(self, args):
            if args[:2] == ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory"]:
                return SimpleNamespace(returncode=0, stdout=f"{UUID},{self.pid},llama-server,1000\n"
                                                             f"{UUID},9999,other-compute,2048\n")
            return super().__call__(args)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = CoTenantCommands(world)
    shared = A.preflight(**kwargs)
    assert shared["co_tenant_count"] == 1 and shared["co_tenant_memory_mib"] == 2048
    class WrongTemplate(FakeCommands):
        def __call__(self, args):
            if args[0] == "sha256sum" and args[1] == world["runtime"]["template_path"]:
                return SimpleNamespace(returncode=0, stdout="0" * 64 + "  " + args[1] + "\n")
            return super().__call__(args)
    kwargs = _admission_kwargs(world, transport)
    kwargs["command_runner"] = WrongTemplate(world)
    with pytest.raises(A.InfrastructureStop, match="template source digest"):
        A.preflight(**kwargs)
    class WrongContext(FakeTransport):
        def get_json(self, path):
            value = super().get_json(path)
            if path == "/props":
                value = copy.deepcopy(value)
                value["default_generation_settings"]["n_ctx"] = 4096
            return value
    kwargs = _admission_kwargs(world, WrongContext(world))
    with pytest.raises(A.InfrastructureStop, match="n_ctx/total_slots"):
        A.preflight(**kwargs)
    high_floor = copy.deepcopy(world["runtime"])
    high_floor["admission_min_free_mib"] = 90000
    kwargs = _admission_kwargs(world, transport)
    kwargs["runtime"] = high_floor
    with pytest.raises(A.ProtocolStop, match="does not bind the measured peak"):
        A.preflight(**kwargs)


def test_lightgbm_not_imported():
    assert "lightgbm" not in sys.modules
