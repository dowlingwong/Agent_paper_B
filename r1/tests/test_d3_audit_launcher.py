"""Synthetic fixtures for production G6 staging, dispatch, and G7 input bytes."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from r1.c3.d3 import audit as g6, audit_launcher as launcher
from r1.c3.d3.assemble import load_audits
from r1.c3.d3.campaign_chunk import sha256sums
from r1.c3.d3.snapshots import config_sha256


NODE = "digits_mlp"
START = {"train.py": "1"}
MID = {"train.py": "2"}
END = {"train.py": "3"}


def runner(node, files, seeds):
    return [g6.Run(seed, int(files["train.py"]) + seed / 10000, f"{node}-{files['train.py']}-{seed}")
            for seed in seeds]


def factory(case, scratch, runtime):
    return runner


def failure_factory(case, scratch, runtime):
    def fail(node, files, seeds):
        return [g6.Run(seed, float("nan"), "synthetic-failure") for seed in seeds]
    return fail


def sample(out, phase, active):
    return None


def input_case(chunk, arm, seed, *, w=7):
    instance = f"{NODE}__s{seed}"
    path = chunk / "campaigns" / instance
    snap = path / "snapshots"
    snap.mkdir(parents=True)
    identity = {"schema": g6.SNAPSHOT_SCHEMA, "stage": "a", "arm": arm, "node": NODE,
                "repetition": 0, "instance_id": instance}
    for name, files, count in (("w5.json", MID, 5), ("final.json", END if w else START, w)):
        if count > w:
            continue
        launcher._write(snap / name, {**identity, "w": count, "worker_runs": count, "final": name == "final.json",
                                     "ended_on": "llm_call_cap", "start_config": START, "incumbent_config": files,
                                     "config_sha256": config_sha256(files)})
    if w:
        keep = path / "keeps"
        keep.mkdir()
        for count, files in ((5, MID), (7, END)):
            launcher._write(keep / f"keep-{count}.json", {"keep_run": count, "files": files,
                                                         "config_sha256": config_sha256(files)})
    return launcher.Case("a", arm, NODE, 0, instance, seed, path, w)


def test_parallel_aggregates_and_provenance_match_sequential_g6_byte_for_byte(tmp_path):
    groups = {}
    chunks = []
    for arm in ("A0", "A0R"):
        chunk = tmp_path / arm
        chunks.append(chunk)
        groups["a", arm, 0] = [input_case(chunk, arm, 6201), input_case(chunk, arm, 6202),
                               input_case(chunk, arm, 6203, w=0)]
    sequential = tmp_path / "sequential"
    sequential.mkdir()
    cache = g6.Cache(sequential / "cache.jsonl")
    for chunk in chunks:
        g6.audit_chunk(chunk, sequential, sigma_node=2.0, runner=runner, cache=cache)

    parallel = tmp_path / "parallel"
    parallel.mkdir()
    assert launcher._run_groups(groups, parallel, tmp_path / "runtime", {NODE: 2.0}, {}, workers=2,
                                runner_factory=factory, sample=sample) == 6
    for name in (*launcher.AGGREGATES, "cache.jsonl"):
        assert (parallel / name).read_bytes() == (sequential / name).read_bytes(), name
    for record in sequential.glob("a/**/*.json"):
        assert (parallel / record.relative_to(sequential)).read_bytes() == record.read_bytes()
    records = load_audits([parallel])
    assert len(records) == 16
    assert all(not rec["campaign_id"].endswith("__s6203__r0") for rec in records)
    assert len(g6.Cache(parallel / "cache.jsonl").rows) == 60


def test_failed_seed_refuses_merge(tmp_path):
    case = input_case(tmp_path / "chunk", "A0", 6201)
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(g6.AuditStop, match="non-finite"):
        launcher._run_groups({("a", "A0", 0): [case]}, out, tmp_path / "scratch", {NODE: 2}, {}, workers=1,
                             runner_factory=failure_factory, sample=sample)
    assert not (out / "g7_rows.jsonl").exists()


@pytest.fixture
def staging_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(launcher.design, "ARMS_D3A", ("A0",))
    monkeypatch.setattr(launcher.design, "NODES", (NODE,))
    monkeypatch.setattr(launcher.design, "INSTANCE_SEEDS", (6201,))
    source = tmp_path / "source"
    chunk = source / f"A0__{NODE}__r0"
    case = input_case(chunk, "A0", 6201)
    # Full source manifests have rows for many more paths. Projection needs
    # only chunk/ledger metadata and the sealed snapshots/keeps.
    (case.source / "events.jsonl").write_text("synthetic source-only event\n")
    manifest = launcher._manifest_bytes(launcher.REPO)
    sha256sums(chunk)
    _, _, metadata, launch = launcher._chunk_files(
        (chunk / launcher.SEAL).read_bytes()
        + ("0" * 64 + "  chunk.json\n" + "0" * 64 + "  retry_ledger.json\n").encode(),
        "A0", NODE, 0, manifest,
    )
    launcher._write(chunk / "chunk.json", metadata)
    launcher._write(chunk / "retry_ledger.json", {
        "schema": "r1_d3_retry_ledger/v1", "run_id": launcher.RUN_ID,
        "chunk": {**{key: launch[key] for key in ("stage", "node", "arm", "repetition", "instance_seeds")},
                  "manifest_sha256": launcher.MANIFEST_SHA, "gpu_model": metadata["gpu_model"]},
        "attempts": [{"attempt_id": "a02-fixture", "state": "current"}],
    })
    sha256sums(chunk)
    capture = tmp_path / "capture"
    capture.mkdir()
    launch_status = {"attempt": "a02", "host": "ucrtasl", "checkout": launcher.CAMPAIGN_PAPER,
                     "manifest_sha256": launcher.MANIFEST_SHA, "note_sha256": launcher.CAMPAIGN_NOTE_SHA,
                     "chunks": "1", "production_run_id": launcher.RUN_ID, "driver_rc": "0",
                     "ended_utc": "2026-11-30T22:00:00Z"}
    (capture / "launch.status").write_text("".join(f"{k}={v}\n" for k, v in launch_status.items()))
    (capture / "DRIVER_EXIT").write_text("0\n")
    (capture / "status.log").write_text("2026-11-30T22:00:00Z chunk_rc=0 tag=01\n")
    return source, capture, chunk, case, manifest


def admission(chunk, failures=0):
    data = json.dumps({"schema": "r1_d3a_audit_admission/v1", "run_id": launcher.RUN_ID,
                       "attempt": "a02", "predeclaration_sha256": launcher.PREDECL_SHA,
                       "section_10_verdict": "PASS",
                       "chunks": {chunk.name: {"seal_sha256": launcher._sha((chunk / launcher.SEAL).read_bytes()),
                                               "charged_runs": 7, "worker_failures": failures}}}).encode()
    return data, launcher._sha(data)


def test_stage_only_audit_inputs_and_refuse_transit_tampering(tmp_path, staging_fixture):
    source, capture, chunk, case, manifest = staging_fixture
    staged = tmp_path / "staged"
    data, digest = admission(chunk)
    launcher._staging(source, capture, staged, manifest, data, digest)
    groups, _ = launcher._inputs(staged, manifest, digest)
    with pytest.raises(g6.AuditStop, match="independent-review handoff"):
        launcher._inputs(staged, manifest, "0" * 64)
    staged_case, = groups["a", "A0", 0]
    assert staged_case.source.is_relative_to(staged)
    assert staged_case.instance == case.instance
    assert not (staged_case.source / "events.jsonl").exists()
    assert (staged_case.source / "keeps/keep-7.json").is_file()
    (staged_case.source / "snapshots/final.json").write_text("{}")
    with pytest.raises(g6.AuditStop, match="source seal differs"):
        launcher._inputs(staged, manifest, digest)


def test_transfer_rejects_extra_keep_absent_from_original_seal(tmp_path, staging_fixture):
    source, capture, chunk, _, manifest = staging_fixture
    staged = tmp_path / "staged"
    data, digest = admission(chunk)
    launcher._staging(source, capture, staged, manifest, data, digest)
    bad_keep = staged / chunk.name / "campaigns" / f"{NODE}__s6201" / "keeps" / "keep-6.json"
    bad_keep.write_text("this data must not be read")
    (staged / launcher.SEAL).rename(tmp_path / "original.SHA256SUMS")
    launcher._seal(staged)
    with pytest.raises(g6.AuditStop, match="exact G1 and admission artifact roster"):
        launcher._inputs(staged, manifest, digest)


def test_transfer_rejects_noncanonical_chunk_exit_bytes(tmp_path, staging_fixture):
    source, capture, chunk, _, manifest = staging_fixture
    staged = tmp_path / "staged"
    data, digest = admission(chunk)
    launcher._staging(source, capture, staged, manifest, data, digest)
    with (staged / "a02/chunk-exits.txt").open("a") as statuses:
        statuses.write("added line\n")
    with pytest.raises(g6.AuditStop, match="staged chunk exit bytes"):
        launcher._inputs(staged, manifest, digest)


def test_incomplete_chunk_exit_refuses_and_seals_stop(tmp_path, staging_fixture):
    source, capture, chunk, _, manifest = staging_fixture
    (capture / "status.log").write_text("2026-11-30T22:00:00Z chunk_rc=90 tag=01\n")
    out = tmp_path / "staged"
    with pytest.raises(g6.AuditStop, match="successful chunk exits"):
        launcher._staging(source, capture, out, manifest, *admission(chunk))
    assert "STOP.json" in launcher._entries((out / launcher.SEAL).read_bytes())
    assert not (out / launcher.STAGE_RECORD).exists()


def test_missing_original_keep_refuses(tmp_path, staging_fixture):
    source, capture, chunk, case, manifest = staging_fixture
    (case.source / "keeps/keep-7.json").rename(tmp_path / "misplaced.json")
    with pytest.raises(g6.AuditStop, match="missing regular file"):
        launcher._staging(source, capture, tmp_path / "out", manifest, *admission(chunk))


def test_stage_pool_above_frozen_rate_is_a_stop(tmp_path, staging_fixture):
    source, capture, chunk, _, manifest = staging_fixture
    out = tmp_path / "out"
    with pytest.raises(g6.AuditStop, match="2/7 exceeds 18.53%"):
        launcher._staging(source, capture, out, manifest, *admission(chunk, failures=2))
    assert "STOP.json" in launcher._entries((out / launcher.SEAL).read_bytes())
    assert not (out / launcher.STAGE_RECORD).exists()


def test_co_tenancy_recheck_uses_actual_worker_count(tmp_path, monkeypatch):
    monkeypatch.setattr(launcher.os, "getloadavg", lambda: (31.0, 26.0, 22.0))
    with pytest.raises(launcher.CapacityUnavailable, match="9.00 free"):
        launcher._sample(tmp_path, "prelaunch", 0)
    launcher._sample(tmp_path, "during", 2)
    with pytest.raises(g6.AuditStop, match="co-tenancy breach"):
        launcher._sample(tmp_path, "during", 0)
    entries = [json.loads(line) for line in (tmp_path / "cotenancy.log").read_text().splitlines()]
    assert [(row["our_workers"], row["free_for_others"], row["ok"]) for row in entries] == [
        (0, 9.0, False), (2, 11.0, True), (0, 9.0, False),
    ]
